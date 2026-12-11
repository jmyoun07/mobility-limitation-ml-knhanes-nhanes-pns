# -*- coding: utf-8 -*-
"""Explainability of the locked LR models.

For a linear-logit model with an independent (interventional) masker, the exact SHAP value of predictor j for
person i is beta_j * (x_ij - E_dev[x_j]) on the model's (imputed, standardised) input scale. The development data
serve as the fixed background, so values are comparable across countries.

Outputs
  figures/fig5_shap.png               beeswarm, core (a) and full (b) model, development data
  figures/fig6_shap_by_country.png    mean |SHAP| of each predictor in each cohort (full model)
  results/shap_by_country.json        mean |SHAP| and mean signed SHAP by cohort and model
"""
import sys, os, json
import numpy as np, pandas as pd, joblib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import shap

FIG = os.path.join(BASE, "figures")
plt.rcParams.update({"font.family": "Arial", "font.size": 9})
NAMES = {"age": "Age", "male": "Male sex", "bmi": "Body mass index", "srh": "Self-rated health (worse)",
         "edu": "Education (higher)", "arthritis": "Arthritis", "active": "Physically active",
         "diabetes": "Diabetes", "hypertension": "Hypertension", "smoker": "Current smoking",
         "depressed": "Depressed mood"}
dev = load("KN_dev")
pns = load("PNS")
pns_self = pns.copy(); pns_self["bmi"] = pns_self["bmi_self"]
COH = {"Korea (development)": dev, "Korea 2023": load("KN_2023"), "USA": load("NHANES"),
       "Brazil (measured BMI)": pns[pns.bmi.notna()], "Brazil (self-reported BMI)": pns_self}


def lin_shap(m, X):
    z = m[:-1].transform(X); zdev = m[:-1].transform(dev[X.columns])
    return m[-1].coef_[0] * (z - zdev.mean(axis=0))


out = {}
for s in ["core", "full"]:
    m = joblib.load(os.path.join(RES, f"model_{s}_LR.joblib")); cols = SETS[s]
    # sanity: equals shap.LinearExplainer with dev background
    Zd = m[:-1].transform(dev[cols]); ref = shap.LinearExplainer(m[-1], shap.maskers.Independent(Zd, max_samples=len(Zd))).shap_values(m[:-1].transform(dev[cols].iloc[:200]))
    assert np.allclose(ref, lin_shap(m, dev[cols].iloc[:200]), atol=1e-6)
    out[s] = {}
    for c, df in COH.items():
        if df[cols].isna().all(axis=0).any(): continue
        sv = lin_shap(m, df[cols])
        out[s][c] = dict(mean_abs={k: float(v) for k, v in zip(cols, np.abs(sv).mean(axis=0))},
                         mean_signed={k: float(v) for k, v in zip(cols, sv.mean(axis=0))})
json.dump(out, open(os.path.join(RES, "shap_by_country.json"), "w"), indent=1)

# Fig 5: beeswarm core (a) and full (b)
paths = []
for s, tag in [("core", "a"), ("full", "b")]:
    m = joblib.load(os.path.join(RES, f"model_{s}_LR.joblib")); cols = SETS[s]
    sv = lin_shap(m, dev[cols]); X = dev[cols].rename(columns=NAMES)
    plt.figure(); shap.summary_plot(sv, X, show=False, plot_size=(5.2, 0.32 * len(cols) + 1.0), max_display=len(cols))
    plt.title(f"({tag}) {'Core' if s == 'core' else 'Full'} model", loc="left", fontsize=10)
    p = os.path.join(FIG, f"_fig5{tag}.png"); plt.tight_layout(); plt.savefig(p, dpi=300); plt.close(); paths.append(p)
ims = [plt.imread(p) for p in paths]; w = max(i.shape[1] for i in ims)
pad = lambda i: np.pad(i, ((0, 0), (0, w - i.shape[1]), (0, 0)), constant_values=1)
plt.imsave(os.path.join(FIG, "fig5_shap.png"), np.vstack([pad(i) for i in ims]), dpi=300)
for p in paths: os.remove(p)

# Fig 8: mean |SHAP| by cohort, full model
cols = SETS["full"]; cs = list(out["full"])
order = sorted(cols, key=lambda k: -out["full"]["Korea (development)"]["mean_abs"][k])
fig, ax = plt.subplots(figsize=(6.8, 3.6))
W = 0.8 / len(cs); colr = ["#4C72B0", "#C44E52", "#DD8452", "#8172B3"]
for j, c in enumerate(cs):
    ax.barh(np.arange(len(order)) + j * W, [out["full"][c]["mean_abs"][k] for k in order], height=W, color=colr[j], label=c)
ax.set_yticks(np.arange(len(order)) + W * (len(cs) - 1) / 2); ax.set_yticklabels([NAMES[k] for k in order])
ax.invert_yaxis(); ax.set_xlabel("Mean |SHAP value| (log-odds)"); ax.legend(frameon=False, fontsize=7)
ax.spines[["top", "right"]].set_visible(False)
plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig6_shap_by_country.png"), dpi=300); plt.close()
for s in out:
    print(s); print(pd.DataFrame({c: v["mean_abs"] for c, v in out[s].items()}).round(3).to_string())
