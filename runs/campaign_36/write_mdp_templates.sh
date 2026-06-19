#!/usr/bin/env bash
# Sourced by build_matrix_36.sh — writes temperature-specific mdp files into $1 (mdp directory)
# Usage: write_mdp_set <target_dir> <T_K>
set -euo pipefail

write_mdp_set() {
  local MDP_DIR="$1"
  local T="$2"
  mkdir -p "${MDP_DIR}"

  cat > "${MDP_DIR}/ions.mdp" << 'IONS'
; For grompp before genion
integrator  = md
dt          = 0.002
nsteps      = 1
nstlist     = 10
cutoff-scheme = Verlet
coulombtype = PME
rcoulomb    = 1.2
rvdw        = 1.2
pbc         = xyz
IONS

  cat > "${MDP_DIR}/em.mdp" << 'EM'
; Energy minimization
integrator  = steep
emtol       = 1000.0
emstep      = 0.01
nsteps      = 50000
nstlist     = 10
cutoff-scheme = Verlet
coulombtype = PME
rcoulomb    = 1.2
rvdw        = 1.2
pbc         = xyz
EM

  cat > "${MDP_DIR}/nvt.mdp" << NVT
; NVT equilibration — position restraints; T = ${T} K
define                  = -DPOSRES
integrator              = md
dt                      = 0.002
nsteps                  = 25000
nstxout-compressed      = 5000
nstenergy               = 500
nstlog                  = 500
continuation            = no
constraint_algorithm    = lincs
constraints             = h-bonds
lincs_iter              = 1
lincs_order             = 4
cutoff-scheme           = Verlet
nstlist                 = 10
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
DispCorr                = EnerPres
tcoupl                  = V-rescale
tc-grps                 = System
tau_t                   = 0.1
ref_t                   = ${T}
pcoupl                  = no
pbc                     = xyz
gen_vel                 = yes
gen_temp                = ${T}
gen_seed                = -1
NVT

  cat > "${MDP_DIR}/npt_eq.mdp" << NPT
; NPT equilibration — Berendsen; T = ${T} K
define                  = -DPOSRES
integrator              = md
dt                      = 0.002
nsteps                  = 25000
nstxout-compressed      = 5000
nstenergy               = 500
nstlog                  = 500
continuation            = yes
constraint_algorithm    = lincs
constraints             = h-bonds
lincs_iter              = 1
lincs_order             = 4
cutoff-scheme           = Verlet
nstlist                 = 10
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
DispCorr                = EnerPres
tcoupl                  = V-rescale
tc-grps                 = System
tau_t                   = 0.1
ref_t                   = ${T}
pcoupl                  = Berendsen
pcoupltype              = isotropic
tau_p                   = 2.0
ref_p                   = 1.01325
compressibility         = 4.5e-5
refcoord_scaling        = com
pbc                     = xyz
gen_vel                 = no
NPT

  cat > "${MDP_DIR}/md_prod.mdp" << MDP
; Production NPT — T = ${T} K ; 500000 steps = 1 ns at dt=0.002
integrator              = md
dt                      = 0.002
nsteps                  = 500000
nstxout-compressed      = 5000
nstenergy               = 5000
nstlog                  = 5000
continuation            = yes
constraint_algorithm    = lincs
constraints             = h-bonds
lincs_iter              = 1
lincs_order             = 4
cutoff-scheme           = Verlet
nstlist                 = 10
coulombtype             = PME
rcoulomb                = 1.2
rvdw                    = 1.2
DispCorr                = EnerPres
tcoupl                  = V-rescale
tc-grps                 = System
tau_t                   = 1.0
ref_t                   = ${T}
pcoupl                  = Parrinello-Rahman
pcoupltype              = isotropic
tau_p                   = 5.0
ref_p                   = 1.01325
compressibility         = 4.5e-5
pbc                     = xyz
gen_vel                 = no
MDP
}
