#!/usr/bin/env python3
import argparse
import csv
import json
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Build a TSV review queue from normalized JSONL.")
    p.add_argument("--input", required=True, help="Input JSONL path")
    p.add_argument("--out", default="02_review/queue.tsv", help="Output TSV path")
    args = p.parse_args()

    input_path = Path(args.input)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rows = []
    with input_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            rows.append(
                {
                    "id": obj.get("id", ""),
                    "tags": " ".join(obj.get("tags", []) or []),
                    "difficulty": obj.get("difficulty") or "",
                    "skill": obj.get("skill") or "",
                    "common_trap": obj.get("common_trap") or "",
                    "concept_note": "",
                    "keep_verbatim": "",
                }
            )

    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "id",
                "tags",
                "difficulty",
                "skill",
                "common_trap",
                "concept_note",
                "keep_verbatim",
            ],
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

