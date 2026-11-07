import csv
import random
from typing import Dict, List, Tuple
from .model import EpithelialLattice, SimulationConfig

DEFAULT_SEEDS = tuple(10001 + i for i in range(20))

def find_contained_seeds_at_t300(
    csv_path: str = "reports/002-results.csv",
) -> List[Tuple[float, float, float, int, int]]:
    contained_conditions: List[Tuple[float, float, float]] = []
    with open(csv_path, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if int(row["contained_count"]) > 0:
                contained_conditions.append(
                    (float(row["delta_r"]), float(row["gamma"]), float(row["e_mut"]))
                )

    records: List[Tuple[float, float, float, int, int]] = []
    for dr, gm, em in contained_conditions:
        for seed in DEFAULT_SEEDS:
            rng = random.Random(seed)
            cfg = SimulationConfig(
                grid_size=32,
                max_steps=300,
                delta_r=dr,
                gamma=gm,
                e_mut=em,
            )
            sim = EpithelialLattice(cfg, rng)
            res = sim.run()
            if res.fate == "contained":
                records.append((dr, gm, em, seed, res.final_mutant_count))

    return records

def run_seed_to_horizon(
    dr: float,
    gm: float,
    em: float,
    seed: int,
    horizon: int = 1500,
) -> Dict[str, object]:
    rng = random.Random(seed)
    cfg = SimulationConfig(
        grid_size=32,
        max_steps=horizon,
        delta_r=dr,
        gamma=gm,
        e_mut=em,
    )
    sim = EpithelialLattice(cfg, rng)

    size_300 = 0
    size_750 = 0
    size_1500 = 0
    peak_count = 1
    final_step = horizon
    fate = "contained"

    for step in range(horizon):
        mut_count, _, mut_coords, wt_coords = sim.count_cells()
        if mut_count > peak_count:
            peak_count = mut_count

        if step == 300:
            size_300 = mut_count
        if step == 750:
            size_750 = mut_count

        if mut_count == 0:
            fate = "eliminated"
            final_step = step
            if step <= 300:
                size_300 = 0
            if step <= 750:
                size_750 = 0
            size_1500 = 0
            break

        if mut_count >= sim.escape_count:
            fate = "escapes"
            final_step = step
            if step <= 300:
                size_300 = mut_count
            if step <= 750:
                size_750 = mut_count
            size_1500 = mut_count
            break

        sim.step_death_and_extrusion(mut_coords, wt_coords)
        sim.step_proliferation()

    if fate == "contained":
        final_mut, _, _, _ = sim.count_cells()
        if final_mut > peak_count:
            peak_count = final_mut
        size_1500 = final_mut
        if size_300 == 0 and horizon >= 300:
            size_300 = final_mut
        if size_750 == 0 and horizon >= 750:
            size_750 = final_mut

        if final_mut == 0:
            fate = "eliminated"
        elif final_mut >= sim.escape_count:
            fate = "escapes"
        else:
            fate = "contained"

    return {
        "delta_r": dr,
        "gamma": gm,
        "e_mut": em,
        "seed": seed,
        "size_at_300": size_300,
        "size_at_750": size_750,
        "size_at_1500": size_1500,
        "resolved_fate_t1500": fate,
        "resolved_step": final_step,
        "peak_mutant_count": peak_count,
        "is_bounded_at_1500": 1 if fate == "contained" else 0,
    }

def execute_horizon_extension(
    input_csv: str = "reports/002-results.csv",
    output_csv: str = "reports/002-horizon-extension.csv",
    horizon: int = 1500,
) -> List[Dict[str, object]]:
    contained_seeds = find_contained_seeds_at_t300(input_csv)
    results: List[Dict[str, object]] = []

    fieldnames = [
        "delta_r",
        "gamma",
        "e_mut",
        "seed",
        "size_at_300",
        "size_at_750",
        "size_at_1500",
        "resolved_fate_t1500",
        "resolved_step",
        "peak_mutant_count",
        "is_bounded_at_1500",
    ]

    with open(output_csv, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for dr, gm, em, seed, _ in contained_seeds:
            rec = run_seed_to_horizon(dr, gm, em, seed, horizon=horizon)
            writer.writerow(rec)
            f.flush()
            results.append(rec)

    return results

if __name__ == "__main__":
    execute_horizon_extension()
