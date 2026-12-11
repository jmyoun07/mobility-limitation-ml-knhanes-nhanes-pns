# -*- coding: utf-8 -*-
"""Exploratory extension (post hoc, reported as such): more predictors and more ML algorithms.

Predictor sets
  full      : 11 predictors of the main analysis
  expanded  : full + stroke, heart disease, asthma, cancer, dyslipidemia, living alone, income rank (18)
Algorithms: the 8 of the main analysis + CatBoost, ExtraTrees, AdaBoost, k-NN, Gaussian NB,
            balanced random forest, soft-voting ensemble, and XGBoost/LightGBM/CatBoost with a wider random search.
Design identical to the main analysis: nested CV (5-fold x 3 outer, 3-fold inner) in KNHANES 2019+2021,
then each algorithm is tuned on all development data, locked and applied unchanged to NHANES and PNS.
Usage: py 06_extended_ml.py [cv|validate|all]
"""
import sys, os, json, time, warnings
import numpy as np, pandas as pd, joblib
from scipy.stats import loguniform, randint, uniform
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import RepeatedStratifiedKFold, StratifiedKFold, GridSearchCV, RandomizedSearchCV
from sklearn.metrics import roc_auc_score, brier_score_loss
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import ExtraTreesClassifier, AdaBoostClassifier, VotingClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.neural_network import MLPClassifier
from catboost import CatBoostClassifier
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier
warnings.filterwarnings("ignore")
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

OUT = os.path.join(RES, "extended_ml"); os.makedirs(OUT, exist_ok=True)
EXPANDED = FULL + ["stroke", "heart", "asthma", "cancer", "dyslipidemia", "alone", "income"]
XSETS = {"full": FULL, "expanded": EXPANDED}


def P(est):
    return Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler()), ("m", est)])


def zoo2():
    """name -> (factory, search space, 'grid' | 'random')."""
    z = {k: (v[0], v[1], "grid") for k, v in zoo().items()}
    z.update({
        "CatBoost": (lambda: P(CatBoostClassifier(iterations=500, learning_rate=0.03, verbose=0, random_seed=SEED,
                                                  thread_count=8)),
                     {"m__depth": [3, 4, 6], "m__l2_leaf_reg": [3, 10]}, "grid"),
        "ExtraTrees": (lambda: P(ExtraTreesClassifier(n_estimators=500, n_jobs=8, random_state=SEED)),
                       {"m__max_depth": [6, 10, None], "m__min_samples_leaf": [20, 50]}, "grid"),
        "AdaBoost": (lambda: P(AdaBoostClassifier(random_state=SEED)),
                     {"m__n_estimators": [100, 300], "m__learning_rate": [0.05, 0.3]}, "grid"),
        "kNN": (lambda: P(KNeighborsClassifier(weights="distance")),
                {"m__n_neighbors": [50, 100, 200]}, "grid"),
        "NaiveBayes": (lambda: P(GaussianNB()), {}, "grid"),
        "BalancedRF": (lambda: P(RandomForestClassifier(n_estimators=500, class_weight="balanced_subsample",
                                                        n_jobs=8, random_state=SEED)),
                       {"m__max_depth": [6, 10], "m__min_samples_leaf": [20, 50]}, "grid"),
        "SoftVoting": (lambda: P(VotingClassifier(voting="soft", estimators=[
                           ("xgb", XGBClassifier(n_estimators=400, max_depth=3, learning_rate=0.03, subsample=0.8,
                                                 colsample_bytree=0.8, eval_metric="logloss", n_jobs=8,
                                                 random_state=SEED, verbosity=0)),
                           ("cat", CatBoostClassifier(iterations=500, depth=4, learning_rate=0.03, verbose=0,
                                                      random_seed=SEED, thread_count=8)),
                           ("mlp", MLPClassifier(hidden_layer_sizes=(16, 8), alpha=0.1, max_iter=800,
                                                 early_stopping=True, random_state=SEED))])), {}, "grid"),
        "XGBoost_tuned": (lambda: P(XGBClassifier(eval_metric="logloss", n_jobs=8, random_state=SEED, verbosity=0)),
                          {"m__n_estimators": randint(150, 900), "m__learning_rate": loguniform(0.01, 0.2),
                           "m__max_depth": randint(2, 7), "m__min_child_weight": loguniform(1, 50),
                           "m__subsample": uniform(0.6, 0.4), "m__colsample_bytree": uniform(0.5, 0.5),
                           "m__reg_lambda": loguniform(0.1, 30), "m__gamma": uniform(0, 2)}, "random"),
        "LightGBM_tuned": (lambda: P(LGBMClassifier(subsample_freq=1, n_jobs=8, random_state=SEED, verbose=-1)),
                           {"m__n_estimators": randint(150, 900), "m__learning_rate": loguniform(0.01, 0.2),
                            "m__num_leaves": randint(4, 48), "m__min_child_samples": randint(20, 200),
                            "m__subsample": uniform(0.6, 0.4), "m__colsample_bytree": uniform(0.5, 0.5),
                            "m__reg_lambda": loguniform(0.1, 30)}, "random"),
        "CatBoost_tuned": (lambda: P(CatBoostClassifier(verbose=0, random_seed=SEED, thread_count=8)),
                           {"m__iterations": randint(200, 900), "m__learning_rate": loguniform(0.01, 0.15),
                            "m__depth": randint(3, 8), "m__l2_leaf_reg": loguniform(1, 30)}, "random"),
    })
    return z


def tuner(make, space, kind, cv):
    if kind == "random":
        return RandomizedSearchCV(make(), space, n_iter=20, scoring="roc_auc", cv=cv, n_jobs=1, random_state=SEED)
    return GridSearchCV(make(), space, scoring="roc_auc", cv=cv, n_jobs=1) if space else make()


def fitted(m):
    return m.best_estimator_ if hasattr(m, "best_estimator_") else m


# ---------------------------------------------------------------- nested CV in development
def run_cv():
    dev = load("KN_dev"); y = dev.y.values
    outer = RepeatedStratifiedKFold(n_splits=5, n_repeats=3, random_state=SEED)
    jf = os.path.join(OUT, "nested_cv.json")
    res = json.load(open(jf)) if os.path.exists(jf) else {}
    oof = {}
    for sname, cols in XSETS.items():
        X = dev[cols]; res.setdefault(sname, {})
        for aname, (make, space, kind) in zoo2().items():
            t0 = time.time(); aucs = []; pred = np.zeros((3, len(y)))
            for k, (tr, te) in enumerate(outer.split(X, y)):
                m = tuner(make, space, kind, StratifiedKFold(3, shuffle=True, random_state=SEED + k))
                m.fit(X.iloc[tr], y[tr]); p = m.predict_proba(X.iloc[te])[:, 1]
                pred[k // 5, te] = p; aucs.append(roc_auc_score(y[te], p))
            res[sname][aname] = dict(auc_mean=float(np.mean(aucs)), auc_sd=float(np.std(aucs, ddof=1)),
                                     folds=[float(a) for a in aucs], seconds=round(time.time() - t0, 1))
            oof[f"{sname}_{aname}"] = pred.mean(axis=0)
            print(f"[cv] {sname:8s} {aname:15s} AUC {np.mean(aucs):.3f} ± {np.std(aucs, ddof=1):.3f} "
                  f"(vs LR {res[sname].get('LR', {}).get('auc_mean', float('nan')):.3f})  {time.time()-t0:.0f}s",
                  flush=True)
            json.dump(res, open(jf, "w"), indent=1)
    pd.DataFrame(oof).assign(y=y).to_parquet(os.path.join(OUT, "oof.parquet"))


# ---------------------------------------------------------------- lock and validate externally
def run_validate():
    dev = load("KN_dev"); y = dev.y.values
    pns = load("PNS"); p2 = pns.copy(); p2["bmi"] = p2["bmi_self"]
    cohorts = {"NHANES": load("NHANES"), "PNS_measured": pns[pns.bmi.notna()].copy(), "PNS_selfBMI": p2}
    oof = pd.read_parquet(os.path.join(OUT, "oof.parquet"))
    out = {}
    for sname, cols in XSETS.items():
        preds = {}
        for aname, (make, space, kind) in zoo2().items():
            t0 = time.time()
            m = tuner(make, space, kind, StratifiedKFold(5, shuffle=True, random_state=SEED))
            m.fit(dev[cols], y); m = fitted(m)
            joblib.dump(m, os.path.join(OUT, f"model_{sname}_{aname}.joblib"))
            preds[aname] = {c: m.predict_proba(df[cols])[:, 1] for c, df in cohorts.items()}
            print(f"[fit] {sname} {aname} {time.time()-t0:.0f}s", flush=True)
        for cname, df in {"KN_dev_OOF": dev, **cohorts}.items():
            yy = df.y.values; r = {}
            P_ = {a: (oof[f"{sname}_{a}"].values if cname == "KN_dev_OOF" else preds[a][cname]) for a in preds}
            for a, pa in P_.items():
                lo, hi = boot_auc(yy, pa, B=300)
                citl, slope = calib(yy, pa)
                r[a] = dict(auc=float(roc_auc_score(yy, pa)), lo=lo, hi=hi, citl=citl, slope=slope,
                            brier=float(brier_score_loss(yy, pa)))
            rng = np.random.default_rng(SEED + 1); dd = {a: [] for a in P_ if a != "LR"}
            for _ in range(500):
                i = rng.integers(0, len(yy), len(yy))
                if yy[i].min() == yy[i].max(): continue
                base = roc_auc_score(yy[i], P_["LR"][i])
                for a in dd: dd[a].append(roc_auc_score(yy[i], P_[a][i]) - base)
            for a, v in dd.items():
                r[a]["delta_vs_LR"] = [float(np.mean(v)), float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]
            out[f"{sname}|{cname}"] = r
            best = sorted(r, key=lambda a: -r[a]["auc"])[:4]
            print(f"[val] {sname:8s} {cname:13s} LR {r['LR']['auc']:.3f} | " +
                  "  ".join(f"{a} {r[a]['auc']:.3f}" for a in best), flush=True)
        json.dump(out, open(os.path.join(OUT, "validation.json"), "w"), indent=1)


if __name__ == "__main__":
    step = (sys.argv[1:] or ["all"])[0]
    if step in ("cv", "all"): run_cv()
    if step in ("validate", "all"): run_validate()
