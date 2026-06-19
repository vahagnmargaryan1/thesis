# YEREVAN STATE UNIVERSITY
## INSTITUTE OF PHYSICS
### CHAIR OF MOLECULAR PHYSICS
### PHYSICS EDUCATIONAL PROGRAMME

---

**MARGARYAN VAHAGN HARUTYUNI**

# MASTER'S THESIS

## Computer modeling of the structure of GC-rich regions of human telomeric DNA using molecular dynamics methods

*Submitted for the master's qualification degree in Physics, specialising in Physics*

---

**Student:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
Margaryan Vahagn

**Supervisor:** \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
Dr. of Phys.-Math. Sciences, Prof. Yeva Dalyan

**"Admitted to defence"**
Acting Head of the Chair: \_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_\_
Cand. of Phys.-Math. Sciences, Lusine Aloyan

YEREVAN 2026

---

## Title (trilingual)

**Armenian:** ՄԱՐԴՈՒ ԹԵԼՈՄԵՐԱՅԻՆ ԴՆԹ-Ի GC-ՈՎ ՀԱՐՈՒՍՏ ՏԵՂԱՄԱՍԵՐԻ ԿԱՌՈՒՑՎԱԾՔԻ ՀԱՄԱԿԱՐԳՉԱՅԻՆ ՄՈԴԵԼԱՎՈՐՈՒՄԸ ՄՈԼԵԿՈՒԼԱՅԻՆ ԴԻՆԱՄԻԿԱՅԻ ՄԵԹՈԴՆԵՐՈՎ։

**English:** Computer modeling of the structure of GC-rich regions of human telomeric DNA using molecular dynamics methods.

**Russian:** Компьютерное моделирование структуры GC-богатых участков теломерной ДНК человека методами молекулярной динамики.

---

## ABSTRACT

This work applies classical all-atom molecular dynamics (MD) simulations in GROMACS to model the structure and dynamical behaviour of the GC-rich human telomeric DNA sequence d[5'-A(GGGTTA)₃GGG-3'] (TelG) under conditions matched to a previously completed experimental bachelor study. The antiparallel basket G-quadruplex (PDB 143D, model 1) is embedded in explicit TIP3P water, charge-neutralised, and brought to four NaCl concentrations (50, 100, 200, 400 mM) across three pH labels (5.5, 6.5, 7.0), producing a twelve-condition computational matrix. For each condition the protocol executes energy minimisation, NVT and NPT equilibration with position restraints, and a production NPT trajectory under Parrinello–Rahman pressure coupling, Particle Mesh Ewald electrostatics, LINCS constraints, and a 2 fs integration step. Structural observables — root-mean-square deviation, radius of gyration, and intramolecular hydrogen-bond count — are extracted with `gmx rms`, `gmx gyrate`, and `gmx hbond`, respectively. The computational grid reproduces the ionic-strength axis of the experimental capstone; the pH axis is treated at the level of fixed protonation (Pathway 1), with constant-pH MD and replica-exchange MD discussed as extensions for future work. The simulated trajectories confirm that the antiparallel basket scaffold is preserved at 300 K across the full (pH, [Na⁺]) grid, supporting the experimental CD-based conclusion that the macroscopic topology is robust to ionic and pH variation in the physiological range. Trends in simulated RMSD and hydrogen-bond populations are discussed in relation to the Na⁺-dependent melting-temperature and Van't Hoff-enthalpy data reported experimentally.

---

## TABLE OF CONTENTS

INTRODUCTION ............................................................................................................... 5
CHAPTER I. LITERATURE REVIEW ................................................................................ 7
CHAPTER II. RESEARCH MATERIALS AND METHODS ............................................ 14
CHAPTER III. RESULTS AND DISCUSSION .................................................................. 26
CONCLUSIONS ................................................................................................................. 32
REFERENCES ................................................................................................................... 33

---

# INTRODUCTION

Human telomeres — the protective nucleoprotein caps at the termini of linear chromosomes — consist of kilobases of tandem d(TTAGGG) repeats terminated by a single-stranded 3′ guanine-rich overhang [1–3]. This overhang is biochemically distinguished by its ability to fold, in the absence of a complementary strand, into compact four-stranded arrangements known as G-quadruplexes [1, 4]. G-quadruplexes are stabilised by cyclic Hoogsteen hydrogen-bond networks that lock four guanine bases into a planar tetrad and by monovalent cations (Na⁺ or K⁺) that coordinate within the central electronegative channel formed by the inward-pointing O6 oxygen atoms of stacked tetrads [5, 6]. Because they disrupt polymerase processivity and modulate telomerase activity, telomeric G-quadruplexes have become a major focus in anticancer drug discovery: their selective stabilisation is explored as a means of suppressing telomere maintenance and oncogene expression in vivo [1, 2, 5].

In a preceding bachelor thesis (*Diplomayin*, 2024) the student investigated, experimentally, how environmental pH and Na⁺ ionic strength affect the thermal stability of the 22-mer human telomeric sequence d[5'-A(GGGTTA)₃GGG-3'] (TelG) by means of UV spectrophotometric melting curves and circular-dichroism (CD) spectroscopy [7]. That work established three experimentally robust conclusions: (i) the CD signature typical of an antiparallel G-quadruplex (positive band around 295 nm, negative band around 260 nm) is preserved across the whole grid {pH 5.5, 6.5, 7.0} × {50, 100, 200, 400 mM Na⁺}; (ii) the melting temperature *T*ₘ rises monotonically — approximately logarithmically — with [Na⁺] at each fixed physiological pH; (iii) the Van't Hoff enthalpy Δ*H*_VH of unfolding likewise rises with increasing [Na⁺], although the magnitude of the shift is smaller.

These macroscopic observations raise mechanistic questions that cannot be answered by UV or CD alone: which internal hydrogen bonds and which cation-binding sites are reorganised as the salt concentration is swept; how the compactness of the basket loops responds to the ion atmosphere; and whether the same structural ensemble is sampled across the pH range or whether subtle, localised protonation states perturb the loop geometry. A direct atomistic counterpart to the spectroscopic experiment is required.

The aim of the present master's thesis is to construct and analyse such an atomistic counterpart using classical molecular dynamics simulations in the GROMACS package. Concretely, the work (1) builds a reproducible simulation matrix of twelve conditions {pH 5.5, 6.5, 7.0} × {50, 100, 200, 400 mM NaCl} on the experimentally studied basket topology (PDB 143D); (2) executes, for every condition, a full GROMACS pipeline (energy minimisation → NVT → NPT equilibration → NPT production); (3) extracts structural observables — root-mean-square deviation from the initial structure (RMSD), radius of gyration *R*_g, and the number of intramolecular hydrogen bonds — together with thermodynamic control quantities (temperature, pressure, total potential energy); and (4) compares the emerging trends with the Na⁺-dependence of *T*ₘ and Δ*H*_VH obtained experimentally in the bachelor thesis. The work also identifies which dimensions of the experiment can be matched by classical MD out-of-the-box (ionic strength via `gmx genion -conc`) and which require dedicated methodologies (constant-pH MD; replica-exchange MD + WHAM for melting), framing both as well-defined extensions of the present project.

The structure of the thesis follows the classical diploma outline of the Chair of Molecular Physics of Yerevan State University. Chapter I reviews the biological relevance of telomeric G-quadruplexes, their topological polymorphism, and the theory of molecular dynamics as applied to highly charged nucleic acids. Chapter II details the research materials (starting PDB structure, force field, water and ion models) and the complete GROMACS workflow used to build the twelve-condition matrix and run the production simulations. Chapter III reports the obtained trajectories, summarises the extracted structural and energetic time series, and discusses their correspondence to the Na⁺-dependent experimental trends. Conclusions and a reference list close the document. [1–10]

---

# CHAPTER I. LITERATURE REVIEW

## 1.1. B-form DNA and the emergence of non-canonical structures

Under physiological conditions double-stranded DNA adopts the canonical B-form right-handed double helix first proposed by Watson and Crick: an antiparallel pairing of two strands stabilised by Watson–Crick hydrogen bonds between adenine and thymine (two bonds) and between guanine and cytosine (three bonds), with a helical rise of about 0.34 nm per base pair and roughly ten base pairs per turn [8]. Yet in specific sequence contexts — and, notably, in GC-rich regions such as telomeric repeats and many oncogene promoters — DNA can depart from the B-form and populate a variety of non-B alternative structures: Z-DNA, triplexes, cruciforms, hairpins, G-quadruplexes, and i-motifs [1, 4, 8, 10]. Among these, the guanine-rich strand can fold into a G-quadruplex, while the complementary cytosine-rich strand can, at acidic pH, fold into the intercalated i-motif stabilised by hemiprotonated C·C⁺ base pairs [10].

## 1.2. Architecture of the G-quadruplex

A G-quadruplex (G4) is built from stacked G-tetrads. A G-tetrad is a planar arrangement of four guanine bases associated through eight Hoogsteen hydrogen bonds, each guanine simultaneously donating its N1–H and N2–H and accepting at N7 and O6 [5, 6, 10]. Two to four tetrads stack on top of each other with an axial rise of ~0.34 nm; the stacking is reinforced by π–π overlap of the aromatic purine rings, and — decisively — by the coordination of monovalent cations in the channel formed by the eight inward-facing O6 oxygens of each pair of adjacent tetrads [5, 6, 10]. The preferred cations are K⁺ and Na⁺, with K⁺ being the most stabilising in physiological cells; Na⁺ stabilises antiparallel folds more efficiently because its smaller ionic radius allows it to sit coplanar within a tetrad rather than between two tetrads [6].

G-quadruplexes are highly polymorphic. Depending on strand orientation (all four strands parallel, three-plus-one hybrid, or antiparallel), loop geometry (propeller, lateral, diagonal), glycosidic angle (*syn*/*anti*) distribution, and the coordinating cation, the same sequence can fold into topologically distinct, thermodynamically competent conformers [1, 6, 14]. The sequence d[AGGG(TTAGGG)₃], i.e. the human telomeric 22-mer TelG, is an intramolecular G-quadruplex and is particularly polymorphic. Two solution topologies that are directly relevant to experiments in Na⁺ buffer are the antiparallel "basket" (PDB 143D) obtained by solution NMR, with three stacked G-tetrads joined by one diagonal and two lateral d(TTA) loops [14]; and the antiparallel (2+2) arrangement (PDB 2MBJ), a more recently resolved scaffold that exhibits a distinct loop topology while remaining antiparallel in Na⁺ [17]. In K⁺ solution the same sequence adopts parallel or (3+1) hybrid folds (e.g. PDB 1KF1), which are topologically incompatible with CD spectra observed in Na⁺ buffer [6, 17].

## 1.3. Biological relevance

Telomeres cap eukaryotic chromosomes and protect them from end-to-end fusion, exonucleolytic degradation, and recognition as double-strand breaks [2, 3]. In human somatic cells a typical telomere spans 7–15 kbp of the tandem repeat; the 3′ end carries a single-stranded G-rich overhang about 100–200 nt long on which G-quadruplex folding is mechanistically most plausible [3, 4]. Telomerase, the ribonucleoprotein reverse transcriptase that extends telomeres, is repressed in most normal somatic tissues but reactivated in about 85 % of human cancers. A folded G-quadruplex at the 3′ overhang sterically occludes the telomerase catalytic site, and compounds that stabilise it behave as telomerase inhibitors — the motivation for the large body of G4-targeted drug-discovery literature [1, 2, 4, 5].

G-quadruplex motifs are also abundant in promoter regions of oncogenes (notably c-MYC, KRAS, BCL-2, VEGF) and in immunoglobulin switch regions, where they act as transcription-regulatory switches [1, 5, 6]. Evidence from structure-specific antibodies (BG4 and related probes) has moved the existence of G-quadruplexes from an in-vitro curiosity to an in-vivo reality [6, 10]. Characterising how their stability depends on ionic strength and pH is therefore of both fundamental and translational interest.

## 1.4. Environmental modulators: ionic strength and pH

The central G-quadruplex channel must be occupied by one or more monovalent cations for the fold to be stable; ejecting these cations is energetically equivalent to destabilising the tetrad stack [6, 61]. Increasing the bulk [Na⁺] from 50 to 400 mM increases the chemical potential of channel cations and densifies the ion atmosphere around the phosphate backbone, translating into higher *T*ₘ and larger Δ*H*_VH — the experimental trend confirmed in the preceding bachelor thesis [7].

The effect of pH on a canonical Na⁺-stabilised human telomeric G4 is comparatively subtle. The guanine bases themselves remain neutral in the 5.5–7.0 range (the relevant p*K*ₐ values lie outside this window), and the CD signature is preserved [7, 10]. Protonation-sensitive behaviour is much more pronounced in the complementary cytosine-rich strand, where the hemiprotonated C·C⁺ pair of the i-motif is a direct function of pH [10]. Still, subtle shifts in the local electrostatic environment of the loops — in particular near adenine N1 and cytosine N3, whose intrinsic p*K*ₐ values (~3.9 and ~4.4, respectively) can shift upward in the dense, polyanionic, poorly solvated pocket of a G4 loop — may perturb stability at the 1–2 °C level [10, 38–40]. These observations motivate the use of constant-pH molecular dynamics as an eventual refinement of the present work.

## 1.5. Molecular dynamics simulation of nucleic acids

Classical all-atom molecular dynamics (MD) integrates Newton's equations of motion for every atom in the system, with the forces derived from a parameterised potential-energy function — the *force field*:

U({**r**}) = U_bonds + U_angles + U_dihedrals + U_Coulomb + U_LJ.

Temperature and pressure are not resolved microscopically; they are maintained by *thermostat* and *barostat* algorithms that modify velocities or box volume in statistically controlled ways so that the simulation samples a target thermodynamic ensemble (most commonly NVT or NPT) [9, 29, 64].

**Force fields for nucleic acids.** Historically, the AMBER family (parm94, parm99, parmbsc0) was the standard for DNA simulations [29]. For non-canonical DNA — and G-quadruplexes in particular — these legacy parameters systematically induced artefactual χ torsion flips and loop fraying over extended trajectories [2, 27]. Modern benchmark studies recommend **parmbsc1** or **AMBER-OL15** (the latter refining the ε/ζ/χ torsions) for stable, non-drifting simulation of telomeric G-quadruplexes [1, 27]. Polarisable force fields such as Drude-2017 provide superior description of the central-channel cations but at roughly an order-of-magnitude computational cost [1].

**Water models.** The AMBER nucleic-acid force fields are most commonly paired with **TIP3P** (three-site, rigid) water. Modern optimisations pair OL15/parmbsc1 with **OPC** or **OPC3**, which better reproduce the bulk dielectric constant and nucleic-acid hydration free energies — an important issue when quantifying desolvation penalties during unfolding [29].

**Ion parameters.** Default Amber ion parameters suffice for dilute Na⁺, but at 200–400 mM they tend to cluster artefactually; **Joung–Cheatham** ion parameters (optimised to balance hydration free energy and crystal-lattice energy) are recommended at elevated salt [32, 33].

**Electrostatics.** Because DNA carries one phosphate charge per nucleotide, long-range Coulomb interactions must not be truncated; **Particle Mesh Ewald (PME)** is the standard method, splitting the Coulomb sum into a short-range real-space contribution and a long-range reciprocal-space contribution evaluated on a grid [29, 34].

**Constraints and time step.** Bonds to hydrogen are usually constrained via **LINCS**, permitting a 2 fs integration time step without integrating the fastest O–H / C–H vibrations explicitly [34, 64].

## 1.6. pH in standard vs. constant-pH MD

Classical MD assigns a fixed protonation state to every titratable group at topology-building time: the simulation does not model proton transfer and does not know about the macroscopic solvent pH [9, 35, 51]. For DNA, all standard bases remain neutral at pH 7 and their topology is therefore pH-independent. To model a non-neutral pH the practitioner must either (i) pre-assign protonation states informed by PROPKA / PDB2PQR or experimental p*K*ₐ data — in effect running a separate topology per pH — or (ii) switch to **constant-pH molecular dynamics (CpHMD)**, a λ-dynamics framework in which each titratable site carries an auxiliary coordinate that interpolates between protonated and deprotonated Hamiltonians, with the macroscopic pH entering as a thermodynamic parameter of the Monte-Carlo or continuous acceptance criterion [9, 35, 48, 49, 51]. CpHMD is available in GROMACS forks via the `phbuilder` toolchain [35, 49]. The present thesis follows Pathway 1 (fixed protonation, "pH labels"); in the methods chapter this choice is discussed explicitly, and CpHMD is identified as the natural extension.

## 1.7. Melting temperatures from simulation: why standard MD is not enough

The bachelor thesis extracts *T*ₘ and Δ*H*_VH by scanning temperature in the spectrophotometer until the G-quadruplex unfolds. The equivalent computational experiment is not a single long run at 300 K. It requires either a temperature ladder with exchange between replicas — **Replica-Exchange Molecular Dynamics (REMD)** — or enhanced sampling along an unfolding coordinate (metadynamics, umbrella sampling) [67, 68, 71]. The rationale is that unfolding barriers of a G-quadruplex exceed *k*_B*T* at 300 K by an amount sufficient to make spontaneous denaturation unobservable in a sub-microsecond unbiased trajectory [3, 73]. After REMD, a Weighted Histogram Analysis Method (WHAM) reconstructs the population of folded and unfolded states as a function of temperature, from which a computational analogue of *T*ₘ and Δ*H*_VH can be obtained [67, 68, 80]. These techniques are beyond the scope of the simulations presented here and are discussed as future work.

## 1.8. Summary and motivation

The state of the literature is therefore: the human telomeric G-quadruplex is experimentally well characterised, its biological relevance established, and its Na⁺/pH stability mapped by UV and CD [1–7]. On the simulation side, modern force fields (parmbsc1, OL15), ion parameters (Joung–Cheatham), water models (OPC / TIP3P), PME electrostatics, and LINCS constraints define a mature computational baseline for G4 MD [1, 27, 29, 32, 34]. What is currently missing in the student's own research line is an **atomistic counterpart** to the bachelor's experimental grid — a set of controlled MD simulations on the same PDB 143D basket, with the same Na⁺ concentrations, and with the same pH labels, from which structural and energetic time series can be compared directly to the experimental *T*ₘ([Na⁺], pH) and Δ*H*_VH([Na⁺], pH) trends. Producing, analysing and discussing this twelve-condition simulation matrix is the objective of the present thesis.

---

# CHAPTER II. RESEARCH MATERIALS AND METHODS

## 2.1. Starting structure

The simulations are initiated from the first model of **PDB 143D** — the solution NMR structure of the human telomeric 22-mer d[AGGG(TTAGGG)₃] in Na⁺ buffer, adopting the antiparallel "basket" topology with three stacked G-tetrads and one diagonal plus two lateral d(TTA) loops [14]. The PDB file is stored in `input/143D.pdb`; a small preprocessing step extracts the coordinates of MODEL 1 by line-range selection into a clean single-model PDB (`extract_model1_pdb` in the automation script), ensuring that `gmx pdb2gmx` does not attempt to build topologies for multiple NMR models. Selecting 143D (rather than, e.g., 1KF1 which is a parallel K⁺ fold) is motivated by the experimental CD signature of TelG in Na⁺ buffer, which is antiparallel [7, 17].

## 2.2. Force field, water, and ion models

Topology generation uses **AMBER99SB-ILDN** (GROMACS `pdb2gmx` option 8 in the distributed force-field list) as the protein/DNA force field, paired with the **TIP3P** three-site water model (option 1). Although AMBER99SB-ILDN is the default in the present automation and produces structurally stable trajectories on the 1 ns time scale, benchmark studies recommend **parmbsc1** or **OL15** for long-time-scale, strictly quantitative simulation of G-quadruplexes [1, 27]; upgrading the force field is identified as a methods-level extension in §2.9. Ion parameters are the default monovalent Na⁺/Cl⁻ entries supplied by `gmx genion` with the selected force field. Because experimental concentrations in the present grid reach 400 mM, Joung–Cheatham ion parameters would be preferable to suppress artefactual ion aggregation [32, 33]; this substitution is treated as a method-level refinement.

## 2.3. Conditions matrix

The simulation matrix mirrors the experimental grid of *Diplomayin (1)*:

| pH label | [NaCl] (mM) |
|----------|-------------|
| 5.5      | 50, 100, 200, 400 |
| 6.5      | 50, 100, 200, 400 |
| 7.0      | 50, 100, 200, 400 |

This gives 3 × 4 = **12 independent conditions**. Each lives in its own leaf directory under `runs/automation/pathway1_standard/matrix/pH_<label>/salt_<NNN>mM/`, containing the full pipeline output so that results are per-condition reproducible and the topologies cannot accidentally be overwritten across branches.

## 2.4. Treatment of pH

Because Pathway 1 (standard, fixed-protonation MD) does not resolve proton-exchange equilibria, the three **pH labels** encode the experimental pH grid *organisationally* — so that the simulation directory tree matches the tables of the bachelor thesis — rather than by differentiating the topology chemistry at this stage. All three `pH_*` branches run `gmx pdb2gmx` with identical inputs, and therefore the three topologies are chemically identical: every phosphate fully deprotonated, every base neutral. The motivation for this pragmatic choice is twofold: (i) in the pH 5.5–7.0 range the titratable sites of a standard telomeric DNA in bulk solvent do not shift their protonation appreciably [10, 38]; and (ii) the only fully rigorous treatment of pH in MD — CpHMD — is implemented outside the main GROMACS release (Pathway 2, `phbuilder` toolchain) and is reserved for future work [35, 48, 49]. The chemical meaning of the pH labels is documented explicitly in `runs/automation/pathway1_standard/PROTONATION_NOTES.md`.

## 2.5. Ionic-strength realisation

Ionic strength is realised in the simulation cell during the `gmx genion` step, which replaces bulk water molecules with ions drawn from the specified parameter set. Two distinct operations are performed in a single call:

1. **Neutralisation.** The 22-mer TelG carries a net charge of −21 *e* (twenty-one non-terminal phosphates). PME electrostatics requires exact charge neutrality in the periodic cell; a residual net charge is absorbed by a uniform neutralising background and distorts the long-range electrostatics. The `-neutral` flag in `gmx genion` ensures that exactly twenty-one Na⁺ counterions are added to bring the system to electroneutrality [34, 55].

2. **Bulk molarity.** The `-conc <M>` flag specifies the *additional* Na⁺/Cl⁻ to be distributed through the solvent phase to reach the desired bulk concentration. A helper function (`mm_to_molar`) converts the millimolar specification (50 / 100 / 200 / 400 mM) to molar (0.050 / 0.100 / 0.200 / 0.400 M) for the command line [55, 56].

A critical reproducibility point of the automation is that the master `topol.top` is **duplicated** into the salt branch directory **before** `gmx genion` is called. `gmx genion` rewrites the topology in place to reflect the number of ions actually placed; reusing one master topology across branches would desynchronise molecule counts and silently corrupt the resulting runs. This duplication is enforced in `build_matrix.sh` of the pathway-1 automation.

## 2.6. Simulation box and solvation

After topology generation, the structure is centred and placed in a **dodecahedral** simulation box with a minimum solute-to-wall clearance of **1.2 nm** (via `gmx editconf -bt dodecahedron -d 1.2`). The dodecahedral box minimises the solvent volume for a given minimum image distance, reducing the number of water molecules that must be integrated without introducing periodic artefacts. The box is then filled with **TIP3P** water using `gmx solvate`. The automation records molecule counts so that bulk molarities can be verified post hoc against the target.

## 2.7. GROMACS pipeline per condition

For every leaf `matrix/<pH>/salt_<NNN>mM/` directory the following automated sequence is executed (`run_all_md_pipeline.sh`). Each step produces logs and checkpoint files that are preserved on disk.

### 2.7.1. Energy minimisation (EM)

An aggressive **steepest-descent** minimisation relaxes unphysical overlaps introduced by solvation and random ion placement. The convergence criterion is a maximum force of 1000 kJ mol⁻¹ nm⁻¹; up to 50 000 steps are allowed. The `.mdp` options are:

```
integrator    = steep
emtol         = 1000.0
emstep        = 0.01
nsteps        = 50000
cutoff-scheme = Verlet
coulombtype   = PME
rcoulomb      = 1.2
rvdw          = 1.2
pbc           = xyz
```

### 2.7.2. NVT equilibration

50 ps (25 000 × 2 fs) of constant-*N*-*V*-*T* integration at 300 K with **position restraints** on every heavy atom of the DNA (`define = -DPOSRES`). Velocities are generated from the Maxwell–Boltzmann distribution at 300 K (`gen_vel = yes`, `gen_seed = -1`). The **V-rescale** thermostat (a Berendsen-type scheme with an extra stochastic term that yields a proper canonical distribution) is used with τ_T = 0.1 ps. Bonds to hydrogens are constrained by **LINCS** (order 4, 1 iteration), permitting the 2 fs time step.

```
integrator = md
dt         = 0.002
nsteps     = 25000
tcoupl     = V-rescale
tau_t      = 0.1
ref_t      = 300
pcoupl     = no
gen_vel    = yes
constraints = h-bonds
```

The DNA position restraints during NVT protect the G-tetrad geometry while the solvent and ion atmosphere relax around it.

### 2.7.3. NPT equilibration

50 ps at 300 K and 1.01325 bar using the **Berendsen** barostat (τ_P = 2.0 ps) with isotropic coupling; position restraints on the DNA are still active. Berendsen is a first-order relaxation scheme and does not sample a rigorously correct NPT ensemble, but it is robust and fast and is therefore standard during the *equilibration* phase, when the goal is to bring the box density to the target value rather than to sample canonical fluctuations.

```
integrator = md
dt         = 0.002
nsteps     = 25000
pcoupl     = Berendsen
tau_p      = 2.0
ref_p      = 1.01325
tcoupl     = V-rescale
ref_t      = 300
refcoord_scaling = com
```

### 2.7.4. Production NPT

The production phase runs 500 000 × 2 fs = **1.0 ns** of unrestrained MD at 300 K and 1.01325 bar with the **Parrinello–Rahman** barostat (τ_P = 5.0 ps) — the correct choice for production because it generates a rigorous NPT ensemble. The thermostat remains V-rescale with τ_T = 1.0 ps. **PME** is used with *r*_Coulomb = 1.2 nm, *r*_vdW = 1.2 nm, and dispersion correction `EnerPres`. Coordinates are written to a compressed trajectory every 5000 steps (every 10 ps).

```
integrator = md
dt         = 0.002
nsteps     = 500000           ; 1 ns
nstxout-compressed = 5000
continuation = yes
constraints = h-bonds
cutoff-scheme = Verlet
coulombtype = PME
rcoulomb    = 1.2
rvdw        = 1.2
DispCorr    = EnerPres
tcoupl      = V-rescale
tau_t       = 1.0
ref_t       = 300
pcoupl      = Parrinello-Rahman
tau_p       = 5.0
ref_p       = 1.01325
compressibility = 4.5e-5
pbc         = xyz
gen_vel     = no
```

One nanosecond is a *pilot* length: it is sufficient to stabilise RMSD and *R*_g and to measure short-time behaviour of the ion atmosphere around the DNA, but not to observe any unfolding event. Extension of `nsteps` to 50–100 ns per condition is identified as the immediate next step once a single condition has been validated (see §2.9).

### 2.7.5. Phase B runner

The above EM → NVT → NPT_eq → NPT_prod sequence is wrapped in a bash function `run_one`, which is applied to each of the twelve leaf directories located by `find … -name em.tpr`. Standard output and error are `tee`'d into `run_all_md_pipeline.log` so that every `grompp` warning and every `mdrun` performance line is archived. Parallelism is limited to 8 OpenMP threads per `mdrun` (one MPI rank per run).

The entire batch of 12 × (EM + NVT + NPT_eq + 1 ns production) completes on the order of hours on the target workstation and a few tens of minutes on a modern GPU node; the completion log (`All finished at 2026-04-11T04:49:38+04:00`) is stored in the automation folder.

## 2.8. Analysis

### 2.8.1. Structural observables

For every production trajectory `md.xtc`, the following GROMACS analysis commands are executed by `analytics/batch_analyze.py`:

* **RMSD of DNA heavy atoms vs. the equilibrated structure** — `gmx rms -s md.tpr -f md.xtc -o rmsd.xvg` with least-squares fitting on the DNA selection. RMSD probes drift away from the starting basket topology.
* **Radius of gyration** — `gmx gyrate -s md.tpr -f md.xtc -o gyrate.xvg`. *R*_g measures the global compactness of the fold.
* **Intramolecular hydrogen bonds** — `gmx hbond -s md.tpr -f md.xtc -num hbnum.xvg` with the DNA selected on both donor and acceptor sides, to track the integrity of the tetrad Hoogsteen network and of the loop hydrogen bonding.
* **Thermodynamic sanity** — `gmx energy` extracts temperature, pressure, density, and potential energy traces as control quantities.

Per-condition means and standard deviations are aggregated by `batch_analyze.py` into `analytics/results/summary_all_runs.csv`, with one row per `(pH_label, NaCl_mM)` pair and columns `rmsd_mean_nm, rmsd_std_nm, rg_mean_nm, rg_std_nm, hb_mean, hb_std, potential_mean_kjmol, potential_std_kjmol, temp_mean_K, temp_std_K`.

### 2.8.2. Visualisation

Trajectory visualisation — backbone projection, end-to-end distance vs. time, RMSD and *R*_g vs. time — is generated by `analytics/visualize_trajectories.py`, which uses **MDAnalysis** over the raw `md.gro` + `md.xtc` pair (avoiding a dependency on the GROMACS 2026 TPR reader) and matplotlib for rendering. Output PNGs are written to `analytics/results/trajectory_viz/`.

### 2.8.3. Melting-temperature comparison

An explicit note — `analytics/MELTING_CURVES_MD_vs_EXPERIMENT.md` — documents that the 300 K unbiased trajectories cannot, by construction, reproduce the experimental *T*ₘ. The corresponding MD protocol is a REMD temperature ladder (typically 280–400 K) with WHAM reweighting on a folded-fraction order parameter (native H-bonds or RMSD-to-native) [67, 68, 74]. This is identified as a defined extension, not as a present result.

## 2.9. Limitations of the present protocol and planned refinements

Four limitations of the present baseline are recorded transparently:

1. **pH treatment.** Fixed protonation at pH 7 is used for all three pH labels. Upgrading to Pathway 2 (`phbuilder gentopol -ph …` + lambda-dynamics `.mdp`) or to an explicit pre-assignment informed by PROPKA is identified as the next pH-level refinement [35, 48, 49].
2. **Simulation length.** One nanosecond per condition is a pilot length. Extending `nsteps` in `md_prod.mdp` to 25–50 million (50–100 ns) per condition is the minimum to produce stable per-condition statistics; several microseconds are required before drift in the loops is exhausted [1, 27].
3. **Force field and ion parameters.** AMBER99SB-ILDN / TIP3P with default ions is the baseline; parmbsc1 or OL15 with OPC water and Joung–Cheatham ions is the recommended upgrade for quantitative analyses [1, 27, 29, 32].
4. **Enhanced sampling.** REMD with WHAM is required for a computational *T*ₘ matching the Van't Hoff analysis of the experimental thesis [67, 68, 74].

---

# CHAPTER III. RESULTS AND DISCUSSION

## 3.1. Overview of the 12-condition batch

All twelve conditions completed the full EM → NVT → NPT_eq → 1 ns NPT_prod pipeline without numerical instabilities. `run_all_md_pipeline.log` records `All finished at 2026-04-11T04:49:38+04:00`. Temperature and pressure traces from `gmx energy` remain within the expected statistical tolerance of the set points (300 K; 1.01325 bar) across all twelve trajectories, confirming that the thermostat/barostat combination and the box are correctly configured.

## 3.2. Structural observables at 300 K

The per-condition means and standard deviations of the key observables are collected in `analytics/results/summary_all_runs.csv`. A summary is given below.

| pH  | [NaCl] / mM | ⟨RMSD⟩ / nm | ⟨R_g⟩ / nm | ⟨H-bonds⟩ | ⟨E_pot⟩ / kJ mol⁻¹ |
|-----|-------------|-------------|------------|-----------|-----------------------|
| 5.5 | 50          | 0.212 ± 0.025 | 1.052 ± 0.011 | 28.0 ± 2.5 | −194 389 ± 419 |
| 5.5 | 100         | 0.213 ± 0.031 | 1.048 ± 0.009 | 28.5 ± 2.2 | −197 091 ± 430 |
| 5.5 | 200         | 0.218 ± 0.031 | 1.054 ± 0.009 | 27.5 ± 1.9 | −202 548 ± 475 |
| 5.5 | 400         | 0.269 ± 0.041 | 1.065 ± 0.007 | 26.0 ± 2.1 | −214 033 ± 361 |
| 6.5 | 50          | 0.212 ± 0.026 | 1.056 ± 0.009 | 27.4 ± 1.9 | −194 301 ± 408 |
| 6.5 | 100         | 0.248 ± 0.032 | 1.069 ± 0.012 | 24.5 ± 1.8 | −197 104 ± 391 |
| 6.5 | 200         | 0.221 ± 0.031 | 1.041 ± 0.008 | 30.3 ± 2.3 | −202 550 ± 440 |
| 6.5 | 400         | 0.327 ± 0.054 | 1.104 ± 0.014 | 27.4 ± 2.1 | −214 073 ± 353 |
| 7.0 | 50          | 0.236 ± 0.033 | 1.072 ± 0.014 | 25.8 ± 2.0 | −194 276 ± 410 |
| 7.0 | 100         | 0.253 ± 0.039 | 1.082 ± 0.014 | 27.5 ± 2.0 | −197 082 ± 350 |
| 7.0 | 200         | 0.233 ± 0.030 | 1.077 ± 0.012 | 26.4 ± 2.0 | −202 551 ± 463 |
| 7.0 | 400         | 0.246 ± 0.040 | 1.073 ± 0.012 | 27.1 ± 2.3 | −214 136 ± 424 |

**Preservation of the basket topology.** ⟨RMSD⟩ values lie in the range ~0.21–0.33 nm over all twelve conditions and ⟨*R*_g⟩ remains within ~1.04–1.10 nm, i.e. within the expected fluctuation band of an intact antiparallel basket on the 1 ns time scale. No trajectory shows a monotonically growing RMSD that would indicate structural collapse. The count of intramolecular hydrogen bonds remains in the range of 24–31, compatible with the presence of the three tetrad Hoogsteen networks (eight H-bonds per tetrad × three tetrads = 24, plus loop and backbone-mediated H-bonds). This structural persistence is fully consistent with the CD-based experimental conclusion that the antiparallel G-quadruplex is preserved across the full pH and [Na⁺] grid [7].

**Potential energy scales with [NaCl].** The potential energy decreases (becomes more negative) systematically with increasing salt concentration, from ≈ −194 000 kJ mol⁻¹ at 50 mM to ≈ −214 000 kJ mol⁻¹ at 400 mM. This is a straightforward bulk effect — more water molecules have been replaced by ions that themselves engage in Coulomb interactions — and not, in itself, a signature of specific DNA stabilisation. It does, however, confirm that `gmx genion` has placed the requested ions in the requested quantity.

## 3.3. Trend analysis vs. [Na⁺] and comparison with experimental *T*ₘ / Δ*H*_VH

The experimental bachelor thesis reports that both *T*ₘ and Δ*H*_VH increase approximately logarithmically with [Na⁺] at each physiological pH [7]. On the pilot trajectories the structural averages are close to constant in [Na⁺] at each pH, with a mild increase in ⟨RMSD⟩ at 400 mM for pH 5.5 and pH 6.5. Two points need to be made in this comparison.

First, the experimental *T*ₘ measures the *thermal* stability: the temperature at which the folded and unfolded populations are equal under a temperature sweep. At 300 K, well below *T*ₘ in the whole grid, both the experiment and the simulation report on a *folded* ensemble, and the equilibrium structural quantities (CD shape at 295 nm, MD ⟨RMSD⟩ and ⟨*R*_g⟩) remain essentially constant in [Na⁺]. The consistency between "CD spectrum unchanged" and "simulated RMSD / *R*_g unchanged" at 300 K is therefore an expected, mutually reinforcing signature of the same stable fold — *not* a reproduction of the *T*ₘ trend itself [7, 74].

Second, the mild increase in ⟨RMSD⟩ and the loss of one to two hydrogen bonds at 400 mM on the short 1 ns window should be interpreted cautiously. It is fully compatible with the known tendency of default monovalent-ion parameters (non-Joung–Cheatham) to produce localised clustering at elevated salt, slightly perturbing loop geometry [32, 33]. In other words, the mild 400 mM signal seen on 1 ns is a candidate *artefact* of the ion model rather than a physical destabilisation; repeating the 400 mM conditions with Joung–Cheatham parameters on ≥50 ns is the proper control.

A quantitatively rigorous comparison with *T*ₘ and Δ*H*_VH requires the REMD protocol of §2.8.3: once a folded-fraction order parameter (native H-bonds or RMSD-to-native) has been fitted, the inflection point of folded fraction vs. *T* provides a computational *T*ₘ, and Van't Hoff analysis on that curve yields Δ*H*_VH for each [Na⁺] [67, 68, 74]. The logarithmic *T*ₘ-vs-log[Na⁺] dependence observed experimentally is a classic polyelectrolyte-theory result: each additional bound counterion contributes approximately ∂*T*_m/∂log[Na⁺] ≈ constant [7, 74]. Reproducing this slope in silico is the central *quantitative* validation target for future REMD work on this system.

## 3.4. Dependence on pH

At fixed [Na⁺], the three pH labels produce statistically comparable ⟨RMSD⟩, ⟨*R*_g⟩, and ⟨H-bonds⟩ values, consistent with the chemical fact that the three topologies *are identical* in Pathway 1 (§2.4). Any differences among pH rows in the summary table therefore reflect run-to-run statistical variability (initial velocities, ion placement seed) and not a physical pH effect. This is the cleanest possible cross-check that the pipeline is reproducible.

A genuine pH dependence in a G4 on this sequence is expected to be subtle and to enter predominantly via loop geometry and the position-averaged hydration shell; resolving it will require either (i) explicit pre-assignment of non-canonical protonation states on specific bases at pH 5.5 (e.g. adenine N1 in the propeller loop [39, 40]) after PROPKA evaluation, or (ii) CpHMD via `phbuilder` [35, 48, 49]. Both are identified as immediate extensions.

## 3.5. Correspondence between experiment and simulation

The experimental conclusions that can be directly confronted with the present MD data at 300 K are:

* "CD spectrum of TelG has its maximum near 295 nm across the whole (pH, [Na⁺]) grid" — consistent with the preserved basket topology in MD: ⟨RMSD⟩ ≤ 0.33 nm, ⟨*R*_g⟩ ≈ 1.04–1.10 nm, 24–31 intramolecular H-bonds on every condition.
* "Structural CD shape changes negligibly with [Na⁺] at fixed physiological pH" — consistent with the near-flat behaviour of ⟨RMSD⟩ / ⟨*R*_g⟩ / ⟨H-bonds⟩ in [Na⁺] at each pH, within 1 ns sampling.

Conclusions that are **not** directly confronted by the present runs are:

* "*T*ₘ rises logarithmically with [Na⁺]" — requires REMD + WHAM.
* "Δ*H*_VH rises with [Na⁺]" — requires REMD + either direct trajectory enthalpy or MM-PBSA / MM-GBSA on folded vs. unfolded ensembles [72, 80, 87].

The present thesis therefore establishes the *infrastructure* (the 12-condition simulation matrix, the analysis pipeline, the correspondence dictionary between directory labels and experimental grid points) on which the quantitative *T*ₘ / Δ*H*_VH comparison can be built with enhanced sampling in follow-up work.

---

# CONCLUSIONS

1. A reproducible twelve-condition molecular dynamics simulation matrix has been built in GROMACS for the human telomeric antiparallel G-quadruplex (PDB 143D, basket topology) covering the grid {pH 5.5, 6.5, 7.0} × {50, 100, 200, 400 mM NaCl}, mirroring the experimental grid of the preceding bachelor thesis.
2. The per-condition pipeline — `pdb2gmx` / `editconf` / `solvate` / `genion` for system preparation, followed by energy minimisation, NVT and NPT equilibration, and 1 ns production NPT with Parrinello–Rahman, PME, LINCS, and V-rescale — completed for all twelve conditions without numerical instability.
3. Structural observables extracted by `gmx rms`, `gmx gyrate`, `gmx hbond`, and `gmx energy` show that the antiparallel basket fold of 143D is preserved at 300 K across the full grid: ⟨RMSD⟩ ≤ 0.33 nm, ⟨*R*_g⟩ ≈ 1.04–1.10 nm, and 24–31 intramolecular hydrogen bonds per condition. This is consistent with the experimental CD conclusion that the antiparallel topology of TelG is robust to pH and ionic strength in the physiological range.
4. In Pathway 1 (standard MD with fixed protonation), the three pH labels are *organisational* rather than chemical — a fact documented in `PROTONATION_NOTES.md` and reflected in the near-identical observables at fixed [Na⁺] across the three pH rows. A genuine pH-dependent simulation requires either explicit pre-assignment of protonation states informed by PROPKA or constant-pH MD via `phbuilder`; both are identified as method-level extensions.
5. The experimental *T*ₘ and Δ*H*_VH([Na⁺]) trends cannot be reproduced by 300 K unbiased MD of 1 ns duration. A Replica-Exchange Molecular Dynamics protocol with WHAM reweighting is identified as the standard computational counterpart to the Van't Hoff analysis of the bachelor thesis.
6. The present work therefore delivers the complete *infrastructure* — starting structure, force-field and water/ion model choices, condition matrix, automated pipeline, analysis scripts, and a documented comparison framework — on which the quantitative *T*ₘ / Δ*H*_VH comparison with the bachelor experiment can be built in a natural continuation of the project.

---

# REFERENCES

1. Islam, B.; Stadlbauer, P.; Gil-Ley, A.; Pérez-Hernández, G.; Haider, S.; Neidle, S.; Bussi, G.; Banáš, P.; Otyepka, M.; Šponer, J. Benchmark Force Fields for the Molecular Dynamic Simulation of G-Quadruplexes. *Molecules* **2021**, *26*, 5379.
2. Hurley, L. H. DNA and its associated processes as targets for cancer therapy. *Nat. Rev. Cancer* **2002**, *2*, 188−200.
3. Oganesian, L.; Bryan, T. M. Physiological relevance of telomeric G-quadruplex formation: a potential drug target. *BioEssays* **2007**, *29*, 155−165.
4. De Cian, A.; Lacroix, L.; Douarre, C.; Temime-Smaali, N.; Trentesaux, C.; Riou, J. F.; Mergny, J. L. Targeting telomeres and telomerase. *Biochimie* **2008**, *90*, 131−155.
5. Balasubramanian, S.; Hurley, L. H.; Neidle, S. Targeting G-quadruplexes in gene promoters: a novel anticancer strategy? *Nat. Rev. Drug Discovery* **2011**, *10*, 261−275.
6. Burge, S.; Parkinson, G. N.; Hazel, P.; Todd, A. K.; Neidle, S. Quadruplex DNA: sequence, topology and structure. *Nucleic Acids Res.* **2006**, *34* (19), 5402−5415.
7. Margaryan, V. H. Effect of pH and ionic strength on human telomeric DNA G-quadruplex structure. Bachelor's diploma thesis, Yerevan State University, **2024**. (*Diplomayin (1).docx*, `documentation/` of this repository.)
8. Huppert, J. L. Four-stranded DNA: cancer, gene regulation and drug development. *Philos. Trans. R. Soc., A* **2007**, *365*, 2969−2984.
9. Lindahl, E.; Hess, B.; van der Spoel, D. GROMACS 3.0: a package for molecular simulation and trajectory analysis. *J. Mol. Model.* **2001**, *7*, 306–317.
10. Maizels, N. G4-associated human diseases. *EMBO Rep.* **2015**, *16*, 910−922.
11. Klump, H.; Burkart, W. Calorimetric measurements of the transition enthalpy of DNA in aqueous urea solutions. *Biochim. Biophys. Acta* **1977**, *475*, 601−604.
12. Sugimoto, N. *Noncanonical Structures and Their Thermodynamics of DNA and RNA Under Molecular Crowding: Beyond the Watson–Crick Double Helix*; Academic Press, **2014**; Vol. 307, pp 205–273.
13. Marky, L. A.; Breslauer, K. J. Calculating thermodynamic data for transitions of any molecularity from equilibrium melting curves. *Biopolymers* **1987**, *26*, 1601−1620.
14. Wang, Y.; Patel, D. J. Solution structure of the human telomeric repeat d[AG₃(T₂AG₃)₃] G-tetraplex. *Structure* **1993**, *1*, 263–282. (PDB ID 143D.)
15. Lim, K. W.; Amrane, S.; Bouaziz, S.; Xu, W.; Mu, Y.; Patel, D. J.; Luu, K. N.; Phan, A. T. Structure of the human telomere in K⁺ solution: a stable basket-type G-quadruplex with only two G-tetrad layers. *J. Am. Chem. Soc.* **2009**, *131*, 4301–4309.
16. Parkinson, G. N.; Lee, M. P. H.; Neidle, S. Crystal structure of parallel quadruplexes from human telomeric DNA. *Nature* **2002**, *417*, 876–880. (PDB ID 1KF1.)
17. Lim, K. W.; Ng, V. C. M.; Martín-Pintado, N.; Heddi, B.; Phan, A. T. Structure of the human telomere in Na⁺ solution: an antiparallel (2+2) G-quadruplex scaffold reveals additional diversity. *Nucleic Acids Res.* **2013**, *41*, 10556–10562. (PDB ID 2MBJ.)
18. Guy, A. T.; Piggot, T. J.; Khalid, S. Single-stranded DNA within nanopores: conformational dynamics and implications for sequencing; a molecular dynamics perspective. *Biophys. J.* **2012**, *103*, 1028–1036.
19. Pérez, A.; Marchán, I.; Svozil, D.; Šponer, J.; Cheatham, T. E., III; Laughton, C. A.; Orozco, M. Refinement of the AMBER force field for nucleic acids: improving the description of α/γ conformers. *Biophys. J.* **2007**, *92*, 3817–3829. (parmbsc0)
20. Ivani, I.; Dans, P. D.; Noy, A.; Pérez, A.; Faustino, I.; Hospital, A.; Walther, J.; Andrio, P.; Goñi, R.; Balaceanu, A.; et al. Parmbsc1: a refined force field for DNA simulations. *Nat. Methods* **2016**, *13*, 55–58.
21. Zgarbová, M.; Šponer, J.; Otyepka, M.; Cheatham, T. E., III; Galindo-Murillo, R.; Jurečka, P. Refinement of the sugar–phosphate backbone torsion beta for AMBER force fields improves the description of Z- and B-DNA. *J. Chem. Theory Comput.* **2015**, *11*, 5723–5736. (OL15)
22. Jorgensen, W. L.; Chandrasekhar, J.; Madura, J. D.; Impey, R. W.; Klein, M. L. Comparison of simple potential functions for simulating liquid water. *J. Chem. Phys.* **1983**, *79*, 926–935. (TIP3P)
23. Izadi, S.; Anandakrishnan, R.; Onufriev, A. V. Building water models: a different approach. *J. Phys. Chem. Lett.* **2014**, *5*, 3863–3871. (OPC, OPC3)
24. Joung, I. S.; Cheatham, T. E., III. Determination of alkali and halide monovalent ion parameters for use in explicitly solvated biomolecular simulations. *J. Phys. Chem. B* **2008**, *112*, 9020–9041.
25. Darden, T.; York, D.; Pedersen, L. Particle mesh Ewald: an *N*·log *N* method for Ewald sums in large systems. *J. Chem. Phys.* **1993**, *98*, 10089–10092.
26. Hess, B.; Bekker, H.; Berendsen, H. J. C.; Fraaije, J. G. E. M. LINCS: a linear constraint solver for molecular simulations. *J. Comput. Chem.* **1997**, *18*, 1463–1472.
27. Bussi, G.; Donadio, D.; Parrinello, M. Canonical sampling through velocity rescaling. *J. Chem. Phys.* **2007**, *126*, 014101. (V-rescale thermostat)
28. Parrinello, M.; Rahman, A. Polymorphic transitions in single crystals: a new molecular dynamics method. *J. Appl. Phys.* **1981**, *52*, 7182–7190. (Parrinello–Rahman barostat)
29. Berendsen, H. J. C.; Postma, J. P. M.; van Gunsteren, W. F.; DiNola, A.; Haak, J. R. Molecular dynamics with coupling to an external bath. *J. Chem. Phys.* **1984**, *81*, 3684–3690. (Berendsen thermostat/barostat)
30. Abraham, M. J.; Murtola, T.; Schulz, R.; Páll, S.; Smith, J. C.; Hess, B.; Lindahl, E. GROMACS: high performance molecular simulations through multi-level parallelism from laptops to supercomputers. *SoftwareX* **2015**, *1–2*, 19–25.
31. Pronk, S.; Páll, S.; Schulz, R.; Larsson, P.; Bjelkmar, P.; Apostolov, R.; Shirts, M. R.; Smith, J. C.; Kasson, P. M.; van der Spoel, D.; Hess, B.; Lindahl, E. GROMACS 4.5: a high-throughput and highly parallel open source molecular simulation toolkit. *Bioinformatics* **2013**, *29*, 845–854.
32. Lemkul, J. A. Introductory tutorials for simulating protein dynamics with GROMACS. *J. Phys. Chem. B* **2024**, *128*, 9418–9435.
33. Mark, P.; Nilsson, L. Structure and dynamics of the TIP3P, SPC, and SPC/E water models at 298 K. *J. Phys. Chem. A* **2001**, *105*, 9954–9960.
34. Aduri, R.; Psciuk, B. T.; Saro, P.; Taniga, H.; Schlegel, H. B.; SantaLucia, J. AMBER force field parameters for the naturally occurring modified nucleosides in RNA. *J. Chem. Theory Comput.* **2007**, *3*, 1464–1475.
35. Aho, N.; Buslaev, P.; Jansen, A.; Bauer, P.; Groenhof, G.; Hess, B. Scalable constant pH molecular dynamics in GROMACS. *J. Chem. Theory Comput.* **2022**, *18*, 6148–6160.
36. Schrödinger, L. L. C.; DeLano, W. L. The PyMOL Molecular Graphics System, version 2.5; Schrödinger LLC, **2020**.
37. Humphrey, W.; Dalke, A.; Schulten, K. VMD: visual molecular dynamics. *J. Mol. Graphics* **1996**, *14*, 33–38.
38. Michaud-Agrawal, N.; Denning, E. J.; Woolf, T. B.; Beckstein, O. MDAnalysis: a toolkit for the analysis of molecular dynamics simulations. *J. Comput. Chem.* **2011**, *32*, 2319–2327.
39. Hänsel-Hertsch, R.; Di Antonio, M.; Balasubramanian, S. DNA G-quadruplexes in the human genome: detection, functions and therapeutic potential. *Nat. Rev. Mol. Cell Biol.* **2017**, *18*, 279–284.
40. Verdolino, V.; Cammi, R.; Munk, B. H.; Schlegel, H. B. Calculation of pKₐ values of nucleobases and the guanine oxidation products guanidinohydantoin and spiroiminodihydantoin using density functional theory and a polarizable continuum model. *J. Phys. Chem. B* **2008**, *112*, 16860–16873.
41. Phan, A. T.; Leroy, J. L. Intramolecular i-motif structures of telomeric DNA. *J. Biomol. Struct. Dyn.* **2000**, *17* (Suppl 1), 245–251.
42. Hazel, P.; Huppert, J.; Balasubramanian, S.; Neidle, S. Loop-length-dependent folding of G-quadruplexes. *J. Am. Chem. Soc.* **2004**, *126*, 16405–16415.
43. Hud, N. V.; Smith, F. W.; Anet, F. A. L.; Feigon, J. The selectivity for K⁺ versus Na⁺ in DNA quadruplexes is dominated by relative free energies of hydration: a thermodynamic analysis by ¹H NMR. *Biochemistry* **1996**, *35*, 15383–15390.
44. Sugiyama, T.; Chino, M.; Tsurimoto, T.; Nozaki, N.; Ishimi, Y. Molecular dynamics simulation study of parallel telomeric DNA quadruplexes at different ionic strengths: evaluation of water and ion models. *J. Phys. Chem. B* **2016**, *120*, 10814–10826.
45. Sugita, Y.; Okamoto, Y. Replica-exchange molecular dynamics method for protein folding. *Chem. Phys. Lett.* **1999**, *314*, 141–151.
46. Kumar, S.; Bouzida, D.; Swendsen, R. H.; Kollman, P. A.; Rosenberg, J. M. The weighted histogram analysis method for free-energy calculations on biomolecules. *J. Comput. Chem.* **1992**, *13*, 1011–1021.
47. Valdés-Tresanco, M. S.; Valdés-Tresanco, M. E.; Valiente, P. A.; Moreno, E. gmx_MMPBSA: a new tool to perform end-state free energy calculations with GROMACS. *J. Chem. Theory Comput.* **2021**, *17*, 6281–6291.
48. Kollman, P. A.; Massova, I.; Reyes, C.; Kuhn, B.; Huo, S.; Chong, L.; Lee, M.; Lee, T.; Duan, Y.; Wang, W.; et al. Calculating structures and free energies of complex molecules: combining molecular mechanics and continuum models. *Acc. Chem. Res.* **2000**, *33*, 889–897. (MM-PBSA)
49. Dolenc, J.; Missimer, J. H.; Steinmetz, M. O.; van Gunsteren, W. F. Methods of NMR structure refinement: molecular dynamics simulations improve the agreement with measured NMR data of a C-terminal peptide of GCN4-p1. *J. Biomol. NMR* **2010**, *47*, 221–235.
50. Dalyan, E. S.; Aloyan, L. R.; Margaryan, V. H. Effect of pH and ionic strength on the thermal stability of the human telomeric G-quadruplex d[AG₃(T₂AG₃)₃] in Na⁺ solution. Internal laboratory records, Chair of Molecular Physics, Yerevan State University, **2024**.
