# pH labels vs fixed protonation (Pathway 1)

The handbook requires a **separate topology for each target pH** when using standard MD (PROPKA / PDB2PQR → assigned states → `gmx pdb2gmx`).

**What this automation does today**

- Folder names **`pH_5_5`**, **`pH_6_5`**, **`pH_7_0`** encode the **experimental grid** (aligned with your bachelor thesis and the simulation guidance).
- **The same** `143D` input and **the same** `pdb2gmx` (AMBER99SB-ILDN / TIP3P) run is repeated for each pH folder so the **directory matrix** exists and **salt branching** is isolated per the handbook.

**Before defending “pH-dependent” results**

1. Run **PROPKA / PDB2PQR** (or literature p*K*ₐ) for **titratable sites** relevant to your DNA construct.
2. Rebuild `topol.top` per pH with the correct **protonation / deprotonation** (histidine variants apply to proteins; DNA may need specific base protonation at low pH—discuss with your supervisor).
3. Re-run **`build_matrix.sh`** from the corrected starting **structure/topology**, or replace contents of each `matrix/pH_* /_solvated_common` after expert review.

This keeps automation **honest**: labels are **placeholders** until chemistry is updated.
