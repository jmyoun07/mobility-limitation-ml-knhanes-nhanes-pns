# -*- coding: utf-8 -*-
"""Nested cross-validation benchmark of 8 algorithms in KNHANES 2019+2021 (development only).

Outer: 5-fold stratified x 3 repeats (performance estimate)
Inner: 3-fold stratified grid search on AUROC (tuning)
Run for both predictor sets (core, extended).
"""
import sys, os, json, time
import numpy as np, pandas as pd
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, GridSearchCV
from sklearn.metrics import roc_auc_score, brier_score_loss
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

dev = load("KN_dev"); y = dev.y.values
outer = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
# optional CLI: names of predictor sets to (re)run; other sets are kept from earlier runs
RUN = sys.argv[1:] or list(SETS)
JF, OF = os.path.join(RES, "benchmark_nestedcv.json"), os.path.join(RES, "oof_predictions.parquet")
res = json.load(open(JF)) if os.path.exists(JF) else {}
oof = pd.read_parquet(OF).drop(columns="y").to_dict("series") if os.path.exists(OF) else {}
oof = {k: np.asarray(v) for k, v in oof.items()}
for sname, cols in ((s, SETS[s]) for s in RUN):
    X = dev[cols]
    res[sname] = {}
    for aname, (make, grid) in zoo().items():
        t0 = time.time(); aucs, briers = [], []
        pred = np.zeros((3, len(y)))
        for k, (tr, te) in enumerate(outer.split(X, y)):
            inner = StratifiedKFold(3, shuffle=True, random_state=SEED + k)
            m = GridSearchCV(make(), grid, scoring="roc_auc", cv=inner, n_jobs=1) if grid else make()
            m.fit(X.iloc[tr], y[tr])
            p = m.predict_proba(X.iloc[te])[:, 1]
            pred[k // 5, te] = p
            aucs.append(roc_auc_score(y[te], p)); briers.append(brier_score_loss(y[te], p))
        res[sname][aname] = dict(auc_mean=float(np.mean(aucs)), auc_sd=float(np.std(aucs, ddof=1)),
                                 brier_mean=float(np.mean(briers)), folds=[float(a) for a in aucs],
                                 seconds=round(time.time() - t0, 1))
        oof[f"{sname}_{aname}"] = pred.mean(axis=0)
        print(f"{sname:9s} {aname:9s} AUROC {np.mean(aucs):.3f} ± {np.std(aucs, ddof=1):.3f}  "
              f"Brier {np.mean(briers):.4f}  ({time.time()-t0:.0f}s)", flush=True)

json.dump(res, open(os.path.join(RES, "benchmark_nestedcv.json"), "w"), indent=1)
pd.DataFrame(oof).assign(y=y).to_parquet(os.path.join(RES, "oof_predictions.parquet"))
