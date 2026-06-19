# Instructions: 36 GROMACS simulations (server bundle)

**Read this first after unzipping** `campaign_36_server_bundle.zip`.

---

## What you have

| Item | Description |
|------|-------------|
| **`campaign_36/matrix/`** | **36** run folders. Each contains `topol.top`, `solvated_ions.gro`, **`em.tpr`**, and **`mdp/`** with thermostat temperatures **290, 300, or 330 K** and NaCl **50–400 mM**. |
| **`campaign_36/run_all_md_pipeline_36.sh`** | Runs **energy minimization → NVT → NPT → 1 ns production** for **every** folder, one after another. |
| **`campaign_36/README.md`** | Technical details (grid, naming). |
| **`HANDOFF_FOR_ADVISOR.md`** | Same guidance with slightly more troubleshooting. |

**Dynamics are not pre-computed** — only input files are included.

---

## Unpack

```bash
unzip campaign_36_server_bundle.zip
cd campaign_36
```

(If the zip was extracted elsewhere, `cd` to the folder that contains `matrix/` and `run_all_md_pipeline_36.sh`.)

---

## Software

- **GROMACS** — setup used **2026.x**; if your `gmx` rejects `.tpr` files, regenerate `em.tpr` in each folder with your `grompp` (same `mdp/em.mdp`, `solvated_ions.gro`, `topol.top`).
- Set the executable if needed: `export GMX=gmx` or `export GMX=gmx_mpi`.
- **Threads:** `export NTO=16` (or match allocated cores). Default in script is 8.

---

## Run all 36 simulations (one command)

```bash
chmod +x run_all_md_pipeline_36.sh
# module load gromacs/2026    # if your site uses modules

export GMX=gmx
export NTO=16

nohup ./run_all_md_pipeline_36.sh > run_all_nohup.out 2>&1 &
tail -f run_all_md_pipeline_36.log
```

**Log file:** `run_all_md_pipeline_36.log`  
**Rough runtime:** on the order of **~20–30 minutes × 36** per stage sequence if similar to a modern workstation — **plan for multi-day** sequential wall time, or split runs / use a long SLURM allocation.

### SLURM example (edit partition/time/account)

```bash
#!/bin/bash
#SBATCH -J g4_36
#SBATCH -N 1
#SBATCH --cpus-per-task=16
#SBATCH -t 7-00:00:00
#SBATCH -o slurm_%j.out

module load gromacs
cd "$SLURM_SUBMIT_DIR/campaign_36"   # adjust path
export GMX=gmx NTO=16
./run_all_md_pipeline_36.sh
```

---

## If something fails

| Problem | What to try |
|---------|-------------|
| `gmx` not found | Load module or fix `PATH` / `GMX`. |
| `.tpr` / version error | Regenerate `em.tpr` with local `grompp`. |
| Job time limit | Resume with `mdrun -cpi md.cpt` or shorten `nsteps` in each `mdp/md_prod.mdp`. |
| Disk full | Trajectories `md.xtc` per run — reserve **tens of GB**. |

---

## Science note (thesis context)

**pH** in folder names (**5.5 / 6.5 / 7.0**) labels conditions; **standard MD** uses **fixed protonation** from the initial PDB/`pdb2gmx` — not full constant-pH simulation. **Temperature** and **ionic strength** are set in the input files.

---

## Student contact

Student should confirm: **GROMACS version** used for setup, **recommended** `module` line, and whether to **split** the 36 runs across jobs.
