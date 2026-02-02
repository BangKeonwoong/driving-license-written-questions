#!/usr/bin/env python3
import argparse
import csv
import hashlib
import json
import os
import sys
from datetime import datetime
from typing import List, Optional


def _norm_space(s: str) -> str:
    return " ".join((s or "").replace("\u00a0", " ").split()).strip()


def _stable_id(source_name: str, prompt: str, choices: Optional[List[str]]) -> str:
    base = source_name + "\n" + _norm_space(prompt)
    if choices:
        base += "\n" + "\n".join(_norm_space(c) for c in choices if c is not None)
    digest = hashlib.sha256(base.encode("utf-8")).hexdigest()[:16]
    return f"q_{digest}"


def _as_int_if_possible(value: str):
    v = _norm_space(value)
    if v == "":
        return None
    try:
        return int(v)
    except ValueError:
        return v


def main() -> int:
    p = argparse.ArgumentParser(description="Normalize driving test questions from CSV into JSONL.")
    p.add_argument("--input", required=True, help="Input CSV path")
    p.add_argument("--mapping", required=True, help="JSON mapping file (field -> column name)")
    p.add_argument("--out", required=True, help="Output JSONL path")
    p.add_argument("--source-name", default="unknown", help="Source name to store in each record")
    p.add_argument("--source-year", type=int, default=None, help="Source year (optional)")
    p.add_argument("--exam", default="학과", help="Exam type")
    p.add_argument("--vehicle", default="2종자동", help="Vehicle type")
    args = p.parse_args()

    with open(args.mapping, "r", encoding="utf-8") as f:
        mapping = json.load(f)

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)

    written = 0
    now = datetime.now().strftime("%Y-%m-%d")
    with open(args.out, "w", encoding="utf-8") as out_f:
        with open(args.input, "r", encoding="utf-8-sig", newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                prompt = _norm_space(row.get(mapping.get("prompt", ""), ""))
                if not prompt:
                    continue

                choices: List[str] = []
                for key in ("choice_1", "choice_2", "choice_3", "choice_4", "choice_5"):
                    col = mapping.get(key)
                    if not col:
                        continue
                    val = _norm_space(row.get(col, ""))
                    if val != "":
                        choices.append(val)
                choices_or_none: Optional[List[str]] = choices if choices else None

                provided_id_col = mapping.get("id")
                provided_id = _norm_space(row.get(provided_id_col, "")) if provided_id_col else ""
                record_id = provided_id if provided_id else _stable_id(args.source_name, prompt, choices_or_none)

                answer_col = mapping.get("answer")
                answer_val = row.get(answer_col, "") if answer_col else ""
                answer = _as_int_if_possible(answer_val)
                if answer is None:
                    continue

                explanation_col = mapping.get("explanation")
                explanation = _norm_space(row.get(explanation_col, "")) if explanation_col else ""
                explanation = explanation if explanation else None

                qtype_col = mapping.get("question_type")
                qtype = _norm_space(row.get(qtype_col, "")) if qtype_col else ""
                qtype = qtype if qtype else None

                tags_col = mapping.get("tags")
                tags_raw = row.get(tags_col, "") if tags_col else ""
                tags = (
                    [t for t in (_norm_space(tags_raw).replace(",", " ").split(" ")) if t] if tags_raw else []
                )

                record = {
                    "id": record_id,
                    "source": {
                        "name": args.source_name,
                        "file": os.path.basename(args.input),
                        "year": args.source_year,
                        "url": None,
                        "imported_at": now,
                    },
                    "exam": args.exam,
                    "vehicle": args.vehicle,
                    "question_type": qtype,
                    "prompt": prompt,
                    "choices": choices_or_none,
                    "answer": answer,
                    "explanation": explanation,
                    "tags": tags,
                    "difficulty": None,
                    "skill": None,
                    "common_trap": None,
                    "stats": {"attempts": 0, "wrong_count": 0, "last_seen": None, "next_review": None},
                }
                out_f.write(json.dumps(record, ensure_ascii=False) + "\n")
                written += 1

    print(f"Wrote {written} records to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
