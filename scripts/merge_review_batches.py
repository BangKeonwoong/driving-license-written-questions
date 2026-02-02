#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path


def _read_tsv(path: Path) -> tuple[list[str], list[dict]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = list(reader)
        if not reader.fieldnames:
            raise SystemExit(f"No header found: {path}")
        return list(reader.fieldnames), rows


def main() -> int:
    p = argparse.ArgumentParser(description="Merge edited batch TSV files back into the main review queue TSV.")
    p.add_argument("--queue", default="02_review/queue.tsv", help="Main queue TSV path")
    p.add_argument("--batches-dir", default="02_review/batches", help="Directory with batch_*.tsv")
    p.add_argument("--out", default=None, help="Output TSV path (default: overwrite --queue)")
    args = p.parse_args()

    queue_path = Path(args.queue)
    batches_dir = Path(args.batches_dir)
    out_path = Path(args.out) if args.out else queue_path

    fieldnames, queue_rows = _read_tsv(queue_path)
    if "id" not in fieldnames:
        raise SystemExit("Queue TSV must contain 'id' column")

    by_id: dict[str, dict] = {}
    order: list[str] = []
    for row in queue_rows:
        qid = row.get("id", "")
        if not qid:
            continue
        by_id[qid] = row
        order.append(qid)

    batch_files = sorted(batches_dir.glob("batch_*.tsv"))
    if not batch_files:
        raise SystemExit(f"No batch files found in {batches_dir}")

    updated = 0
    for bf in batch_files:
        b_fields, b_rows = _read_tsv(bf)
        if b_fields != fieldnames:
            raise SystemExit(f"Header mismatch in {bf} (expected {fieldnames}, got {b_fields})")
        for row in b_rows:
            qid = row.get("id", "")
            if not qid or qid not in by_id:
                continue
            by_id[qid] = row
            updated += 1

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t")
        w.writeheader()
        for qid in order:
            w.writerow(by_id[qid])

    print(f"Merged {len(batch_files)} batch files; updated_rows={updated}; wrote {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

