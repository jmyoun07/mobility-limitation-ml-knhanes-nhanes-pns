# -*- coding: utf-8 -*-
"""Shared definitions: predictor sets, algorithm zoo, metrics."""
import os, numpy as np, pandas as pd
from sklearn.pipeline import make_pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier, HistGradientBoostingClassifier, StackingClassifier
from sklearn.svm import SVC
from sklearn.neural_network import MLPClassifier
from sklearn.metrics import roc_auc_score, brier_score_loss
from xgboost import XGBClassifier
from lightgbm import LGBMClassifier

BASE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA = os.path.join(BASE, "data")
RES = os.path.join(BASE, "results")
os.makedirs(RES, exist_ok=True)
SEED = 20261120

CORE = ["age", "male", "bmi", "srh"]
EXTENDED = CORE + ["edu", "arthritis", "active"]
FULL = EXTENDED + ["diabetes", "hypertension", "smoker", "depressed"]
SETS = {"core": CORE, "extended": EXTENDED, "full": FULL}


def load(name):
    return pd.read_parquet(os.path.join(DATA, name + ".parquet"))


def pre():
    return [SimpleImputer(strategy="median"), StandardScaler()]


def zoo():
    """name -> (pipeline factory, param grid for inner search; keys prefixed with 'm__')."""
    def P(est):
        from sklearn.pipeline import Pipeline
        return Pipeline([("imp", SimpleImputer(strategy="median")), ("sc", StandardScaler()), ("m", est)])
    return {
        "LR": (lambda: P(LogisticRegression(max_iter=5000)),
               {"m__C": [0.01, 0.1, 1.0, 10.0]}),
        "RF": (lambda: P(RandomForestClassifier(n_estimators=500, n_jobs=8, random_state=SEED)),
               {"m__max_depth": [4, 6, 8], "m__min_samples_leaf": [20, 50]}),
        "XGBoost": (lambda: P(XGBClassifier(n_estimators=400, learning_rate=0.03, subsample=0.8, colsample_bytree=0.8,
                                            eval_metric="logloss", n_jobs=8, random_state=SEED, verbosity=0)),
                    {"m__max_depth": [2, 3, 4], "m__min_child_weight": [1, 10]}),
        "LightGBM": (lambda: P(LGBMClassifier(n_estimators=400, learning_rate=0.03, subsample=0.8, subsample_freq=1,
                                              colsample_bytree=0.8, n_jobs=8, random_state=SEED, verbose=-1)),
                     {"m__num_leaves": [4, 8, 16], "m__min_child_samples": [20, 80]}),
        "HistGB": (lambda: P(HistGradientBoostingClassifier(learning_rate=0.05, max_iter=300, random_state=SEED)),
                   {"m__max_depth": [2, 3, None], "m__l2_regularization": [0.0, 1.0]}),
        "SVM": (lambda: P(SVC(kernel="rbf", probability=True, random_state=SEED)),
                {"m__C": [0.1, 1.0], "m__gamma": ["scale", 0.05]}),
        "MLP": (lambda: P(MLPClassifier(hidden_layer_sizes=(16, 8), max_iter=800, early_stopping=True,
                                        random_state=SEED)),
                {"m__alpha": [1e-3, 1e-1, 1.0]}),
        "Stacking": (lambda: P(StackingClassifier(
                         estimators=[("lr", LogisticRegression(max_iter=5000)),
                                     ("xgb", XGBClassifier(n_estimators=300, max_depth=3, learning_rate=0.03,
                                                           eval_metric="logloss", n_jobs=8, random_state=SEED,
                                                           verbosity=0)),
                                     ("rf", RandomForestClassifier(n_estimators=300, max_depth=6,
                                                                   min_samples_leaf=50, n_jobs=8,
                                                                   random_state=SEED))],
                         final_estimator=LogisticRegression(max_iter=5000), cv=3)),
                     {}),
    }


def wauc(y, p, w=None):
    return roc_auc_score(y, p, sample_weight=w)


def boot_auc(y, p, w=None, B=1000, seed=SEED):
    y, p = np.asarray(y), np.asarray(p)
    w = None if w is None else np.asarray(w)
    rng = np.random.default_rng(seed); n = len(y); out = []
    for _ in range(B):
        i = rng.integers(0, n, n)
        if y[i].min() == y[i].max(): continue
        out.append(roc_auc_score(y[i], p[i], sample_weight=None if w is None else w[i]))
    return float(np.percentile(out, 2.5)), float(np.percentile(out, 97.5))


def calib(y, p):
    """Calibration intercept (calibration-in-the-large, slope fixed at 1) and slope (logistic recalibration)."""
    import statsmodels.api as sm
    p = np.clip(np.asarray(p), 1e-6, 1 - 1e-6); lp = np.log(p / (1 - p)); y = np.asarray(y)
    citl = sm.GLM(y, np.ones_like(lp), family=sm.families.Binomial(), offset=lp).fit().params[0]
    slope = sm.GLM(y, sm.add_constant(lp), family=sm.families.Binomial()).fit().params[1]
    return float(citl), float(slope)


def net_benefit(y, p, thr, w=None):
    y = np.asarray(y); p = np.asarray(p); w = np.ones_like(p) if w is None else np.asarray(w)
    out = []
    for t in thr:
        pos = p >= t; N = w.sum()
        tp = (w * (pos & (y == 1))).sum() / N; fp = (w * (pos & (y == 0))).sum() / N
        out.append(tp - fp * t / (1 - t))
    return np.array(out)
