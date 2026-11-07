# Visual Figures: Clonal Competition and Tipping Points

- `phase_map_dr_0.20.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=0.20 (condition slice from reports/002-results.csv).
- `phase_map_dr_0.50.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=0.50 (condition slice from reports/002-results.csv).
- `phase_map_dr_0.80.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=0.80 (condition slice from reports/002-results.csv).
- `phase_map_dr_1.20.svg` (and `.png`): Heatmap of escaped fraction across contact inhibition gamma and extrusion e_mut for proliferation advantage dr=1.20 (condition slice from reports/002-results.csv).
- `snapshot_strip_elimination.svg` (and `.png`): Horizontal 4-frame lattice strip (steps 0, 3, 8, 15) showing early single-clone apoptotic extrusion; gamma=0.98, e_mut=0.25, dr=1.20, seed 10001.
- `snapshot_strip_containment.svg` (and `.png`): Horizontal 4-frame lattice strip (steps 0, 50, 150, 300; mutant counts: 1, 9, 60, 319) showing delayed clonal expansion under strict contact inhibition; gamma=0.98, e_mut=0.02, dr=1.20, seed 10002; right-censored at step 300 before escaping at step 361.
- `snapshot_strip_escape.svg` (and `.png`): Horizontal 4-frame lattice strip (steps 0, 15, 30, 46) showing runaway displacement and tissue takeover; gamma=0.30, e_mut=0.02, dr=1.20, seed 10001.
- `animation_containment.gif`: 151-frame animated loop showing delayed clonal expansion and radial growth retardation under strict contact inhibition (gamma=0.98, e_mut=0.02, dr=1.20, seed 10002); right-censored at step 300 before resolving to escape at step 361.
- `animation_escape.gif`: 47-frame animated loop of rapid neoplastic expansion overcoming boundary constraints; gamma=0.30, e_mut=0.02, dr=1.20, seed 10001.

### Color Legend
- Blue (`#4A90E2`): Wild-Type epithelial cells (WT)
- Red (`#E74C3C`): Driver-mutated epithelial cells (MUT)
- Dark Slate (`#2C3E50`): Empty vacancies cleared by extrusion or turnover