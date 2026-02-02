#!/usr/bin/env bash
set -euo pipefail

INPUT="${1:-}"
MAPPING="${2:-}"
SOURCE_NAME="${3:-unknown}"
SOURCE_YEAR="${4:-}"

if [[ -z "${INPUT}" || -z "${MAPPING}" ]]; then
  echo "Usage: scripts/pipeline_from_csv.sh <input.csv> <mapping.json> [source_name] [source_year]"
  exit 1
fi

OUT_JSONL="01_normalized/questions.jsonl"
QUEUE_TSV="02_review/queue.tsv"
ANKI_TSV="output/anki.tsv"

YEAR_ARGS=()
if [[ -n "${SOURCE_YEAR}" ]]; then
  YEAR_ARGS=(--source-year "${SOURCE_YEAR}")
fi

python3 scripts/normalize_from_csv.py \
  --input "${INPUT}" \
  --mapping "${MAPPING}" \
  --out "${OUT_JSONL}" \
  --source-name "${SOURCE_NAME}" \
  "${YEAR_ARGS[@]}"

python3 scripts/validate_jsonl.py --input "${OUT_JSONL}"
python3 scripts/build_review_queue.py --input "${OUT_JSONL}" --out "${QUEUE_TSV}"
python3 scripts/quick_stats.py --input "${OUT_JSONL}"
python3 scripts/export_anki_tsv.py --questions "${OUT_JSONL}" --queue "${QUEUE_TSV}" --out "${ANKI_TSV}"

echo "Done:"
echo "  ${OUT_JSONL}"
echo "  ${QUEUE_TSV}"
echo "  ${ANKI_TSV}"

