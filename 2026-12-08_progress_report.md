# fifi_SIPNET

Active-subspace MCMC for calibrating the SIPNET land surface model, compared against full MCMC.
Built on [arob5/lsm-active-subspace](https://github.com/arob5/lsm-active-subspace).

## Question

Calibrating SIPNET: we are finding which parameter values are consistent with the Harvard Forest
flux data. MCMC does this, but needs many thousands of model runs. The data only inform a few
*combinations* of parameters, so this project:

1. runs **EKI** (ensemble Kalman inversion), a cheap gradient-free method, to find those directions
   (the active subspace),
2. runs **MCMC only in those directions**,
3. compares the result with an exact reference posterior, with **EKI alone**, and with **full MCMC on
   the same budget** of model runs.

## Progress so far

[`2026-12-02_toy_progress.ipynb`](2026-12-02_toy_progress.ipynb):
the toy problem (a simplified SIPNET in JAX, 14 parameters, real Harvard Forest data), 3 seeds
per method.

| Method | Model runs | Mean marginal W1 vs reference (lower is better) |
|---|---|---|
| Active-subspace MCMC | ~6,600 | **0.16** |
| EKI alone | 600 | 0.27 |
| Full MCMC, same budget | 6,600 | 0.49 |

With 7 active directions out of 14, active-subspace MCMC is the most accurate at a fixed budget.

### Real SIPNET (`harvard_forest_small`, 10 parameters), seed 1

Run with [`run_sipnet_comparison.py`](run_sipnet_comparison.py) on 2026-12-08; scored against the
stored MCMC reference posterior. Results are in [`results/`](results/) (`METHOD_1.npz`).

| Method | SIPNET runs | Time | Mean marginal W1 (lower is better) | 90% interval coverage |
|---|---|---|---|---|
| Active-subspace MCMC | 6,604 | 43 min | **0.117** | 0.90 |
| Full MCMC, same budget | 6,604 | 43 min | 0.275 | 0.84 |
| EKI alone | 600 | 4 min | 0.391 | 0.86 |

- **The toy result holds on real SIPNET:** at the same budget, active-subspace MCMC is about 2.4×
  closer to the reference than full MCMC, and its 90% intervals have the right coverage.
- **6 active directions out of 10** (chosen by the repo's rank rule, below). They capture 99.7% of
  the reference posterior's information; the largest principal angle to the reference subspace is 15°.
- **Most active parameters:** photosynthetic capacity (by far), then half-saturation light,
  leaf-on growth, soil water-holding capacity, respiration share and soil respiration flux —
  the uptake, water and respiration groups of the repo's design 03.
- **Caveat:** one seed so far.

![Mean marginal W1 for each method, toy vs real SIPNET](figures/toy_vs_sipnet_w1.png)

Active-subspace MCMC is the most accurate on both problems. Full MCMC and EKI alone swap places:
full MCMC does better on real SIPNET (10 parameters to explore instead of 14, with the same budget),
and EKI alone does worse (real SIPNET is more nonlinear than the toy). Drawn by
[`make_figure_toy_vs_sipnet.py`](make_figure_toy_vs_sipnet.py); toy bars are means over 3 seeds,
SIPNET bars one seed.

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
eigenvalues sum to at most ½. On SIPNET the eigenvalues were 35.7, 7.0, 5.8, 1.8, 0.99, 0.26,
0.23, 0.08, 0.04, 0.03: keeping 6 discards 0.38, keeping 5 would discard 0.64, so the rule keeps 6.
The rule comes from theory: Zahm et al. (2022) bound the error (in KL divergence) from ignoring
directions by about half the sum of the discarded eigenvalues, so capping the discarded sum caps how
wrong the reduced problem can be. Caveat: the repo's design 03 notes that the estimated eigenvalues
come out about 40% low, so the rule may keep slightly too few directions.

## Next steps

1. Seeds 2 and 3 of the real-SIPNET comparison, to confirm the seed-1 result.
2. Budget sweep: error against number of SIPNET runs for each method.
3. Better subspace estimation (e.g. a quadratic fit pooling the EKI runs, in progress), and how
   many directions to keep.
4. Separate the error sources: MCMC on the reference subspace at the same budget.
5. All 46 parameters (`harvard_forest`), once the 10-parameter results are solid.
