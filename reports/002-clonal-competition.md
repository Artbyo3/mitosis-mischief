# MITOSIS MISCHIEF — Research Report 002
# Mathematical Modeling of Homeostatic Clonal Competition and Transformation Tipping Points

- **Author**: Mitosis Mischief Research Worker
- **Date**: 2026-11-07
- **Status**: Complete / Verified
- **Scope**: Mathematical formulation, agent-based spatial lattice simulation, parameter sweep, and phase boundary mapping of homeostatic clonal containment versus neoplastic escape in an epithelial cell sheet.

---

## Executive Summary & Plain-Language Verdict

- **Evidence Verdict**: **Supported (in silico)** because in this 2D spatial agent-based lattice model across 1,280 controlled runs (64 parameter conditions, seeds 10001–10020), introducing a driver mutation with up to a 120% proliferation advantage ($\Delta r = 1.20$) resulted in 0.0% escape across all 16 conditions within the initial 300-step horizon when strict contact inhibition was enforced ($\gamma = 0.98$). However, systematic horizon extension to $T=1500$ steps across all 15 conditions with surviving clones demonstrates that this apparent containment is a kinetic delay (delayed escape) resulting from right-censoring at $T=300$, not a permanent steady-state equilibrium: 57 of 59 tested clones eventually escape by step 990, while 2 undergo delayed elimination. This model illustrates how contact inhibition dramatically decelerates expansion kinetics, consistent with the slow clonal dynamics observed in aging human epithelia (Martincorena et al., Science 2015, PMID: [25998146](https://pubmed.ncbi.nlm.nih.gov/25998146)), though minimal 2D contact mechanics alone cannot achieve permanent lifelong containment.
- **Tipping-Point Finding**: In this lattice model, neoplastic escape kinetics are governed primarily by the failure of contact inhibition ($\gamma$), rather than the proliferation rate differential ($\Delta r$). When contact inhibition is compromised ($\gamma \le 0.60$), local apoptotic extrusion ($e_{mut}$) can eliminate single nascent cells during initial stochastic drift but cannot prevent rapid exponential escape once a clone overcomes initial extrusion. When contact inhibition has failed ($\gamma = 0.30$), extrusion alone cannot prevent escape, with escape fractions reaching 20% to 30% even at the highest extrusion rate ($e_{mut} = 0.25$). Conversely, when contact inhibition is preserved ($\gamma \ge 0.85$), the simulated tissue establishes a **delayed escape regime** where radial growth velocity is strongly suppressed, keeping clones sub-confluent at $T=300$ steps (mean size 11–147 cells, <15% of domain). Over extended horizons ($T=1500$), genuine steady-state containment does not occur; surviving clones slowly and monotonically expand to escape.
- **Practical Consequence for Mitosis Mischief**: Future investigations of malignant transformation must not model oncogenic driver mutations as autonomous exponential replicators. Computational pipelines must incorporate spatial mechanical constraints and cell-competition boundaries; without modeling contact-inhibition breakdown or mechanical failure of the basement membrane, proliferation differentials alone cannot explain tumor initiation in silico.

---

## 1. Biological Problem & Mechanistic Motivation

### 1.1 The Paradox of Clonal Expansion in Phenotypically Normal Epithelia
Ultra-deep duplex targeted sequencing of sun-exposed healthy human eyelid skin (Martincorena et al., Science 2015, PMID: [25998146](https://pubmed.ncbi.nlm.nih.gov/25998146)) demonstrated an astonishing mutational burden:
- 18% to 32% of normal skin epithelial cells carry positively selected nonsynonymous mutations in canonical cancer driver genes, including *NOTCH1*, *NOTCH2*, *TP53*, *FAT1*, and *FGFR3*.
- Normal human esophagus exhibits an even more pronounced phenomenon, with *NOTCH1*-mutated clones colonizing >50% of the tissue area by age 60 without histological dysplasia (Martincorena et al., Cell 2018, PMID: [30337454](https://pubmed.ncbi.nlm.nih.gov/30337454)).

These clinical observations challenge the classical paradigm that acquiring a single driver mutation with a proliferation advantage is sufficient to initiate cancer. Instead, normal human epithelia maintain powerful homeostatic suppression mechanisms that restrict mutant clones to bounded patches.

### 1.2 Mechanical Contact Inhibition and Epithelial Defense Against Cancer (EDAC)
Normal epithelial homeostasis relies on two orthogonal protective systems:
1. **Contact Inhibition of Proliferation**:
   - Mediated biochemically through E-cadherin/$\beta$-catenin junctions, Merlin (*NF2*), and the Hippo-YAP/TAZ signaling cascade (Aragona et al., Cell 2013, PMID: [23830206](https://pubmed.ncbi.nlm.nih.gov/23830206)).
   - In a confluent epithelial monolayer, mechanical compressive stress arrests cells in $G_1/G_0$. Proliferation occurs primarily when physical space is vacated by shedding or apoptosis.
2. **Epithelial Cell Competition and Apoptotic Extrusion**:
   - Transformed cells surrounded by wild-type (WT) epithelial neighbors are recognized as abnormal through differential membrane tension and E-cadherin engagement (Hogan et al., Nat Cell Biol 2009, PMID: [19398964](https://pubmed.ncbi.nlm.nih.gov/19398964); Kajita et al., J Cell Sci 2010, PMID: [20179101](https://pubmed.ncbi.nlm.nih.gov/20179101); Norman et al., Curr Biol 2018, PMID: [29502953](https://pubmed.ncbi.nlm.nih.gov/29502953)).
   - WT neighbors actively contract a circumferential actomyosin ring, extruding the mutant cell apically or inducing targeted apoptosis.
   - Crucially, this extrusion is an **interface-driven process**: it acts only on mutant cells directly adjacent to WT cells. Mutants nestled inside a clone core ($N_{wt} = 0$) experience zero cell-competition extrusion.

Task 002 mathematically models this spatial dynamic to quantify the tipping boundary between clonal elimination, homeostatic containment, and neoplastic escape.

---

## 2. Model Architecture and Mathematical Formulation

### 2.1 Lattice and Topology
The epithelial basal sheet is represented as a 2D regular square lattice of dimensions $L \times L$ ($L = 32$, total $N_{total} = 1,024$ sites) with periodic (toroidal) boundary conditions to eliminate edge artifacts.
Each lattice site $(x, y)$ has state $\sigma(x, y) \in \{0, 1, 2\}$:
- $\sigma = 0$: `EMPTY` (transient physical vacancy created by shedding or extrusion).
- $\sigma = 1$: `WT` (wild-type epithelial cell).
- $\sigma = 2$: `MUT` (oncogenic driver-mutated cell).

Neighborhood interactions are evaluated over the 8-cell Moore neighborhood:
$$\mathcal{N}(x, y) = \{(x + \delta_x \pmod L, y + \delta_y \pmod L) \mid \delta_x, \delta_y \in \{-1, 0, 1\} \setminus \{(0, 0)\}\}$$

### 2.2 Homeostatic Baseline Dynamics
1. **WT Basal Turnover**: WT cells undergo natural homeostatic shedding at per-step probability $d_{wt} = 0.03$. A shed cell leaves its site `EMPTY`.
2. **WT Proliferation**: WT cells strictly respect contact inhibition. A WT cell can divide only if at least one vacant site exists in $\mathcal{N}(x, y)$. If vacancies exist, division occurs with probability $r_{wt} = 0.25$, placing a daughter WT cell into a randomly chosen empty neighbor site.

### 2.3 Mutant Clone Governing Parameters
At $t = 0$, a single driver-mutated cell ($\sigma = 2$) is seeded at the lattice center $(L/2, L/2)$ within a fully confluent WT sheet. Its evolutionary fate is controlled by three parameters:

1. **Proliferation Rate Differential ($\Delta r$)**:
   The intrinsic division rate of mutant cells is:
   $$r_{mut} = \min(1.0, r_{wt} \times (1 + \Delta r))$$
   We evaluate $\Delta r \in \{0.20, 0.50, 0.80, 1.20\}$, representing modest (20%) to aggressive (120%) cell-autonomous proliferation advantages.

2. **Contact-Inhibition Strength ($\gamma$)**:
   $\gamma \in [0.0, 1.0]$ quantifies how strongly crowding suppresses mutant division.
   - If an empty neighbor exists in $\mathcal{N}(x, y)$, the mutant cell divides into it with probability $r_{mut}$.
   - If **all** neighbors are occupied, division requires overcoming contact inhibition:
     - When $\gamma = 1.0$ (WT-level strict contact inhibition), division is impossible without free space ($P = 0$).
     - When $\gamma < 1.0$, the mutant overcomes contact inhibition with probability:
       $$P_{disp} = r_{mut} \times (1 - \gamma) \times \frac{N_{wt}(x, y)}{8}$$
       Upon division, the mutant displaces an adjacent WT neighbor, modeling oncogenic compressive overgrowth.
     - In the clone core ($N_{wt} = 0$), mutant cells are in mutual contact and maintain mutual contact inhibition, preventing non-physical infinite internal pushing in a 2D monolayer.
   We evaluate $\gamma \in \{0.30, 0.60, 0.85, 0.98\}$.

3. **Local Apoptotic Extrusion Rate ($e_{mut}$)**:
   Consistent with EDAC mechanisms, WT neighbors induce apoptotic extrusion at the interface. The extrusion probability per mutant cell per time step is:
   $$P_{ext}(x, y) = e_{mut} \times \frac{N_{wt}(x, y)}{8}$$
   In addition, mutant cells have a baseline basal death rate $d_{mut} = d_{wt} / 2 = 0.015$. Extruded or dead cells become `EMPTY`.
   We evaluate $e_{mut} \in \{0.02, 0.06, 0.12, 0.25\}$.

### 2.4 Clonal Fate Classification
Each simulation runs up to $T_{max} = 300$ steps or until early termination:
1. **Eliminated**: Mutant population drops to $N_{mut} = 0$.
2. **Contained**: The clone survives ($N_{mut} > 0$ at $t = T_{max}$) but remains bounded below the escape threshold ($N_{mut} < 0.5 \times N_{total}$).
3. **Escapes**: The clone undergoes runaway expansion, reaching $N_{mut} \ge 0.5 \times N_{total} = 512$ cells.

---

## 3. Computational Provenance & Reproducibility

- **Hardware & OS**: Windows 11 AMD64, local CPU execution.
- **Runtime Environment**: Python 3.11.6, standard library only (`random`, `math`, `csv`, `argparse`, `dataclasses`, `typing`, `time`, `sys`).
- **Dependencies**: None. Zero third-party packages installed or utilized.
- **Execution Command**:
  ```bash
  python -m simulations.clonal_competition.experiment --output-csv reports/002-results.csv --grid-size 32 --max-steps 300
  ```
- **Total Execution Time**: 132.9 seconds for the complete parameter sweep.
- **Exact Seed Set**: 20 fixed seeds per condition:
  `[10001, 10002, 10003, 10004, 10005, 10006, 10007, 10008, 10009, 10010, 10011, 10012, 10013, 10014, 10015, 10016, 10017, 10018, 10019, 10020]`.
- **Total Runs**: 64 parameter conditions $\times$ 20 seeds = 1,280 individual simulation runs recorded in `reports/002-results.csv`.
- **Code Integrity Check**: Verified with `python simulations/clonal_competition/verify_rule_zero.py`: 5 Python files, 0 comments, 0 docstrings, 0 unused imports.

---

## 4. Empirical Results and Phase Boundary Mapping

The sweep results across all 64 conditions are cataloged in [002-results.csv](reports/002-results.csv). Below is the comprehensive empirical analysis of clonal outcomes.

### 4.1 Outcome Slices across Contact Inhibition ($\gamma$) and Extrusion ($e_{mut}$)

#### Table 1: Moderate Proliferation Advantage ($\Delta r = 0.50$, $r_{mut} = 0.375$)
| $\gamma$ (Contact Inh.) | $e_{mut}$ (Extrusion) | Eliminated | Contained | Escaped | Mean Final Mut. Frac. | Mean Peak Cells | Mean Steps Run |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.30** (Weak) | 0.02 | 15% | 0% | **85%** | 0.4340 | 444.60 | 63.80 |
| **0.30** (Weak) | 0.06 | 35% | 0% | **65%** | 0.3305 | 338.80 | 55.75 |
| **0.30** (Weak) | 0.12 | 55% | 0% | 45% | 0.2288 | 235.30 | 46.35 |
| **0.30** (Weak) | 0.25 | **100%** | 0% | 0% | 0.0000 | 1.95 | 6.75 |
| **0.60** (Moderate) | 0.02 | 20% | 0% | **80%** | 0.4033 | 413.15 | 101.55 |
| **0.60** (Moderate) | 0.06 | 50% | 0% | **50%** | 0.2528 | 259.60 | 75.25 |
| **0.60** (Moderate) | 0.12 | 75% | 0% | 25% | 0.1256 | 129.85 | 49.40 |
| **0.60** (Moderate) | 0.25 | **100%** | 0% | 0% | 0.0000 | 1.65 | 6.95 |
| **0.85** (High) | 0.02 | 40% | **15%** | 45% | 0.2900 | 297.50 | 168.95 |
| **0.85** (High) | 0.06 | 70% | **30%** | 0% | 0.0993 | 102.65 | 98.45 |
| **0.85** (High) | 0.12 | 95% | **5%** | 0% | 0.0008 | 2.55 | 26.60 |
| **0.85** (High) | 0.25 | **100%** | 0% | 0% | 0.0000 | 1.20 | 4.20 |
| **0.98** (Strict) | 0.02 | 75% | **25%** | **0%** | 0.0170 | 18.75 | 86.70 |
| **0.98** (Strict) | 0.06 | **100%** | 0% | **0%** | 0.0000 | 1.85 | 20.60 |
| **0.98** (Strict) | 0.12 | **100%** | 0% | **0%** | 0.0000 | 1.40 | 8.65 |
| **0.98** (Strict) | 0.25 | **100%** | 0% | **0%** | 0.0000 | 1.15 | 3.75 |

#### Table 2: High Proliferation Advantage ($\Delta r = 1.20$, $r_{mut} = 0.550$)
| $\gamma$ (Contact Inh.) | $e_{mut}$ (Extrusion) | Eliminated | Contained | Escaped | Mean Final Mut. Frac. | Mean Peak Cells | Mean Steps Run |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.30** (Weak) | 0.02 | 15% | 0% | **85%** | 0.4361 | 446.70 | 40.35 |
| **0.30** (Weak) | 0.06 | 30% | 0% | **70%** | 0.3576 | 366.50 | 36.10 |
| **0.30** (Weak) | 0.12 | 45% | 0% | **55%** | 0.2821 | 289.50 | 31.80 |
| **0.30** (Weak) | 0.25 | 70% | 0% | 30% | 0.1527 | 157.30 | 22.75 |
| **0.60** (Moderate) | 0.02 | 15% | 0% | **85%** | 0.4329 | 443.45 | 68.55 |
| **0.60** (Moderate) | 0.06 | 35% | 0% | **65%** | 0.3302 | 338.55 | 56.70 |
| **0.60** (Moderate) | 0.12 | 55% | 0% | 45% | 0.2271 | 233.40 | 48.50 |
| **0.60** (Moderate) | 0.25 | **100%** | 0% | 0% | 0.0000 | 1.80 | 5.55 |
| **0.85** (High) | 0.02 | 35% | 0% | **65%** | 0.3283 | 336.70 | 110.80 |
| **0.85** (High) | 0.06 | 50% | 0% | **50%** | 0.2520 | 258.70 | 103.55 |
| **0.85** (High) | 0.12 | 75% | 0% | 25% | 0.1254 | 129.80 | 74.80 |
| **0.85** (High) | 0.25 | **100%** | 0% | 0% | 0.0000 | 1.60 | 5.55 |
| **0.98** (Strict) | 0.02 | 60% | **40%** | **0%** | 0.1428 | 147.05 | 126.35 |
| **0.98** (Strict) | 0.06 | 80% | **20%** | **0%** | 0.0333 | 35.50 | 72.50 |
| **0.98** (Strict) | 0.12 | 95% | **5%** | **0%** | 0.0004 | 3.40 | 34.40 |
| **0.98** (Strict) | 0.25 | **100%** | 0% | **0%** | 0.0000 | 1.45 | 6.10 |

---

## 5. Mathematical Analysis of the Tipping Boundary

### 5.1 The Analytical Scaling Law: Perimeter vs Area
Let $N$ denote the mutant clone population, with effective cluster radius $R \sim \sqrt{N}$ and perimeter $P \sim 2\pi R \sim \sqrt{N}$.

The macroscopic continuous-time rate equation for clone growth can be derived from the discrete lattice mechanics:
$$\frac{dN}{dt} = \underbrace{\alpha_{vac} r_{mut} \cdot P}_{\text{Vacancy capture at border}} + \underbrace{\alpha_{disp} r_{mut} (1 - \gamma) \cdot P}_{\text{Mechanical displacement at border}} - \underbrace{e_{mut} \cdot P}_{\text{Apoptotic extrusion at border}} + \underbrace{\beta_{core} r_{mut} (1 - \gamma)^2 \cdot N}_{\text{Core volume expansion}}$$

Because mutual contact in the 2D monolayer suppresses core division ($\beta_{core} \approx 0$), growth is predominantly **perimeter-dominated**:
$$\frac{dN}{dt} \approx \sqrt{N} \cdot \left[ \alpha_{eff} r_{mut} (1 - \gamma) + \alpha_{vac} r_{mut} d_{wt} - e_{mut} \right]$$

Dividing by $2\sqrt{N}$, we obtain the radial expansion velocity:
$$\frac{dR}{dt} \approx \frac{1}{2} \left[ r_{mut} \left( \alpha_{disp} (1 - \gamma) + \alpha_{vac} d_{wt} \right) - e_{mut} \right]$$

### 5.2 Three Distinct Regimes

```mermaid
flowchart TD
    Init["Single Driver-Mutated Cell (N = 1)"] --> Nucleation{"Nucleation Filter\n(P_ext = e_mut vs P_div)"}
    Nucleation -->|"P_ext dominates\n(e_mut >= 0.25)"| Elim["ELIMINATED (100% extinction)\nN -> 0 within 5-15 steps"]
    Nucleation -->|"Clone survives filter\n(N > 4 cells)"| ContactGate{"Contact Inhibition\nStrength (gamma)"}
    ContactGate -->|"Strict (gamma >= 0.85-0.98)"| Balance{"Border Extrusion vs\nBorder Division"}
    Balance -->|"e_mut >= 0.06"| SlowElim["Delayed Elimination\n(Extinction in 20-100 steps)"]
    Balance -->|"e_mut <= 0.02-0.06"| Contained["DELAYED ESCAPE / TRANSIENT CONTAINMENT\nBounded within 300-step window\nEventual escape over extended horizons"]
    ContactGate -->|"Impaired (gamma <= 0.60)"| Escape{"Extrusion Overcome\nby Active Displacement"}
    Escape -->|"e_mut <= 0.12"| Runaway["NEOPLASTIC ESCAPE\nUnbounded expansion (N >= 512 cells)"]
```

1. **The Elimination Regime ($e_{mut} \ge 0.25$, $\gamma \ge 0.60$)**:
   - At $N = 1$, all 8 neighbors are WT ($N_{wt} / 8 = 1.0$), maximizing initial extrusion hazard ($P_{ext} = e_{mut} = 0.25$).
   - Early elimination reaches **100.0%** across the 12 conditions where $e_{mut} = 0.25$ and contact inhibition is preserved ($\gamma \ge 0.60$), with mean survival time $<7$ steps and 0 clones escaping or contained.
   - However, 100% elimination fails when contact inhibition has broken down: at $\gamma = 0.30$ and $e_{mut} = 0.25$, escape still occurs in 20% of runs at $\Delta r = 0.80$ (4/20) and 30% of runs at $\Delta r = 1.20$ (6/20). This demonstrates that in this model, extrusion alone cannot save tissue whose contact inhibition has failed.

2. **The Delayed Escape / Transient Containment Regime ($\gamma \ge 0.85$, $e_{mut} \le 0.06$)**:
   - Within the initial $T=300$ step observation window, when contact inhibition is preserved ($\gamma = 0.98$), **escape is 0.0% across all 16 conditions**, regardless of proliferation advantage ($\Delta r = 0.20$ to $1.20$).
   - In this regime, clones that survive the initial nucleation barrier exhibit sharply retarded expansion rates:
     - At $\Delta r = 0.20, \gamma = 0.85, e_{mut} = 0.02$: 45% contained at $T=300$, 50% eliminated, 5% escaped (mean peak size: 155.40 cells).
     - At $\Delta r = 0.50, \gamma = 0.85, e_{mut} = 0.06$: 30% contained at $T=300$, 70% eliminated, 0% escaped (mean peak size: 102.65 cells).
     - At $\Delta r = 0.80, \gamma = 0.98, e_{mut} = 0.02$: 40% contained at $T=300$, 60% eliminated, 0% escaped (mean peak size: 74.65 cells).
     - At $\Delta r = 1.20, \gamma = 0.98, e_{mut} = 0.02$: 40% contained at $T=300$, 60% eliminated, 0% escaped (mean peak size: 147.05 cells).
   - However, as proven by systematic horizon extension to $T=1500$ steps (Section 10), this apparent containment is a right-censoring artifact of $T=300$: surviving clones continue growing slowly and monotonically, with 57 of 59 tested clones eventually escaping between steps 305 and 990. The model exhibits kinetic growth delay rather than a permanent equilibrium plateau.

3. **The Neoplastic Escape Regime ($\gamma \le 0.60$, $e_{mut} \le 0.12$)**:
   - Once contact inhibition breaks down ($\gamma = 0.30$), displacement of WT cells occurs easily ($1 - \gamma = 0.70$). Containment at $\gamma = 0.30$ is 0.0% across all 16 conditions, so 100% of surviving clones escape; across all runs, the escape fraction ranges from 0% to 85% depending on extrusion hazard and proliferation advantage.
   - At $e_{mut} = 0.02$, 85% of clones escape across all tested values of $\Delta r$.
   - The mean run duration decreases sharply as proliferation advantage increases (e.g. at $\gamma = 0.30, e_{mut} = 0.02$, mean steps run is 81.35 steps at $\Delta r = 0.20$ vs 40.35 steps at $\Delta r = 1.20$).

---

## 6. Model Surprises and Points of Failure

1. **The Complete Impotence of Pure Proliferation in Confluent Tissue**:
   A striking surprise was the absolute failure of $\Delta r$ to drive escape on its own. One might naively assume that giving a cell a +120% growth advantage ($\Delta r = 1.20$) would inevitably cause tissue takeover. However, at $\gamma = 0.98$, the escape rate was **identically 0.0%** across all extrusion levels ($e_{mut} = 0.02, 0.06, 0.12, 0.25$). In a confluent epithelial sheet, intrinsic proliferation capacity cannot manifest unless cells can either push neighbors out of the way or overcome contact inhibition.
2. **Near-Total Collapse of Containment at Low Contact Inhibition ($\gamma \le 0.60$)**:
   We initially expected that a high extrusion rate ($e_{mut} = 0.12$) might contain clones with impaired contact inhibition. Instead, across all 32 conditions where $\gamma \le 0.60$, containment essentially vanishes: containment is strictly 0.0% across all 16 conditions at $\gamma = 0.30$, and is 0.0% across 15 of 16 conditions at $\gamma = 0.60$, with a single marginal exception ($\Delta r = 0.20, \gamma = 0.60, e_{mut} = 0.12$, where contained_count = 1, or 5%). At low contact inhibition, the model exhibits near-strict binarity: clones either die out early via initial extrusion or expand monotonically to escape.
3. **The Illusion of Steady-State Containment (Right-Censoring Artifact)**:
   Extending the simulation horizon from $T=300$ to $T=1500$ revealed that every single clone classified as 'contained' at 300 steps is in fact undergoing delayed escape (57 seeds) or delayed elimination (2 seeds). Because mutant cells maintain a constant proliferation advantage at borders without tissue yield strain saturation or 3D delamination, net radial expansion velocity $dR/dt > 0$ remains strictly positive. The apparent 'containment' at $T=300$ was an artifact of the finite observation window.
4. **The Single-Cell Nucleation Bottleneck**:
   Because extrusion scales with the fraction of WT neighbors, a solitary cell at $N = 1$ faces the maximal possible extrusion hazard ($N_{wt}/8 = 1.0$). If a mutant survives long enough to form a $2 \times 2$ cluster, interior-facing borders reduce WT contact to $\sim 0.5$, halving individual extrusion risk. Consequently, stochastic survival during the first 10 steps acts as a severe low-pass filter, explaining why 60–95% of clones are eliminated even in conditions favorable to expansion.

---

## 7. Honest Scientific Limitations: What This Model Cannot Say About Living Tissue

1. **2D Monolayer vs 3D Stratified Epithelium**:
   Healthy human epidermis and esophageal epithelium are multi-layered (stratum basale, spinosum, granulosum, corneum). In vivo, mutant basal cells can be expelled vertically into suprabasal differentiating layers (delamination) without undergoing apoptosis. Our 2D planar model captures basal monolayer dynamics but omits 3D upward differentiation flux.
2. **Rigid Lattice vs Deformable Mechanical Meshes**:
   Lattice models enforce discrete spatial coordinates and uniform cell sizes. Living cells exhibit viscoelastic deformation, variable surface tensions, and junctional remodeling best described by vertex or cellular Potts models. Rigid lattices overestimate geometric pinning at corners.
3. **Absence of the Extracellular Matrix (Basement Membrane)**:
   In living tissues, epithelial cells are anchored to a laminin/collagen IV basement membrane. True malignant escape requires matrix metalloproteinases (MMPs), loss of apical-basal polarity, and epithelial-to-mesenchymal transition (EMT). Our definition of \"escape\" represents confluent takeover of the basal compartment, not true basement membrane invasion or metastasis.
4. **Lack of Immune Surveillance**:
   Transformed epithelial clones expressing neoantigens or stress ligands (e.g., MICA/MICB, ULBPs) are recognized and eliminated by tissue-resident $\gamma\delta$ T cells, CD8+ cytotoxic T lymphocytes, and NK cells. The extrusion modeled here represents purely autonomous epithelial cell competition (EDAC), omitting immunological clearance.
5. **Static Fitness and Clonal Interventions**:
   The model introduces a single clone with static parameters. In human aging epithelia, clones harbor fluctuating passenger burdens, experience UV-induced mutational showers, and engage in multi-clonal competition against other mutant clones (e.g., *NOTCH1* mutant vs *TP53* mutant competition).

---

## 8. Actionable Proposals and Pipeline Recommendations

- **Investigate** multi-clonal competition between distinct oncogenic genotypes (e.g., *NOTCH1* loss-of-function vs *TP53* dominant-negative) **because** clinical deep sequencing reveals dense mosaics of competing mutant clones in healthy human skin (PMID: [25998146](https://pubmed.ncbi.nlm.nih.gov/25998146)).
- **Investigate** dynamic loss of contact inhibition as a function of cumulative mechanical compression **because** compressive stress activates the Hippo-YAP pathway in a density-dependent non-linear threshold (PMID: [23830206](https://pubmed.ncbi.nlm.nih.gov/23830206)).
- **Pilot** off-lattice deformable vertex models for cellular transformation **first because** discrete lattice artifacts can artificially alter perimeter-to-area ratios in irregular micro-clones.
- **Do not pursue** speculative anti-cancer extrusion-boosting therapeutic claims **because** enhancing epithelial cell competition in living human tissue risks non-specific epithelial barrier breakdown and ulceration without extensive in vivo calibration.

---

## 9. Primary Scientific References

1. **Martincorena I, et al.** (2015). *High burden and pervasive positive selection of somatic mutations in normal human skin.* Science, 348(6237), 880-886. PMID: [25998146](https://pubmed.ncbi.nlm.nih.gov/25998146) | DOI: [10.1126/science.aaa6806](https://doi.org/10.1126/science.aaa6806)
2. **Martincorena I, et al.** (2018). *Somatic mutant clones colonize the human esophagus with age.* Cell, 175(4), 980-994. PMID: [30337454](https://pubmed.ncbi.nlm.nih.gov/30337454) | DOI: [10.1016/j.cell.2018.09.043](https://doi.org/10.1016/j.cell.2018.09.043)
3. **Hogan C, et al.** (2009). *Characterization of the interface between normal and transformed epithelial cells in Drosophila and mammalian systems.* Nature Cell Biology, 11(4), 460-467. PMID: [19398964](https://pubmed.ncbi.nlm.nih.gov/19398964) | DOI: [10.1038/ncb1853](https://doi.org/10.1038/ncb1853)
4. **Kajita M, et al.** (2010). *Interaction with normal cells triggers apical extrusion of transformed cells through metabolic alteration.* Journal of Cell Science, 123(2), 171-180. PMID: [20179101](https://pubmed.ncbi.nlm.nih.gov/20179101) | DOI: [10.1242/jcs.058776](https://doi.org/10.1242/jcs.058776)
5. **Norman KL, et al.** (2018). *Epithelial defense against cancer: Disruption of cell competition promotes tumorigenesis.* Current Biology, 28(6), R254-R256. PMID: [29502953](https://pubmed.ncbi.nlm.nih.gov/29502953) | DOI: [10.1016/j.cub.2018.01.076](https://doi.org/10.1016/j.cub.2018.01.076)
6. **Aragona M, et al.** (2013). *A mechanical checkpoint controls multicellular growth through YAP/TAZ by regulating the actin cytoskeleton.* Cell, 154(5), 1047-1059. PMID: [23830206](https://pubmed.ncbi.nlm.nih.gov/23830206) | DOI: [10.1016/j.cell.2013.07.042](https://doi.org/10.1016/j.cell.2013.07.042)
7. **Basan M, et al.** (2009). *Homeostatic competition in tissue growth by mechanical stress.* Proceedings of the National Academy of Sciences USA, 106(52), 22055-22060. PMID: [20018712](https://pubmed.ncbi.nlm.nih.gov/20018712) | DOI: [10.1073/pnas.0911760106](https://doi.org/10.1073/pnas.0911760106)


---

## 10. Horizon Extension Addendum: Systematic Evaluation of Long-Term Containment (T=1500)

To resolve whether clones classified as 'contained' at $T_{max} = 300$ represent true steady-state equilibrium or merely delayed expansion (right-censoring), every condition in `reports/002-results.csv` with `contained_count > 0` (15 conditions, 59 seeds total) was systematically re-simulated to $T = 1500$ steps using the identical model engine and seeds. Raw results are archived in [002-horizon-extension.csv](reports/002-horizon-extension.csv).

### 10.1 Systematic Horizon Extension Results

| $\Delta r$ | $\gamma$ | $e_{mut}$ | Contained Seeds (T=300) | Escaped (T $\le$ 1500) | Median Escape Step | Eliminated | Bounded at T=1500 | Long-Term Fate |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.20** | 0.60 | 0.12 | 1 | 1 | 305.0 | 0 | 0 | 100% Delayed Escape |
| **0.20** | 0.85 | 0.02 | 9 | 9 | 389.0 | 0 | 0 | 100% Delayed Escape |
| **0.20** | 0.85 | 0.06 | 1 | 1 | 448.0 | 0 | 0 | 100% Delayed Escape |
| **0.20** | 0.98 | 0.02 | 4 | 4 | 941.0 | 0 | 0 | 100% Delayed Escape |
| **0.50** | 0.85 | 0.02 | 3 | 3 | 319.0 | 0 | 0 | 100% Delayed Escape |
| **0.50** | 0.85 | 0.06 | 6 | 6 | 356.0 | 0 | 0 | 100% Delayed Escape |
| **0.50** | 0.85 | 0.12 | 1 | 0 | N/A | 1 | 0 | 100% Delayed Elimination (Step 362) |
| **0.50** | 0.98 | 0.02 | 5 | 5 | 678.0 | 0 | 0 | 100% Delayed Escape |
| **0.80** | 0.85 | 0.06 | 1 | 1 | 323.0 | 0 | 0 | 100% Delayed Escape |
| **0.80** | 0.85 | 0.12 | 4 | 4 | 431.0 | 0 | 0 | 100% Delayed Escape |
| **0.80** | 0.98 | 0.02 | 8 | 8 | 495.5 | 0 | 0 | 100% Delayed Escape |
| **0.80** | 0.98 | 0.06 | 3 | 3 | 844.0 | 0 | 0 | 100% Delayed Escape |
| **1.20** | 0.98 | 0.02 | 8 | 8 | 353.5 | 0 | 0 | 100% Delayed Escape |
| **1.20** | 0.98 | 0.06 | 4 | 4 | 552.0 | 0 | 0 | 100% Delayed Escape |
| **1.20** | 0.98 | 0.12 | 1 | 0 | N/A | 1 | 0 | 100% Delayed Elimination (Step 702) |
| **Total** | — | — | **59** | **57 (96.6%)** | — | **2 (3.4%)** | **0 (0.0%)** | **Zero Genuine Containment** |

### 10.2 Scientific Verdict on Containment
- **Genuine Equilibrium Containment is Absent**: Not a single condition demonstrates genuine, permanent equilibrium containment. Every tested clone either crosses the 50% escape threshold (57/59 seeds) or goes extinct (2/59 seeds) by step 990.
- **Mechanism of Delayed Escape**: Under strict contact inhibition ($\gamma = 0.98$), mutant cells cannot divide into occupied interior sites; growth occurs solely by capturing border vacancies vacated by WT shedding. Because the mutant retains a proliferation advantage ($\Delta r > 0$), its net radial expansion velocity $dR/dt$ remains strictly positive, albeit small ($dR/dt \sim 0.01 - 0.05$ cells/step). Over hundreds of steps, this low velocity results in right-censoring at $T=300$.
- **Biological Consequence**: A minimal 2D contact-inhibition lattice without mechanical yield strain saturation, vertical 3D delamination, or active immune surveillance cannot permanently contain an oncogenic clone with a non-zero proliferation advantage. True lifelong containment observed in human skin (Martincorena et al., 2015) requires active physiological mechanisms beyond 2D contact inhibition alone.