#!/usr/bin/env python3
import argparse
import csv
import json
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Export a simple Anki-import TSV from normalized JSONL + review queue.")
    p.add_argument("--questions", required=True, help="Normalized JSONL path")
    p.add_argument("--queue", default="02_review/queue.tsv", help="Review queue TSV path")
    p.add_argument("--out", default="output/anki.tsv", help="Output TSV path")
    args = p.parse_args()

    q_by_id: dict[str, dict] = {}
    with Path(args.questions).open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            q_by_id[obj.get("id")] = obj

    notes_by_id: dict[str, dict] = {}
    queue_path = Path(args.queue)
    if queue_path.exists():
        with queue_path.open("r", encoding="utf-8", newline="") as f:
            reader = csv.DictReader(f, delimiter="\t")
            for row in reader:
                notes_by_id[row["id"]] = row

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    # Front: concept_note 있으면 우선, 없으면 prompt(원문 저장 모드에서만 추천)
    # Back: 정답 + explanation(있으면)
    written = 0
    with out_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, delimiter="\t")
        writer.writerow(["Front", "Back", "Tags", "Id"])
        for qid, q in q_by_id.items():
            note = notes_by_id.get(qid, {})
            concept = (note.get("concept_note") or "").strip()
            front = concept if concept else (q.get("prompt") or "").strip()
            if not front:
                continue
            media = q.get("media") or {}
            images = media.get("images") or []
            videos = media.get("videos") or []
            if images:
                for img in images:
                    if img:
                        front += f'\n<br><img src="{img}">'
            if videos:
                for v in videos:
                    if isinstance(v, dict):
                        vf = (v.get("file") or "").strip()
                        vu = (v.get("url") or "").strip()
                        if vf:
                            front += f'\n<br><video controls src="{vf}"></video>'
                        elif vu:
                            front += f'\n<br><a href="{vu}">동영상 보기</a>'
            elif q.get("question_type") == "video":
                front += "\n<br><a href=\"https://www.safedriving.or.kr/notice/rerBankMovieList.do?menuCode=MN-PO-1153\">동영상 목록(공식)</a>"
            answer = q.get("answer")
            explanation = (q.get("explanation") or "").strip()
            back = f"정답: {answer}"
            if explanation:
                back += f"\n\n해설: {explanation}"
            tags = (note.get("tags") or "").strip() or " ".join(q.get("tags") or [])
            writer.writerow([front, back, tags, qid])
            written += 1

    print(f"Wrote {written} cards to {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
