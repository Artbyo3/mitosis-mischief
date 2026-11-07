from dataclasses import dataclass
import random
from typing import List, Tuple

EMPTY = 0
WT = 1
MUT = 2

NEIGHBOR_OFFSETS = (
    (-1, -1), (-1, 0), (-1, 1),
    (0, -1),           (0, 1),
    (1, -1),  (1, 0),  (1, 1),
)

@dataclass(frozen=True)
class SimulationConfig:
    grid_size: int = 32
    max_steps: int = 300
    r_wt: float = 0.25
    d_wt: float = 0.03
    delta_r: float = 0.5
    gamma: float = 0.85
    e_mut: float = 0.06
    escape_threshold: float = 0.5
    s: float = 0.0
    init_mutant: bool = True

@dataclass(frozen=True)
class SimulationResult:
    fate: str
    steps_run: int
    final_mutant_count: int
    final_mutant_fraction: float
    peak_mutant_count: int

class EpithelialLattice:
    def __init__(self, config: SimulationConfig, rng: random.Random) -> None:
        self.config = config
        self.rng = rng
        self.size = config.grid_size
        self.total_cells = self.size * self.size
        self.grid = [[WT for _ in range(self.size)] for _ in range(self.size)]
        if self.config.init_mutant:
            center = self.size // 2
            self.grid[center][center] = MUT
        self.r_mut = min(1.0, config.r_wt * (1.0 + config.delta_r))
        self.escape_count = int(self.total_cells * config.escape_threshold)

    def count_cells(self) -> Tuple[int, int, List[Tuple[int, int]], List[Tuple[int, int]]]:
        mutant_count = 0
        wt_count = 0
        mutant_coords: List[Tuple[int, int]] = []
        wt_coords: List[Tuple[int, int]] = []
        for r in range(self.size):
            row = self.grid[r]
            for c in range(self.size):
                val = row[c]
                if val == MUT:
                    mutant_count += 1
                    mutant_coords.append((r, c))
                elif val == WT:
                    wt_count += 1
                    wt_coords.append((r, c))
        return mutant_count, wt_count, mutant_coords, wt_coords

    def step_death_and_extrusion(self, mutant_coords: List[Tuple[int, int]], wt_coords: List[Tuple[int, int]]) -> None:
        for r, c in wt_coords:
            if self.rng.random() < self.config.d_wt:
                self.grid[r][c] = EMPTY

        mutant_basal_death = self.config.d_wt * 0.5
        for r, c in mutant_coords:
            wt_neighbors = 0
            for dr, dc in NEIGHBOR_OFFSETS:
                nr = (r + dr) % self.size
                nc = (c + dc) % self.size
                if self.grid[nr][nc] == WT:
                    wt_neighbors += 1
            extrusion_prob = self.config.e_mut * (wt_neighbors / 8.0)
            if self.rng.random() < extrusion_prob or self.rng.random() < mutant_basal_death:
                self.grid[r][c] = EMPTY

    def step_shedding(self) -> None:
        if self.config.s <= 0.0:
            return
        for r in range(self.size):
            for c in range(self.size):
                if self.grid[r][c] != EMPTY and self.rng.random() < self.config.s:
                    self.grid[r][c] = EMPTY

    def step_proliferation(self) -> None:
        coords = [(r, c) for r in range(self.size) for c in range(self.size)]
        self.rng.shuffle(coords)

        for r, c in coords:
            val = self.grid[r][c]
            if val == EMPTY:
                continue

            empty_neighbors: List[Tuple[int, int]] = []
            wt_neighbors: List[Tuple[int, int]] = []
            for dr, dc in NEIGHBOR_OFFSETS:
                nr = (r + dr) % self.size
                nc = (c + dc) % self.size
                nval = self.grid[nr][nc]
                if nval == EMPTY:
                    empty_neighbors.append((nr, nc))
                elif nval == WT:
                    wt_neighbors.append((nr, nc))

            if val == WT:
                if empty_neighbors and self.rng.random() < self.config.r_wt:
                    target_r, target_c = self.rng.choice(empty_neighbors)
                    self.grid[target_r][target_c] = WT
            elif val == MUT:
                if empty_neighbors:
                    if self.rng.random() < self.r_mut:
                        target_r, target_c = self.rng.choice(empty_neighbors)
                        self.grid[target_r][target_c] = MUT
                elif wt_neighbors:
                    displacement_prob = self.r_mut * (1.0 - self.config.gamma) * (len(wt_neighbors) / 8.0)
                    if self.rng.random() < displacement_prob:
                        target_r, target_c = self.rng.choice(wt_neighbors)
                        self.grid[target_r][target_c] = MUT

    def run(self) -> SimulationResult:
        peak_count = 1
        for step in range(self.config.max_steps):
            mutant_count, _, mutant_coords, wt_coords = self.count_cells()
            if mutant_count > peak_count:
                peak_count = mutant_count

            if mutant_count == 0:
                return SimulationResult(
                    fate="eliminated",
                    steps_run=step,
                    final_mutant_count=0,
                    final_mutant_fraction=0.0,
                    peak_mutant_count=peak_count,
                )

            if mutant_count >= self.escape_count:
                return SimulationResult(
                    fate="escapes",
                    steps_run=step,
                    final_mutant_count=mutant_count,
                    final_mutant_fraction=mutant_count / self.total_cells,
                    peak_mutant_count=peak_count,
                )

            self.step_death_and_extrusion(mutant_coords, wt_coords)
            self.step_shedding()
            self.step_proliferation()

        final_count, _, _, _ = self.count_cells()
        if final_count > peak_count:
            peak_count = final_count
        final_fraction = final_count / self.total_cells

        if final_count == 0:
            fate = "eliminated"
        elif final_count >= self.escape_count:
            fate = "escapes"
        else:
            fate = "contained"

        return SimulationResult(
            fate=fate,
            steps_run=self.config.max_steps,
            final_mutant_count=final_count,
            final_mutant_fraction=final_fraction,
            peak_mutant_count=peak_count,
        )
