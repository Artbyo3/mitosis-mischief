import random
from .model import EpithelialLattice, SimulationConfig

def test_homeostasis_without_mutant() -> None:
    rng = random.Random(101)
    config = SimulationConfig(
        grid_size=16,
        max_steps=50,
        r_wt=0.25,
        d_wt=0.03,
        delta_r=0.0,
        gamma=1.0,
        e_mut=1.0,
    )
    sim = EpithelialLattice(config, rng)
    sim.grid[8][8] = 1
    for _ in range(50):
        mut_count, wt_count, mut_coords, wt_coords = sim.count_cells()
        sim.step_death_and_extrusion(mut_coords, wt_coords)
        sim.step_proliferation()
    final_mut, final_wt, _, _ = sim.count_cells()
    assert final_mut == 0
    assert final_wt > 0.8 * (16 * 16)

def test_extreme_escape() -> None:
    rng = random.Random(202)
    config = SimulationConfig(
        grid_size=16,
        max_steps=100,
        r_wt=0.3,
        d_wt=0.01,
        delta_r=1.5,
        gamma=0.0,
        e_mut=0.0,
        escape_threshold=0.5,
    )
    sim = EpithelialLattice(config, rng)
    res = sim.run()
    assert res.fate == "escapes"
    assert res.final_mutant_fraction >= 0.5

def test_extreme_elimination() -> None:
    rng = random.Random(303)
    config = SimulationConfig(
        grid_size=16,
        max_steps=50,
        r_wt=0.2,
        d_wt=0.05,
        delta_r=0.0,
        gamma=1.0,
        e_mut=0.9,
    )
    sim = EpithelialLattice(config, rng)
    res = sim.run()
    assert res.fate == "eliminated"
    assert res.final_mutant_count == 0

def test_seed_determinism() -> None:
    config = SimulationConfig(
        grid_size=16,
        max_steps=50,
        delta_r=0.5,
        gamma=0.7,
        e_mut=0.1,
    )
    rng1 = random.Random(404)
    sim1 = EpithelialLattice(config, rng1)
    res1 = sim1.run()

    rng2 = random.Random(404)
    sim2 = EpithelialLattice(config, rng2)
    res2 = sim2.run()

    assert res1.fate == res2.fate
    assert res1.steps_run == res2.steps_run
    assert res1.final_mutant_count == res2.final_mutant_count

def test_s0_regression() -> None:
    conditions = [
        (0.2, 0.3, 0.02, 3, 0, 17),
        (0.5, 0.85, 0.06, 14, 6, 0),
        (1.2, 0.98, 0.02, 12, 8, 0),
    ]
    for dr, gm, em, exp_elim, exp_cont, exp_esc in conditions:
        outcomes = {"eliminated": 0, "contained": 0, "escapes": 0}
        for seed in range(10001, 10021):
            cfg = SimulationConfig(
                grid_size=32,
                max_steps=300,
                delta_r=dr,
                gamma=gm,
                e_mut=em,
                s=0.0,
            )
            sim = EpithelialLattice(cfg, random.Random(seed))
            res = sim.run()
            outcomes[res.fate] += 1
        assert outcomes["eliminated"] == exp_elim
        assert outcomes["contained"] == exp_cont
        assert outcomes["escapes"] == exp_esc

def run_all_tests() -> bool:
    test_homeostasis_without_mutant()
    test_extreme_escape()
    test_extreme_elimination()
    test_seed_determinism()
    test_s0_regression()
    return True

if __name__ == "__main__":
    success = run_all_tests()
    if success:
        print("All tests passed.")
