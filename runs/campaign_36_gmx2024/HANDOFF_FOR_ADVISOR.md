# GROMACS campaign — handoff for server execution

**Student:** (fill in)  
**What this is:** **36** independent MD jobs (human telomeric G-quadruplex **143D**, AMBER99SB-ILDN / TIP3P, NaCl). Each folder has **topology, solvated ions, `em.tpr`**, and **temperature-specific** `.mdp` files (**290 / 300 / 330 K**). **Dynamics have not been run** — only setup.

---

## 1. What to copy to the server

Minimum archive contents:

| Path | Purpose |
|------|---------|
| `campaign_36/matrix/` | All **36** run directories (~13k atoms each) |
| `campaign_36/run_all_md_pipeline_36.sh` | **Single script** that runs EM → NVT → NPT → 1 ns production **sequentially** for every run |
| `campaign_36/HANDOFF_FOR_ADVISOR.md` | This file |

Optional: `campaign_36/config.env` (only needed if you **rebuild** the matrix on the server).

**Suggested transfer:** `scp`, `rsync`, or institutional **Globus / ownCloud** — the `matrix/` folder is large (order of **hundreds of MB to a few GB** depending on compression); exact size: check with `du -sh campaign_36/matrix`.

---

## 2. Software expectations

- **GROMACS** (same major version as used for setup **2026.x** recommended; if the server has **2024/2025**, try it — if `grompp`/`mdrun` reject the `.tpr`, regenerate `em.tpr` on the server with the same `mdp/` + `solvated_ions.gro` + `topol.top`).
- Command name: usually `gmx` or `gmx_mpi`. If needed:

  ```bash
  export GMX=gmx_mpi
  ```

- **OpenMP threads:** the script uses **`NTO=8`** by default. Set to match allocated cores, e.g.:

  ```bash
  export NTO=16
  ```

- **No GPU required** for this protocol (CPU OpenMP is fine).

---

## 3. Running everything (simplest path)

On the server login node or an interactive session:

```bash
tar -xzvf campaign_36_for_server.tar.gz   # if you received an archive
cd campaign_36
chmod +x run_all_md_pipeline_36.sh
# optional: module load gromacs/2026   # site-specific

export GMX=gmx          # or gmx_mpi
export NTO=16           # match your node

nohup ./run_all_md_pipeline_36.sh > run_all_nohup.out 2>&1 &
tail -f run_all_md_pipeline_36.log
```

- **Main log:** `run_all_md_pipeline_36.log`  
- **Wall time:** very rough order **~20–30 min × 36 runs** on a typical many-core node if performance is similar to a modern laptop (~1 ns production each) — **plan for days** of sequential wall time, or split the script / use a job array (below).

---

## 4. If the cluster uses SLURM (optional)

Ask your IT for **partition**, **time limit**, **account**. Either:

- Increase wall time and run the **single** script as one long job, or  
- Split: run **one folder at a time** in an array job (student can provide a `slurm_array_template.sh` if needed).

Example **single long job** (edit `#SBATCH` lines):

```bash
#!/bin/bash
#SBATCH -J g4_36
#SBATCH -N 1
#SBATCH --cpus-per-task=16
#SBATCH -t 7-00:00:00
#SBATCH -o slurm_%j.out

module load gromacs/2026   # example
cd "${SLURM_SUBMIT_DIR}/campaign_36"
export GMX=gmx NTO=16
./run_all_md_pipeline_36.sh
```

---

## 5. What to check if something fails

| Symptom | Likely cause |
|---------|----------------|
| `gmx: command not found` | Load GROMACS module or set `PATH` / `GMX` |
| `.tpr` version mismatch | Regenerate `em.tpr` with server’s `grompp` (same `mdp/em.mdp`, `solvated_ions.gro`, `topol.top`) |
| Job killed (wall time) | Use checkpoints (`md.cpt`) and **resume** `mdrun`, or shorter `nsteps` in `mdp/md_prod.mdp` |
| Out of disk | Each run writes **`md.xtc`** (~MB–tens of MB); ensure **tens of GB** free |

---

## 6. Scientific caveat (for reporting)

**pH** folder names (**5.5 / 6.5 / 7.0**) label the experimental design; **standard MD** uses **fixed protonation** from `pdb2gmx` — not full constant-pH dynamics. **Ionic strength** and **temperature** are implemented in the setup as described in the student’s methods text.

---

## 7. Contact

Student should provide: **GROMACS version used for setup**, **any site-specific** `module` commands, and **expected total runtime** after a short test (1–2 runs).
