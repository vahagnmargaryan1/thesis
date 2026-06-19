# Molecular dynamics campaign — summary (telomeric G-quadruplex, 143D)

This document summarizes **what was simulated**, the **physical meaning** of the methods and parameters, and **how each step was implemented** (scripts and GROMACS commands). It complements the Jupyter notebook `first_run_analysis.ipynb`, which focuses on plotting outputs from a single pilot folder.

**Batch completion:** `All finished at 2026-04-11T04:49:38+04:00` (see `runs/automation/pathway1_standard/run_all_md_pipeline.log`).

---

## 1. What simulations were performed

### 1.1 Biological system

- **Structure:** Human telomeric G-quadruplex **PDB 143D** (NMR ensemble), **model 1** only — antiparallel “basket” topology, sequence context matching the well-studied telomeric repeat in Na⁺-like modeling conditions.
- **Representation:** All-atom **DNA** + **explicit water** (TIP3P) + **Na⁺ and Cl⁻** ions added to **neutralize** the polyanionic backbone and to set **target NaCl concentrations** in the bulk.

### 1.2 Condition matrix (12 independent runs)

Simulations were organized in a **nested directory tree** (pH label × ionic strength), matching the automation handbook and the experimental grid discussed in the thesis plan:

| pH folder (label) | NaCl targets (mM) |
|-------------------|-------------------|
| `pH_5_5` | 50, 100, 200, 400 |
| `pH_6_5` | 50, 100, 200, 400 |
| `pH_7_0` | 50, 100, 200, 400 |

Each leaf folder under:

`runs/automation/pathway1_standard/matrix/<pH_tag>/salt_<NNN>mM/`

contains a **full pipeline output**: energy minimization, NVT equilibration, NPT equilibration, and **1 ns** of production NPT molecular dynamics (see §3 for exact lengths and integrators).

**Important interpretive note (pH):** In **Pathway 1 (standard MD)**, protonation states are **fixed** in the topology. The three **pH_* folders** encode the **experimental pH grid** for organization and later comparison; **the current topologies are identical** across those folders (same `pdb2gmx` run per pH branch in the build script — see `PROTONATION_NOTES.md` in the automation folder). True **pH-dependent** chemistry requires **different protonation assignments** (e.g. PROPKA / PDB2PQR workflows) or **constant-pH MD** (separate toolchain). Ionic strength differences are **fully realized** in the simulation via `genion`.

---

## 2. Physics and methodology (detailed)

### 2.1 Molecular dynamics (MD)

Molecular dynamics **integrates Newton’s equations of motion** for every atom (and for virtual sites if any), using a **classical empirical force field**:

\[
\mathbf{F}_i = -\nabla_i U(\{\mathbf{r}\})
\]

where \(U\) is the **potential energy** (bonded terms: bonds, angles, dihedrals; nonbonded: Coulomb + van der Waals). Temperature and pressure are **not** solved as microscopic variables; they are **maintained** by **thermostats** and **barostats** that modify velocities / box volume in statistically controlled ways.

### 2.2 Force field and solvent

- **Protein/DNA parameterization:** **AMBER99SB-ILDN** for bonded and protein parameters; **nucleic acids** use the **AMBER94-derived DNA** parameters bundled with that family in GROMACS (upgrade to **parmbsc1 / OL15** is recommended in the literature for non-canonical DNA, but was not the default in this build).
- **Water:** **TIP3P** — a rigid three-site water model with fixed partial charges, common with AMBER-style DNA setups.
- **Ions:** Standard monovalent ion entries in the topology after **`gmx genion`** (replacing water molecules with Na⁺/Cl⁻ to achieve **charge neutrality** plus **target salt concentration**).

### 2.3 Periodic boundary conditions (PBC)

`pbc = xyz` — the system is **replicated** in space so atoms leaving one face **re-enter** through the opposite face. This removes artificial vacuum interfaces and allows a **small** simulation box with bulk-like solvation, at the cost of **periodic artifacts** if the box is too small (mitigated by keeping ~1.2 nm clearance around the solute in `editconf`).

### 2.4 Electrostatics: PME

`coulombtype = PME` — **Particle Mesh Ewald** splits Coulomb interactions into **short-range** (real space) and **long-range** (reciprocal space on a grid). This is **essential** for highly charged polymers such as DNA so that **electrostatic screening** and **ion–DNA** interactions are not truncated incorrectly.

- **Real-space cutoff:** `rcoulomb = 1.2` nm (short-range part of electrostatics).
- **Van der Waals:** `rvdw = 1.2` nm with **energy–pressure dispersion correction** (`DispCorr = EnerPres`) for homogeneous bulk solvent.

### 2.5 Constraints

`constraints = h-bonds` with **LINCS** — bonds involving hydrogens are constrained, allowing a **2 fs** time step (`dt = 0.002` ps) without integrating the fastest bond vibrations explicitly.

### 2.6 Ensembles used in this project

| Stage | Ensemble | Purpose |
|-------|----------|---------|
| **Energy minimization** | Energy minimization (steepest descent) | Remove bad contacts from solvation / ion placement; drive forces below threshold. |
| **NVT** | Canonical (constant **N**, **V**, **T**) | Heat the system to 300 K with **position restraints** on DNA so the solvent and ions relax without distorting the quadruplex. |
| **NPT (equilibration)** | Isothermal–isobaric with **Berendsen** barostat | Relax box size toward **~1 bar** with restraints still on DNA (fast first-order barostat; not a rigorous ensemble for production). |
| **NPT (production)** | Isothermal–isobaric with **Parrinello–Rahman** | **Correct** fluctuating volume ensemble for **production** sampling; **unrestrained** DNA. |

**Thermostat (production):** `V-rescale` — stochastic velocity rescaling, generates a **proper canonical**-like distribution when combined with the barostat in practice for biomolecular setups.

**Target state:** `ref_t = 300` K, `ref_p = 1.01325` bar (≈1 atm).

### 2.7 Ionic strength in the simulation cell

After solvation, **`gmx genion`** replaces solvent molecules with **Na⁺** and **Cl⁻**:

- **`-neutral`** — first adds counterions until the **net charge** of the cell is **zero** (critical for PME with a charged solute).
- **`-conc [M]`** — specifies **additional** salt concentration in **mol/L** (approximate bulk concentration for the finite box).

Higher **[NaCl]** increases **ion atmosphere** density around the DNA phosphate backbone and in the **G-quadruplex central channel** (competition with water and direct Coulomb interactions). This is the main **physical knob** varied across the `salt_*mM` folders.

### 2.8 What observables the trajectory encodes

Each production run stores **atomic trajectories** (`md.xtc`) and **time series** of energies (`md.edr`). From these you can compute (as in the analysis notebook):

- **RMSD** — deviation from a reference structure after **least-squares fitting** (fold stability / drift).
- **Radius of gyration \(R_g\)** — compactness of the molecule.
- **Hydrogen bonds** — geometric proxy for base pairing / tetrad-related H-bonding.
- **Temperature, pressure, density** — sanity checks for **thermostat/barostat** behavior.

These are **structural and thermodynamic monitoring** quantities; **experimental melting temperatures** (*T*ₘ) require **enhanced sampling** or very long unbiased runs and are **not** automatically reproduced by 1 ns NPT MD.

---

## 3. How each step was reached (functions, scripts, commands)

Automation lives under **`runs/automation/pathway1_standard/`**.

### 3.1 Phase A — Build the pH × salt matrix (no `mdrun`)

**Script:** `build_matrix.sh`  
**Config:** `config.env` (`PH_LIST`, `SALT_MM_LIST`, force-field indices, box settings)

**Logical steps inside the script (shell functions / loops):**

1. **`extract_model1_pdb`** — Extracts **MODEL 1** coordinates from `input/143D.pdb` (sed line ranges) to a clean PDB for `pdb2gmx`.
2. **Per pH folder** (`matrix/pH_* /_solvated_common/`):
   - **`gmx pdb2gmx`** — Builds `conf.gro`, `topol.top`, `posre.itp` (non-interactive: pipes FF and water choices from `config.env`).
   - **`gmx editconf`** — Centers the solute and builds a **truncated octahedron** (`dodecahedron`) box with **~1.2 nm** clearance.
   - **`gmx solvate`** — Fills the box with TIP3P water and updates `topol.top` with **SOL** molecules.
3. **Per salt subfolder** (`matrix/.../salt_*mM/`):
   - **Copy** `solvated.gro` and **`topol.top`** fresh (handbook: **never reuse one `topol` across `genion` runs**).
   - **`gmx grompp`** with `mdp/ions.mdp` → `ions.tpr`.
   - **`gmx genion`** — `-neutral -conc <M>` with `-pname NA -nname CL` → `solvated_ions.gro`, updated `topol.top`.
   - **`gmx grompp`** with `mdp/em.mdp` → **`em.tpr`** (ready for minimization).
4. Copies **`grompp_stages_after_em.sh`** into each salt folder for optional manual `grompp` after EM.

**Key shell helper:** `mm_to_molar` — converts **mM** to **mol/L** for `-conc`.

### 3.2 Phase B — Run EM → NVT → NPT → production for every condition

**Script:** `run_all_md_pipeline.sh`

**Mechanism:**

- **`find`** all `em.tpr` paths under `matrix/`, **`sort`**, take **`dirname`** → list of **12** run directories.
- **`run_one`** (bash function) for each directory:
  1. `gmx mdrun -deffnm em -ntomp 8` — **Energy minimization** (uses `em.tpr`).
  2. `gmx grompp -f mdp/nvt.mdp -c em.gro -r em.gro -p topol.top -o nvt.tpr`
  3. `gmx mdrun -deffnm nvt`
  4. `gmx grompp -f mdp/npt_eq.mdp -c nvt.gro -r nvt.gro -p topol.top -o npt_eq.tpr`
  5. `gmx mdrun -deffnm npt_eq`
  6. `gmx grompp -f mdp/md_prod.mdp -c npt_eq.gro -p topol.top -o md.tpr`
  7. `gmx mdrun -deffnm md`

**Logging:** `exec > >(tee -a run_all_md_pipeline.log)` — all stdout/stderr appended to **`run_all_md_pipeline.log`**.

**Parallelism:** `NTO=8` OpenMP threads per `mdrun` (single MPI rank).

### 3.3 Parameter files (`mdp/`)

| File | Role |
|------|------|
| `ions.mdp` | Minimal dynamics input to build **`ions.tpr`** for `genion` only. |
| `em.mdp` | Steepest-descent energy minimization. |
| `nvt.mdp` | 50 ps NVT, **position restraints** (`-DPOSRES`), **V-rescale**, `gen_vel yes` on fresh EM structure. |
| `npt_eq.mdp` | 50 ps NPT, **Berendsen** barostat, restraints still on. |
| `md_prod.mdp` | **500 000 steps** × **0.002 ps** = **1.0 ns** production, **Parrinello–Rahman**, **V-rescale**, **PME**, **LINCS**, coordinates every 5000 steps to compressed trajectory. |

### 3.4 Outputs per run folder (typical)

| Artifact | Meaning |
|----------|---------|
| `em.gro`, `em.tpr`, `em.edr` | Minimized structure and EM logs. |
| `nvt.*` | NVT equilibration trajectory and energy. |
| `npt_eq.*` | NPT equilibration with restraints. |
| `md.tpr`, `md.xtc`, `md.edr`, `md.log` | **Production** run input, **trajectory**, energies, human-readable log. |
| `topol.top`, `posre.itp` | Final topology and position-restraint definitions. |

---

## 4. References inside this repository

| Document / path | Content |
|-------------------|---------|
| `documentation/Masters_Thesis_GROMACS_TODO.md` | Thesis-wide plan, experimental comparison, limitations. |
| `runs/automation/pathway1_standard/README_RUN_ORDER.md` | Order of commands if rerunning manually. |
| `runs/automation/pathway1_standard/PROTONATION_NOTES.md` | pH labels vs fixed protonation. |
| `documentation/GROMACS_Automation_Setup_Index.md` | Index to automation layout. |
| `first_run_analysis.ipynb` | Example **loading and plotting** `.xvg` analyses for one run. |

---

## 5. Batch analysis (automated)

- **Script:** `analytics/batch_analyze.py` — runs **`gmx rms`**, **`gmx gyrate`**, **`gmx hbond`**, **`gmx energy`** (potential + temperature) on **each** of the 12 production runs and writes:
  - **`analytics/results/summary_all_runs.csv`** — mean ± std of RMSD, *R*g, H-bonds, potential, temperature per condition.
  - **`analytics/results/figures/`** — RMSD and *R*g vs **[NaCl]** for each **pH** folder (requires `matplotlib`).
- **Trajectory figures (RMSD, *R*g, end-to-end, 3D backbone):** run **`analytics/visualize_trajectories.py`** (uses **MDAnalysis** + **matplotlib**; falls back to **`md.gro` + `md.xtc`** when GROMACS 2026 **TPR** is not readable). Output: **`analytics/results/trajectory_viz/*.png`**.
- **Melting curves (UV-style) vs bachelor thesis:** not obtainable from 300 K trajectories alone — see **`analytics/MELTING_CURVES_MD_vs_EXPERIMENT.md`**.

**Suggested next steps (optional):** extend **simulation length** (`nsteps` in `md_prod.mdp`) before strong conclusions; for *T*ₘ-level comparison with *Diplomayin (1).docx*, plan **REMD** or other enhanced sampling (see melting note).

This summary reflects the **actual scripts and parameters** used in the completed batch; if you change `config.env` or `mdp/` files in the future, update this file or regenerate a short “methods” subsection from the new `mdout.mdp` / logs.
