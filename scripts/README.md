# Scripts

## 1) CSV → JSONL 정규화

1. 원본 CSV를 `00_inbox/`에 넣기
2. 컬럼명을 `templates/mapping.example.json`에 맞춰 매핑 파일 작성
3. 실행:

```bash
python3 scripts/normalize_from_csv.py \
  --input 00_inbox/your.csv \
  --mapping templates/mapping.example.json \
  --out 01_normalized/questions.jsonl \
  --source-name "your_source" \
  --source-year 2025
```

한 번에 파이프라인으로 돌리기:

```bash
scripts/pipeline_from_csv.sh 00_inbox/your.csv templates/mapping.example.json "your_source" 2025
```

## 2) 검수 큐 만들기

```bash
python3 scripts/build_review_queue.py --input 01_normalized/questions.jsonl --out 02_review/queue.tsv
```

## 3) 간단 검증/통계

```bash
python3 scripts/validate_jsonl.py --input 01_normalized/questions.jsonl
python3 scripts/quick_stats.py --input 01_normalized/questions.jsonl
```

## 4) Anki TSV 내보내기

```bash
python3 scripts/export_anki_tsv.py --questions 01_normalized/questions.jsonl --queue 02_review/queue.tsv --out output/anki.tsv
```

## 5) KoROAD 공식 PDF(문제은행) → JSONL 파이프라인

```bash
scripts/pipeline_from_koroad_pdf.sh \
  00_inbox/official/koroad_questionbank_1-2_regular_large_special_2025-08-25.pdf \
  2025-08-25 \
  KoROAD \
  2025
```

## 6) 1차 자동 태깅(초안) + 검수 배치 쪼개기

```bash
python3 scripts/autotag_questions.py \
  --input 01_normalized/koroad_20250825_questions.jsonl \
  --out 01_normalized/koroad_20250825_tagged.jsonl

python3 scripts/build_review_queue.py --input 01_normalized/koroad_20250825_tagged.jsonl --out 02_review/queue.tsv
python3 scripts/split_review_queue.py --input 02_review/queue.tsv --out-dir 02_review/batches --batch-size 50
```

배치 파일을 편집했다면 병합:

```bash
python3 scripts/merge_review_batches.py --queue 02_review/queue.tsv --batches-dir 02_review/batches
```

## 7) KoROAD 공식 PDF에서 이미지 추출 + 동영상 첨부(Anki 미디어)

이미지 추출(문항별 매칭):

```bash
python3 scripts/attach_images_from_koroad_pdf.py \
  --pdf 00_inbox/official/koroad_questionbank_1-2_regular_large_special_2025-08-25.pdf \
  --questions 01_normalized/koroad_20250825_tagged.jsonl \
  --out 01_normalized/koroad_20250825_tagged_media.jsonl \
  --media-dir output/anki_media/koroad_20250825/images
```

동영상(공식 게시판 첨부파일) 다운로드 + 매니페스트 생성:

```bash
python3 scripts/fetch_koroad_video_posts.py \
  --date-label "2025년 8월 25일 시행" \
  --out-dir output/anki_media/koroad_20250825/videos \
  --manifest output/anki_media/koroad_20250825/videos/manifest.tsv
```

동영상 매니페스트를 JSONL에 붙이기:

```bash
python3 scripts/attach_videos_from_manifest.py \
  --questions 01_normalized/koroad_20250825_tagged_media.jsonl \
  --manifest output/anki_media/koroad_20250825/videos/manifest.tsv \
  --out 01_normalized/koroad_20250825_tagged_media_full.jsonl
```

미디어 포함 TSV 내보내기:

```bash
python3 scripts/export_anki_tsv.py \
  --questions 01_normalized/koroad_20250825_tagged_media_full.jsonl \
  --queue 02_review/queue.tsv \
  --out output/anki.tsv
```
