# -*- coding: utf-8 -*-
"""SHAP for the locked core model and the main figures.

Fig 1  Algorithm benchmark (nested CV, development)
Fig 2  ROC curves in the four validation cohorts
Fig 3  Calibration (before and after country-specific intercept recalibration)
Fig 4  Decision curves
Fig 5  SHAP summary (development)
Fig 6  Subgroup AUROC forest plot
"""
import sys, os, json
import numpy as np, pandas as pd, joblib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.metrics import roc_curve
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

FIG = os.path.join(BASE, "figures"); os.makedirs(FIG, exist_ok=True)
plt.rcParams.update({"font.family": "Arial", "font.size": 9, "axes.spines.top": False, "axes.spines.right": False})
bench = json.load(open(os.path.join(RES, "benchmark_nestedcv.json")))
val = json.load(open(os.path.join(RES, "validation.json")))
pr = pd.read_parquet(os.path.join(RES, "validation_predictions.parquet"))
COH = [("KN_dev_OOF", "Korea, development\n(KNHANES 2019+2021, CV)"), ("KN_2023", "Korea, temporal\n(KNHANES 2023)"),
       ("NHANES", "USA, external\n(NHANES 2021-23)"), ("PNS_measured", "Brazil, external\n(PNS 2019)")]
COL = {"KN_dev_OOF": "#4C72B0", "KN_2023": "#55A868", "NHANES": "#C44E52", "PNS_measured": "#DD8452",
       "PNS_selfBMI": "#8172B3"}
final = val["selection"]["core"]["final"]

# Fig 1 benchmark
fig, axes = plt.subplots(1, 3, figsize=(10.0, 3.0), sharey=True)
for ax, s in zip(axes, ["core", "extended", "full"]):
    b = bench[s]; names = sorted(b, key=lambda a: bench["core"][a]["auc_mean"])
    m = [b[a]["auc_mean"] for a in names]; e = [b[a]["auc_sd"] for a in names]
    ax.barh(names, m, xerr=e, color=["#C44E52" if a == val["selection"][s]["final"] else "#9DB4D3" for a in names],
            capsize=2)
    ax.set_xlim(0.70, 0.86); ax.set_title(f"{s.capitalize()} predictor set"); ax.set_xlabel("Nested-CV AUROC (mean ± SD)")
    for i, v in enumerate(m): ax.text(v + 0.004, i, f"{v:.3f}", va="center", fontsize=7)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig1_benchmark.png"), dpi=300); plt.close()

# Fig 2 ROC
fig, ax = plt.subplots(figsize=(3.6, 3.6))
for c, lab in COH:
    d = pr[(pr.set == "core") & (pr.cohort == c)]
    if d.empty: continue
    f, t, _ = roc_curve(d.y, d.p); a = val["validation"][f"core|{c}"][final]
    ax.plot(f, t, color=COL[c], lw=1.4, label=f"{lab.split(chr(10))[0]}: {a['auc']:.3f} ({a['auc_lo']:.3f}-{a['auc_hi']:.3f})")
ax.plot([0, 1], [0, 1], ls=":", c="grey"); ax.set_xlabel("1 - specificity"); ax.set_ylabel("Sensitivity")
ax.legend(fontsize=6.5, loc="lower right", frameon=False); plt.tight_layout()
plt.savefig(os.path.join(FIG, "fig2_roc.png"), dpi=300); plt.close()

# Fig 3 calibration (deciles), raw and intercept-recalibrated
def deciles(y, p, q=10):
    b = pd.qcut(p, q, duplicates="drop"); g = pd.DataFrame(dict(y=y, p=p, b=b)).groupby("b", observed=True)
    return g.p.mean().values, g.y.mean().values
fig, axes = plt.subplots(1, 2, figsize=(7.2, 3.4), sharey=True)
for ax, recal in zip(axes, [False, True]):
    for c, lab in COH:
        d = pr[(pr.set == "core") & (pr.cohort == c)]
        if d.empty: continue
        p = d.p.values
        if recal:
            citl = val["validation"][f"core|{c}"][final]["citl"]; lp = np.log(p / (1 - p)); p = 1 / (1 + np.exp(-(lp + citl)))
        x, o = deciles(d.y.values, p); ax.plot(x, o, "o-", ms=3, lw=1, color=COL[c], label=lab.split("\n")[0])
    ax.plot([0, 0.6], [0, 0.6], ls=":", c="grey"); ax.set_xlim(0, 0.6); ax.set_ylim(0, 0.6)
    ax.set_xlabel("Predicted probability"); ax.set_title("Intercept recalibrated" if recal else "Locked model, no updating")
axes[0].set_ylabel("Observed proportion"); axes[0].legend(fontsize=6.5, frameon=False)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig3_calibration.png"), dpi=300); plt.close()

# Fig 4 DCA
fig, axes = plt.subplots(1, 4, figsize=(9.6, 2.8), sharey=True)
for ax, (c, lab) in zip(axes, COH):
    k = f"core|{c}"
    if k not in val["dca"]: continue
    d = val["dca"][k]
    ax.plot(d["thr"], d["model"], c=COL[c], lw=1.5, label="Model"); ax.plot(d["thr"], d["agesex"], c="k", ls="--", lw=1, label="Age + sex")
    ax.plot(d["thr"], d["all"], c="grey", lw=0.8, label="Assess all"); ax.axhline(0, c="grey", lw=0.8, ls=":")
    ax.set_ylim(-0.02, 0.16); ax.set_title(lab, fontsize=7.5); ax.set_xlabel("Threshold probability")
axes[0].set_ylabel("Net benefit"); axes[0].legend(fontsize=6.5, frameon=False)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig4_dca.png"), dpi=300); plt.close()

# Fig 5 SHAP on development data (core, locked final model)
import shap
dev = load("KN_dev"); m = joblib.load(os.path.join(RES, f"model_core_{final}.joblib"))
Xt = pd.DataFrame(m[:-1].transform(dev[CORE]), columns=CORE)
names = {"age": "Age", "male": "Male sex", "bmi": "Body mass index", "srh": "Self-rated health (1 best - 5 worst)"}
est = m[-1]
if final in ("XGBoost", "LightGBM", "RF", "HistGB"):
    sv = shap.TreeExplainer(est).shap_values(Xt)
    sv = sv[1] if isinstance(sv, list) else sv
    if getattr(sv, "ndim", 2) == 3: sv = sv[:, :, 1]
elif final == "LR":
    sv = shap.LinearExplainer(est, Xt).shap_values(Xt)
else:
    bg = shap.sample(Xt, 200, random_state=SEED)
    sv = shap.KernelExplainer(lambda z: est.predict_proba(z)[:, 1], bg).shap_values(Xt.sample(500, random_state=SEED))
    Xt = Xt.sample(500, random_state=SEED)
plt.figure(); shap.summary_plot(sv, dev.loc[Xt.index, CORE].rename(columns=names), show=False, plot_size=(5.5, 3))
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig5_shap.png"), dpi=300); plt.close()
imp = pd.Series(np.abs(sv).mean(axis=0), index=CORE).sort_values(ascending=False)
json.dump(imp.to_dict(), open(os.path.join(RES, "shap_importance_core.json"), "w"), indent=1)

# Fig 6 subgroup forest
rows = []
for c, lab in COH:
    sg = val["subgroups"].get(f"core|{c}", {})
    for g in ["female", "male", "age50_64", "age65plus", "bmi_lt30", "bmi30plus", "arthritis_no", "arthritis_yes"]:
        if g in sg: rows.append((lab.split("\n")[0], g, sg[g]))
fig, ax = plt.subplots(figsize=(5.2, 0.17 * len(rows) + 0.8))
for i, (c, g, s) in enumerate(rows[::-1]):
    colr = [v for k, v in COL.items() if k in [x[0] for x in COH if x[1].startswith(c)]]
    ax.errorbar(s["auc"], i, xerr=[[s["auc"] - s["lo"]], [s["hi"] - s["auc"]]], fmt="o", ms=3, c=colr[0] if colr else "k", capsize=2)
ax.set_yticks(range(len(rows))); ax.set_yticklabels([f"{c} | {g} (n={s['n']})" for c, g, s in rows[::-1]], fontsize=6)
ax.axvline(0.5, c="grey", ls=":"); ax.set_xlabel("AUROC (95% CI)"); plt.tight_layout()
plt.savefig(os.path.join(FIG, "fig8_subgroups.png"), dpi=300); plt.close()
print("figures saved; SHAP importance:", imp.round(4).to_dict())

# Fig 7 transportability: AUROC of every algorithm in each cohort (each predictor set)
A = ["LR", "RF", "XGBoost", "LightGBM", "HistGB", "MLP", "Stacking", "SVM"]
MK = dict(zip(A, ["o", "s", "^", "v", "D", "P", "X", "*"]))
fig, axes = plt.subplots(1, 3, figsize=(10.0, 3.2), sharey=True)
for ax, s in zip(axes, ["core", "extended", "full"]):
    cs = [c for c, _ in COH + [("PNS_selfBMI", "Brazil, self-BMI")] if f"{s}|{c}" in val["validation"]]
    for a in A:
        ys = [val["validation"][f"{s}|{c}"][a]["auc"] for c in cs]
        ax.plot(range(len(cs)), ys, marker=MK[a], ms=4, lw=1.6 if a == "LR" else 0.8,
                c="#C44E52" if a == "LR" else "#7F7F7F", alpha=1 if a == "LR" else 0.7, label=a)
    ax.set_xticks(range(len(cs)))
    ax.set_xticklabels([{"KN_dev_OOF": "KR dev\n(CV)", "KN_2023": "KR\n2023", "NHANES": "USA", "PNS_measured": "Brazil\n(meas. BMI)",
                         "PNS_selfBMI": "Brazil\n(self BMI)"}[c] for c in cs], fontsize=7)
    ax.set_ylim(0.76, 0.85); ax.set_title(f"{s.capitalize()} predictor set")
axes[0].set_ylabel("AUROC"); axes[2].legend(fontsize=6, frameon=False, ncol=2, loc="lower left")
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig7_algorithms_external.png"), dpi=300); plt.close()
print("fig7 saved")
