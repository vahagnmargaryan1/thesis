#!/usr/bin/env bash
# ZIP bundle: campaign 36 for GROMACS 2024 (separate folder; original campaign_36 untouched).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OUT_ZIP="${SCRIPT_DIR}/campaign_36_gmx2024_server_bundle.zip"

cd "${SCRIPT_DIR}"

rm -f "${OUT_ZIP}"

zip -r -q "${OUT_ZIP}" \
  campaign_36_gmx2024/README_FIRST.txt \
  campaign_36_gmx2024/EXTRACT.txt \
  campaign_36_gmx2024/BUILD_INFO.txt \
  campaign_36_gmx2024/server_site_paths.sh \
  campaign_36_gmx2024/matrix \
  campaign_36_gmx2024/run_all_md_pipeline_36.sh \
  campaign_36_gmx2024/run_all_md_pipeline_36_slurm.sh \
  campaign_36_gmx2024/slurm_campaign_36_example.sh \
  campaign_36_gmx2024/INSTRUCTIONS_FOR_PROFESSOR.md \
  campaign_36_gmx2024/HANDOFF_FOR_ADVISOR.md \
  campaign_36_gmx2024/README.md \
  campaign_36_gmx2024/config.env \
  campaign_36_gmx2024/write_mdp_templates.sh \
  campaign_36_gmx2024/build_matrix_36.sh

echo "Created: ${OUT_ZIP}"
ls -lh "${OUT_ZIP}"
