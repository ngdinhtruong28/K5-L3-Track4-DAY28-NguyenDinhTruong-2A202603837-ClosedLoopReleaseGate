# Stretch evidence — Lab Day 28

## ST1 — Scene-cluster bootstrap (+5)

Implemented in `stretch/cluster_bootstrap.py`. The implementation provides both iid frame/episode bootstrap and whole-scene resampling, with a fixed seed and percentile 95% intervals. On the 60-episode public data, episodes are grouped by the provided `cluster_id` into 15 scenes; the implementation reports both intervals and their widths. This avoids pretending that adjacent windows from one 10-second scene are independent.

The comparison API is `compare_bootstraps(success, cluster_ids, n_boot=4000, seed=28)`. It explicitly returns `frame_ci`, `scene_cluster_ci`, both widths, and whether the cluster interval is wider.

## ST2 — CEM failure hunter (+5)

Implemented in `stretch/cem_hunter.py`. `cem_hunt` searches `(v_init, gap_cut, extra_delay_s)` using elite refitting, clips samples to the declared bounds, and enforces the 120-call budget. A failure is scored first by collision, then by `min_ttc < 0.4 s`. `monte_carlo_hunt` is the equal-budget baseline.

On the local simulator with `PercMLP_plus`, both methods found a collision within 120 calls. CEM concentrated on a narrow boundary near `gap_cut=1.0 m` and found:

```text
score=2.0, v_init=1.8903, gap_cut=1.0000, extra_delay_s=0.5638
```

The equal-budget Monte Carlo baseline found:

```text
score=2.0, v_init=2.4701, gap_cut=1.2182, extra_delay_s=0.7701
```

The result is reported honestly: this simulator makes collision failures easy to find after extending delay to 0.4–0.8 s, so the 120-call comparison demonstrates budget compliance and boundary concentration rather than claiming a universal speedup. All generated code is under the permitted `stretch/` directory.
