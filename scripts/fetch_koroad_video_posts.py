#!/usr/bin/env python3
import argparse
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Optional

import requests


LIST_URL = "https://www.safedriving.or.kr/notice/rerBankMovieList.do?menuCode=MN-PO-1153"
VIEW_URL = "https://www.safedriving.or.kr/notice/rerBankMovieView.do?menuCode=MN-PO-1153&searchBbscttSn={sn}"


@dataclass(frozen=True)
class VideoPost:
    sn: str
    title: str
    qnum: int
    file_url: str


def _extract_posts_from_list_html(html: str) -> list[tuple[str, str]]:
    out: list[tuple[str, str]] = []
    # href='javascript:fnGoDetail("1793");'>TITLE</a>
    for sn, title in re.findall(
        r"href=['\"]javascript:fnGoDetail\(\"(\d+)\"\);['\"]>\s*([^<]+)</a>", html
    ):
        out.append((sn, title.strip()))
    return out


def _post_page(session: requests.Session, page_index: int) -> str:
    resp = session.post(
        LIST_URL,
        data={
            "pageIndex": str(page_index),
            "searchBbscttSn": "",
            "searchKeyCondition": "0",
            "searchKeyword": "",
        },
        timeout=30,
    )
    resp.raise_for_status()
    return resp.text


def _parse_file_url_from_view(html: str) -> Optional[str]:
    # view contains link to koroad.or.kr FileDown.do
    m = re.search(r'href="(https://www\.koroad\.or\.kr/file/FileDown\.do\?atchFileId=[^"]+)"', html)
    if not m:
        return None
    return m.group(1).replace("&amp;", "&")


def _qnum_from_title(title: str) -> Optional[int]:
    m = re.search(r"\((\d{1,4})\)\s*$", title)
    if not m:
        return None
    return int(m.group(1))


def iter_video_posts(session: requests.Session, *, 시행일: str) -> Iterable[VideoPost]:
    # Ensure session cookies are set
    session.get(LIST_URL, timeout=30)

    page_index = 1
    seen_any = False
    while True:
        html = _post_page(session, page_index)
        rows = _extract_posts_from_list_html(html)
        if not rows:
            break
        seen_any = True

        matched = 0
        for sn, title in rows:
            if 시행일 not in title:
                continue
            qnum = _qnum_from_title(title)
            if qnum is None:
                continue
            view_html = session.get(VIEW_URL.format(sn=sn), timeout=30).text
            file_url = _parse_file_url_from_view(view_html)
            if not file_url:
                continue
            matched += 1
            yield VideoPost(sn=sn, title=title, qnum=qnum, file_url=file_url)

        # Heuristic stop: if page has zero matches and we're already past the target date block.
        # List is reverse chronological; once we hit older dates, further pages won't match.
        if matched == 0 and "2025년" in 시행일:
            if "2025년 2월" in html or "2024년" in html:
                break

        page_index += 1
        if page_index > 200:
            break

    if not seen_any:
        raise SystemExit("No posts found; site layout may have changed")


def download_file(session: requests.Session, url: str, dest: Path) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    with session.get(url, stream=True, timeout=120) as r:
        r.raise_for_status()
        dest_tmp = dest.with_suffix(dest.suffix + ".part")
        with dest_tmp.open("wb") as f:
            for chunk in r.iter_content(chunk_size=1024 * 256):
                if chunk:
                    f.write(chunk)
        dest_tmp.replace(dest)


def main() -> int:
    p = argparse.ArgumentParser(description="Fetch KoROAD video question posts and download attached files.")
    p.add_argument("--date-label", default="2025년 8월 25일 시행", help="Title substring to match (Korean)")
    p.add_argument("--out-dir", default="output/anki_media/koroad_20250825/videos", help="Output directory for videos")
    p.add_argument("--manifest", default="output/anki_media/koroad_20250825/videos/manifest.tsv", help="Write qnum->file mapping")
    p.add_argument("--limit", type=int, default=None, help="Download only first N matches (debug)")
    args = p.parse_args()

    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0"})

    digits = re.findall(r"\d+", args.date_label)
    if len(digits) >= 3:
        year = digits[0]
        month = digits[1].zfill(2)
        day = digits[2].zfill(2)
        date_slug = f"{year}{month}{day}"
    else:
        date_slug = "unknown"

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    rows: list[tuple[int, str, str]] = []
    count = 0
    for post in iter_video_posts(session, 시행일=args.date_label):
        count += 1
        if args.limit is not None and count > args.limit:
            break
        # extension guess from URL; default mp4
        ext = "mp4"
        m = re.search(r"\\.([a-zA-Z0-9]{2,5})(?:\\?|$)", post.file_url)
        if m:
            ext = m.group(1).lower()
        filename = f"koroad_{date_slug}_q{post.qnum:04d}.{ext}"
        dest = out_dir / filename
        if not dest.exists():
            download_file(session, post.file_url, dest)
        rows.append((post.qnum, filename, post.file_url))
        print(f"Downloaded q{post.qnum:04d} -> {dest}")

    manifest_path = Path(args.manifest)
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    with manifest_path.open("w", encoding="utf-8") as f:
        f.write("qnum\tfile\turl\n")
        for qnum, filename, url in sorted(rows, key=lambda x: x[0]):
            f.write(f"{qnum}\t{filename}\t{url}\n")

    print(f"Wrote manifest: {manifest_path} (rows={len(rows)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
