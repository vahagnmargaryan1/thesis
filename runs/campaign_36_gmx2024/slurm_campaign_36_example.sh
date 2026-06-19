#!/bin/bash
# SLURM batch script — matches this cluster's GROMACS/OpenMPI layout (see sample.sh).
# Submits one job that runs all 36 systems sequentially; each mdrun uses mpirun like the site RNA example.
#
# Adjust #SBATCH lines (partition, walltime, ntasks) to your allocation policy.
#
#SBATCH --job-name=g4_36
#SBATCH --partition=compute
#SBATCH --ntasks=320
#SBATCH --cpus-per-task=1
#SBATCH --time=144:00:00
#SBATCH --output=g4_%j.out
#SBATCH --error=g4_%j.err

set -euo pipefail

# Directory containing matrix/ and the run script (default: job submit directory)
CAMPAIGN_ROOT="${CAMPAIGN_ROOT:-${SLURM_SUBMIT_DIR}/campaign_36_gmx2024}"

cd "${CAMPAIGN_ROOT}"

# Source LAST after any `module load` so OpenMPI/GROMACS paths win over system MPI.
# shellcheck source=/dev/null
source "${CAMPAIGN_ROOT}/server_site_paths.sh"

# Same GROMACS + OpenMPI binary as sample.sh; grompp stays serial inside the pipeline script.
export GMX="${GMX_CLUSTER_BIN}"
export USE_MPIRUN_MDRUN=1
export MPI_NP="${SLURM_NTASKS}"
export NTO=1

chmod +x ./run_all_md_pipeline_36_slurm.sh
./run_all_md_pipeline_36_slurm.sh
