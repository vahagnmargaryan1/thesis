# Master’s thesis — GROMACS work plan (mentor brief)

**Student:** Molecular Physics, Yerevan State University  
**Thesis title:** *Computer modeling of the structure of GC-rich regions of human telomeric DNA using molecular dynamics methods*  

**Context:** The bachelor’s capstone (*Diplomayin (1).docx*) experimentally studied **human telomeric G-quadruplex** stability vs **pH** and **Na⁺ ionic strength** (UV / CD; sequence TelG: d[5′-A(GGGTTA)₃GGG-3′]), in a **Na⁺ concentration range 50–400 mM** and **physiological pH** values. The master’s work aims to **model** comparable conditions **in silico**, **analyze** trajectories, and **compare** trends with the experimental thesis where meaningful.

---

## Part A — Scientific alignment (what can match the bachelor experiment exactly, and what cannot)

| Aspect | Bachelor (experiment) | Master’s (GROMACS, classical FF) | Action |
|--------|----------------------|-----------------------------------|--------|
| **Ionic strength / [Na⁺]** | Controlled buffer salt (50–400 mM range in thesis) | Can mimic by **varying the number of ions / water** in the simulation box (`gmx genion -conc …`) for **approximate** bulk concentration | **Primary grid:** replicate **multiple [salt]** conditions (see Part C). |
| **pH** | True solution pH (protonation equilibria) | **Standard MD does not solve pH.** Protonation of titratable groups is **fixed** in the topology unless **constant-pH MD** or **manually chosen** protonation states per target pH | **Discuss with mentor:** (1) **Simplified protocol:** one representative protonation (physiological) + **vary salt only** (closest to “same experiment” for MD). (2) **Stricter:** add **discrete pH “states”** (e.g. select protonation for acidic pH on specific bases if chemically justified — literature + p*K*ₐ estimates). (3) **Advanced:** separate software / workflow for **constant pH** (not vanilla GROMACS; extra learning curve). |
| **Observables** | *T*ₘ, Δ*H*ᵥₕ from melting (UV), CD signatures | MD gives **structural / energetic time series** (RMSD, *R*g, H-bonds, etc.). **Melting *T*ₘ** needs **enhanced sampling** (REMD, metadynamics) — **long CPU** | **Phase 1:** structural comparison across conditions. **Phase 2 (optional):** REMD + WHAM vs experimental *T*ₘ (thesis-level stretch goal). |
| **Structure** | TelG in solution | Atomistic model from **PDB** (e.g. **143D** basket, Na⁺) or build TelG and equilibrate | Already started with **143D**; optionally **second structure (2MBJ)** for polymorphism (as in internal guidance doc). |

**Takeaway for the mentor:** The student can **fully align the ionic-strength axis** with the bachelor work. The **pH axis** requires an explicit **modeling choice**; the table above should be agreed in advance so the thesis claims stay defensible.

---

## Part B — Software and force field (baseline)

- [ ] **GROMACS** installed and version recorded (reproducibility).
- [ ] **Force field:** plan upgrade from bundled **AMBER99SB-ILDN + AMBER94 DNA** to **parmbsc1** or **OL15** for DNA + matching water (**OPC/OPC3**) per literature for G-quadruplexes (see internal *DNA G-Quadruplex Simulation Guidance*).
- [ ] **Ion parameters:** document which ion model is used (e.g. default Amber ions in `ions.itp` vs Joung–Cheatham if ported).
- [ ] **Sequence / construct:** confirm whether the thesis focuses on **143D topology** only or also **TelG-built** models to match the bachelor sequence literally.

---

## Part C — Experimental grid to mirror (from bachelor + guidance)

**Ionic strength (Na⁺ / buffer salt):** target the same order as the bachelor study, e.g. **50, 100, 200, 400 mM** (exact values to match tables in *Diplomayin* and lab notebooks).

**pH:** **5.5, 6.5, 7.0** (as in the simulation guidance table tied to the experimental thesis) — implement per **Part A** decision (salt-only vs protonation states vs advanced cpH).

**Minimum useful MD matrix (example):**

1. **Salt series at fixed “reference” pH model** (fastest, clearest MD):  
   - Conditions: (50, 100, 200, 400 mM) × 1 protonation setup → **4 long runs** (+ duplicates if time).
2. **pH / protonation series at fixed salt** (if mentor approves simplified chemistry):  
   - e.g. **3** conditions at **150 mM** → **3 runs**.
3. **Full factorial** (4×3 = **12** conditions) only if **runtime and analysis time** are acceptable.

---

## Part D — Reproducible workflow per condition (checklist)

For **each** (pH model, ionic strength) pair:

1. [ ] **Structure:** PDB model (e.g. 143D model 1) or built structure; clean TER/MODEL.
2. [ ] **`pdb2gmx`:** topology + `posre.itp`; note `-ignh` / protonation.
3. [ ] **Box:** `editconf` (distance to box wall ~1.2 nm or as optimized).
4. [ ] **Solvation:** `solvate` (TIP3P/OPC per FF).
5. [ ] **Ions:** `gmx genion` — **neutralize** DNA charge + add **Na⁺/Cl⁻** to target **concentration** (document formula: *n*ᵢₒₙₛ from box volume).
6. [ ] **EM:** steep descent; verify *E*ₚₒₜ converged, *F*ₘₐₓ acceptable.
7. [ ] **NVT:** short (e.g. 50–100 ps), **position restraints** on DNA, V-rescale.
8. [ ] **NPT:** short (e.g. 50–100 ps), Berendsen or C-rescale barostat (equilibration only).
9. [ ] **Production NPT:** unrestrained, **Parrinello–Rahman** (or agreed barostat), **PME**, **constraints** on h-bonds, 2 fs timestep (or 4 fs if validated + constraints).
10. [ ] **Length:** start with **≥50–100 ns** per condition for stable statistics (extend if drift is large); **1 ns** is only a pilot.
11. [ ] **Outputs:** `md.xtc`, `md.edr`, `md.log`, `topol.top`, all `mdp` files saved with **condition label** in folder name.

**Naming example:** `runs/143D_Na050mM_pH7_model/` (adjust for actual convention).

---

## Part E — Analysis and comparison with bachelor results

For **each** trajectory:

- [ ] **Structural stability:** RMSD (DNA heavy atoms), **radius of gyration** *R*g.
- [ ] **Secondary / H-bonding:** `gmx hbond` (intra-DNA); optional **native H-bond** count vs time if defined.
- [ ] **Thermodynamics monitoring:** `gmx energy` — *T*, pressure, density, potential (trends; not absolute experimental Δ*G* without enhanced sampling).
- [ ] **Optional:** radial distribution **g(r)** Na⁺–O6(G); solvent density near quadruplex.

**Comparison to bachelor thesis:**

- [ ] Tabulate **experimental** *T*ₘ vs [Na⁺] at each pH from *Diplomayin*.
- [ ] Tabulate **simulation** observables (mean RMSD, mean *R*g, mean H-bonds, etc.) vs [Na⁺] and vs pH model.
- [ ] **Discussion paragraph:** what **qualitative** agreement is expected (e.g. tighter ion atmosphere at higher [Na⁺] may correlate with **lower** fluctuation / different *R*g trend); avoid over-claiming **numerical** *T*ₘ without REMD.

---

## Part F — Thesis chapter outline (suggested)

1. Introduction (telomeres, G-quadruplex, motivation).  
2. Theory (MD, force fields, limitations: pH, sampling).  
3. Methods (system setup, grid of conditions, simulation protocol).  
4. Results (figures per condition + comparison table vs bachelor experiment).  
5. Discussion (limitations, future REMD / MM-PBSA / CD modeling).  
6. Conclusions.

---

## Part G — Deliverables for the committee

- [ ] Written thesis (HY / EN abstract as required by faculty).
- [ ] **Supplementary:** all `mdp`, `topol`, representative `gro`, and analysis scripts / notebook (`analytics/`).
- [ ] **Figure set:** RMSD, *R*g, H-bonds, example structures (VMD/PyMOL).

---

## Part H — Milestones and mentor sign-off

| Milestone | Deliverable | Mentor sign-off |
|-----------|-------------|-----------------|
| M1 | pH modeling decision (Part A) + final condition grid (Part C) | ☐ |
| M2 | First **full-length** run at **one** reference condition + analysis notebook | ☐ |
| M3 | **Salt sweep** completed (or justified subset) | ☐ |
| M4 | **Comparison table** vs bachelor experimental trends + draft Discussion | ☐ |
| M5 | Thesis draft + figures | ☐ |

---

*Document version: 2026-04-09 — for discussion between student and supervisor.*
