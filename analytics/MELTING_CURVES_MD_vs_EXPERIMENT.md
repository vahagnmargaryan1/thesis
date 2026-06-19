# Melting curves: bachelor experiment vs molecular dynamics

## What *Diplomayin (1).docx* measures

The bachelor work uses **UV absorption** (and CD) while **scanning temperature**. As the G-quadruplex **unfolds**, the UV signal near **~260 nm** changes (hyperchromicity for duplex-like denaturation; G-quadruplex has characteristic behavior including changes near **~295 nm** in CD). The **melting temperature** *T*ₘ is extracted from the **inflection** of absorbance vs *T* (or from the derivative), often assuming a **two-state** model to obtain **Van’t Hoff** enthalpy Δ*H*ᵥₕ.

So the experimental “melting curve” is **signal(*T*)** at **thermodynamic equilibrium** (slow heating relative to kinetics, or quasi-equilibrium).

---

## What the current MD trajectories give you

All **12 production runs** here are **constant temperature** (**300 K**) **NPT** simulations of **1 ns** each. They answer: *“How does this model behave **at 300 K** under this salt/pH folder label?”*

They do **not** automatically produce a curve **absorbance vs *T*** or **fraction folded vs *T***, because:

1. **Temperature is fixed** — there is no sweep of *T* in a single run.
2. **Time scale** — **unfolding** at 300 K is typically **much slower** than 1 ns; trajectories usually stay in the **folded basin** (or drift slowly), so you rarely see a full **folded → unfolded** transition in one short unbiased run.
3. **UV absorbance** is not a native GROMACS output — it would require **electronic structure** or empirical models linked to structure.

Therefore you **cannot** reconstruct the **same** experimental melting curve **from these files alone**.

---

## How to approach melting-like behavior *in silico* (thesis-level options)

| Approach | Idea | Typical GROMACS workflow | Difficulty |
|----------|------|---------------------------|------------|
| **Replica Exchange MD (REMD)** | Many replicas at different *T*; exchanges sample **folded** and **unfolded** basins | Multiple `.tpr` at temperatures spanning *T*ₘ; `mdrun -multidir`; **WHAM** or similar on an **order parameter** (native H-bonds, RMSD to native) | High CPU |
| **Temperature replica series** | Separate MD at each *T* (no exchange) | Run matrix of *T* values; compute **fraction folded** from a structural criterion; plot vs *T* | Medium CPU |
| **Steered / biased MD** | Pull apart or bias collective variable | Metadynamics, umbrella sampling along **end-to-end distance** or **number of native contacts** | Medium–high |
| **Implicit “melting” proxy** | Heat the system (**annealing**) and watch RMSD/H-bonds | `annealing` in `.mdp` — **not** rigorous equilibrium melting; easy to misinterpret | Low; weak for quantitative *T*ₘ |

To **compare** with the bachelor **Δ*H*ᵥₕ** and *T*ₘ trends, the usual path is **REMD + WHAM** (or well-tempered metadynamics) with a clear **reaction coordinate**, then extract **population vs *T***. That is a **separate project** from the 300 K production batch already completed.

---

## Practical recommendation for your thesis text

- **Use the current runs** for **structural stability** vs **[NaCl]** (RMSD, *R*g, H-bonds) at **300 K** — aligned with `results/summary_all_runs.csv`.
- **Cite the bachelor melting curves** as **experimental** reference.
- **State explicitly** that **atomistic melting temperatures** were **not** computed in this stage, and list **REMD** (or chosen method) as **future work** if you extend the project.

If you install a **constant-pH** or **enhanced-sampling** stack later, add a new subsection “Methods” rather than over-interpreting the present 300 K trajectories as melting data.
