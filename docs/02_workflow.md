# 02. 작업 흐름(정리 루프)

## 1) 수집(Inbox)

- 원본은 그대로 `00_inbox/`에 넣고 파일명에 출처/날짜를 포함합니다.
  - 예: `00_inbox/TS_questionbank_2025-12-16.csv`

## 2) 정규화(Normalize)

- `scripts/normalize_from_csv.py`로 원본을 표준 스키마(JSONL)로 변환합니다.
- 변환 결과는 `01_normalized/questions.jsonl`(또는 날짜별 파일)로 저장합니다.

## 3) 검수/태깅(Review)

- 자동 태깅(키워드 기반)은 1차로만 사용하고,
- 실제 태그/핵심 개념/함정 포인트는 `02_review/queue.tsv`에서 사람이 보정합니다.

## 4) 복습/오답노트(Study)

- 오답은 **규칙/판단 포인트**로 환원하여 카드화합니다(Concept-only).
- 반복해서 틀리는 태그를 “우선순위 큐”로 올려 매일 먼저 복습합니다.

## 5) 내보내기(Export)

- Anki TSV, 프린트용 요약, 주제별 Markdown으로 내보냅니다.

