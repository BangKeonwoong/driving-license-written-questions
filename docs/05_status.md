# 05. 현재 진행상태

## 수집(공식)

- KoROAD 안전운전 통합민원 “학과시험 문제[한국어]” 게시판의 최신 문제은행 PDF를 `00_inbox/official/`에 저장
- 파일: `00_inbox/official/koroad_questionbank_1-2_regular_large_special_2025-08-25.pdf`

## 정규화 산출물

- 원문 그대로(JSONL): `01_normalized/koroad_20250825_questions.jsonl`
- 1차 자동 태그 적용(JSONL): `01_normalized/koroad_20250825_tagged.jsonl`
- 이미지/동영상 첨부(JSONL): `01_normalized/koroad_20250825_tagged_media_full.jsonl`

## 검수/복습 산출물

- 검수 큐(TSV): `02_review/queue.tsv`
- 50문항 배치: `02_review/batches/batch_001.tsv` ~ `batch_020.tsv`
- Anki Import TSV(미디어 포함): `output/anki.tsv`
- Anki 미디어 파일: `output/anki_media/koroad_20250825/` (이미지/동영상)

## 다음 액션(추천)

1. `02_review/batches/batch_001.tsv`부터 열고, 틀리기 쉬운 문항 위주로 `concept_note`를 채우기
2. 매일 1~2 배치(50~100문항)씩 처리
3. 처리 후 병합 + 카드 갱신
   - `python3 scripts/merge_review_batches.py --queue 02_review/queue.tsv --batches-dir 02_review/batches`
   - `python3 scripts/export_anki_tsv.py --questions 01_normalized/koroad_20250825_tagged.jsonl --queue 02_review/queue.tsv --out output/anki.tsv`
