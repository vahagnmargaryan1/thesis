#!/usr/bin/env bash
# Build 3×3×4 = 36 run folders: solvate per pH, genion per (T,pH,salt), grompp → em.tpr
# Writes mdp/ with ref_t = T for nvt, npt_eq, md_prod.
# Does NOT run gmx mdrun.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/config.env"
# shellcheck source=/dev/null
source "${SCRIPT_DIR}/write_mdp_templates.sh"

ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
INPUT_PDB="${ROOT}/input/143D.pdb"
EXTRACT_TMP="${SCRIPT_DIR}/.143D_model1_extract.pdb"
MATRIX="${SCRIPT_DIR}/matrix"
GMX="${GMX:-gmx}"
export GMX_MAXBACKUP=-1

log() { echo "[build_matrix_36] $*"; }

mm_to_molar() {
  awk -v mm="$1" 'BEGIN { printf "%.6f", mm / 1000.0 }'
}

ph_to_tag() {
  echo "$1" | tr '.' '_'
}

extract_model1_pdb() {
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
mkdir -p "${MATRIX}"

# --- Per pH: pdb2gmx + solvate (shared before ion/salt branching) ---
for PH in ${PH_LIST}; do
  PH_TAG="pH_$(ph_to_tag "${PH}")"
  BASE="${MATRIX}/${PH_TAG}/_solvated_common"
  mkdir -p "${BASE}"
  log "=== Solvated base: ${PH_TAG} → ${BASE} ==="
  cp -f "${EXTRACT_TMP}" "${BASE}/143D_model1.pdb"
  (
    cd "${BASE}"
    printf '%s\n%s\n' "${PDB2GMX_FF}" "${PDB2GMX_WATER}" | \
      ${GMX} pdb2gmx -f 143D_model1.pdb -o conf.gro -p topol.top -ignh
    ${GMX} editconf -f conf.gro -o boxed.gro -c -d "${BOX_DISTANCE_NM}" -bt "${BOX_TYPE}"
    ${GMX} solvate -cp boxed.gro -cs spc216.gro -o solvated.gro -p topol.top
  )
done

# --- Full factorial: copy solvated, genion, em.tpr, write mdp(T) ---
COUNT=0
for T in ${T_LIST}; do
  for PH in ${PH_LIST}; do
    PH_TAG="pH_$(ph_to_tag "${PH}")"
    BASE="${MATRIX}/${PH_TAG}/_solvated_common"
    for MM in ${SALT_MM_LIST}; do
      MM_PAD=$(printf '%03d' "${MM}")
      RUN_NAME="T${T}_${PH_TAG}_Na${MM_PAD}mM"
      RUN="${MATRIX}/${RUN_NAME}"
      mkdir -p "${RUN}"

      log "=== ${RUN_NAME} (T=${T} K, NaCl=${MM} mM) ==="

      write_mdp_set "${RUN}/mdp" "${T}"

      cp -f "${BASE}/solvated.gro" "${RUN}/solvated.gro"
      cp -f "${BASE}/topol.top" "${RUN}/topol.top"
      [[ -f "${BASE}/posre.itp" ]] && cp -f "${BASE}/posre.itp" "${RUN}/posre.itp"

      CONC_M="$(mm_to_molar "${MM}")"
      ${GMX} grompp -f "${RUN}/mdp/ions.mdp" -c "${RUN}/solvated.gro" -p "${RUN}/topol.top" -o "${RUN}/ions.tpr" -maxwarn 2

      echo SOL | ${GMX} genion -s "${RUN}/ions.tpr" -o "${RUN}/solvated_ions.gro" -p "${RUN}/topol.top" \
        -pname NA -nname CL -neutral -conc "${CONC_M}"

      ${GMX} grompp -f "${RUN}/mdp/em.mdp" -c "${RUN}/solvated_ions.gro" -p "${RUN}/topol.top" -o "${RUN}/em.tpr" -maxwarn 2

      {
        echo "T_K=${T}"
        echo "pH_label=${PH}"
        echo "NaCl_mM=${MM}"
        echo "genion_conc_molL=${CONC_M}"
        echo "built=$(date -Iseconds)"
      } > "${RUN}/setup.log"

      COUNT=$((COUNT + 1))
    done
  done
done

log "Done. ${COUNT} runs under ${MATRIX} (each has em.tpr + mdp/)."
log "Next on server: ${SCRIPT_DIR}/run_all_md_pipeline_36.sh"
