# Pathway 2 — Constant pH MD (`phbuilder` + GROMACS cpH fork)

The handbook **recommends** this route when **dynamic protonation** is required.

## Requirements (not bundled with Homebrew GROMACS)

- A **GROMACS build with constant-pH MD** (project-specific fork / patch level your group uses).
- **`phbuilder`** installed and on `PATH`.

## Handbook commands (reference only)

```text
phbuilder gentopol -f input.pdb -ph [TARGET_PH]
phbuilder neutralize    # buffer particles — see upstream docs for flags
phbuilder genparams     # writes lambda / cpH .mdp files
```

## What to put here when available

- `gentopol` outputs: `topol.top`, coordinate files.
- `phbuilder`-generated `mdp/` for cpH / λ-dynamics.
- A `build_cph_matrix.sh` mirroring the **same pH × salt grid** as Pathway 1 for side-by-side comparison.

**This folder is intentionally empty** until those tools are installed on your machine or cluster.
