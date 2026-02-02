# 06. Anki에서 이미지/동영상 같이 보기(운영 가이드)

## 핵심 원리

Anki는 카드 내용(HTML)에서 `<img src="파일명">`, `<video src="파일명">`처럼 **파일명으로 미디어를 참조**합니다.  
이 파일들은 **Anki 프로필의 `collection.media` 폴더 안에 있어야** 실제로 표시/재생됩니다.

이 프로젝트에서는:

- 이미지: `output/anki_media/koroad_20250825/images/`
- 동영상(mp4): `output/anki_media/koroad_20250825/videos/`

에 미디어를 저장하고, `output/anki.tsv`에는 `<img>`/`<video>` 태그를 포함해 내보냅니다.

## 작업 순서(권장)

1. 정규화 + 태그 + 이미지/동영상 첨부 JSONL 생성
2. `output/anki.tsv` 생성
3. `output/anki_media/...`의 파일을 Anki의 `collection.media`로 복사
4. Anki에서 `output/anki.tsv` Import(HTML 허용)

## 주의

- 동영상 파일은 용량이 큽니다(수십 MB 단위). iCloud 동기화/AnkiWeb 사용 시 용량/시간 이슈가 있을 수 있습니다.
- 2025-08-25 시행 기준, 공식 게시판에서 **mp4로 내려받을 수 있는 동영상 문항은 일부(8개: 981, 982, 983, 984, 985, 988, 990, 996)**만 확인되었습니다. 나머지 동영상 문항은 카드에 “동영상 목록(공식)” 링크만 붙습니다.
- 동영상이 재생되지 않으면:
  - 해당 mp4가 `collection.media`에 있는지
  - 카드 앞면에 `<video>` 태그가 들어갔는지
  - Anki 버전/플랫폼에서 비디오 재생이 가능한지
  를 먼저 확인하세요.
