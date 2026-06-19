# Pathway 1 — Standard MD (fixed protonation)

Implements the **branching directory** and **safe `genion` duplication** rules from  
`documentation/GROMACS Automation Guide_ Simulating pH and Ionic Strength Environments.docx`.

## Contents

| File / folder | Purpose |
|---------------|---------|
| `config.env` | pH list, salt list (mM), `gmx`, pdb2gmx selections |
| `mdp/` | `em`, `nvt`, `npt_eq`, `md_prod`, `ions` parameter files |
| `build_matrix.sh` | Builds `matrix/pH_*/salt_*mM/` with solvation, **independent** `genion`, **`em.tpr`** |
| `grompp_stages_after_em.sh` | Template copied into each salt folder; run **`grompp`** after `em.gro` exists |
| `PROTONATION_NOTES.md` | How pH folders relate to real titration modeling |
| `README_RUN_ORDER.md` | Exact order of `mdrun` / `grompp` |

## Quick start

```bash
cd runs/automation/pathway1_standard
source config.env
./build_matrix.sh
```

Then follow **`README_RUN_ORDER.md`** (energy minimization → equilibration → production).

## Matrix layout

```
matrix/
  pH_5_5/
    _solvated_common/     # shared pdb2gmx + solvate (per pH branch)
    salt_050mM/
    salt_100mM/
    ...
  pH_6_5/
  ...
```

Each **`salt_*mM`** directory is self-contained for **`genion`** (fresh `topol.top` copy).
