# 04. 반복 운영 규칙(매일/매주 루틴)

## 파일/버전 규칙

- 원본 파일명: `출처_형식_날짜.ext`
  - 예: `TS_questionbank_csv_2025-12-16.csv`
- 정규화 산출물은 가능하면 “출처별”로 쪼갭니다.
  - 예: `01_normalized/TS_questionbank_2025.jsonl`

## 하루 루틴(권장 45~60분)

1. (10분) `output/anki.tsv`로 어제 카드 복습
2. (20분) 새 문항 30~50개 정리: `02_review/batches/batch_001.tsv` 같은 배치 파일에서 `concept_note` 작성
3. (10분) 틀린 태그 상위 3개를 `docs/03_strategy.md` 기준으로 재정리
4. (5분) 배치 변경사항 병합 + 최신 카드 반영
   - `python3 scripts/merge_review_batches.py --queue 02_review/queue.tsv --batches-dir 02_review/batches`
   - `python3 scripts/export_anki_tsv.py --questions 01_normalized/koroad_20250825_tagged.jsonl --queue 02_review/queue.tsv --out output/anki.tsv`

## 검수 우선순위 규칙

- `오답 태그` > `난이도 높음(4~5)` > `함정 포인트가 있는 문항` 순으로 먼저 정리합니다.
- 태그는 처음엔 넓게, 자주 틀리는 영역만 쪼갭니다(태그 폭발 방지).

## 중복(동일 문항) 처리 기준

- 출처가 다르지만 내용이 거의 같으면 `id`를 통합하지 말고,
  - `tags`/`concept_note`만 공유되도록 운영(나중에 자동 중복 탐지 도입 가능)
