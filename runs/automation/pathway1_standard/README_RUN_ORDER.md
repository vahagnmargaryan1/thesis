# Run order (Pathway 1 — standard GROMACS)

`build_matrix.sh` has already created, **for each** `pH_* / salt_*mM` folder:

- `solvated.gro`, `solvated_ions.gro`, `topol.top`, `posre.itp`
- `ions.tpr`, **`em.tpr`**

**No `mdrun` was executed** during the build.

## 1. Energy minimization (per condition)

```bash
cd matrix/pH_5_5/salt_050mM   # example
gmx mdrun -deffnm em -ntomp 8
```

## 2. Generate NVT / NPT / production input files

After `em.gro` exists:

```bash
./grompp_stages_after_em.sh
```

This script runs **only `grompp`**. It stops until `nvt.gro` / `npt_eq.gro` exist if you want to batch `grompp` in stages—or edit the script to only run the lines you need.

**Manual equivalent:**

```bash
gmx grompp -f ../../mdp/nvt.mdp -c em.gro -r em.gro -p topol.top -o nvt.tpr -maxwarn 2
gmx mdrun -deffnm nvt -ntomp 8

gmx grompp -f ../../mdp/npt_eq.mdp -c nvt.gro -r nvt.gro -p topol.top -o npt_eq.tpr -maxwarn 2
gmx mdrun -deffnm npt_eq -ntomp 8

gmx grompp -f ../../mdp/md_prod.mdp -c npt_eq.gro -p topol.top -o md.tpr -maxwarn 2
gmx mdrun -deffnm md -ntomp 8
```

Paths assume your current working directory is the salt folder (`matrix/pH_5_5/salt_050mM`).

## 3. Checkpoints (long production)

```bash
gmx mdrun -deffnm md -cpi md.cpt -maxh 23.5
```
