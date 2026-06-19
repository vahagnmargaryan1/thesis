#!/usr/bin/env bash
# Build campaign_36_server_bundle.zip for the professor (ZIP format).
# Includes: matrix/, run script, instruction docs, rebuild helpers.
# Excludes: local temp files, packaging scripts (optional).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
RUNS_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
OUT_ZIP="${RUNS_DIR}/campaign_36_server_bundle.zip"

cd "${RUNS_DIR}"

rm -f "${OUT_ZIP}"

zip -r -q "${OUT_ZIP}" \
  campaign_36/README_FIRST.txt \
  campaign_36/matrix \
  campaign_36/run_all_md_pipeline_36.sh \
  campaign_36/INSTRUCTIONS_FOR_PROFESSOR.md \
  campaign_36/HANDOFF_FOR_ADVISOR.md \
  campaign_36/README.md \
  campaign_36/config.env \
  campaign_36/write_mdp_templates.sh \
  campaign_36/build_matrix_36.sh

echo "Created: ${OUT_ZIP}"
ls -lh "${OUT_ZIP}"
echo ""
echo "Share: campaign_36_server_bundle.zip + point your professor to INSTRUCTIONS_FOR_PROFESSOR.md inside the archive."
