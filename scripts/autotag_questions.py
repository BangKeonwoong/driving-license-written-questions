#!/usr/bin/env python3
import argparse
import json
import re
from pathlib import Path
from typing import Iterable, List, Set, Tuple


def _norm(s: str) -> str:
    return (s or "").strip()


def _contains_any(text: str, needles: Iterable[str]) -> bool:
    return any(n in text for n in needles)


def _rules_koroad_basic() -> List[Tuple[str, List[str]]]:
    return [
        ("보험/벌점·행정처분", ["벌점", "범칙금", "과태료", "면허정지", "면허 취소", "취소", "행정처분", "처분", "정지처분"]),
        ("응급/사고 후 조치·구호", ["사고", "부상", "구호", "응급", "신고", "119", "현장", "구급"]),
        ("안전/긴급차·사이렌·양보", ["긴급자동차", "사이렌", "구급차", "소방", "경찰"]),
        ("안전/사고예방·특수상황(야간·우천·빙판)", ["우천", "빗길", "눈길", "빙판", "안개", "야간", "터널", "수막현상"]),
        ("안전/방어운전·위험예측", ["방어운전", "위험", "예측", "안전운전", "급출발", "급가속", "급제동"]),
        ("법규/보행자·어린이·고령자", ["보행자", "횡단보도", "어린이", "보호구역", "노인", "장애인", "통학버스"]),
        ("법규/주정차·정차", ["주차", "정차", "주정차", "주차금지", "정차금지"]),
        ("법규/속도·거리·안전운전", ["속도", "제동거리", "안전거리", "제한속도", "감속"]),
        ("법규/차로·우선·추월", ["차로", "우선", "추월", "진로변경", "끼어들기", "교차로", "회전교차로", "좌회전", "우회전", "유턴"]),
        ("법규/노면표시·유도선", ["노면표시", "유도선", "차선", "중앙선", "정지선"]),
        ("법규/표지(경고·규제·지시·보조)", ["도로표지", "표지", "표지판", "경고표지", "규제표지", "지시표지", "보조표지"]),
        ("법규/신호·표지", ["신호", "신호기", "보행신호", "적색", "황색", "녹색"]),
        ("차량/기초정비·경고등", ["타이어", "공기압", "브레이크", "제동", "엔진오일", "냉각수", "경고등", "배터리", "ABS", "에어백"]),
    ]


def main() -> int:
    p = argparse.ArgumentParser(description="Rule-based auto-tagging for normalized JSONL questions.")
    p.add_argument("--input", required=True, help="Input JSONL path")
    p.add_argument("--out", required=True, help="Output JSONL path")
    p.add_argument("--mode", default="koroad-basic", choices=["koroad-basic"], help="Tagging rule set")
    p.add_argument("--overwrite", action="store_true", help="Overwrite existing tags instead of merging")
    args = p.parse_args()

    in_path = Path(args.input)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    rules = _rules_koroad_basic()

    written = 0
    with in_path.open("r", encoding="utf-8") as src, out_path.open("w", encoding="utf-8") as dst:
        for line in src:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            prompt = _norm(obj.get("prompt", ""))
            explanation = _norm(obj.get("explanation", ""))
            text = f"{prompt} {explanation}"

            tags: Set[str] = set()
            if not args.overwrite:
                tags.update(obj.get("tags") or [])

            for tag, needles in rules:
                if _contains_any(text, needles):
                    tags.add(tag)

            if obj.get("question_type") == "video":
                tags.add("형식/동영상")

            obj["tags"] = sorted(tags)
            dst.write(json.dumps(obj, ensure_ascii=False) + "\n")
            written += 1

    print(f"Wrote {written} records to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

