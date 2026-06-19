# Instructions: 36 GROMACS simulations (server bundle)

**Read this first after unzipping** `campaign_36_gmx2024_server_bundle.zip` (GROMACS **2024**-compatible `em.tpr`; see `BUILD_INFO.txt`).

---

## What you have

| Item | Description |
|------|-------------|
| **`campaign_36_gmx2024/matrix/`** | **36** run folders. Each contains `topol.top`, `solvated_ions.gro`, **`em.tpr`** (built for **GROMACS 2024**), and **`mdp/`** with thermostat temperatures **290, 300, or 330 K** and NaCl **50–400 mM**. |
| **`campaign_36_gmx2024/run_all_md_pipeline_36.sh`** | Runs **energy minimization → NVT → NPT → 1 ns production** for **every** folder, one after another. |
| **`campaign_36_gmx2024/README.md`** | Technical details (grid, naming). |
| **`server_site_paths.sh`** | **`PATH`**, **`LD_LIBRARY_PATH`** (GROMACS libs + **OpenMPI `lib`/`lib64` first**), **`GMX_CLUSTER_BIN`** (`gmx_mpi_d` for **`mdrun`**), **`GROMPP_BIN`** (**`gmx_d`** or **`gmx`** for **`grompp`** — avoids **`MPI_Init`** errors after parallel **`mdrun`**), **`MPIRUN_BIN`**. |
| **`EXTRACT.txt`** | How to unzip **once** so you do not get **`campaign_36_gmx2024/campaign_36_gmx2024/`**. |
| **`slurm_campaign_36_example.sh`** | Example **SBATCH** job: sources **`server_site_paths.sh`**, sets **`USE_MPIRUN_MDRUN=1`** ( **`mpirun`** for **`mdrun`**, like the site RNA script). |
| **`run_all_md_pipeline_36_slurm.sh`** | Pipeline; auto-sources **`server_site_paths.sh`** if present. |
| **`HANDOFF_FOR_ADVISOR.md`** | Same guidance with slightly more troubleshooting. |

**Dynamics are not pre-computed** — only input files are included.

---

## Unpack

```bash
unzip campaign_36_gmx2024_server_bundle.zip
cd campaign_36_gmx2024
```

(If the zip was extracted elsewhere, `cd` to the folder that contains `matrix/` and `run_all_md_pipeline_36.sh`.)

**Nested duplicate folder:** if you see **`.../campaign_36_gmx2024/campaign_36_gmx2024/`**, you unzipped inside an existing folder of the same name. Remove the inner copy or re-unzip from the parent — see **`EXTRACT.txt`**.

---

## Software

- **GROMACS** — this bundle’s **`em.tpr`** files target **GROMACS 2024** (see **`BUILD_INFO.txt`**). If your `mdrun` still rejects a `.tpr`, regenerate **`em.tpr`** with your local `grompp` (`mdp/em.mdp`, `solvated_ions.gro`, `topol.top`).
- **This cluster:** source **`server_site_paths.sh`** (or use **`slurm_campaign_36_example.sh`**, which does that). It sets the same paths as the site **`sample.sh`**: **`/home/soft/gromacs2024`**, OpenMPI **`/soft/libraries/openmpi/3.1.6`**, binary **`gmx_mpi_d`**.
- **`grompp`** is run with **`GROMPP_BIN`** (default **`gmx_d`** or **`gmx`**, **not** **`gmx_mpi_d`**). Using the **MPI** binary for **`grompp`** after **`mpirun mdrun`** can trigger **`MPI_Init` / `opal_init`** failures when the wrong OpenMPI (**`/usr/lib64/openmpi`**) is picked up. **`mdrun`** still uses **`gmx_mpi_d`** via **`mpirun`** when **`USE_MPIRUN_MDRUN=1`**.
- **Threads / MPI:** with **`USE_MPIRUN_MDRUN=1`**, the example sets **`NTO=1`** and **`MPI_NP=$SLURM_NTASKS`** (match **`#SBATCH --ntasks`** to your allocation).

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
cd "$SLURM_SUBMIT_DIR/campaign_36_gmx2024"   # adjust path
export GMX=gmx NTO=16
./run_all_md_pipeline_36.sh
```

---

## If something fails

| Problem | What to try |
|---------|-------------|
| `gmx` not found | Load module or fix `PATH` / `GMX`. |
| `MPI_Init` / `opal_init` / help files under **`/usr/lib64/openmpi`** | Updated **`server_site_paths.sh`** sets **`OPAL_PREFIX`** and **`OMPI_HOME`** to **`/soft/libraries/openmpi/3.1.6`**, strips **`/usr/lib64/openmpi`** from **`LD_LIBRARY_PATH`**, then prepends that OpenMPI’s **`lib64`/`lib`** and GROMACS **`libs`**. **`grompp`** uses **`GROMPP_BIN`** (**`gmx_d`**, not **`gmx_mpi_d`**). **`mpirun`** = **`${MPIRUN_PREFIX}/bin/mpirun`**. Source this file **after** any `module load` that might inject system MPI. If it still fails, try SLURM-native launch: **`USE_MPIRUN_MDRUN=0`**, **`USE_SRUN=1`**, and ask the cluster docs for **`gmx_mpi`** + **`srun`**. |
| `.tpr` / version error | Regenerate `em.tpr` with local `grompp`. |
| Job time limit | Resume with `mdrun -cpi md.cpt` or shorten `nsteps` in each `mdp/md_prod.mdp`. |
| Disk full | Trajectories `md.xtc` per run — reserve **tens of GB**. |

---

## Science note (thesis context)

**pH** in folder names (**5.5 / 6.5 / 7.0**) labels conditions; **standard MD** uses **fixed protonation** from the initial PDB/`pdb2gmx` — not full constant-pH simulation. **Temperature** and **ionic strength** are set in the input files.

---

## Student contact

Student should confirm: **GROMACS version** used for setup, **recommended** `module` line, and whether to **split** the 36 runs across jobs.
