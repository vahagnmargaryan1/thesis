# Computer Modeling of GC-rich Human Telomeric DNA by Molecular Dynamics

Master's thesis project — **Yerevan State University**, Institute of Physics, Chair of Molecular Physics (2026).

All-atom molecular dynamics (MD) simulations in **GROMACS** of the GC-rich human
telomeric DNA sequence `d[5'-A(GGGTTA)₃GGG-3']` (TelG), an antiparallel basket
**G-quadruplex** (PDB **143D**, model 1). The structure is solvated in explicit
TIP3P water and simulated across a **12-condition matrix** — four NaCl
concentrations (50, 100, 200, 400 mM) × three pH labels (5.5, 6.5, 7.0) — to test
whether the quadruplex topology is robust to ionic-strength and pH variation, in
comparison with prior experimental (CD / melting) results.

## Methods at a glance

- **System:** DNA + explicit TIP3P water, charge-neutralised, Na⁺/Cl⁻ to target ionic strength (`genion`).
- **Protocol:** energy minimisation → NVT + NPT equilibration (position restraints) → production NPT.
- **Engine settings:** Parrinello–Rahman pressure coupling, Particle Mesh Ewald electrostatics, LINCS constraints, 2 fs timestep.
- **Observables:** RMSD (`gmx rms`), radius of gyration (`gmx gyrate`), H-bond count (`gmx hbond`).
- **pH treatment:** fixed protonation (Pathway 1); constant-pH MD and REMD outlined as future work.

## Repository layout

| Path | Contents |
|------|----------|
| `thesis_draft.md` / `.docx` | Thesis manuscript (English) |
| `thesis_draft_hy.md` / `.docx` | Thesis manuscript (Armenian) |
| `presentation_hy.pptx`, `presentation_hy_speech.md` | Defence presentation + speaker notes |
| `input/` | Starting structure (`143D.pdb`) |
| `runs/automation/` | Pipeline scripts, `.mdp` configs, run-order docs |
| `runs/campaign_36*/` | 12-condition campaign: build matrix, run, and HPC/SLURM scripts |
| `runs/hpc_skeleton/` | SLURM templates and transfer scripts for cluster runs |
| `analytics/` | Analysis code (Python + Jupyter), figures, and data tables (`.xvg`/`.csv`) |
| `documentation/` | Methodology guides and project notes |

> **Note:** raw trajectories (`.xtc`, `.trr`, `.tpr`, `.cpt`, `.edr`, `.gro`) and the
> conda environment are intentionally **not** tracked — they are large and fully
> regenerable from the scripts and `.mdp` files here. See `.gitignore`.

## Reproducing the analysis

```bash
cd analytics
pip install -r requirements.txt        # numpy, matplotlib, MDAnalysis
jupyter notebook first_run_analysis.ipynb   # single-run plots
python batch_analyze.py                # batch analysis across the matrix
```

## Running the simulations

Requires a working **GROMACS 2024** install (and `gmx` on PATH). The end-to-end
pipeline for the 12-condition matrix is driven by the scripts in
`runs/campaign_36_gmx2024/` — see the `README.md` and `INSTRUCTIONS_FOR_PROFESSOR.md`
there, plus `PROTONATION_NOTES.md` in `runs/automation/pathway1_standard/` for the
pH-handling caveats.

## Author

**Vahagn Margaryan** — Master's thesis, Physics. Supervisor: Prof. Yeva Dalyan.
