#!/usr/bin/env bash
# Pathway 1 — build pH × salt directory matrix through grompp for EM.
# Does NOT run gmx mdrun (no EM / NVT / NPT / production dynamics).
#
# Handbook rules implemented:
#   - Nested tree: matrix/pH_<ph>/salt_<mM>mM/
#   - Fresh copy of topol.top + solvated.gro before each genion (no inline corruption).
#   - genion: -neutral -conc <M> with NA/CL (M in mol/L).
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
source "${SCRIPT_DIR}/config.env"

ROOT="$(cd "${SCRIPT_DIR}/../../.." && pwd)"
INPUT_PDB="${ROOT}/input/143D.pdb"
EXTRACT_TMP="${SCRIPT_DIR}/.143D_model1_extract.pdb"

GMX="${GMX:-gmx}"
export GMX_MAXBACKUP=-1

log() { echo "[build_matrix] $*"; }

mm_to_molar() {
  # 50 -> 0.05 mol/L
  awk -v mm="$1" 'BEGIN { printf "%.6f", mm / 1000.0 }'
}

extract_model1_pdb() {
  # Lines 270-276 CRYST1 block; 278-993 ATOM; END
  {
    sed -n '270,276p' "${INPUT_PDB}"
    sed -n '278,993p' "${INPUT_PDB}"
    echo END
  } > "${EXTRACT_TMP}"
}

if [[ ! -f "${INPUT_PDB}" ]]; then
  log "ERROR: missing ${INPUT_PDB}"
  exit 1
fi

extract_model1_pdb
MATRIX="${SCRIPT_DIR}/matrix"
MDP="${SCRIPT_DIR}/mdp"
mkdir -p "${MATRIX}"

for PH in ${PH_LIST}; do
  PH_TAG="pH_$(echo "${PH}" | tr '.' '_')"
  PH_DIR="${MATRIX}/${PH_TAG}"
  BASE="${PH_DIR}/_solvated_common"
  mkdir -p "${BASE}"

  log "=== ${PH_TAG}: pdb2gmx + box + solvate → ${BASE} ==="
  cp -f "${EXTRACT_TMP}" "${BASE}/143D_model1.pdb"

  (
    cd "${BASE}"
    printf '%s\n%s\n' "${PDB2GMX_FF}" "${PDB2GMX_WATER}" | \
      ${GMX} pdb2gmx -f 143D_model1.pdb -o conf.gro -p topol.top -ignh
    ${GMX} editconf -f conf.gro -o boxed.gro -c -d "${BOX_DISTANCE_NM}" -bt "${BOX_TYPE}"
    ${GMX} solvate -cp boxed.gro -cs spc216.gro -o solvated.gro -p topol.top
  )

  for MM in ${SALT_MM_LIST}; do
    SALT_TAG="salt_$(printf '%03d' "${MM}")mM"
    RUN="${PH_DIR}/${SALT_TAG}"
    mkdir -p "${RUN}"

    LOG="${RUN}/setup.log"
    : > "${LOG}"

    {
      echo "pH_target=${PH} (folder label; see PROTONATION_NOTES.md)"
      echo "NaCl_target_mM=${MM}"
      echo "timestamp=$(date -Iseconds)"
    } >> "${LOG}"

    log "  → ${RUN}: copy topology, genion, grompp em"

    # CRITICAL: duplicate post-solvate files before genion (handbook)
    cp -f "${BASE}/solvated.gro" "${RUN}/solvated.gro"
    cp -f "${BASE}/topol.top" "${RUN}/topol.top"
    [[ -f "${BASE}/posre.itp" ]] && cp -f "${BASE}/posre.itp" "${RUN}/posre.itp"

    CONC_M="$(mm_to_molar "${MM}")"
    echo "genion -conc ${CONC_M} (mol/L)" >> "${LOG}"

    ${GMX} grompp -f "${MDP}/ions.mdp" -c "${RUN}/solvated.gro" -p "${RUN}/topol.top" -o "${RUN}/ions.tpr" -maxwarn 2

    echo SOL | ${GMX} genion -s "${RUN}/ions.tpr" -o "${RUN}/solvated_ions.gro" -p "${RUN}/topol.top" \
      -pname NA -nname CL -neutral -conc "${CONC_M}" 2>&1 | tee -a "${LOG}"

    ${GMX} grompp -f "${MDP}/em.mdp" -c "${RUN}/solvated_ions.gro" -p "${RUN}/topol.top" -o "${RUN}/em.tpr" -maxwarn 2

    # Reference mdp paths for the next stage (no mdrun here)
    cp -f "${SCRIPT_DIR}/grompp_stages_after_em.sh" "${RUN}/grompp_stages_after_em.sh"
    chmod +x "${RUN}/grompp_stages_after_em.sh"

    echo "em.tpr ready. Next: see README_RUN_ORDER.md" >> "${LOG}"
  done
done

log "Done. Matrix root: ${MATRIX}"
log "Next: run energy minimization per condition, then ./grompp_stages_after_em.sh (see README_RUN_ORDER.md)"
