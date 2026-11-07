# Spatial Lattice Model of Epithelial Clonal Competition

This directory contains a minimal 2D spatial agent-based lattice model of homeostatic clonal competition and cellular transformation tipping points in an epithelial cell sheet, written in pure Python (Python standard library only).

## Scientific Background

In healthy human epithelia, deep sequencing studies demonstrate pervasive colonization by clones harboring oncogenic driver mutations (e.g., *NOTCH1*, *TP53*, *PIK3CA*) without progression to invasive cancer (Martincorena et al., Science 2015, PMID: 25998146). Epithelial tissue architecture, contact inhibition, and active cell competition (Epithelial Defense Against Cancer / EDAC; Hogan et al., Nat Cell Biol 2009; Norman et al., Curr Biol 2018) establish a homeostatic barrier against clonal expansion. This model investigates the quantitative tipping boundary between three distinct clonal fates:
1. **Elimination**: The mutant clone is eradicated by surrounding wild-type (WT) tissue ($N_{mut} \to 0$).
2. **Containment**: The mutant clone persists bounded as a stable or slowly drifting microscopic patch without overgrowing the tissue patch ($0 < N_{mut} < N_{escape}$ at $T_{max}$).
3. **Escape**: The mutant clone overcomes tissue constraints and undergoes unbounded expansion ($N_{mut} \ge 0.5 \times L^2$).

## Model Parameters

The fate of a single driver-mutated clone introduced at the center of a confluent WT lattice ($L \times L$) is governed by three primary parameters:
1. `delta_r` ($\Delta r$): Proliferation rate differential relative to wild-type ($r_{mut} = r_{wt} \times (1 + \Delta r)$).
2. `gamma` ($\gamma$): Contact-inhibition strength ($\gamma \in [0.0, 1.0]$). When $\gamma = 1.0$, contact inhibition is strict and cells only divide into adjacent vacancies. When $\gamma < 1.0$, mutant cells can overcome contact inhibition and displace adjacent wild-type neighbors with probability $r_{mut} \times (1 - \gamma) \times (N_{wt} / 8)$.
3. `e_mut` ($e_{mut}$): Local apoptotic extrusion rate per WT contact. At each time step, a mutant cell undergoes extrusion with hazard $P_{ext} = e_{mut} \times (N_{wt} / 8)$, leaving an empty site.

## Exact Seed Set and Provenance

- **Python Version**: Python 3.11.6 (standard library only; zero third-party dependencies).
- **Exact Seed Set**: 20 fixed pseudo-random generator seeds per condition:
  `10001, 10002, 10003, 10004, 10005, 10006, 10007, 10008, 10009, 10010, 10011, 10012, 10013, 10014, 10015, 10016, 10017, 10018, 10019, 10020`.
- **Parameter Grid**:
  - `delta_r` $\in \{0.20, 0.50, 0.80, 1.20\}$ (4 levels)
  - `gamma` $\in \{0.30, 0.60, 0.85, 0.98\}$ (4 levels)
  - `e_mut` $\in \{0.02, 0.06, 0.12, 0.25\}$ (4 levels)
  - Total conditions: $4 \times 4 \times 4 = 64$ conditions
  - Total runs: $64 \times 20 = 1,280$ individual stochastic simulations.
- **Fixed System Parameters**:
  - Grid size: $L = 32$ ($1,024$ sites)
  - Max simulation steps: $T_{max} = 300$
  - WT division rate: $r_{wt} = 0.25$
  - WT turnover / shedding rate: $d_{wt} = 0.03$
  - Escape threshold: $50\%$ of lattice ($512$ cells)

## Directory Structure

- `__init__.py`: Package entry point exposing core classes (`EpithelialLattice`, `SimulationConfig`, `SimulationResult`).
- `model.py`: Core 2D agent-based lattice simulation engine with cell-cell contact evaluation, apoptotic extrusion, and density-dependent proliferation.
- `experiment.py`: Bounded parameter sweep orchestrator that runs the 64 conditions across the 20 seeds and outputs results to CSV.
- `test_model.py`: Executable unit test suite verifying WT homeostasis, extreme parameter regimes (guaranteed escape, guaranteed elimination), and seed determinism.
- `verify_rule_zero.py`: AST and tokenizer validation tool ensuring zero comments, docstrings, or standalone string expressions exist in any code file.
- `README.md`: This documentation.

## How to Run

### 1. Verify Codebase Integrity (Rule Zero Check)
To verify that all Python source files strictly comply with Rule Zero (0 comments, 0 docstrings):
```bash
python simulations/clonal_competition/verify_rule_zero.py simulations/clonal_competition
```

### 2. Run the Unit Test Suite
To verify model mechanics, homeostatic baseline, and deterministic reproducibility:
```bash
python -m simulations.clonal_competition.test_model
```

### 3. Run the Full Experiment Sweep
To execute the complete 64-condition parameter sweep (1,280 runs) and generate the results CSV:
```bash
python -m simulations.clonal_competition.experiment --output-csv reports/002-results.csv --grid-size 32 --max-steps 300
```
