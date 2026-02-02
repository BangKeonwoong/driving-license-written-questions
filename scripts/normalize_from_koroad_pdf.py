#!/usr/bin/env python3
import argparse
import json
import os
import re
from datetime import datetime
from typing import Dict, List, Optional, Tuple, Union

import fitz  # PyMuPDF


QUESTION_START_RE = re.compile(r"^(\d+)\.\s*(.*)$")
CHOICE_RE = re.compile(r"^[\s]*([①②③④⑤])\s*(.*)$")
ANSWER_RE = re.compile(r"^■\s*정답\s*[:：]\s*(.*)$")
EXPL_RE = re.compile(r"^■\s*해설\s*[:：]\s*(.*)$")


def _norm_space(s: str) -> str:
    return " ".join((s or "").replace("\u00a0", " ").split()).strip()


def _parse_answer(raw: str) -> Union[int, str, List[int]]:
    raw = _norm_space(raw)
    nums = [int(x) for x in re.findall(r"\d+", raw)]
    if len(nums) == 1:
        return nums[0]
    if len(nums) > 1:
        return nums
    return raw


def _guess_question_type(prompt: str) -> Optional[str]:
    p = prompt or ""
    if "동영상" in p or "홈페이지 참조" in p:
        return "video"
    return "text"


def _split_choices_inline(line: str) -> List[Tuple[str, str]]:
    markers = ["①", "②", "③", "④", "⑤"]
    positions = [(line.find(m), m) for m in markers if m in line]
    positions = [p for p in positions if p[0] >= 0]
    positions.sort(key=lambda x: x[0])
    if not positions:
        return []

    chunks: List[Tuple[str, str]] = []
    first_pos, first_marker = positions[0]
    if first_pos > 0:
        prefix = line[:first_pos].strip()
        if prefix:
            chunks.append(("①", prefix))

    for i, (pos, marker) in enumerate(positions):
        start = pos + len(marker)
        end = positions[i + 1][0] if i + 1 < len(positions) else len(line)
        text = line[start:end].strip()
        if text:
            chunks.append((marker, text))
    return chunks


def _finalize_question(
    qnum: int,
    raw_qnum: Optional[int],
    page: Optional[int],
    prompt_lines: List[str],
    choices_by_key: Dict[str, List[str]],
    answer_raw: Optional[str],
    explanation_lines: List[str],
    source_name: str,
    source_file: str,
    source_year: Optional[int],
    imported_at: str,
    exam: str,
    vehicle: str,
) -> Optional[dict]:
    prompt = _norm_space(" ".join(_norm_space(x) for x in prompt_lines if _norm_space(x)))
    if not prompt:
        return None

    choice_order = ["①", "②", "③", "④", "⑤"]
    choices: List[str] = []
    for k in choice_order:
        if k in choices_by_key:
            choices.append(_norm_space(" ".join(_norm_space(x) for x in choices_by_key[k] if _norm_space(x))))

    answer = _parse_answer(answer_raw or "")
    if answer in ("", None):
        return None

    explanation = _norm_space(" ".join(_norm_space(x) for x in explanation_lines if _norm_space(x)))
    explanation = explanation if explanation else None

    record_id = f"koroad_{imported_at.replace('-', '')}_{qnum:04d}"

    meta = {"qnum": qnum}
    if raw_qnum is not None:
        meta["raw_qnum"] = raw_qnum
    if page is not None:
        meta["page"] = page

    return {
        "id": record_id,
        "source": {
            "name": source_name,
            "file": os.path.basename(source_file),
            "year": source_year,
            "url": None,
            "imported_at": imported_at,
        },
        "exam": exam,
        "vehicle": vehicle,
        "question_type": _guess_question_type(prompt),
        "prompt": prompt,
        "choices": choices if choices else None,
        "answer": answer,
        "explanation": explanation,
        "tags": [],
        "difficulty": None,
        "skill": None,
        "common_trap": None,
        "stats": {"attempts": 0, "wrong_count": 0, "last_seen": None, "next_review": None},
        "meta": meta,
    }


def normalize_pdf(
    pdf_path: str,
    *,
    source_name: str,
    source_year: Optional[int],
    exam: str,
    vehicle: str,
    imported_at: str,
    max_questions: Optional[int],
) -> List[dict]:
    doc = fitz.open(pdf_path)
    questions: List[dict] = []

    current_raw_qnum: Optional[int] = None
    current_page: Optional[int] = None
    prompt_lines: List[str] = []
    choices_by_key: Dict[str, List[str]] = {}
    last_choice_key: Optional[str] = None
    answer_raw: Optional[str] = None
    explanation_lines: List[str] = []
    state: Optional[str] = None  # prompt|choices|explanation

    def flush():
        nonlocal current_raw_qnum, current_page, prompt_lines, choices_by_key, last_choice_key, answer_raw, explanation_lines, state
        if current_raw_qnum is None:
            return
        candidate_qnum = len(questions) + 1
        rec = _finalize_question(
            candidate_qnum,
            current_raw_qnum,
            current_page,
            prompt_lines,
            choices_by_key,
            answer_raw,
            explanation_lines,
            source_name,
            pdf_path,
            source_year,
            imported_at,
            exam,
            vehicle,
        )
        if rec is not None:
            questions.append(rec)
        current_raw_qnum = None
        current_page = None
        prompt_lines = []
        choices_by_key = {}
        last_choice_key = None
        answer_raw = None
        explanation_lines = []
        state = None

    for page_index in range(doc.page_count):
        text = doc.load_page(page_index).get_text("text")
        for raw_line in text.splitlines():
            line = raw_line.strip()
            if not line:
                continue

            m_q = QUESTION_START_RE.match(line)
            if m_q:
                if max_questions is not None and len(questions) >= max_questions:
                    flush()
                    return questions
                flush()
                current_raw_qnum = int(m_q.group(1))
                current_page = page_index + 1
                prompt_lines = [m_q.group(2)]
                state = "prompt"
                continue

            if current_raw_qnum is None:
                continue

            m_a = ANSWER_RE.match(line)
            if m_a:
                answer_raw = m_a.group(1)
                state = None
                continue

            m_e = EXPL_RE.match(line)
            if m_e:
                explanation_lines = [m_e.group(1)]
                state = "explanation"
                continue

            if state in ("prompt", "choices") and not line.startswith("■") and any(m in line for m in ("①", "②", "③", "④", "⑤")):
                chunks = _split_choices_inline(line)
                if chunks:
                    for key, text_part in chunks:
                        last_choice_key = key
                        choices_by_key.setdefault(key, []).append(text_part)
                    state = "choices"
                    continue

            m_c = CHOICE_RE.match(line)
            if m_c:
                last_choice_key = m_c.group(1)
                choices_by_key.setdefault(last_choice_key, []).append(m_c.group(2))
                state = "choices"
                continue

            if state == "prompt":
                prompt_lines.append(line)
            elif state == "choices" and last_choice_key:
                choices_by_key.setdefault(last_choice_key, []).append(line)
            elif state == "explanation":
                explanation_lines.append(line)
            else:
                # fallback: if we've already seen choices, treat as continuation of last choice; else prompt.
                if choices_by_key and last_choice_key:
                    choices_by_key.setdefault(last_choice_key, []).append(line)
                else:
                    prompt_lines.append(line)

    flush()
    return questions


def main() -> int:
    p = argparse.ArgumentParser(description="Normalize KoROAD question bank PDF into JSONL.")
    p.add_argument("--input", required=True, help="Input PDF path")
    p.add_argument("--out", required=True, help="Output JSONL path")
    p.add_argument("--source-name", default="KoROAD", help="Source name")
    p.add_argument("--source-year", type=int, default=None, help="Source year (optional)")
    p.add_argument("--imported-at", default=None, help="YYYY-MM-DD (default: today)")
    p.add_argument("--exam", default="학과", help="Exam type")
    p.add_argument("--vehicle", default="2종자동", help="Vehicle type")
    p.add_argument("--max-questions", type=int, default=None, help="Stop after N questions (debug)")
    args = p.parse_args()

    imported_at = args.imported_at or datetime.now().strftime("%Y-%m-%d")

    questions = normalize_pdf(
        args.input,
        source_name=args.source_name,
        source_year=args.source_year,
        exam=args.exam,
        vehicle=args.vehicle,
        imported_at=imported_at,
        max_questions=args.max_questions,
    )

    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        for q in questions:
            f.write(json.dumps(q, ensure_ascii=False) + "\n")

    print(f"Wrote {len(questions)} records to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
