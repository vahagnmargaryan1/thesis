#!/usr/bin/env bash
# Run EM → NVT → NPT → production for every folder under matrix/ that contains em.tpr.
# Uses each run's mdp/ (temperature-specific ref_t).
#
# Usage:
#   cd campaign_36 && ./run_all_md_pipeline_36.sh
#   NTO=16 GMX=gmx_mpi ./run_all_md_pipeline_36.sh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MATRIX="${SCRIPT_DIR}/matrix"
GMX="${GMX:-gmx}"
NTO="${NTO:-8}"
export GMX_MAXBACKUP=-1

MAIN_LOG="${SCRIPT_DIR}/run_all_md_pipeline_36.log"
exec > >(tee -a "${MAIN_LOG}") 2>&1

run_one() {
  local d="$1"
  local name
  name="$(echo "${d}" | sed "s|${MATRIX}/||")"
  local MDP="${d}/mdp"

  echo ""
  echo "========== $(date -Iseconds) START ${name} =========="
  cd "${d}"

  ${GMX} mdrun -deffnm em -ntomp "${NTO}"

  ${GMX} grompp -f "${MDP}/nvt.mdp" -c em.gro -r em.gro -p topol.top -o nvt.tpr -maxwarn 2
  ${GMX} mdrun -deffnm nvt -ntomp "${NTO}"

  ${GMX} grompp -f "${MDP}/npt_eq.mdp" -c nvt.gro -r nvt.gro -p topol.top -o npt_eq.tpr -maxwarn 2
  ${GMX} mdrun -deffnm npt_eq -ntomp "${NTO}"

  ${GMX} grompp -f "${MDP}/md_prod.mdp" -c npt_eq.gro -p topol.top -o md.tpr -maxwarn 2
  ${GMX} mdrun -deffnm md -ntomp "${NTO}"

  echo "========== DONE ${name} =========="
}

DIRS=()
while IFS= read -r f; do
  DIRS+=("$(dirname "${f}")")
done < <(find "${MATRIX}" -name em.tpr | sort)

echo "Found ${#DIRS[@]} runs. Log: ${MAIN_LOG}"
for d in "${DIRS[@]}"; do
  run_one "${d}"
done

echo "All finished at $(date -Iseconds)"
