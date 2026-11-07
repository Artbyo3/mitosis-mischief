import argparse
import csv
import random
import sys
import time
from typing import Dict, List

from .model import EpithelialLattice, SimulationConfig

DEFAULT_DELTA_R_VALUES = (0.2, 0.5, 0.8, 1.2)
DEFAULT_GAMMA_VALUES = (0.3, 0.6, 0.85, 0.98)
DEFAULT_E_MUT_VALUES = (0.02, 0.06, 0.12, 0.25)
DEFAULT_SEEDS = tuple(10001 + i for i in range(20))

def run_parameter_condition(
    grid_size: int,
    max_steps: int,
    r_wt: float,
    d_wt: float,
    delta_r: float,
    gamma: float,
    e_mut: float,
    seeds: List[int],
) -> Dict[str, object]:
    outcomes = {"eliminated": 0, "contained": 0, "escapes": 0}
    final_fractions: List[float] = []
    peak_counts: List[int] = []
    steps_list: List[int] = []

    for seed in seeds:
        rng = random.Random(seed)
        config = SimulationConfig(
            grid_size=grid_size,
            max_steps=max_steps,
            r_wt=r_wt,
            d_wt=d_wt,
            delta_r=delta_r,
            gamma=gamma,
            e_mut=e_mut,
            escape_threshold=0.5,
        )
        sim = EpithelialLattice(config, rng)
        res = sim.run()
        outcomes[res.fate] = outcomes.get(res.fate, 0) + 1
        final_fractions.append(res.final_mutant_fraction)
        peak_counts.append(res.peak_mutant_count)
        steps_list.append(res.steps_run)

    total_runs = len(seeds)
    return {
        "grid_size": grid_size,
        "max_steps": max_steps,
        "r_wt": r_wt,
        "d_wt": d_wt,
        "delta_r": delta_r,
        "gamma": gamma,
        "e_mut": e_mut,
        "seed_count": total_runs,
        "eliminated_count": outcomes["eliminated"],
        "contained_count": outcomes["contained"],
        "escaped_count": outcomes["escapes"],
        "eliminated_fraction": outcomes["eliminated"] / total_runs,
        "contained_fraction": outcomes["contained"] / total_runs,
        "escaped_fraction": outcomes["escapes"] / total_runs,
        "mean_final_mutant_fraction": sum(final_fractions) / total_runs,
        "mean_peak_mutant_count": sum(peak_counts) / total_runs,
        "mean_steps_run": sum(steps_list) / total_runs,
    }

def run_experiment_sweep(
    output_csv_path: str,
    grid_size: int = 32,
    max_steps: int = 300,
    r_wt: float = 0.25,
    d_wt: float = 0.03,
    delta_r_values: tuple = DEFAULT_DELTA_R_VALUES,
    gamma_values: tuple = DEFAULT_GAMMA_VALUES,
    e_mut_values: tuple = DEFAULT_E_MUT_VALUES,
    seeds: tuple = DEFAULT_SEEDS,
) -> List[Dict[str, object]]:
    start_time = time.time()
    results: List[Dict[str, object]] = []
    total_conditions = len(delta_r_values) * len(gamma_values) * len(e_mut_values)
    current_index = 0

    csv_headers = [
        "grid_size",
        "max_steps",
        "r_wt",
        "d_wt",
        "delta_r",
        "gamma",
        "e_mut",
        "seed_count",
        "eliminated_count",
        "contained_count",
        "escaped_count",
        "eliminated_fraction",
        "contained_fraction",
        "escaped_fraction",
        "mean_final_mutant_fraction",
        "mean_peak_mutant_count",
        "mean_steps_run",
    ]

    with open(output_csv_path, mode="w", newline="", encoding="utf-8") as csv_file:
        writer = csv.DictWriter(csv_file, fieldnames=csv_headers)
        writer.writeheader()

        for dr in delta_r_values:
            for gm in gamma_values:
                for em in e_mut_values:
                    current_index += 1
                    condition_summary = run_parameter_condition(
                        grid_size=grid_size,
                        max_steps=max_steps,
                        r_wt=r_wt,
                        d_wt=d_wt,
                        delta_r=dr,
                        gamma=gm,
                        e_mut=em,
                        seeds=list(seeds),
                    )
                    writer.writerow(condition_summary)
                    csv_file.flush()
                    results.append(condition_summary)

                    sys.stdout.write(
                        f"[{current_index}/{total_conditions}] dr={dr:.2f} gm={gm:.2f} em={em:.2f} | "
                        f"elim={condition_summary['eliminated_fraction']:.2f} "
                        f"cont={condition_summary['contained_fraction']:.2f} "
                        f"esc={condition_summary['escaped_fraction']:.2f}\n"
                    )
                    sys.stdout.flush()

    elapsed = time.time() - start_time
    sys.stdout.write(f"Completed {total_conditions} conditions ({total_conditions * len(seeds)} runs) in {elapsed:.1f}s\n")
    sys.stdout.flush()
    return results

def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-csv", type=str, default="reports/002-results.csv")
    parser.add_argument("--grid-size", type=int, default=32)
    parser.add_argument("--max-steps", type=int, default=300)
    parser.add_argument("--r-wt", type=float, default=0.25)
    parser.add_argument("--d-wt", type=float, default=0.03)
    args = parser.parse_args()

    run_experiment_sweep(
        output_csv_path=args.output_csv,
        grid_size=args.grid_size,
        max_steps=args.max_steps,
        r_wt=args.r_wt,
        d_wt=args.d_wt,
    )

if __name__ == "__main__":
    main()
