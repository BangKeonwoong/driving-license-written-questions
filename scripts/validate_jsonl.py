#!/usr/bin/env python3
import argparse
import json
from pathlib import Path


REQUIRED_TOP = ("id", "source", "exam", "vehicle", "prompt", "answer")


def main() -> int:
    p = argparse.ArgumentParser(description="Lightweight validation for normalized question JSONL.")
    p.add_argument("--input", required=True, help="Input JSONL path")
    args = p.parse_args()

    path = Path(args.input)
    bad = 0
    total = 0
    seen_ids = set()
    with path.open("r", encoding="utf-8") as f:
        for i, line in enumerate(f, start=1):
            line = line.strip()
            if not line:
                continue
            total += 1
            try:
                obj = json.loads(line)
            except json.JSONDecodeError:
                bad += 1
                print(f"[line {i}] invalid json")
                continue

            missing = [k for k in REQUIRED_TOP if k not in obj or obj.get(k) in (None, "")]
            if missing:
                bad += 1
                print(f"[line {i}] missing {missing}")
                continue

            qid = obj.get("id")
            if qid in seen_ids:
                bad += 1
                print(f"[line {i}] duplicate id: {qid}")
                continue
            seen_ids.add(qid)

            prompt = obj.get("prompt")
            if not isinstance(prompt, str) or not prompt.strip():
                bad += 1
                print(f"[line {i}] invalid prompt")
                continue

            choices = obj.get("choices")
            if choices is not None:
                if not isinstance(choices, list) or len(choices) < 2 or not all(
                    isinstance(c, str) and c.strip() for c in choices
                ):
                    bad += 1
                    print(f"[line {i}] invalid choices")
                    continue

    print(f"Checked {total} records; bad={bad}")
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    raise SystemExit(main())

