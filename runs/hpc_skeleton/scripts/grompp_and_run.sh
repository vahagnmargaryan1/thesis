#!/usr/bin/env bash
# One-off local/server run: set paths, then ./grompp_and_run.sh
set -euo pipefail

RUNDIR="${RUNDIR:-$(cd "$(dirname "$0")/../.." && pwd)/143d_md}"
MDP="${MDP:-$(dirname "$0")/../mdp/md_long.mdp.template}"
GRO="${GRO:-$RUNDIR/npt_eq.gro}"
TOP="${TOP:-$RUNDIR/topol.top}"

echo "Using RUNDIR=$RUNDIR"
gmx grompp -f "$MDP" -c "$GRO" -p "$TOP" -o "$RUNDIR/md_long.tpr" -maxwarn 2
gmx mdrun -deffnm "$RUNDIR/md_long" -ntomp "${OMP_NUM_THREADS:-8}"
