# Templates

- `question.schema.json`: 정규화된 문항 레코드의 기준 스키마(참고용)
- `mapping.example.json`: 원본 CSV 컬럼 → 표준 필드 매핑 예시

원본 CSV 컬럼명이 다르면 `mapping.example.json`을 복사해 본인 파일에 맞게 바꾸고,
`scripts/normalize_from_csv.py --mapping <your_mapping.json>`로 실행합니다.

