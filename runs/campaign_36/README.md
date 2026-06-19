# Campaign: 36 simulations (T × pH × NaCl)

Grid:

| Parameter | Values |
|-----------|--------|
| **T** (K) | 290, 300, 330 |
| **pH** (folder label) | 5.5, 6.5, 7.0 |
| **[NaCl]** (mM) | 50, 100, 200, 400 |

**Total:** 3 × 3 × 4 = **36** independent folders.

## Folder naming

```
matrix/T290_pH_5_5_Na050mM/
matrix/T300_pH_7_0_Na400mM/
```

(`Na` + three-digit millimolar + `mM` for stable sorting.)

Each folder is self-contained: `topol.top`, `solvated_ions.gro`, **`em.tpr`**, and **`mdp/`** with `ref_t` / `gen_temp` set to that run’s **T**.

## Prepare (no MD) — laptop or login node

```bash
cd runs/campaign_36
source config.env
chmod +x build_matrix_36.sh write_mdp_templates.sh
./build_matrix_36.sh
```

This runs `pdb2gmx`, `editconf`, `solvate` **once per pH**, then for each (T, pH, salt) duplicates topology before **`genion`**, builds **`em.tpr`**. It does **not** run `gmx mdrun`.

## Run all dynamics — server / workstation

```bash
cd runs/campaign_36
chmod +x run_all_md_pipeline_36.sh
nohup ./run_all_md_pipeline_36.sh > run_all_nohup.out 2>&1 &
# or: NTO=16 ./run_all_md_pipeline_36.sh
```

Log: `run_all_md_pipeline_36.log`.

## pH vs topology

As in Pathway 1 automation: **pH_* labels** match the experimental grid; **standard MD** uses **one protonation** from `pdb2gmx` per pH solvated branch (same chemistry unless you replace PDB/topology after PROPKA). **Temperature** is fully set in **`mdp/`**.

## Pack for transfer (student → advisor / server)

**Recommended:** use the packaging script (includes **`HANDOFF_FOR_ADVISOR.md`**):

```bash
cd runs/campaign_36
chmod +x package_for_advisor.sh
./package_for_advisor.sh
# creates ../campaign_36_for_server.tar.gz
```

Share **`HANDOFF_FOR_ADVISOR.md`** (print or PDF) with your professor — it explains one-command execution, modules, SLURM, and caveats.

Minimal manual archive:

```bash
tar -czvf campaign_36_matrix.tar.gz -C runs campaign_36/matrix campaign_36/run_all_md_pipeline_36.sh campaign_36/HANDOFF_FOR_ADVISOR.md
```
