#!/usr/bin/env python3
import argparse
import csv
import json
from pathlib import Path


def main() -> int:
    p = argparse.ArgumentParser(description="Attach video files (from manifest.tsv) to question JSONL.")
    p.add_argument("--questions", required=True, help="Input JSONL path")
    p.add_argument("--manifest", required=True, help="Manifest TSV with columns: qnum, file, url")
    p.add_argument("--out", required=True, help="Output JSONL path")
    args = p.parse_args()

    manifest_path = Path(args.manifest)
    mapping: dict[int, dict] = {}
    with manifest_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            try:
                qnum = int(row["qnum"])
            except Exception:
                continue
            mapping[qnum] = {"file": row.get("file", ""), "url": row.get("url", "")}

    updated = 0
    total = 0
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with Path(args.questions).open("r", encoding="utf-8") as src, out_path.open("w", encoding="utf-8") as dst:
        for line in src:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            total += 1
            qnum = int(obj.get("meta", {}).get("qnum"))
            if qnum in mapping:
                media = obj.setdefault("media", {})
                videos = list(media.get("videos") or [])
                entry = mapping[qnum]
                videos.append({"file": entry.get("file") or "", "url": entry.get("url") or ""})
                media["videos"] = videos
                obj["question_type"] = "video"
                updated += 1
            dst.write(json.dumps(obj, ensure_ascii=False) + "\n")

    print(f"Wrote {total} records to {out_path}; updated_videos={updated}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

