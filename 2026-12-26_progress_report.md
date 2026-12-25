# fifi_SIPNET

Active-subspace MCMC for calibrating the SIPNET, compared against full MCMC.
Built on [arob5/lsm-active-subspace](https://github.com/arob5/lsm-active-subspace).

## Question

Calibrating SIPNET: finding which parameter values are consistent with the Harvard Forest
flux data. This project:

1. runs **EKI** (ensemble Kalman inversion), a gradient-free method, to find the active subspace,
2. runs **MCMC in select directions**,
3. compares the result with a reference posterior using full MCMC, with **EKI alone**, and with **full MCMC on
   the same budget** of model runs.

## Progress so far

[`2026-12-02_toy_progress.ipynb`](2026-12-02_toy_progress.ipynb):
toy problem (simplified SIPNET, 14 parameters, Harvard Forest data), 3 seeds per method.

| Method | Model runs | Mean marginal W1 vs reference (lower is better) |
|---|---|---|
| Active-subspace MCMC | ~6,600 | **0.16** |
| EKI alone | 600 | 0.27 |
| Full MCMC, same budget | 6,600 | 0.49 |

With 7/14 active directions, active-subspace MCMC is the most accurate at a fixed budget.

### Real SIPNET (`harvard_forest_small`, 10 parameters), seeds 1, 2 and 3

Run with [`run_sipnet_comparison.py`](run_sipnet_comparison.py) on 2026-12-08 (seed 1),
2026-12-09 (seed 2) and 2026-12-26 (seed 3); scored against the stored MCMC reference posterior.
Results are in [`results/`](results/) (`METHOD_SEED.npz`).

| Method | SIPNET runs, seed 1 | SIPNET runs, seed 2 | SIPNET runs, seed 3 | Time, seed 1 | Time, seed 2 | Time, seed 3 | Mean marginal W1, seed 1 | Mean marginal W1, seed 2 | Mean marginal W1, seed 3 | Mean marginal W1, average of seeds (lower is better) | Mean marginal W1, sd of seeds | 90% interval coverage, seed 1 | 90% interval coverage, seed 2 | 90% interval coverage, seed 3 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Active-subspace MCMC | 6,604 | 6,704 | 6,704 | 43 min | 46 min | 48 min | 0.117 | 0.120 | 0.142 | **0.126** | 0.014 | 0.90 | 0.91 | 0.91 |
| Full MCMC, same budget | 6,604 | 6,604 | 6,604 | 43 min | 45 min | 47 min | 0.275 | 0.300 | 0.297 | 0.290 | 0.013 | 0.84 | 0.90 | 0.89 |
| EKI alone | 600 | 700 | 700 | 4 min | 7 min | 7 min | 0.391 | 0.315 | 0.306 | 0.338 | 0.047 | 0.86 | 0.88 | 0.88 |

- **The toy problem results are consistent with results using real SIPNET (3 seeds done):** with the
  same budget, AS MCMC is 2.3× closer to the reference than full MCMC, and its 90%
  intervals have the right coverage on all three seeds. Its worst seed (0.142) is still better than
  full MCMC's best (0.275).
- **6/10 directions on all three seeds** (chosen by the rank rule in Andrew's repo).
- **Most active parameters:** photosynthetic capacity, then half-saturation light,
  leaf-on growth, soil water-holding capacity, respiration share and soil respiration flux

![Mean marginal W1 for each method, toy vs real SIPNET](figures/toy_vs_sipnet_3seeds.png)

Active-subspace MCMC is the most accurate on both problems.

### How the scores and the rank are defined

**Mean marginal W1.** For each parameter, the 1-Wasserstein ("earth mover's") distance between the
method's histogram and the reference's, divided by the reference's standard deviation for that
parameter, then averaged over the parameters. 0 for identical distributions, picks up any
mismatch in center, width or shape; 0.1 means off by about a tenth of the true uncertainty.

**90% interval coverage.** For each parameter, take the method's central 90% interval (its 5th to
95th percentile) and count the share of the reference's draws that fall inside it; average over the
parameters. The ideal is 0.90. Below 0.90 means overconfident, above means too cautious.

**Number of active directions (rank).** The smallest number of directions whose discarded
eigenvalues sum to at most ½. On SIPNET (seed 1) the eigenvalues were 35.7, 7.0, 5.8, 1.8, 0.99, 0.26,
0.23, 0.08, 0.04, 0.03: keeping 6 discards 0.38, keeping 5 would discard 0.64, so the rule keeps 6.
The rule comes from theory: Zahm et al. (2022) bound the error (in KL divergence) from ignoring
directions by about half the sum of the discarded eigenvalues, so capping the discarded sum caps how
wrong the reduced problem can be.

## Next steps
1. Better subspace estimation (a quadratic fit)
2. All 46 parameters (`harvard_forest`), once the 10-parameter results are solid.
3. Changing budget, or changing the number of preserved parameters
