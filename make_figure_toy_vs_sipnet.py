"""Draw figures/toy_vs_sipnet_<N>seeds.png (N = number of real-SIPNET seeds; a new name per update so GitHub never shows a stale copy): toy means (3 seeds) and one bar per real-SIPNET seed in results/.

Run from this folder: uv run --project ../lsm-active-subspace python make_figure_toy_vs_sipnet.py
"""
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
import glob
w1 = lambda f: json.loads(str(np.load(f, allow_pickle=True)["scores"]))["marginal_w1_mean"]
files = {m: sorted(glob.glob(f"results/{m}_*.npz")) for m in ("as","rwmh","eki")}
seeds = sorted(int(f.split("_")[-1][:-4]) for f in files["as"])
methods = ["Active-subspace MCMC", "Full MCMC", "EKI"]
toy = [0.16, 0.49, 0.27]
TXT, TXT2, BLUE = "#191919", "#666666", "#257de0"
SEED_STYLE = [("#d62728", None), ("#008a17", "///"), ("#f47230", "...")]  # seed 1 red, seed 2 green (hatched), seed 3 orange (dotted)
plt.rcParams.update({"font.size": 10, "text.color": TXT, "axes.labelcolor": TXT2, "xtick.color": TXT, "ytick.color": TXT2,
                     "hatch.color": "white", "hatch.linewidth": 1.2})
fig, ax = plt.subplots(figsize=(7.5, 4), dpi=200)
x = np.arange(3); n = 1 + len(seeds); w = 0.8 / n
groups = [(toy, BLUE, None, "Toy (14 params, mean of 3 seeds)")]
for k, seed in enumerate(seeds):
    col, hatch = SEED_STYLE[k]
    groups.append(([w1(f"results/{m}_{seed}.npz") for m in ("as", "rwmh", "eki")], col, hatch, f"Real SIPNET (10 params), seed {seed}"))
for i, (vals, col, hatch, lab) in enumerate(groups):
    bars = ax.bar(x + (i - (n - 1) / 2) * (w + 0.01), vals, w, color=col, hatch=hatch, label=lab, edgecolor="white", linewidth=1)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+0.01, f"{v:.2f}", ha="center", va="bottom", fontsize=8, color=TXT)
ax.set_xticks(x, methods); ax.set_ylim(0, 0.56)
ax.set_ylabel("Mean marginal W1")
ax.set_title("Toy vs real SIPNET results (~6,600 model runs; EKI 600–700)", fontsize=10, loc="left", color=TXT)
for s in ("top","right"): ax.spines[s].set_visible(False)
for s in ("left","bottom"): ax.spines[s].set_color("#cccccc")
ax.yaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True); ax.tick_params(length=0)
ax.legend(frameon=False, fontsize=9, loc="upper right")
fig.tight_layout(); fig.savefig(f"figures/toy_vs_sipnet_{len(seeds)}seeds.png", facecolor="white")
