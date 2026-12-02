# fifi_SIPNET

Active-subspace MCMC for calibrating the SIPNET land surface model, compared against full MCMC.
Built on [arob5/lsm-active-subspace](https://github.com/arob5/lsm-active-subspace).

## The question

Calibrating SIPNET means finding which parameter values are consistent with the Harvard Forest
flux data. MCMC does this, but needs many thousands of model runs. The data only inform a few
*combinations* of parameters, so this project:

1. runs **EKI** (ensemble Kalman inversion), a cheap gradient-free method, to find those directions
   (the active subspace),
2. runs **MCMC only in those directions**,
3. compares the result with an exact reference posterior, with **EKI alone**, and with **full MCMC on
   the same budget** of model runs.

## Progress so far

[`progress_toy_active_subspace.ipynb`](progress_toy_active_subspace.ipynb):
the toy problem (a simplified SIPNET in JAX, 14 parameters, real Harvard Forest data), 3 seeds
per method.

| Method | Model runs | Mean marginal W1 vs reference (lower is better) |
|---|---|---|
| Active-subspace MCMC | ~6,600 | **0.16** |
| EKI alone | 600 | 0.27 |
| Full MCMC, same budget | 6,600 | 0.49 |

With 7 active directions out of 14, active-subspace MCMC is the most accurate at a fixed budget.
Next step: the same comparison on real SIPNET (`harvard_forest_small`, 10 parameters).

## Running the notebook

The notebook uses the `lsmas` package from `lsm-active-subspace`, which needs to be cloned next to
this repository:

```bash
git clone https://github.com/arob5/lsm-active-subspace.git
git clone https://github.com/feixuxu/fifi_SIPNET.git
cd fifi_SIPNET
uv init --python 3.12 --bare
uv add --editable ../lsm-active-subspace jupyterlab ipykernel
uv run jupyter lab progress_toy_active_subspace.ipynb
```

A full run takes about 10 minutes. The saved outputs are already in the notebook.
