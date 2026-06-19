#!/usr/bin/env bash
# Run EM → NVT → NPT → production for every folder under matrix/ that contains em.tpr.
# Server/SLURM-safe: grompp is NEVER run under mpirun/srun (single process only).
#
# Usage (from campaign_36 directory):
#   ./run_all_md_pipeline_36_slurm.sh
#
# Environment:
#   GMX          GROMACS binary (default: gmx). Use gmx_mpi only if you intend MPI mdrun.
#   NTO          OpenMP threads per mdrun rank (default: SLURM_CPUS_PER_TASK, else 8).
#                Do NOT set this to SLURM_NTASKS on large multi-task jobs — that was the bug.
#   USE_SRUN=1   Prefix mdrun with: srun "${GMX}" mdrun ...
#                Needed on some clusters for gmx_mpi inside an allocation.
#
# Examples:
#   # Thread-MPI build (recommended on one node):
#   export PATH=/path/to/conda/envs/g6/bin:$PATH
#   export GMX=gmx
#   export NTO=32
#   ./run_all_md_pipeline_36_slurm.sh
#
#   # If only gmx_mpi exists and the site requires srun:
#   export GMX=gmx_mpi
#   export NTO=32
#   export USE_SRUN=1
#   ./run_all_md_pipeline_36_slurm.sh
#
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MATRIX="${SCRIPT_DIR}/matrix"
GMX="${GMX:-gmx}"

if [[ -z "${NTO:-}" ]]; then
  if [[ -n "${SLURM_CPUS_PER_TASK:-}" ]]; then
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
  if [[ "${USE_SRUN:-0}" == "1" ]]; then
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

  # grompp: always serial — never mpirun/srun
  "${GMX}" grompp -f "${MDP}/nvt.mdp" -c em.gro -r em.gro -p topol.top -o nvt.tpr -maxwarn 2
  mdrun_step nvt

  "${GMX}" grompp -f "${MDP}/npt_eq.mdp" -c nvt.gro -r nvt.gro -p topol.top -o npt_eq.tpr -maxwarn 2
  mdrun_step npt_eq

  "${GMX}" grompp -f "${MDP}/md_prod.mdp" -c npt_eq.gro -p topol.top -o md.tpr -maxwarn 2
  mdrun_step md

  echo "========== DONE ${name} =========="
}

DIRS=()
while IFS= read -r f; do
  DIRS+=("$(dirname "${f}")")
done < <(find "${MATRIX}" -name em.tpr | sort)

echo "GMX=${GMX} NTO=${NTO} USE_SRUN=${USE_SRUN:-0}"
echo "Found ${#DIRS[@]} runs. Log: ${MAIN_LOG}"
for d in "${DIRS[@]}"; do
  run_one "${d}"
done

echo "All finished at $(date -Iseconds)"
