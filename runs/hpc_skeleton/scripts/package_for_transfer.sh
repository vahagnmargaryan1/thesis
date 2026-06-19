#!/usr/bin/env bash
# Package inputs to reproduce or extend MD on a remote cluster
set -euo pipefail

RUNDIR="${1:-$(cd "$(dirname "$0")/../.." && pwd)/143d_md}"
OUT="${2:-gromacs_143d_inputs.tar.gz}"

[[ -d "$RUNDIR" ]] || { echo "Not a directory: $RUNDIR"; exit 1; }

tar -czvf "$OUT" \
  -C "$(dirname "$RUNDIR")" \
  "$(basename "$RUNDIR")/topol.top" \
  "$(basename "$RUNDIR")/posre.itp" \
  "$(basename "$RUNDIR")/npt_eq.gro" \
  "$(basename "$RUNDIR")/md_prod.mdp" \
  "$(basename "$RUNDIR")/143D_model1.pdb" \
  "$(basename "$RUNDIR")/em.mdp" \
  "$(basename "$RUNDIR")/nvt.mdp" \
  "$(basename "$RUNDIR")/npt_eq.mdp"

echo "Created: $OUT"
