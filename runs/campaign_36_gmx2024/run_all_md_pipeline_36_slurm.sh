#!/usr/bin/env bash
# Run EM → NVT → NPT → production for every folder under matrix/ that contains em.tpr.
#
# Optional: server_site_paths.sh next to this script (cluster GROMACS + OpenMPI layout).
#
# Environment:
#   GMX                  mdrun binary (default: GMX_CLUSTER_BIN from server_site_paths.sh).
#   GROMPP_BIN           grompp binary (default: serial gmx_d / gmx — NOT gmx_mpi_d).
#   NTO, USE_MPIRUN_MDRUN, MPI_NP, MPIRUN_PREFIX, USE_SRUN — see comments in prior revisions.
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
if [[ -f "${SCRIPT_DIR}/server_site_paths.sh" ]]; then
  # shellcheck source=/dev/null
  source "${SCRIPT_DIR}/server_site_paths.sh"
fi

MATRIX="${SCRIPT_DIR}/matrix"
GMX="${GMX:-${GMX_CLUSTER_BIN:-gmx}}"
GROMPP="${GROMPP_BIN:-${GMX}}"

if [[ -z "${NTO:-}" ]]; then
  if [[ "${USE_MPIRUN_MDRUN:-0}" == "1" ]]; then
    NTO="${NTO_MPI:-1}"
  elif [[ -n "${SLURM_CPUS_PER_TASK:-}" ]]; then
    NTO="${SLURM_CPUS_PER_TASK}"
  elif [[ -n "${SLURM_CPUS_ON_NODE:-}" ]]; then
    NTO="${SLURM_CPUS_ON_NODE}"
  else
    NTO=8
  fi
fi

export GMX_MAXBACKUP=-1

MAIN_LOG="${SCRIPT_DIR}/run_all_md_pipeline_36.log"
exec > >(tee -a "${MAIN_LOG}") 2>&1

mdrun_step() {
  local deffnm="$1"
  if [[ "${USE_MPIRUN_MDRUN:-0}" == "1" ]]; then
    local np="${MPI_NP:-${SLURM_NTASKS:-1}}"
    local prefix="${MPIRUN_PREFIX:-/soft/libraries/openmpi/3.1.6}"
    local mpirun_cmd="${MPIRUN_BIN:-${prefix}/bin/mpirun}"
    "${mpirun_cmd}" -np "${np}" -prefix "${prefix}/" "${GMX}" mdrun -deffnm "${deffnm}" -ntomp "${NTO}"
  elif [[ "${USE_SRUN:-0}" == "1" ]]; then
    srun "${GMX}" mdrun -deffnm "${deffnm}" -ntomp "${NTO}"
  else
    "${GMX}" mdrun -deffnm "${deffnm}" -ntomp "${NTO}"
  fi
}

run_one() {
  local d="$1"
  local name
  name="$(echo "${d}" | sed "s|${MATRIX}/||")"
  local MDP="${d}/mdp"

  echo ""
  echo "========== $(date -Iseconds) START ${name} =========="
  cd "${d}"

  mdrun_step em

  # Serial grompp only (GROMPP_BIN — not the MPI mdrun binary)
  "${GROMPP}" grompp -f "${MDP}/nvt.mdp" -c em.gro -r em.gro -p topol.top -o nvt.tpr -maxwarn 2
  mdrun_step nvt

  "${GROMPP}" grompp -f "${MDP}/npt_eq.mdp" -c nvt.gro -r nvt.gro -p topol.top -o npt_eq.tpr -maxwarn 2
  mdrun_step npt_eq

  "${GROMPP}" grompp -f "${MDP}/md_prod.mdp" -c npt_eq.gro -p topol.top -o md.tpr -maxwarn 2
  mdrun_step md

  echo "========== DONE ${name} =========="
}

DIRS=()
while IFS= read -r f; do
  DIRS+=("$(dirname "${f}")")
done < <(find "${MATRIX}" -name em.tpr | sort)

echo "GMX=${GMX} GROMPP=${GROMPP} NTO=${NTO} USE_MPIRUN_MDRUN=${USE_MPIRUN_MDRUN:-0} MPIRUN_BIN=${MPIRUN_BIN:-unset} MPI_NP=${MPI_NP:-${SLURM_NTASKS:-unset}} USE_SRUN=${USE_SRUN:-0}"
echo "Found ${#DIRS[@]} runs. Log: ${MAIN_LOG}"
for d in "${DIRS[@]}"; do
  run_one "${d}"
done

echo "All finished at $(date -Iseconds)"
