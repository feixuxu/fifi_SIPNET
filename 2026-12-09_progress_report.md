# fifi_SIPNET

Active-subspace MCMC for calibrating the SIPNET land surface model, compared against full MCMC.
Built on [arob5/lsm-active-subspace](https://github.com/arob5/lsm-active-subspace).

## Question

Calibrating SIPNET: finding which parameter values are consistent with the Harvard Forest
flux data. This project:

1. runs **EKI** (ensemble Kalman inversion), a cheap gradient-free method, to find the active subspace,
2. runs **MCMC in select directions**,
3. compares the result with a reference posterior using full MCMC, with **EKI alone**, and with **full MCMC on
   the same budget** of model runs.

## Progress so far

[`2026-12-02_toy_progress.ipynb`](2026-12-02_toy_progress.ipynb):
the toy problem (a simplified SIPNET, 14 parameters, real Harvard Forest data), 3 seeds
per method.

| Method | Model runs | Mean marginal W1 vs reference (lower is better) |
|---|---|---|
| Active-subspace MCMC | ~6,600 | **0.16** |
| EKI alone | 600 | 0.27 |
| Full MCMC, same budget | 6,600 | 0.49 |

With 7 active directions out of 14, active-subspace MCMC is the most accurate at a fixed budget.

### Real SIPNET (`harvard_forest_small`, 10 parameters), seeds 1 and 2

Run with [`run_sipnet_comparison.py`](run_sipnet_comparison.py) on 2026-12-08 (seed 1) and
2026-12-09 (seed 2); scored against the stored MCMC reference posterior. Results are in
[`results/`](results/) (`METHOD_SEED.npz`).

| Method | SIPNET runs, seed 1 | SIPNET runs, seed 2 | Time, seed 1 | Time, seed 2 | Mean marginal W1, seed 1 | Mean marginal W1, seed 2 | Mean marginal W1, average of seeds (lower is better) | 90% interval coverage, seed 1 | 90% interval coverage, seed 2 |
|---|---|---|---|---|---|---|---|---|---|
| Active-subspace MCMC | 6,604 | 6,704 | 43 min | 46 min | 0.117 | 0.120 | **0.119** | 0.90 | 0.91 |
| Full MCMC, same budget | 6,604 | 6,604 | 43 min | 45 min | 0.275 | 0.300 | 0.288 | 0.84 | 0.90 |
| EKI alone | 600 | 700 | 4 min | 7 min | 0.391 | 0.315 | 0.353 | 0.86 | 0.88 |

- **The toy problem results are consistent with results using real SIPNET (2 seeds done):** at the
  same budget, active-subspace MCMC is about 2.4× closer to the reference than full MCMC, and its 90%
  intervals have the right coverage on both seeds. It is also the most consistent method: its score
  moved by 0.003 between seeds.
- **6/10 directions on both seeds** (chosen by the rank rule in Andrew's repo). They capture 99.7%
  (seed 1) and 99.5% (seed 2) of the information that the reference's best 6 directions capture;
  the largest principal angle between them is 15° (seed 1) and 48° (seed 2). The larger angle is in
  the sixth, weakest direction, which is why the captured information barely changes.
- **Most active parameters:** photosynthetic capacity, then half-saturation light,
  leaf-on growth, soil water-holding capacity, respiration share and soil respiration flux

![Mean marginal W1 for each method, toy vs real SIPNET](figures/toy_vs_sipnet_results.png)

Active-subspace MCMC is the most accurate on both problems. Full MCMC and EKI alone swap places:
full MCMC does better on real SIPNET (10 parameters to explore instead of 14, with the same budget),
and EKI alone does worse (real SIPNET is more nonlinear than the toy). Drawn by
[`make_figure_toy_vs_sipnet.py`](make_figure_toy_vs_sipnet.py); toy bars are means over 3 seeds;
real SIPNET has one bar per seed (seed 1 red, seed 2 green and hatched).

### How the scores and the rank are defined

**Mean marginal W1.** For each parameter, the 1-Wasserstein ("earth mover's") distance between the
method's histogram and the reference's, divided by the reference's standard deviation for that
parameter, then averaged over the parameters. It is 0 for identical distributions and picks up any
mismatch in center, width or shape; 0.1 means off by about a tenth of the true uncertainty. About
0.04 is the floor that finite samples give even for a perfect method.

**90% interval coverage.** For each parameter, take the method's central 90% interval (its 5th to
95th percentile) and count the share of the reference's draws that fall inside it; average over the
parameters. The ideal is 0.90. Below 0.90 means overconfident (intervals too narrow or off-center);
above means too cautious (intervals too wide).

**Number of active directions (rank).** The smallest number of directions whose discarded
eigenvalues sum to at most ½. On SIPNET (seed 1) the eigenvalues were 35.7, 7.0, 5.8, 1.8, 0.99, 0.26,
0.23, 0.08, 0.04, 0.03: keeping 6 discards 0.38, keeping 5 would discard 0.64, so the rule keeps 6.
The rule comes from theory: Zahm et al. (2022) bound the error (in KL divergence) from ignoring
directions by about half the sum of the discarded eigenvalues, so capping the discarded sum caps how
wrong the reduced problem can be.

## Next steps
1. Seed 3 of the real-SIPNET comparison.
2. Budget sweep: error against number of SIPNET runs for each method.
3. Better subspace estimation (e.g. a quadratic fit pooling the EKI runs, in progress), and how
   many directions to keep.
4. Separate the error sources: MCMC on the reference subspace at the same budget.
5. All 46 parameters (`harvard_forest`), once the 10-parameter results are solid.
