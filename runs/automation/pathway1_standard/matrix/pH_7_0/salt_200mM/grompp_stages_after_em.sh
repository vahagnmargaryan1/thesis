#!/usr/bin/env bash
# Run from a salt folder AFTER energy minimization produced em.gro:
#   gmx mdrun -deffnm em
# This script only runs grompp (no MD). Uncomment stages as you complete each mdrun.
set -euo pipefail

DIR="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "${DIR}/../.." && pwd)"
MDP="${ROOT}/mdp"
GMX="${GMX:-gmx}"

cd "${DIR}"

[[ -f em.gro ]] || { echo "Missing em.gro — run: ${GMX} mdrun -deffnm em"; exit 1; }

echo "=== grompp NVT ==="
${GMX} grompp -f "${MDP}/nvt.mdp" -c em.gro -r em.gro -p topol.top -o nvt.tpr -maxwarn 2

[[ -f nvt.gro ]] || { echo "After: ${GMX} mdrun -deffnm nvt"; exit 0; }

echo "=== grompp NPT equilibration ==="
${GMX} grompp -f "${MDP}/npt_eq.mdp" -c nvt.gro -r nvt.gro -p topol.top -o npt_eq.tpr -maxwarn 2

[[ -f npt_eq.gro ]] || { echo "After: ${GMX} mdrun -deffnm npt_eq"; exit 0; }

echo "=== grompp production ==="
${GMX} grompp -f "${MDP}/md_prod.mdp" -c npt_eq.gro -p topol.top -o md.tpr -maxwarn 2

echo "Ready for: ${GMX} mdrun -deffnm md"
