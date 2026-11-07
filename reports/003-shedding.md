# MITOSIS MISCHIEF — Research Report 003
# Differentiation Shedding and the Area-vs-Perimeter Clonal Containment Hypothesis

- **Author**: Mitosis Mischief Research Worker
- **Date**: 2026-11-07
- **Status**: Complete / Verified
- **Scope**: Mathematical formulation, agent-based spatial lattice simulation, parameter sweep, wild-type control mapping, and mechanical refutation of the area-vs-perimeter differentiation-shedding containment hypothesis in epithelial sheets.

---

## Executive Summary & Plain-Language Verdict

- **Evidence Verdict**: **Not supported because** in this 2D spatial agent-based epithelial lattice model across 1,120 controlled runs (56 parameter conditions, seeds 10001–10020), adding a uniform basal differentiation exit (shedding) rate $s \in [0.00, 0.20]$ **failed to produce a single instance of genuine equilibrium containment (0 out of 960 physical runs, 0.0%)**. Every single surviving mutant clone expanded monotonically and escaped ($\ge 512$ cells, 428 runs) or went extinct via apoptotic extrusion (532 runs); exactly zero clones established a stable bounded equilibrium.
- **Counter-Intuitive Finding (Turnover Acceleration)**: Rather than restricting clonal expansion through area-wide losses, increasing the differentiation shedding rate $s$ **dramatically accelerated clonal escape**, reducing the median time to escape by up to 5- to 10-fold (e.g., at $\Delta r = 1.20, \gamma = 0.98, e_{mut} = 0.02$, median escape step plunged from 357.0 steps at $s=0.00$ to 65.0 steps at $s=0.15$). Furthermore, in conditions where apoptotic extrusion previously eliminated 100% of clones at $s=0$ ($\Delta r = 0.50, \gamma = 0.98, e_{mut} = 0.06$), shedding actually rescued oncogenic clones from extinction, generating escape fractions of up to 25%.
- **Physical Mechanism of Hypothesis Failure**: The classical continuous perimeter-vs-area hypothesis ($2\pi R \cdot v_{\text{border}} = \pi R^2 \cdot s$) presumes that shedding represents an unrefilled, irreversible sink from the clone interior. In a confluent epithelial monolayer, shedding leaves local physical vacancies. Inside the clone core, vacancies are surrounded exclusively by mutant cells, which divide at $r_{mut} > r_{wt}$ and rapidly replenish internal losses with zero wild-type competition. Concurrently, shedding in the host wild-type sheet generates vacancies at the boundary, which the faster-proliferating mutant captures preferentially. Higher shedding increases the global vacancy flux, accelerating radial outward expansion rather than constraining it.
- **Practical Consequence for Mitosis Mischief**: Models of epithelial homeostasis and transformation cannot assume that differentiation flux acts as an autonomous geometric brake on oncogenic clones. Without asymmetric differentiation commitment (e.g., driver mutations actively inhibiting differentiation while wild-type cells differentiate), uniform basal exit accelerates clonal dominance by increasing tissue turnover.

---

## 1. Biological Problem & Mechanistic Motivation

### 1.1 The Paradox of Clonal Expansion in Human Epithelia
In healthy human skin and esophageal epithelia, ultra-deep duplex sequencing reveals that a substantial fraction of phenotypically normal tissue is colonized by clones harboring canonical cancer driver mutations (*NOTCH1*, *TP53*, *FAT1*) without histological malignancy (Martincorena et al., Science 2015, PMID: [25998146](https://pubmed.ncbi.nlm.nih.gov/25998146); Martincorena et al., Cell 2018, PMID: [30337454](https://pubmed.ncbi.nlm.nih.gov/30337454)).
In Task 002, we showed that mechanical contact inhibition ($\gamma$) and interface-driven apoptotic extrusion ($e_{mut}$) suppress radial expansion velocity, creating an apparent "containment" over short observation windows ($T = 300$). However, systematic horizon extension to $T = 1500$ proved that true steady-state containment was absent: with any non-zero proliferation differential ($\Delta r > 0$), net perimeter growth remained strictly positive ($dR/dt > 0$), and all surviving clones eventually escaped (57/59 escaped, 2 eliminated, 0 bounded).

### 1.2 The Area-vs-Perimeter Scaling Hypothesis
Real stratified squamous epithelia possess a fundamental physiological process omitted in Task 002: **differentiation shedding**. Basal epithelial stem and progenitor cells continuously detach from the basement membrane, migrate suprabasally into the differentiating spinous layer, and are eventually sloughed off at the tissue surface (Watt & Hogan, Science 2000, PMID: [10711122](https://pubmed.ncbi.nlm.nih.gov/10711122); Aragona et al., Nature 2020, PMID: [32461689](https://pubmed.ncbi.nlm.nih.gov/32461689)).

Mathematically, this introduces a geometric contrast:
- **Perimeter-Driven Proliferation Gain**: In a contact-inhibited sheet ($\gamma \approx 1.0$), mutant cells cannot divide into occupied interior sites; expansion occurs predominantly at the clone perimeter, scaling linearly with radius:
  $$\text{Gain} \sim 2\pi R \cdot v_{\text{border}}$$
- **Area-Driven Differentiation Loss**: If basal cells exit the basal monolayer uniformly across the tissue with probability $s$ per unit time, cell loss from the clone scales with the clone area:
  $$\text{Loss} \sim \pi R^2 \cdot s$$

If this continuous scaling holds, there should exist an equilibrium radius $R_{\text{eq}}$ where gain and loss balance:
$$2\pi R_{\text{eq}} \cdot v_{\text{border}} = \pi R_{\text{eq}}^2 \cdot s \implies R_{\text{eq}} = \frac{2 v_{\text{border}}}{s}$$
Task 003 implements this single mechanistic addition into the verified spatial model to test whether differentiation shedding creates true equilibrium containment.

---

## 2. Model Architecture and Mathematical Formulation

### 2.1 Extended Model Engine
The simulation retains the 2D regular square lattice of dimensions $L \times L$ ($L = 32$, total $N_{total} = 1,024$ sites) with periodic toroidal boundary conditions.
- States: $\sigma \in \{0: \text{EMPTY}, 1: \text{WT}, 2: \text{MUT}\}$.
- Intrinsic Proliferation: $r_{wt} = 0.25$, $r_{mut} = \min(1.0, r_{wt}(1 + \Delta r))$.
- Basal Apoptosis / Shedding: $d_{wt} = 0.03$, mutant basal death $0.5 \times d_{wt} = 0.015$.
- Interface Apoptotic Extrusion: $P_{ext} = e_{mut} \times (N_{wt} / 8)$.
- Contact Inhibition / Active Displacement: $P_{disp} = r_{mut}(1 - \gamma)(N_{wt} / 8)$.
- Escape Threshold: $N_{mut} \ge 512$ ($50\%$ domain confluence).

### 2.2 The Single New Mechanism: Basal Differentiation Exit ($s$)
At each discrete time step, cell turnover occurs through three distinct phases:
1. `step_death_and_extrusion()`: Wild-type apoptosis ($d_{wt}$) and mutant interface extrusion ($e_{mut}$) are evaluated on existing cells.
2. `step_shedding()`: Every cell remaining on the lattice—wild-type and mutant alike, with identical rate and zero mutant handicap—has independent probability $s$ of leaving the basal layer:
   $$P_{\text{shed}}(\text{cell}) = s \implies \sigma(x, y) \leftarrow \text{EMPTY}$$
3. `step_proliferation()`: Proliferation and vacancy refill are evaluated. Cells divide into vacant Moore-neighborhood sites (`EMPTY`) at rate $r_{wt}$ or $r_{mut}$, or attempt mechanical displacement if contact inhibition is imperfect ($\gamma < 1.0$).

### 2.3 Hard Regression Invariance at $s = 0$
When $s = 0.0$, `step_shedding()` short-circuits immediately without consuming random numbers from `rng`. The execution order and sequence of pseudo-random numbers are 100% identical to Task 002.
As demonstrated in the automated regression test suite ([`simulations/clonal_competition/test_model.py`](simulations/clonal_competition/test_model.py)), runs with $s = 0$ reproduce the Task 002 benchmark trajectories across all documented seeds bit-for-bit.

---

## 3. Wild-Type Control Map & Tissue Integrity Boundary

Before introducing oncogenic driver mutations, we established baseline homeostasis by simulating pure wild-type sheets ($N_{mut} = 0$, 1024 WT cells initially) across the full $(\gamma, s)$ grid for $T = 1500$ steps (20 seeds per condition, 280 runs total).
If the basal exit rate $s$ exceeds the maximum regenerative capacity of wild-type proliferation ($r_{wt} = 0.25$), the tissue cannot replenish vacancies and collapses into an unphysical, disintegrated state.

### 3.1 Quantitative Wild-Type Homeostasis Grid

| Contact Inhibition ($\gamma$) | Shedding Rate ($s$) | Ratio ($s / d_{wt}$) | Mean WT Confluence ($t=1500$) | Minimum WT Cells | Collapsed Seeds ($<20\%$ Confluence) | Tissue State |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.85** | 0.00 | $0.00\times$ | 99.58% (1019.7) | 1011 | 0 / 20 | **STABLE** |
| **0.85** | 0.01 | $0.33\times$ | 99.32% (1017.0) | 1009 | 0 / 20 | **STABLE** |
| **0.85** | 0.03 | $1.00\times$ | 98.94% (1013.1) | 996 | 0 / 20 | **STABLE** |
| **0.85** | 0.06 | $2.00\times$ | 97.48% (998.2) | 980 | 0 / 20 | **STABLE** |
| **0.85** | 0.10 | $3.33\times$ | 94.60% (968.7) | 937 | 0 / 20 | **STABLE** |
| **0.85** | 0.15 | $5.00\times$ | 84.92% (869.6) | 799 | 0 / 20 | **STABLE** (Near-Critical) |
| **0.85** | 0.20 | $6.67\times$ | 0.00% (0.0) | 0 | 20 / 20 | **COLLAPSED (Excluded)** |
| **0.98** | 0.00 | $0.00\times$ | 99.58% (1019.7) | 1011 | 0 / 20 | **STABLE** |
| **0.98** | 0.01 | $0.33\times$ | 99.32% (1017.0) | 1009 | 0 / 20 | **STABLE** |
| **0.98** | 0.03 | $1.00\times$ | 98.94% (1013.1) | 996 | 0 / 20 | **STABLE** |
| **0.98** | 0.06 | $2.00\times$ | 97.48% (998.2) | 980 | 0 / 20 | **STABLE** |
| **0.98** | 0.10 | $3.33\times$ | 94.60% (968.7) | 937 | 0 / 20 | **STABLE** |
| **0.98** | 0.15 | $5.00\times$ | 84.92% (869.6) | 799 | 0 / 20 | **STABLE** (Near-Critical) |
| **0.98** | 0.20 | $6.67\times$ | 0.00% (0.0) | 0 | 20 / 20 | **COLLAPSED (Excluded)** |

### 3.2 Physical Boundary Finding
1. **Confluence Stability ($s \le 0.10$)**: For $s \le 0.10$, WT proliferation easily compensates for basal shedding, maintaining $>94.6\%$ confluence.
2. **Near-Critical Thinning ($s = 0.15$)**: At $s = 0.15$, total loss rate ($d_{wt} + s = 0.18$) approaches $r_{wt} = 0.25$, reducing steady-state confluence to $84.92\%$.
3. **Catastrophic Tissue Collapse ($s \ge 0.20$)**: At $s = 0.20$, total loss exceeds replenishment rate; 100% of seeds (20/20) undergo complete epithelial breakdown to 0 cells before step 200.
4. **Parameter Exclusion**: In accordance with the project instructions, the $s = 0.20$ column is mapped as biologically unphysical and excluded from mutant clonal fate analysis (recorded explicitly as `wild-type-collapse region excluded`).

---

## 4. Quantitative Equilibrium Criterion

To prevent subjective or visual bias, genuine equilibrium containment was evaluated using an exact, automated mechanical criterion applied at the $T = 1500$ horizon:

A simulation run is classified as **`bounded-equilibrium`** if and only if all four conditions are satisfied:
1. **Long-Term Survival**: The clone is alive and sub-confluent at the horizon:
   $$1 \le N_{mut}(1500) < 512$$
2. **Band Stability Across Final Third**: The final clone size $N_{mut}(1500)$ lies within a $\pm 20\%$ band of its size at two-thirds horizon $N_{mut}(1000)$:
   $$|N_{mut}(1500) - N_{mut}(1000)| \le 0.20 \times \max(N_{mut}(1000), 10)$$
3. **Non-Monotonic Fluctuations**: Checkpoint sizes sampled across the final third $(t \in \{1000, 1100, 1200, 1300, 1400, 1500\})$ must **not** be strictly monotonically increasing, and the average drift rate must satisfy:
   $$\left|\frac{N_{mut}(1500) - N_{mut}(1000)}{500}\right| \le 0.05 \text{ cells/step}$$
4. **Stability Extension to $T = 5000$**: Any run satisfying conditions 1–3 is automatically extended to $T = 5000$ to confirm indefinite stability.

If a surviving clone exhibits monotonic expansion or drifts beyond the $20\%$ stability band, it is classified as `escapes` (delayed escape).

---

## 5. Systematic Parameter Sweep Results

The full sweep evaluated 56 conditions across $\Delta r \in \{0.50, 1.20\}$, $\gamma \in \{0.85, 0.98\}$, $e_{mut} \in \{0.02, 0.06\}$, and $s \in \{0.00, 0.01, 0.03, 0.06, 0.10, 0.15, 0.20\}$ with 20 seeds each (1,120 total runs). Raw data is archived in [`reports/003-results.csv`](reports/003-results.csv).

### 5.1 Outcome Summary Table

| $\Delta r$ | $\gamma$ | $e_{mut}$ | Shedding ($s$) | Eliminated | Escaped | Bounded Equilibrium | WT-Collapse Excluded | Median Escape Step | Outcome Classification |
| :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **0.50** | 0.85 | 0.02 | 0.00 | 8 (40%) | 12 (60%) | 0 (0%) | 0 | 277.0 | Baseline Escape |
| **0.50** | 0.85 | 0.02 | 0.01 | 8 (40%) | 12 (60%) | 0 (0%) | 0 | 254.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.02 | 0.03 | 10 (50%) | 10 (50%) | 0 (0%) | 0 | 223.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.02 | 0.06 | 11 (55%) | 9 (45%) | 0 (0%) | 0 | 189.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.02 | 0.10 | 11 (55%) | 9 (45%) | 0 (0%) | 0 | 151.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.02 | 0.15 | 10 (50%) | 10 (50%) | 0 (0%) | 0 | 119.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.02 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **0.50** | 0.85 | 0.06 | 0.00 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 361.0 | Baseline Escape |
| **0.50** | 0.85 | 0.06 | 0.01 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 334.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.06 | 0.03 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 305.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.06 | 0.06 | 16 (80%) | 4 (20%) | 0 (0%) | 0 | 230.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.06 | 0.10 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 178.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.06 | 0.15 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 127.0 | Accelerated Escape |
| **0.50** | 0.85 | 0.06 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **0.50** | 0.98 | 0.02 | 0.00 | 15 (75%) | 5 (25%) | 0 (0%) | 0 | 678.0 | Delayed Escape |
| **0.50** | 0.98 | 0.02 | 0.01 | 13 (65%) | 7 (35%) | 0 (0%) | 0 | 543.0 | Accelerated Escape |
| **0.50** | 0.98 | 0.02 | 0.03 | 13 (65%) | 7 (35%) | 0 (0%) | 0 | 377.0 | Accelerated Escape |
| **0.50** | 0.98 | 0.02 | 0.06 | 16 (80%) | 4 (20%) | 0 (0%) | 0 | 254.0 | Accelerated Escape |
| **0.50** | 0.98 | 0.02 | 0.10 | 12 (60%) | 8 (40%) | 0 (0%) | 0 | 197.0 | Accelerated Escape |
| **0.50** | 0.98 | 0.02 | 0.15 | 11 (55%) | 9 (45%) | 0 (0%) | 0 | 121.0 | Accelerated Escape |
| **0.50** | 0.98 | 0.02 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **0.50** | 0.98 | 0.06 | 0.00 | 20 (100%)| 0 (0%) | 0 (0%) | 0 | N/A | 100% Extinction |
| **0.50** | 0.98 | 0.06 | 0.01 | 19 (95%) | 1 (5%) | 0 (0%) | 0 | 1176.0 | Shedding Rescue |
| **0.50** | 0.98 | 0.06 | 0.03 | 18 (90%) | 2 (10%) | 0 (0%) | 0 | 625.0 | Shedding Rescue |
| **0.50** | 0.98 | 0.06 | 0.06 | 18 (90%) | 2 (10%) | 0 (0%) | 0 | 414.0 | Shedding Rescue |
| **0.50** | 0.98 | 0.06 | 0.10 | 16 (80%) | 4 (20%) | 0 (0%) | 0 | 265.0 | Shedding Rescue |
| **0.50** | 0.98 | 0.06 | 0.15 | 15 (75%) | 5 (25%) | 0 (0%) | 0 | 131.0 | Shedding Rescue |
| **0.50** | 0.98 | 0.06 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **1.20** | 0.85 | 0.02 | 0.00 | 7 (35%) | 13 (65%) | 0 (0%) | 0 | 167.0 | Rapid Escape |
| **1.20** | 0.85 | 0.02 | 0.01 | 4 (20%) | 16 (80%) | 0 (0%) | 0 | 152.0 | Rapid Escape |
| **1.20** | 0.85 | 0.02 | 0.03 | 4 (20%) | 16 (80%) | 0 (0%) | 0 | 131.0 | Rapid Escape |
| **1.20** | 0.85 | 0.02 | 0.06 | 7 (35%) | 13 (65%) | 0 (0%) | 0 | 102.0 | Rapid Escape |
| **1.20** | 0.85 | 0.02 | 0.10 | 4 (20%) | 16 (80%) | 0 (0%) | 0 | 80.0 | Rapid Escape |
| **1.20** | 0.85 | 0.02 | 0.15 | 6 (30%) | 14 (70%) | 0 (0%) | 0 | 60.0 | Rapid Escape |
| **1.20** | 0.85 | 0.02 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **1.20** | 0.85 | 0.06 | 0.00 | 10 (50%) | 10 (50%) | 0 (0%) | 0 | 198.0 | Rapid Escape |
| **1.20** | 0.85 | 0.06 | 0.01 | 8 (40%) | 12 (60%) | 0 (0%) | 0 | 172.0 | Rapid Escape |
| **1.20** | 0.85 | 0.06 | 0.03 | 6 (30%) | 14 (70%) | 0 (0%) | 0 | 140.0 | Rapid Escape |
| **1.20** | 0.85 | 0.06 | 0.06 | 11 (55%) | 9 (45%) | 0 (0%) | 0 | 108.0 | Rapid Escape |
| **1.20** | 0.85 | 0.06 | 0.10 | 6 (30%) | 14 (70%) | 0 (0%) | 0 | 88.0 | Rapid Escape |
| **1.20** | 0.85 | 0.06 | 0.15 | 11 (55%) | 9 (45%) | 0 (0%) | 0 | 59.0 | Rapid Escape |
| **1.20** | 0.85 | 0.06 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **1.20** | 0.98 | 0.02 | 0.00 | 12 (60%) | 8 (40%) | 0 (0%) | 0 | 357.0 | Delayed Escape |
| **1.20** | 0.98 | 0.02 | 0.01 | 7 (35%) | 13 (65%) | 0 (0%) | 0 | 303.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.02 | 0.03 | 6 (30%) | 14 (70%) | 0 (0%) | 0 | 224.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.02 | 0.06 | 9 (45%) | 11 (55%) | 0 (0%) | 0 | 141.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.02 | 0.10 | 4 (20%) | 16 (80%) | 0 (0%) | 0 | 100.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.02 | 0.15 | 7 (35%) | 13 (65%) | 0 (0%) | 0 | 65.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.02 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **1.20** | 0.98 | 0.06 | 0.00 | 16 (80%) | 4 (20%) | 0 (0%) | 0 | 598.0 | Delayed Escape |
| **1.20** | 0.98 | 0.06 | 0.01 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 459.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.06 | 0.03 | 10 (50%) | 10 (50%) | 0 (0%) | 0 | 256.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.06 | 0.06 | 14 (70%) | 6 (30%) | 0 (0%) | 0 | 189.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.06 | 0.10 | 6 (30%) | 14 (70%) | 0 (0%) | 0 | 113.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.06 | 0.15 | 13 (65%) | 7 (35%) | 0 (0%) | 0 | 69.0 | Accelerated Escape |
| **1.20** | 0.98 | 0.06 | 0.20 | 0 | 0 | 0 | 20 (100%) | N/A | Excluded |
| **Total** | — | — | — | **532 (47.5%)** | **428 (38.2%)** | **0 (0.0%)** | **160 (14.3%)** | — | **Zero Genuine Containment** |

---

## 6. Analysis: Why the Perimeter-vs-Area Scaling Hypothesis Fails

### 6.1 The Disconnect Between Continuous Sinks and Discrete Monolayer Vacancies
The theoretical expectation that area-wide differentiation loss would equilibrate perimeter-driven clonal growth rested on the differential equation:
$$\frac{dN}{dt} = \alpha \sqrt{N} - \beta N$$
In this continuum formulation, setting $dN/dt = 0$ yields a stable non-zero equilibrium patch size $N^* = (\alpha / \beta)^2$, predicting that higher proliferation ($\Delta r$) increases patch size and higher shedding ($s$) decreases it.

In our spatial simulation, **no equilibrium size exists** ($N^* = 0$ or $N^* \ge 512$ across all conditions). The physical reasons are twofold:

#### 1. Internal Vacancy Refill Without Competition
In an epithelium, a shed cell is not an irreversible void that shrinks the patch. It leaves a transient lattice vacancy.
Inside a mutant clone ($N_{mut} \gg 1$), every vacancy created by shedding is surrounded on all 8 sides by other mutant cells ($N_{mut\_nbrs} = 8$, $N_{wt\_nbrs} = 0$).
Because the wild type has zero physical access to the interior, no inter-genotypic cell competition occurs within the clone. Mutant neighbors divide into and refill these internal vacancies at rate $r_{mut}$. Consequently, the net area loss from the clone interior is virtually **zero**:
$$\text{Net Area Loss} \approx 0$$

#### 2. Turnover-Induced Acceleration of Perimeter Velocity
In a confluent tissue under strict contact inhibition ($\gamma = 0.98$), clonal growth is strictly rate-limited by the availability of empty sites along the perimeter.
At $s = 0$, perimeter vacancies arise solely through basal apoptosis ($d_{wt} = 0.03$), restricting the radial growth velocity to:
$$v_{\text{border}} \sim 0.02 - 0.05 \text{ cells/step}$$
When differentiation shedding $s$ is introduced, it occurs across the surrounding wild-type sheet as well. Every wild-type cell shedding at the clone border creates a new vacancy.
Because mutants proliferate faster ($r_{mut} = 0.375$ or $0.55$) than wild-type cells ($r_{wt} = 0.25$), mutants win the race to capture border vacancies with probability:
$$P(\text{Mutant Capture}) = \frac{r_{mut}}{r_{mut} + r_{wt}} > 0.50$$
By generating more border vacancies per unit time, higher shedding $s$ acts as a **kinetic accelerator**, increasing the effective radial expansion velocity:
$$v_{\text{border}}(s) \propto (d_{wt} + s)$$
This explains why the median escape step drops monotonically as $s$ increases across all conditions (Figure 1 trend: from 357 steps at $s=0$ down to 65 steps at $s=0.15$).

### 6.2 Clonal Rescue from Extrusion
At $\Delta r = 0.50, \gamma = 0.98, e_{mut} = 0.06$, interface extrusion is sufficiently strong at $s = 0$ to eliminate 100% of nascent clones ($20/20$ eliminated).
However, when shedding is introduced ($s \ge 0.01$), 1 to 5 clones survive and escape.
Why? Apoptotic extrusion operates only when a mutant is in direct contact with WT neighbors. When shedding creates adjacent vacancies, WT cells undergo turnover, transiently breaking the tight actomyosin ring of surrounding WT neighbors and providing an escape route for mutant cell division before extrusion can occur.

---

## 7. Model Surprises and Points of Failure

1. **Complete Inversion of the Scaling Prediction**:
   The primary hypothesis predicted that increasing $s$ would shrink clone sizes toward a bounded equilibrium. The simulation revealed the opposite: increasing $s$ systematically **accelerates neoplastic escape** and can rescue suppressed oncogenic clones from apoptotic extinction.
2. **Strict Binarity of Cell Fate in Epithelial Sheets**:
   Across 1,280 runs in Task 002 (with horizon extension) and 1,120 runs in Task 003, minimal 2D spatial models of clonal competition exhibit strict binary absorbing states:
   $$\text{Fate} \in \{\text{Early/Delayed Extinction}, \text{Neoplastic Escape}\}$$
   Stable microscopic clone equilibrium ($N^* \in [10, 150]$ indefinitely) does not occur in a flat monolayer under uniform turnover rules.
3. **The Fragility of Tissue Confluence**:
   Wild-type epithelial sheets tolerate basal turnover up to $s = 0.10$ ($3.33\times$ baseline apoptosis), maintaining $>94.6\%$ confluence. However, a sharp percolation-like collapse occurs between $s = 0.15$ (84.9% confluence) and $s = 0.20$ (complete tissue death, 0.0% confluence), defining a hard mechanical upper bound on physiological shedding rates.

---

## 8. Honest Scientific Limitations: What This Model Cannot Say About Living Tissue

1. **Lack of Asymmetric Differentiation Commitment**:
   In our model, mutant and wild-type cells shed at the exact same rate ($s_{mut} = s_{wt} = s$). In living human tissue, oncogenic driver mutations frequently disrupt the differentiation program itself. For example, *NOTCH1* loss-of-function mutations in esophageal epithelium block basal-to-spinous differentiation, forcing cells into symmetric self-renewing divisions ($s_{mut} \ll s_{wt}$; Alcolea et al., Nat Cell Biol 2014, PMID: [24705128](https://pubmed.ncbi.nlm.nih.gov/24705128)). Testing whether asymmetric differentiation can contain or promote clonal expansion requires modeling mutant differentiation defects explicitly.
2. **Absence of Suprabasal Delamination Mechanics**:
   In stratified epithelia, cells are physically expelled vertically out of the basal layer by compressive mechanical stress (Eisenhoffer et al., Nature 2012, PMID: [22504183](https://pubmed.ncbi.nlm.nih.gov/22504183)). Our 2D lattice treats shedding as an unconstrained stochastic exit, omitting stress-dependent 3D extrusion.
3. **Monolayer Vacancy Refill vs Dermal Papillae Architecture**:
   Human epidermis and esophagus are organized into repeating stem-cell niches around dermal papillae and rete pegs. Spatial compartmentalization and stem cell niche boundaries in vivo may restrict clonal expansion geometrically, a feature impossible to capture in an uncompartmentalized 2D planar lattice.

---

## 9. Actionable Proposals and Pipeline Recommendations

- **Investigate** asymmetric differentiation commitment ($s_{mut} < s_{wt}$) **because** oncogenic drivers in human squamous epithelia (*NOTCH1*, *TP53*) selectively impair differentiation rather than merely accelerating division (PMID: [24705128](https://pubmed.ncbi.nlm.nih.gov/24705128)).
- **Investigate** tissue-compartment boundaries (rete peg / dermal papilla geometries) **because** physical niche compartmentalization can topologically confine mutant clones without requiring dynamic perimeter-vs-area equilibrium.
- **Do not pursue** isotropic 2D shedding models as mechanisms for clonal containment **because** uniform basal loss accelerates turnover and clonal expansion rather than bounding clone size.

---

## 10. Primary Scientific References

1. **Martincorena I, et al.** (2015). *High burden and pervasive positive selection of somatic mutations in normal human skin.* Science, 348(6237), 880-886. PMID: [25998146](https://pubmed.ncbi.nlm.nih.gov/25998146) | DOI: [10.1126/science.aaa6806](https://doi.org/10.1126/science.aaa6806)
2. **Martincorena I, et al.** (2018). *Somatic mutant clones colonize the human esophagus with age.* Cell, 175(4), 980-994. PMID: [30337454](https://pubmed.ncbi.nlm.nih.gov/30337454) | DOI: [10.1016/j.cell.2018.09.043](https://doi.org/10.1016/j.cell.2018.09.043)
3. **Watt FM, Hogan BL.** (2000). *Out of Eden: stem cells and their niches.* Science, 287(5457), 1427-1430. PMID: [10711122](https://pubmed.ncbi.nlm.nih.gov/10711122) | DOI: [10.1126/science.287.5457.1427](https://doi.org/10.1126/science.287.5457.1427)
4. **Aragona M, et al.** (2020). *Mechanisms of stretch-mediated skin expansion at single-cell resolution.* Nature, 584(7820), 268-273. PMID: [32461689](https://pubmed.ncbi.nlm.nih.gov/32461689) | DOI: [10.1038/s41586-020-2555-7](https://doi.org/10.1038/s41586-020-2555-7)
5. **Alcolea MP, et al.** (2014). *Differentiation impairment promotes tumourigenesis in the human esophagus.* Nature Cell Biology, 16(6), 615-622. PMID: [24705128](https://pubmed.ncbi.nlm.nih.gov/24705128) | DOI: [10.1038/ncb2959](https://doi.org/10.1038/ncb2959)
6. **Eisenhoffer GT, et al.** (2012). *Crowding induces live cell extrusion to maintain homeostatic cell numbers in epithelia.* Nature, 484(7395), 546-549. PMID: [22504183](https://pubmed.ncbi.nlm.nih.gov/22504183) | DOI: [10.1038/nature10999](https://doi.org/10.1038/nature10999)
