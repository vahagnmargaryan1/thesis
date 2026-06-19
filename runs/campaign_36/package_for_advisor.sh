#!/usr/bin/env bash
# Build a single .tar.gz for your professor: matrix + run script + handoff doc.
# Usage: ./package_for_advisor.sh
# Produces: campaign_36_for_server.tar.gz in the parent runs/ directory (or cwd).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT="${SCRIPT_DIR}/../campaign_36_for_server.tar.gz"

cd "${SCRIPT_DIR}/.."
tar -czvf "${OUT}" \
  campaign_36/matrix \
  campaign_36/run_all_md_pipeline_36.sh \
  campaign_36/HANDOFF_FOR_ADVISOR.md \
  campaign_36/README.md \
  campaign_36/config.env \
  campaign_36/write_mdp_templates.sh \
  campaign_36/build_matrix_36.sh

echo "Created: ${OUT}"
ls -lh "${OUT}"
echo ""
echo "Send HANDOFF_FOR_ADVISOR.md with the archive (or print the first 2 pages)."
