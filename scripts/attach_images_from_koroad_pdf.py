#!/usr/bin/env python3
import argparse
import json
import os
import re
from collections import defaultdict
from pathlib import Path
from typing import DefaultDict, Dict, List, Tuple

import fitz  # PyMuPDF


QUESTION_START_RE = re.compile(r"^(\d+)\.\s+")


def _norm(s: str) -> str:
    return " ".join((s or "").replace("\u00a0", " ").split()).strip()


def _write_image_bytes(image_bytes: bytes, out_path: Path) -> bool:
    if not isinstance(image_bytes, (bytes, bytearray)) or len(image_bytes) < 32:
        return False
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(image_bytes)
    return True


def _page_text_lines_with_bbox(page_dict: dict) -> List[Tuple[Tuple[float, float, float, float], str]]:
    out: List[Tuple[Tuple[float, float, float, float], str]] = []
    for b in page_dict.get("blocks", []):
        if b.get("type") != 0:
            continue
        for ln in b.get("lines", []):
            text = "".join(sp.get("text", "") for sp in ln.get("spans", []))
            text = _norm(text)
            if not text:
                continue
            bbox = tuple(ln.get("bbox", (0, 0, 0, 0)))
            out.append((bbox, text))
    out.sort(key=lambda x: (x[0][1], x[0][0]))
    return out


def _page_images_with_bbox(page_dict: dict) -> List[Tuple[Tuple[float, float, float, float], str, bytes]]:
    imgs: List[Tuple[Tuple[float, float, float, float], str, bytes]] = []
    for b in page_dict.get("blocks", []):
        if b.get("type") != 1:
            continue
        bbox = tuple(b.get("bbox", (0, 0, 0, 0)))
        ext = str(b.get("ext") or "").lower()
        img = b.get("image")
        if not isinstance(img, (bytes, bytearray)):
            continue
        imgs.append((bbox, ext, bytes(img)))
    imgs.sort(key=lambda x: (x[0][1], x[0][0], x[1]))
    return imgs


def main() -> int:
    p = argparse.ArgumentParser(description="Extract embedded images from KoROAD PDF and attach them to question JSONL.")
    p.add_argument("--pdf", required=True, help="Input KoROAD PDF path")
    p.add_argument("--questions", required=True, help="Input questions JSONL (qnum must be 1..N in meta.qnum)")
    p.add_argument("--out", required=True, help="Output JSONL path with media.images attached")
    p.add_argument("--media-dir", required=True, help="Directory to write extracted images (Anki media candidates)")
    p.add_argument("--min-width", type=float, default=40.0, help="Minimum image bbox width (points) to keep")
    p.add_argument("--min-height", type=float, default=40.0, help="Minimum image bbox height (points) to keep")
    args = p.parse_args()

    questions_path = Path(args.questions)
    out_path = Path(args.out)
    media_dir = Path(args.media_dir)
    media_dir.mkdir(parents=True, exist_ok=True)

    questions: List[dict] = []
    q_by_num: Dict[int, dict] = {}
    qnums_by_page: DefaultDict[int, List[int]] = defaultdict(list)
    imported_at = None
    with questions_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            qnum = int(obj.get("meta", {}).get("qnum"))
            page = obj.get("meta", {}).get("page")
            questions.append(obj)
            q_by_num[qnum] = obj
            if isinstance(page, int):
                qnums_by_page[page].append(qnum)
            if imported_at is None:
                imported_at = (obj.get("source") or {}).get("imported_at")

    if imported_at is None:
        imported_at = "unknown"

    for page, nums in qnums_by_page.items():
        nums.sort()

    doc = fitz.open(args.pdf)
    assigned: DefaultDict[int, List[Tuple[Tuple[float, float, float, float], str, bytes]]] = defaultdict(list)

    for page_index in range(doc.page_count):
        page = doc.load_page(page_index)
        page_no = page_index + 1
        if page_no not in qnums_by_page:
            continue
        page_dict = page.get_text("dict")
        lines = _page_text_lines_with_bbox(page_dict)
        imgs = _page_images_with_bbox(page_dict)
        if not lines or not imgs:
            continue

        qnums_on_page = qnums_by_page[page_no]
        used: set[int] = set()
        q_starts: List[Tuple[int, float]] = []
        for bbox, text in lines:
            m = QUESTION_START_RE.match(text)
            if not m:
                continue
            raw_num = int(m.group(1))
            qnum = None
            if raw_num in qnums_on_page and raw_num not in used:
                qnum = raw_num
            else:
                for candidate in qnums_on_page:
                    if candidate not in used:
                        qnum = candidate
                        break
            if qnum is None:
                break
            used.add(qnum)
            q_starts.append((qnum, float(bbox[1])))

        if not q_starts:
            continue

        # Build y-ranges per question on this page.
        page_height = float(page.rect.height)
        ranges: List[Tuple[int, float, float]] = []
        for i, (qnum, y0) in enumerate(q_starts):
            y1 = q_starts[i + 1][1] if i + 1 < len(q_starts) else page_height + 1.0
            ranges.append((qnum, y0, y1))

        # Assign images by vertical center.
        for bbox, ext, img_bytes in imgs:
            w = float(bbox[2] - bbox[0])
            h = float(bbox[3] - bbox[1])
            if w < args.min_width or h < args.min_height:
                continue
            cy = float((bbox[1] + bbox[3]) / 2.0)
            owner = None
            for qnum, y0, y1 in ranges:
                if y0 <= cy < y1:
                    owner = qnum
                    break
            if owner is None:
                continue
            assigned[owner].append((bbox, ext, img_bytes))

    # Extract + attach
    for qnum, items in assigned.items():
        if qnum not in q_by_num:
            continue
        obj = q_by_num[qnum]
        items.sort(key=lambda x: (x[0][1], x[0][0]))

        media = obj.setdefault("media", {})
        images: List[str] = list(media.get("images") or [])

        next_idx = len(images) + 1
        for _, ext, img_bytes in items:
            suffix = "jpg" if ext in ("jpeg", "jpg") else ("png" if ext == "png" else (ext or "bin"))
            filename = f"koroad_{imported_at.replace('-', '')}_q{qnum:04d}_img{next_idx:02d}.{suffix}"
            out_file = media_dir / filename
            if not out_file.exists():
                ok = _write_image_bytes(img_bytes, out_file)
                if not ok:
                    continue
            images.append(filename)
            next_idx += 1

        media["images"] = images
        if images and obj.get("question_type") != "video":
            obj["question_type"] = "image"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8") as f:
        for obj in questions:
            f.write(json.dumps(obj, ensure_ascii=False) + "\n")

    print(f"Wrote {len(questions)} records to {out_path}")
    total_imgs = sum(len((o.get('media') or {}).get('images') or []) for o in questions)
    print(f"Attached images total={total_imgs}; media_dir={media_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
