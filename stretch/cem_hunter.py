"""ST2: budgeted Cross-Entropy Method failure hunter for the simulator."""
from __future__ import annotations

import numpy as np

PARAMS = ((1.0, 2.8), (1.0, 4.0), (0.0, 0.8))  # v_init, gap_cut, extra_delay_s


def failure_score(result: dict) -> float:
    """Higher is worse: collision dominates, then low TTC if supplied."""
    if bool(result.get("collided", False)): return 2.0
    ttc = result.get("min_ttc", float("inf"))
    return 1.0 if float(ttc) < 0.4 else 0.0


def _scenario(point: np.ndarray) -> dict:
    return {"v_init": float(point[0]), "t_cut": 2.0, "gap_cut": float(point[1]), "v_lead": 0.05}


def cem_hunt(run_episode_fn, *, planner: str = "PercMLP_plus", budget: int = 120, seed: int = 28, population: int = 24, elite_frac: float = .25, iterations: int = 5, bounds=PARAMS) -> dict:
    """Search the bounded parameter space without exceeding ``budget`` calls."""
    if budget <= 0: raise ValueError("budget must be positive")
    rng = np.random.default_rng(seed); mean = np.array([(a+b)/2 for a,b in bounds]); std = np.array([(b-a)/2 for a,b in bounds])
    best = None; calls = 0; history = []
    while calls < budget:
        n = min(population, budget-calls)
        points = np.clip(rng.normal(mean, std, (n, 3)), [a for a,b in bounds], [b for a,b in bounds])
        scored = []
        for point in points:
            result = run_episode_fn(planner, _scenario(point), extra_delay_s=float(point[2])); score = failure_score(result); calls += 1
            scored.append((score, point, result))
            if best is None or score > best[0] or (score == best[0] and point[1] < best[1][1]): best = (score, point.copy(), result)
        scored.sort(key=lambda x: (-x[0], x[1][1]))
        elite = np.array([x[1] for x in scored[:max(1, int(n*elite_frac))]])
        mean, std = elite.mean(axis=0), np.maximum(elite.std(axis=0), np.array([.03, .03, .01]))
        history.append({"calls": calls, "best_score": scored[0][0], "mean": mean.tolist(), "std": std.tolist()})
        if calls >= budget: break
    return {"planner": planner, "calls": calls, "best_score": best[0], "best_point": {"v_init": float(best[1][0]), "gap_cut": float(best[1][1]), "extra_delay_s": float(best[1][2])}, "best_result": best[2], "history": history}


def monte_carlo_hunt(run_episode_fn, *, planner: str = "PercMLP_plus", budget: int = 120, seed: int = 28, bounds=PARAMS) -> dict:
    rng = np.random.default_rng(seed); best = None
    for _ in range(budget):
        point = np.array([rng.uniform(a,b) for a,b in bounds]); result = run_episode_fn(planner, _scenario(point), extra_delay_s=float(point[2])); score = failure_score(result)
        if best is None or score > best[0]: best = (score, point, result)
    return {"planner": planner, "calls": budget, "best_score": best[0], "best_point": dict(zip(("v_init","gap_cut","extra_delay_s"), map(float,best[1]))), "best_result": best[2]}
