"""Draw figures/toy_vs_sipnet_w1.png from results/*_1.npz and the toy means (3 seeds).

Run from this folder: uv run --project ../lsm-active-subspace python make_figure_toy_vs_sipnet.py
"""
import json, numpy as np, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
sip = {m: json.loads(str(np.load(f"results/{m}_1.npz", allow_pickle=True)["scores"]))["marginal_w1_mean"] for m in ("as","rwmh","eki")}
methods = ["Active-subspace MCMC", "Full MCMC,\nsame budget", "EKI alone"]
toy = [0.16, 0.49, 0.27]; real = [sip["as"], sip["rwmh"], sip["eki"]]
TXT, TXT2, BLUE, ORANGE = "#191919", "#666666", "#257de0", "#f47230"
plt.rcParams.update({"font.size": 10, "text.color": TXT, "axes.labelcolor": TXT2, "xtick.color": TXT, "ytick.color": TXT2})
fig, ax = plt.subplots(figsize=(7, 4), dpi=200)
x = np.arange(3); w = 0.36
for off, vals, col, lab in [(-w/2-0.01, toy, BLUE, "Toy (14 params, 3 seeds)"), (w/2+0.01, real, ORANGE, "Real SIPNET (10 params, 1 seed)")]:
    bars = ax.bar(x+off, vals, w, color=col, label=lab, edgecolor="white", linewidth=1)
    for b, v in zip(bars, vals):
        ax.text(b.get_x()+b.get_width()/2, v+0.01, f"{v:.2f}", ha="center", va="bottom", fontsize=9, color=TXT)
ax.axhline(0.04, color=TXT2, ls=":", lw=1.2, label="Monte Carlo floor ≈ 0.04")
ax.set_xticks(x, methods); ax.set_ylim(0, 0.56)
ax.set_ylabel("Mean marginal W1 vs reference\n(lower is better)")
ax.set_title("Same comparison, toy vs real SIPNET (~6,600 model runs; EKI 600)", fontsize=10, loc="left", color=TXT)
for s in ("top","right"): ax.spines[s].set_visible(False)
for s in ("left","bottom"): ax.spines[s].set_color("#cccccc")
ax.yaxis.grid(True, color="#eeeeee"); ax.set_axisbelow(True); ax.tick_params(length=0)
ax.legend(frameon=False, fontsize=9, loc="upper right")
fig.tight_layout(); fig.savefig("figures/toy_vs_sipnet_w1.png", facecolor="white")
