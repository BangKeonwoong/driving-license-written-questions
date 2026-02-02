#!/usr/bin/env python3
import argparse
import json
from collections import Counter
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Quick stats from normalized question JSONL.")
    p.add_argument("--input", required=True, help="Input JSONL path")
    args = p.parse_args()

    path = Path(args.input)
    total = 0
    tag_counter = Counter()
    type_counter = Counter()
    with path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            total += 1
            type_counter[obj.get("question_type") or "unknown"] += 1
            for t in obj.get("tags") or []:
                tag_counter[t] += 1

    print(f"total={total}")
    print("question_type:")
    for k, v in type_counter.most_common():
        print(f"  {k}\t{v}")
    if tag_counter:
        print("top tags:")
        for k, v in tag_counter.most_common(30):
            print(f"  {k}\t{v}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

