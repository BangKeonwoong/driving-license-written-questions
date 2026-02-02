# 운전면허 2종 자동(학과) 기출 정리 프로젝트

이 폴더는 “기출문제(또는 문제은행)”를 **분류/정리/복습**하기 위한 작업 공간입니다.
원문 문제를 그대로 저장할지(Verbatim) 또는 개념 중심 요약만 저장할지(Concept-only)는 `docs/00_scope.md`에서 결정합니다.

## 폴더 구조

- `00_inbox/` : 원본 자료(PDF/CSV/이미지 등) 그대로 넣기
- `01_normalized/` : 스키마에 맞춰 정규화된 데이터(JSONL/CSV)
- `02_review/` : 검수/오답노트/태그 보정/진행률
- `docs/` : 범위/분류체계/워크플로우 문서
- `templates/` : 스키마/매핑 예시
- `scripts/` : 변환/정규화/중복제거/내보내기 스크립트
- `output/` : Anki/프린트용 등 최종 산출물

## 바로 시작(자료가 이미 있으면)

1. 원본 파일을 `00_inbox/`에 넣습니다.
2. (CSV라면) `templates/mapping.example.json`을 참고해 컬럼 매핑 파일을 만듭니다.
3. 정규화 실행:
   - `python3 scripts/normalize_from_csv.py --input 00_inbox/your.csv --mapping templates/mapping.example.json --out 01_normalized/questions.jsonl`
4. 결과를 보면서 `02_review/queue.tsv`에서 검수/태그를 보완합니다.

## 미디어(이미지/동영상)까지 Anki에 넣기

- 공식 PDF에서 이미지 추출: `scripts/attach_images_from_koroad_pdf.py`
- 공식 동영상 게시판(mp4) 다운로드: `scripts/fetch_koroad_video_posts.py`
- Anki 카드에서 미디어가 보이려면 파일을 Anki `collection.media`에 복사해야 합니다. 자세한 운영은 `docs/06_anki_media.md`를 참고하세요.

## 다음에 할 일

- `docs/00_scope.md`의 질문에 답해 범위/출처/저장 방식을 확정해주세요.
- 원본 자료 1개(가능하면 CSV 또는 텍스트 기반 PDF)를 `00_inbox/`에 넣어주면, 그 자료부터 실제로 “전부 정리” 루프를 돌리기 시작할 수 있습니다.
