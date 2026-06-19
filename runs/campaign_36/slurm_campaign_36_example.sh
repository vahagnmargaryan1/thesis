#!/bin/bash
# Example SLURM batch script for campaign_36 (EDIT paths and partition before use).
#
# Key points:
# - One node, one task, many CPUs — good for thread-MPI `gmx` or single-rank `gmx_mpi` + OpenMP.
# - Do NOT use --ntasks=400 for this pipeline unless you know how to run multi-rank GROMACS.
# - Do NOT wrap grompp in mpirun (use run_all_md_pipeline_36_slurm.sh).
#
#SBATCH --job-name=g4_36
#SBATCH --partition=compute
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --time=144:00:00
#SBATCH --output=g4_%j.out
#SBATCH --error=g4_%j.err

set -euo pipefail

# --- EDIT: path where you unpacked campaign_36 (must contain matrix/ and the run script) ---
CAMPAIGN_ROOT="${SLURM_SUBMIT_DIR}/campaign_36"

# --- EDIT: conda env with GROMACS (same major version as used to build .tpr, or regenerate tpr on server) ---
CONDA_ENV_BIN="/home/yevgeni_mamasakhlisov/miniconda3/envs/g6/bin"
CONDA_ENV_LIB="/home/yevgeni_mamasakhlisov/miniconda3/envs/g6/lib"

export PATH="${CONDA_ENV_BIN}:${PATH}"
export LD_LIBRARY_PATH="${CONDA_ENV_LIB}:${LD_LIBRARY_PATH:-}"

cd "${CAMPAIGN_ROOT}"

# Prefer thread-MPI `gmx` if present (simpler than gmx_mpi on one node).
if [[ -x "${CONDA_ENV_BIN}/gmx" ]]; then
  export GMX=gmx
elif [[ -x "${CONDA_ENV_BIN}/gmx_mpi" ]]; then
  export GMX=gmx_mpi
  # If your cluster requires launching MPI binaries with srun, uncomment:
  # export USE_SRUN=1
else
  echo "ERROR: neither gmx nor gmx_mpi found in ${CONDA_ENV_BIN}" >&2
  exit 1
fi

# Threads for mdrun (-ntomp). Match your cpus-per-task (e.g. 32 below).
export NTO="${SLURM_CPUS_PER_TASK:-32}"

chmod +x ./run_all_md_pipeline_36_slurm.sh
./run_all_md_pipeline_36_slurm.sh
