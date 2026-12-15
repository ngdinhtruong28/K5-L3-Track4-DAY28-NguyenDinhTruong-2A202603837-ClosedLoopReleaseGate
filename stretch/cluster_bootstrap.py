"""ST1: compare naive frame bootstrap with scene-cluster bootstrap."""
from __future__ import annotations

import numpy as np


def _percentile_ci(values: np.ndarray, alpha: float) -> tuple[float, float]:
    return float(np.quantile(values, alpha / 2)), float(np.quantile(values, 1 - alpha / 2))


def frame_bootstrap_ci(success: np.ndarray, n_boot: int = 4000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    """Naive iid bootstrap, resampling individual episodes."""
    x = np.asarray(success, dtype=float).ravel()
    if x.size == 0 or n_boot <= 0: raise ValueError("success and n_boot must be non-empty/positive")
    rng = np.random.default_rng(seed)
    means = np.mean(x[rng.integers(0, x.size, (n_boot, x.size))], axis=1)
    return _percentile_ci(means, alpha)


def scene_cluster_bootstrap_ci(success: np.ndarray, cluster_ids: np.ndarray, n_boot: int = 4000, seed: int = 0, alpha: float = 0.05) -> tuple[float, float]:
    """Cluster bootstrap: sample whole scenes with replacement."""
    x, ids = np.asarray(success, dtype=float).ravel(), np.asarray(cluster_ids).ravel()
    if x.size == 0 or x.size != ids.size or n_boot <= 0: raise ValueError("invalid inputs")
    uniq = np.unique(ids); groups = [x[ids == u] for u in uniq]
    rng = np.random.default_rng(seed); means = np.empty(n_boot)
    for b in range(n_boot):
        chosen = rng.integers(0, len(groups), len(groups))
        means[b] = np.mean(np.concatenate([groups[i] for i in chosen]))
    return _percentile_ci(means, alpha)


def compare_bootstraps(success: np.ndarray, cluster_ids: np.ndarray, **kwargs) -> dict:
    frame = frame_bootstrap_ci(success, **kwargs)
    cluster = scene_cluster_bootstrap_ci(success, cluster_ids, **kwargs)
    return {"frame_ci": list(frame), "scene_cluster_ci": list(cluster), "frame_width": frame[1]-frame[0], "scene_cluster_width": cluster[1]-cluster[0], "wider_cluster_ci": (cluster[1]-cluster[0]) >= (frame[1]-frame[0])}


if __name__ == "__main__":
    rng = np.random.default_rng(28)
    cluster_ids = np.repeat(np.arange(15), 4)
    success = np.repeat(rng.binomial(1, np.linspace(.55, .98, 15)), 4)
    print(compare_bootstraps(success, cluster_ids))
