#!/usr/bin/env bash
set -euo pipefail

INPUT_PDF="${1:-}"
IMPORTED_AT="${2:-2025-08-25}"
SOURCE_NAME="${3:-KoROAD}"
SOURCE_YEAR="${4:-2025}"

if [[ -z "${INPUT_PDF}" ]]; then
  echo "Usage: scripts/pipeline_from_koroad_pdf.sh <input.pdf> [imported_at=YYYY-MM-DD] [source_name] [source_year]"
  exit 1
fi

OUT_JSONL="01_normalized/koroad_${IMPORTED_AT//-/}_questions.jsonl"
QUEUE_TSV="02_review/queue.tsv"
ANKI_TSV="output/anki.tsv"

python3 scripts/normalize_from_koroad_pdf.py \
  --input "${INPUT_PDF}" \
  --out "${OUT_JSONL}" \
  --source-name "${SOURCE_NAME}" \
  --source-year "${SOURCE_YEAR}" \
  --imported-at "${IMPORTED_AT}" \
  --vehicle "2종자동"

python3 scripts/validate_jsonl.py --input "${OUT_JSONL}"
python3 scripts/build_review_queue.py --input "${OUT_JSONL}" --out "${QUEUE_TSV}"
python3 scripts/quick_stats.py --input "${OUT_JSONL}"
python3 scripts/export_anki_tsv.py --questions "${OUT_JSONL}" --queue "${QUEUE_TSV}" --out "${ANKI_TSV}"

echo "Done:"
echo "  ${OUT_JSONL}"
echo "  ${QUEUE_TSV}"
echo "  ${ANKI_TSV}"

