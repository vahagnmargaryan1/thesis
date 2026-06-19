#!/bin/bash
# First line must be shebang for path logic below; keep #SBATCH immediately after.
#SBATCH -J g4_143d_md
#SBATCH -o slurm_%j.out
#SBATCH -e slurm_%j.err
# --- EDIT for your site ---
#SBATCH -t 24:00:00
#SBATCH -N 1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=16
##SBATCH -p PARTITION_NAME
##SBATCH -A ACCOUNT_NAME

set -euo pipefail

# Default: thesis/runs/143d_md when submitting from .../hpc_skeleton/slurm
_SKEL="$(cd "$(dirname "${BASH_SOURCE[0]:-$0}")/.." && pwd)"
export RUNDIR="${RUNDIR:-$_SKEL/../143d_md}"
export MDP="${MDP:-$_SKEL/mdp/md_long.mdp.template}"
export GRO="${GRO:-$RUNDIR/npt_eq.gro}"
export TOP="${TOP:-$RUNDIR/topol.top}"

# Load GROMACS on the cluster (edit module name)
# module purge
# module load gromacs/2024.1  # example

cd "$(dirname "$GRO")"

echo "RUNDIR=$RUNDIR"
echo "GRO=$GRO TOP=$TOP MDP=$MDP"

gmx grompp -f "${MDP}" -c "${GRO}" -p "${TOP}" -o md.tpr -maxwarn 2

# First run: no md.cpt yet — omit -cpi. Continuations: keep -cpi md.cpt
CPI=()
[[ -f md.cpt ]] && CPI=(-cpi md.cpt)

gmx mdrun -deffnm md -ntomp "${SLURM_CPUS_PER_TASK:-16}" "${CPI[@]}" -maxh 23.5

echo "Finished at $(date)"
