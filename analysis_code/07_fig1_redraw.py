# -*- coding: utf-8 -*-
"""Redraw Figure 1 (nested-CV AUC of eight algorithms) for legibility: dot-and-whisker, labels clear of bars."""
import sys, os, json, shutil
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import RES, BASE
FIG = os.path.join(BASE, "figures")
plt.rcParams.update({"font.family": "Arial", "font.size": 11})
bench = json.load(open(os.path.join(RES, "benchmark_nestedcv.json")))
LAB = {"LR": "Logistic regression", "RF": "Random forest", "XGBoost": "XGBoost", "LightGBM": "LightGBM",
       "HistGB": "Histogram GB", "SVM": "SVM", "MLP": "MLP", "Stacking": "Stacking"}
order = sorted(bench["full"], key=lambda a: bench["full"][a]["auc_mean"])      # same order in every panel
fig, axes = plt.subplots(1, 3, figsize=(13, 4.6), sharey=True)
for ax, (s, ttl) in zip(axes, [("core", "(A) Core set, 4 predictors"), ("extended", "(B) Extended set, 7 predictors"),
                                ("full", "(C) Full set, 11 predictors")]):
    b = bench[s]; lr = b["LR"]["auc_mean"]
    ax.axvline(lr, color="#C44E52", ls="--", lw=1, alpha=0.6, zorder=0)
    for i, a in enumerate(order):
        m, sd = b[a]["auc_mean"], b[a]["auc_sd"]; c = "#C44E52" if a == "LR" else "#2F5D8A"
        ax.errorbar(m, i, xerr=sd, fmt="o", ms=8 if a == "LR" else 6.5, color=c, ecolor=c, elinewidth=1.6, capsize=3)
        ax.text(min(m + sd, 0.865) + 0.004, i, f"{m:.3f}", va="center", fontsize=10.5,
                color=c, fontweight="bold" if a == "LR" else "normal")
    ax.set_xlim(0.70, 0.89); ax.set_xticks([0.70, 0.75, 0.80, 0.85])
    ax.set_title(ttl, fontsize=12, loc="left", fontweight="bold")
    ax.set_xlabel("Nested cross-validated AUC (mean ± SD)")
    ax.grid(axis="x", color="#DDDDDD", lw=0.6); ax.set_axisbelow(True)
    ax.spines[["top", "right"]].set_visible(False)
axes[0].set_yticks(range(len(order))); axes[0].set_yticklabels([LAB[a] for a in order], fontsize=11)
for t in axes[0].get_yticklabels():
    if t.get_text() == "Logistic regression": t.set_color("#C44E52"); t.set_fontweight("bold")
plt.tight_layout(w_pad=1.5)
out = os.path.join(FIG, "fig1_benchmark.png"); plt.savefig(out, dpi=300); plt.close()
shutil.copy(out, os.path.join(BASE, "manuscript_word", "Figure1.png")); print("saved", out)
