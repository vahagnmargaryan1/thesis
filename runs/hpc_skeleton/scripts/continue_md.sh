#!/usr/bin/env bash
# Continue an existing md.tpr / md.cpt in RUNDIR with a wall-clock safety margin
set -euo pipefail

RUNDIR="${RUNDIR:-$(cd "$(dirname "$0")/../.." && pwd)/143d_md}"
MAXH="${MAXH:-23.5}"
NTHREADS="${OMP_NUM_THREADS:-16}"

cd "$RUNDIR"
gmx mdrun -deffnm md -ntomp "$NTHREADS" -cpi md.cpt -maxh "$MAXH"
