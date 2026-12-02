"""Run one method on real SIPNET (harvard_forest_small, 10 parameters) and save its result.

Usage, from this folder, with lsm-active-subspace cloned next to it:

    uv run --project ../lsm-active-subspace python run_sipnet_comparison.py METHOD SEED

METHOD is one of:
    as    active-subspace MCMC (EKI + MCMC on the active directions), ~6,600 SIPNET runs
    eki   EKI alone, ~600 SIPNET runs
    rwmh  full MCMC on all 10 parameters with the same budget, 6,604 SIPNET runs

Each run saves results/METHOD_SEED.npz and prints its score (lower is better; ~0.04 is the floor).
Run the three methods in three separate terminals to use more CPU cores.
"""
import json
import sys
import time
from pathlib import Path

import numpy as np
from probpipe import workflow_run

from lsmas.algorithms import active_subspace_mcmc
from lsmas.experiments import load_reference
from lsmas.experiments.metrics import posterior_scores, subspace_scores
from lsmas.problems import load_inverse_problem

method, seed = sys.argv[1], int(sys.argv[2])
assert method in ("as", "eki", "rwmh"), "METHOD must be as, eki or rwmh"
out = Path(__file__).parent / "results"
out.mkdir(exist_ok=True)

problem = load_inverse_problem("harvard_forest_small", scales="fixed")
reference = load_reference(problem)
coords = problem.coordinates
theta_of = lambda post: np.asarray(post.atoms[coords.block].to_vector()).reshape(-1, coords.dimension)

print(f"Running {method}, seed {seed} at {time.strftime('%H:%M:%S')} ...", flush=True)
start, extra = time.time(), {}
if method == "as":
    result = active_subspace_mcmc(problem, seed=seed)
    theta, runs = theta_of(result.posterior), result.total_forward_runs
    extra = dict(
        eigenvalues=result.subspace.eigenvalues,
        rank=result.subspace.rank,
        activity=result.subspace.activity_scores().reindex(list(coords.names)).values,
        **subspace_scores(result.subspace, reference),
    )
elif method == "eki":
    with workflow_run(seed=100 + seed):
        eki = problem.condition(method="enskit_eki", method_options={"n_particles": 100})
    theta, runs = theta_of(eki), eki.annotations["arviz/eki_history"].sizes["step"] * 100
else:
    with workflow_run(seed=200 + seed):
        full = problem.condition(
            method="blackjax_rwmh",
            method_options={"num_chains": 4, "num_warmup": 500, "num_results": 1150},
        )
    theta, runs = theta_of(full), 4 * 1651

scores = posterior_scores(theta, {}, reference, problem)
minutes = (time.time() - start) / 60
np.savez(out / f"{method}_{seed}.npz", theta=theta, runs=runs, seconds=minutes * 60,
         scores=json.dumps(scores), **extra)
print(f"Done: {method}, seed {seed}: {runs} SIPNET runs, {minutes:.1f} min, "
      f"error (marginal_w1_mean) = {scores['marginal_w1_mean']:.3f}")
