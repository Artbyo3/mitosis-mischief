import concurrent.futures
import csv
import os
import random
import sys
import time
from typing import Dict, List, Tuple

from .model import EMPTY, MUT, WT, EpithelialLattice, SimulationConfig

DEFAULT_SEEDS = tuple(10001 + i for i in range(20))
SWEEP_GAMMAS = (0.85, 0.98)
SWEEP_DELTA_RS = (0.50, 1.20)
SWEEP_E_MUTS = (0.02, 0.06)
SWEEP_S_VALUES = (0.00, 0.01, 0.03, 0.06, 0.10, 0.15, 0.20)

def evaluate_equilibrium(
    alive_1500: bool,
    size_1000: int,
    size_1100: int,
    size_1200: int,
    size_1300: int,
    size_1400: int,
    size_1500: int,
    escape_threshold: int = 512,
) -> bool:
    if not alive_1500 or size_1500 >= escape_threshold or size_1500 <= 0:
        return False

    base_ref = max(size_1000, 10)
    band_diff = abs(size_1500 - size_1000)
    if band_diff > 0.20 * base_ref:
        return False

    series = (size_1000, size_1100, size_1200, size_1300, size_1400, size_1500)
    monotone_increasing = True
    for idx in range(len(series) - 1):
        if series[idx + 1] <= series[idx]:
            monotone_increasing = False
            break

    if monotone_increasing:
        return False

    slope = abs(size_1500 - size_1000) / 500.0
    if slope > 0.05:
        return False

    return True

def run_wt_control(
    s_val: float,
    gamma_val: float,
    seed: int,
    steps: int = 1500,
    grid_size: int = 32,
) -> Dict[str, object]:
    rng = random.Random(seed)
    cfg = SimulationConfig(
        grid_size=grid_size,
        max_steps=steps,
        r_wt=0.25,
        d_wt=0.03,
        gamma=gamma_val,
        s=s_val,
        init_mutant=False,
    )
    sim = EpithelialLattice(cfg, rng)
    total_sites = grid_size * grid_size

    for step in range(steps):
        _, wt_count, _, wt_coords = sim.count_cells()
        if wt_count == 0:
            return {
                "s": s_val,
                "gamma": gamma_val,
                "seed": seed,
                "final_wt": 0,
                "final_fraction": 0.0,
                "collapsed": True,
                "collapse_step": step,
            }
        sim.step_death_and_extrusion([], wt_coords)
        sim.step_shedding()
        sim.step_proliferation()

    final_mut, final_wt, _, _ = sim.count_cells()
    final_fraction = final_wt / total_sites
    collapsed = final_fraction < 0.20
    return {
        "s": s_val,
        "gamma": gamma_val,
        "seed": seed,
        "final_wt": final_wt,
        "final_fraction": final_fraction,
        "collapsed": collapsed,
        "collapse_step": -1 if not collapsed else steps,
    }

def run_mutant_simulation(
    dr: float,
    gm: float,
    em: float,
    s_val: float,
    seed: int,
    is_wt_collapsed: bool,
    horizon: int = 1500,
    stability_horizon: int = 5000,
) -> Dict[str, object]:
    if is_wt_collapsed:
        return {
            "delta_r": dr,
            "gamma": gm,
            "e_mut": em,
            "s": s_val,
            "seed": seed,
            "fate": "wild-type-collapse region excluded",
            "resolved_step": 0,
            "size_300": 0,
            "size_750": 0,
            "size_1000": 0,
            "size_1250": 0,
            "size_1500": 0,
            "peak_mutant_count": 0,
            "size_3000": 0,
            "size_5000": 0,
            "stability_fate": "excluded",
        }

    rng = random.Random(seed)
    cfg = SimulationConfig(
        grid_size=32,
        max_steps=horizon,
        r_wt=0.25,
        d_wt=0.03,
        delta_r=dr,
        gamma=gm,
        e_mut=em,
        s=s_val,
        init_mutant=True,
    )
    sim = EpithelialLattice(cfg, rng)

    size_300 = 0
    size_750 = 0
    size_1000 = 0
    size_1100 = 0
    size_1200 = 0
    size_1300 = 0
    size_1400 = 0
    size_1500 = 0
    peak_count = 1
    resolved_step = horizon
    fate = "bounded-equilibrium"

    for step in range(horizon):
        mut_count, _, mut_coords, wt_coords = sim.count_cells()
        if mut_count > peak_count:
            peak_count = mut_count

        if step == 300:
            size_300 = mut_count
        elif step == 750:
            size_750 = mut_count
        elif step == 1000:
            size_1000 = mut_count
        elif step == 1100:
            size_1100 = mut_count
        elif step == 1200:
            size_1200 = mut_count
        elif step == 1300:
            size_1300 = mut_count
        elif step == 1400:
            size_1400 = mut_count

        if mut_count == 0:
            fate = "eliminated"
            resolved_step = step
            break

        if mut_count >= sim.escape_count:
            fate = "escapes"
            resolved_step = step
            break

        sim.step_death_and_extrusion(mut_coords, wt_coords)
        sim.step_shedding()
        sim.step_proliferation()

    if fate == "bounded-equilibrium":
        final_mut, _, _, _ = sim.count_cells()
        if final_mut > peak_count:
            peak_count = final_mut
        size_1500 = final_mut
        if final_mut == 0:
            fate = "eliminated"
            resolved_step = horizon
        elif final_mut >= sim.escape_count:
            fate = "escapes"
            resolved_step = horizon
        else:
            is_equil = evaluate_equilibrium(
                alive_1500=True,
                size_1000=size_1000,
                size_1100=size_1100,
                size_1200=size_1200,
                size_1300=size_1300,
                size_1400=size_1400,
                size_1500=size_1500,
                escape_threshold=sim.escape_count,
            )
            if is_equil:
                fate = "bounded-equilibrium"
            else:
                fate = "escapes"
                resolved_step = horizon
    else:
        if resolved_step <= 300:
            size_300 = mut_count
        if resolved_step <= 750:
            size_750 = mut_count
        if resolved_step <= 1000:
            size_1000 = mut_count
        if resolved_step <= 1250:
            size_1250 = mut_count
        size_1500 = mut_count

    size_3000 = 0
    size_5000 = 0
    stability_fate = fate

    if fate == "bounded-equilibrium":
        for step in range(horizon, stability_horizon):
            mut_count, _, mut_coords, wt_coords = sim.count_cells()
            if mut_count > peak_count:
                peak_count = mut_count

            if step == 3000:
                size_3000 = mut_count

            if mut_count == 0:
                stability_fate = "eliminated"
                break
            if mut_count >= sim.escape_count:
                stability_fate = "escapes"
                break

            sim.step_death_and_extrusion(mut_coords, wt_coords)
            sim.step_shedding()
            sim.step_proliferation()

        if stability_fate == "bounded-equilibrium":
            end_mut, _, _, _ = sim.count_cells()
            if end_mut > peak_count:
                peak_count = end_mut
            size_5000 = end_mut
            if end_mut == 0:
                stability_fate = "eliminated"
            elif end_mut >= sim.escape_count:
                stability_fate = "escapes"

    return {
        "delta_r": dr,
        "gamma": gm,
        "e_mut": em,
        "s": s_val,
        "seed": seed,
        "fate": fate,
        "resolved_step": resolved_step,
        "size_300": size_300,
        "size_750": size_750,
        "size_1000": size_1000,
        "size_1250": size_1250,
        "size_1500": size_1500,
        "peak_mutant_count": peak_count,
        "size_3000": size_3000,
        "size_5000": size_5000,
        "stability_fate": stability_fate,
    }

def _wt_worker(args: Tuple[float, float, int]) -> Dict[str, object]:
    s, gm, sd = args
    return run_wt_control(s, gm, sd)

def _mutant_worker(args: Tuple[float, float, float, float, int, bool]) -> Dict[str, object]:
    dr, gm, em, s, sd, is_collapsed = args
    return run_mutant_simulation(dr, gm, em, s, sd, is_collapsed)

def execute_shedding_experiment(
    output_csv: str = "reports/003-results.csv",
) -> Dict[str, object]:
    start_time = time.time()
    num_workers = min(16, os.cpu_count() or 4)

    wt_tasks: List[Tuple[float, float, int]] = []
    for gm in SWEEP_GAMMAS:
        for s in SWEEP_S_VALUES:
            for sd in DEFAULT_SEEDS:
                wt_tasks.append((s, gm, sd))

    with concurrent.futures.ProcessPoolExecutor(max_workers=num_workers) as executor:
        wt_results = list(executor.map(_wt_worker, wt_tasks))

    wt_grouped: Dict[Tuple[float, float], List[Dict[str, object]]] = {}
    for r in wt_results:
        key = (float(r["gamma"]), float(r["s"]))
        if key not in wt_grouped:
            wt_grouped[key] = []
        wt_grouped[key].append(r)

    wt_map: Dict[Tuple[float, float], bool] = {}
    wt_summaries: List[Dict[str, object]] = []

    for gm in SWEEP_GAMMAS:
        for s in SWEEP_S_VALUES:
            group = wt_grouped[(gm, s)]
            collapsed_count = sum(1 for item in group if item["collapsed"])
            fractions = [float(item["final_fraction"]) for item in group]
            mean_fraction = sum(fractions) / len(fractions)
            is_collapsed = (collapsed_count >= 10) or (mean_fraction < 0.20)
            wt_map[(gm, s)] = is_collapsed
            wt_summaries.append({
                "gamma": gm,
                "s": s,
                "mean_fraction": mean_fraction,
                "collapsed_seeds": collapsed_count,
                "is_collapsed": is_collapsed,
            })
            sys.stdout.write(
                f"[WT-CONTROL] gm={gm:.2f} s={s:.2f} | mean_confluence={mean_fraction:.2%} "
                f"collapsed={collapsed_count}/20 -> {'EXCLUDED' if is_collapsed else 'STABLE'}\\n"
            )
            sys.stdout.flush()

    mutant_tasks: List[Tuple[float, float, float, float, int, bool]] = []
    task_order: List[Tuple[float, float, float, float, int]] = []
    for dr in SWEEP_DELTA_RS:
        for gm in SWEEP_GAMMAS:
            for em in SWEEP_E_MUTS:
                for s in SWEEP_S_VALUES:
                    is_unphysical = wt_map[(gm, s)]
                    for seed in DEFAULT_SEEDS:
                        mutant_tasks.append((dr, gm, em, s, seed, is_unphysical))
                        task_order.append((dr, gm, em, s, seed))

    with concurrent.futures.ProcessPoolExecutor(max_workers=num_workers) as executor:
        results = list(executor.map(_mutant_worker, mutant_tasks))

    fieldnames = [
        "delta_r",
        "gamma",
        "e_mut",
        "s",
        "seed",
        "fate",
        "resolved_step",
        "size_300",
        "size_750",
        "size_1000",
        "size_1250",
        "size_1500",
        "peak_mutant_count",
        "size_3000",
        "size_5000",
        "stability_fate",
    ]

    with open(output_csv, mode="w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in results:
            writer.writerow(row)

    elapsed = time.time() - start_time
    sys.stdout.write(f"Completed Task 003 full sweep ({len(results)} runs) in {elapsed:.1f}s\\n")
    sys.stdout.flush()

    return {
        "wt_summaries": wt_summaries,
        "results": results,
    }

if __name__ == "__main__":
    out_file = sys.argv[1] if len(sys.argv) > 1 else "reports/003-results.csv"
    execute_shedding_experiment(out_file)
