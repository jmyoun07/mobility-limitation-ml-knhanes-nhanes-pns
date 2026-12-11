# -*- coding: utf-8 -*-
"""Lock the final model in KNHANES 2019+2021 and apply it unchanged to KNHANES 2023, NHANES and PNS.

Model selection rule (pre-specified in STUDY_PROTOCOL.md): the algorithm with the highest nested-CV AUROC is
chosen, unless its gain over logistic regression is < 0.01, in which case logistic regression is the final model.
"""
import sys, os, json
import numpy as np, pandas as pd, joblib
from sklearn.model_selection import StratifiedKFold, GridSearchCV
from sklearn.metrics import roc_auc_score, brier_score_loss
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

bench = json.load(open(os.path.join(RES, "benchmark_nestedcv.json")))
oof = pd.read_parquet(os.path.join(RES, "oof_predictions.parquet"))
dev = load("KN_dev")
cohorts = {"KN_2023": load("KN_2023"), "NHANES": load("NHANES")}
pns = load("PNS")
cohorts["PNS_measured"] = pns[pns.bmi.notna()].copy()
p2 = pns.copy(); p2["bmi"] = p2["bmi_self"]; cohorts["PNS_selfBMI"] = p2

out = {"selection": {}, "validation": {}, "subgroups": {}, "sensitivity_any_difficulty": {}, "dca": {}}
preds = []
THR = np.round(np.arange(0.02, 0.41, 0.01), 2)

for sname, cols in SETS.items():
    b = bench[sname]
    best = max(b, key=lambda a: b[a]["auc_mean"])
    gain = b[best]["auc_mean"] - b["LR"]["auc_mean"]
    final = best if gain >= 0.01 else "LR"
    out["selection"][sname] = dict(best=best, best_auc=b[best]["auc_mean"], lr_auc=b["LR"]["auc_mean"],
                                   gain_vs_lr=gain, final=final)
    print(f"[{sname}] best={best} ({b[best]['auc_mean']:.3f}) LR={b['LR']['auc_mean']:.3f} -> final={final}")

    models = {}
    for a in zoo():                                    # all algorithms are carried to validation (secondary analysis)
        make, grid = zoo()[a]
        m = GridSearchCV(make(), grid, scoring="roc_auc", cv=StratifiedKFold(5, shuffle=True, random_state=SEED),
                         n_jobs=1) if grid else make()
        m.fit(dev[cols], dev.y)
        models[a] = m.best_estimator_ if grid else m
        joblib.dump(models[a], os.path.join(RES, f"model_{sname}_{a}.joblib"))
    # age + sex reference model
    ref = zoo()["LR"][0](); ref.fit(dev[["age", "male"]], dev.y); models["AgeSex"] = ref

    # operating threshold for 80% sensitivity, from development out-of-fold predictions of the final model
    po = oof[f"{sname}_{final}"].values
    thr80 = float(np.quantile(po[dev.y.values == 1], 0.20))
    out["selection"][sname]["threshold_80sens_dev"] = thr80

    sets = {"KN_dev_OOF": None, **cohorts}
    for cname, df in sets.items():
        if cname == "KN_dev_OOF":
            df = dev; p = {a: oof[f"{sname}_{a}"].values for a in zoo()}
        else:
            if df[cols].isna().all(axis=0).any():       # e.g. arthritis not collected in KNHANES 2023
                continue
            p = {a: models[a].predict_proba(df[cols])[:, 1] for a in models if a != "AgeSex"}
        p["AgeSex"] = models["AgeSex"].predict_proba(df[["age", "male"]])[:, 1]
        y, w = df.y.values, df.wt.values
        r = {}
        for a, pa in p.items():
            lo, hi = boot_auc(y, pa, B=1000 if a in (final, "LR", "AgeSex") else 300)
            citl, slope = calib(y, pa)
            # intercept-only recalibration (country-specific), slope kept at 1
            lp = np.log(np.clip(pa, 1e-6, 1 - 1e-6) / (1 - np.clip(pa, 1e-6, 1 - 1e-6)))
            pr = 1 / (1 + np.exp(-(lp + citl)))
            r[a] = dict(n=int(len(y)), events=int(y.sum()), auc=float(roc_auc_score(y, pa)), auc_lo=lo, auc_hi=hi,
                        auc_weighted=float(wauc(y, pa, w)), brier=float(brier_score_loss(y, pa)),
                        brier_recal=float(brier_score_loss(y, pr)), citl=citl, slope=slope,
                        obs_prev=float(y.mean()), mean_pred=float(pa.mean()),
                        weighted_prev=float(np.average(y, weights=w)))
        # paired bootstrap: final vs LR and final vs age+sex
        rng = np.random.default_rng(SEED); d_lr, d_as = [], []
        for _ in range(1000):
            i = rng.integers(0, len(y), len(y))
            if y[i].min() == y[i].max(): continue
            af = roc_auc_score(y[i], p[final][i])
            d_lr.append(af - roc_auc_score(y[i], p["LR"][i])); d_as.append(af - roc_auc_score(y[i], p["AgeSex"][i]))
        r["delta_final_vs_LR"] = [float(np.mean(d_lr)), float(np.percentile(d_lr, 2.5)), float(np.percentile(d_lr, 97.5))]
        # every algorithm vs LR (paired bootstrap, same resamples)
        rng = np.random.default_rng(SEED + 1); dd = {a: [] for a in zoo() if a != "LR"}
        for _ in range(500):
            i = rng.integers(0, len(y), len(y))
            if y[i].min() == y[i].max(): continue
            al = roc_auc_score(y[i], p["LR"][i])
            for a in dd: dd[a].append(roc_auc_score(y[i], p[a][i]) - al)
        for a, v in dd.items():
            r[a]["delta_vs_LR"] = [float(np.mean(v)), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
        r["delta_final_vs_AgeSex"] = [float(np.mean(d_as)), float(np.percentile(d_as, 2.5)), float(np.percentile(d_as, 97.5))]
        # operating point at the locked development threshold
        pf = p[final]; flag = pf >= thr80
        tp = int((flag & (y == 1)).sum())
        r["operating_point"] = dict(threshold=thr80, sensitivity=float(tp / max(y.sum(), 1)),
                                    specificity=float(((~flag) & (y == 0)).sum() / max((y == 0).sum(), 1)),
                                    flagged_per_1000=float(flag.mean() * 1000),
                                    cases_found_per_1000=float(tp / len(y) * 1000),
                                    assessed_per_case=float(flag.sum() / max(tp, 1)))
        out["validation"][f"{sname}|{cname}"] = r
        out["dca"][f"{sname}|{cname}"] = dict(thr=THR.tolist(), model=net_benefit(y, pf, THR).tolist(),
                                             agesex=net_benefit(y, p["AgeSex"], THR).tolist(),
                                             all=net_benefit(y, np.ones_like(pf), THR).tolist())
        print(f"   {cname:13s} n={len(y):6d} ev={int(y.sum()):5d}  {final} AUROC {r[final]['auc']:.3f} "
              f"({r[final]['auc_lo']:.3f}-{r[final]['auc_hi']:.3f})  wAUROC {r[final]['auc_weighted']:.3f}  "
              f"CITL {r[final]['citl']:+.2f} slope {r[final]['slope']:.2f}  | LR {r['LR']['auc']:.3f} "
              f"| Age+sex {r['AgeSex']['auc']:.3f}  | sens {r['operating_point']['sensitivity']:.2f} "
              f"spec {r['operating_point']['specificity']:.2f}", flush=True)

        # subgroups (final model)
        sg = {}
        groups = {"male": df.male == 1, "female": df.male == 0, "age50_64": df.age < 65, "age65plus": df.age >= 65,
                  "bmi30plus": df.bmi >= 30, "bmi_lt30": df.bmi < 30,
                  "arthritis_yes": df.arthritis == 1, "arthritis_no": df.arthritis == 0}
        for g, msk in groups.items():
            msk = msk.values
            if msk.sum() < 50 or y[msk].min() == y[msk].max(): continue
            lo, hi = boot_auc(y[msk], pf[msk], B=500)
            sg[g] = dict(n=int(msk.sum()), events=int(y[msk].sum()), auc=float(roc_auc_score(y[msk], pf[msk])),
                         lo=lo, hi=hi)
        out["subgroups"][f"{sname}|{cname}"] = sg
        # sensitivity: 'some difficulty' or worse (model is not refitted)
        ya = df.y_any.values
        out["sensitivity_any_difficulty"][f"{sname}|{cname}"] = dict(events=int(ya.sum()),
                                                                     auc=float(roc_auc_score(ya, pf)))
        preds.append(pd.DataFrame(dict(set=sname, cohort=cname, y=y, wt=w, p=pf, p_lr=p["LR"],
                                       p_agesex=p["AgeSex"], male=df.male.values, age=df.age.values,
                                       arthritis=df.arthritis.values)))

json.dump(out, open(os.path.join(RES, "validation.json"), "w"), indent=1)
pd.concat(preds, ignore_index=True).to_parquet(os.path.join(RES, "validation_predictions.parquet"))
print("saved")
