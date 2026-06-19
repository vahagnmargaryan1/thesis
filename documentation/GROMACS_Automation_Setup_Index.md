# GROMACS automation setup (index)

This project follows **`GROMACS Automation Guide_ Simulating pH and Ionic Strength Environments.docx`**.

## Implemented layout

| Path | Description |
|------|-------------|
| **`runs/automation/pathway1_standard/`** | **Standard MD** — fixed protonation; nested **`matrix/pH_*/salt_*mM/`**; fresh **`topol.top`** before each **`genion`**; **`em.tpr`** prepared; **no `mdrun`** in the build script. |
| **`runs/automation/pathway2_cphmd/`** | Placeholder for **constant pH** (`phbuilder` + cpH-capable GROMACS). |

## Quick commands

```bash
cd runs/automation/pathway1_standard
source config.env
./build_matrix.sh
```

Then **`README_RUN_ORDER.md`** in that folder (energy minimization → equilibration → production).

## pH folders vs chemistry

See **`runs/automation/pathway1_standard/PROTONATION_NOTES.md`**. Folder names match the experimental **pH grid**; replace topologies after PROPKA / supervisor-approved protonation if you need true pH-specific MD.
