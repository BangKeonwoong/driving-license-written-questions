#!/usr/bin/env python3
import argparse
import csv
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Split review queue TSV into smaller batch TSV files.")
    p.add_argument("--input", default="02_review/queue.tsv", help="Input TSV path")
    p.add_argument("--out-dir", default="02_review/batches", help="Output directory")
    p.add_argument("--batch-size", type=int, default=50, help="Rows per batch")
    args = p.parse_args()

    in_path = Path(args.input)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    with in_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        rows = list(reader)
        fieldnames = reader.fieldnames or []

    if not fieldnames:
        raise SystemExit("No header found in input TSV")

    total = len(rows)
    batches = (total + args.batch_size - 1) // args.batch_size
    for b in range(batches):
        start = b * args.batch_size
        end = min(total, (b + 1) * args.batch_size)
        out_path = out_dir / f"batch_{b+1:03d}.tsv"
        with out_path.open("w", encoding="utf-8", newline="") as f:
            w = csv.DictWriter(f, fieldnames=fieldnames, delimiter="\t")
            w.writeheader()
            w.writerows(rows[start:end])

    print(f"Wrote {batches} batch files to {out_dir} (total rows={total})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

