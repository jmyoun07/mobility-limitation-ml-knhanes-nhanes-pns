# -*- coding: utf-8 -*-
"""Build harmonised cohorts (adults 50+) for the mobility-limitation model.

Development  : KNHANES 2019 + 2021      (HINT-8 stair climbing, LQ_1HT)
Temporal     : KNHANES 2023
External 1   : NHANES Aug 2021-Aug 2023 (FNQ440, walking or climbing steps)
External 2   : PNS 2019 Brazil          (G070/G071, permanent difficulty walking or climbing steps)

Outcome: 'a lot of difficulty' or 'cannot' (code 3 or 4 on each 4-level item).
Outputs one parquet per cohort plus a build report.
"""
import sys, os, io
import numpy as np, pandas as pd, pyreadstat

sys.stdout.reconfigure(encoding="utf-8")
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "data"))
os.makedirs(OUT, exist_ok=True)
KN, NH, PN = (os.path.join(ROOT, d) for d in ("knhanes_raw", "nhanes_raw", "pns_raw"))
log = io.open(os.path.join(OUT, "build_report.txt"), "w", encoding="utf-8")


def W(*a):
    s = " ".join(str(x) for x in a)
    print(s); log.write(s + "\n")


def clean(s, v):
    return s.where(s.isin(v))


def anyof(df, cols, yes, no):
    """1 if any item == yes, 0 if none is yes and at least one item == no, else missing."""
    sub = df[[c for c in cols if c in df]]
    o = pd.Series(np.nan, index=df.index)
    o[(sub == no).any(axis=1)] = 0.0
    o[(sub == yes).any(axis=1)] = 1.0
    return o


def wrank(x, w):
    """Survey-weighted percentile rank (0-1) of x within the cohort; missing stays missing."""
    x = pd.Series(x, dtype=float); w = pd.Series(w, index=x.index, dtype=float).fillna(0)
    ok = x.notna(); o = pd.Series(np.nan, index=x.index)
    xs = x[ok].sort_values(kind="mergesort"); ws = w[xs.index]
    cum = ws.cumsum() - ws / 2.0
    r = cum / ws.sum()
    r = r.groupby(xs.values).transform("mean")           # ties share a rank
    o[xs.index] = r.values
    return o


EXTRA = ["stroke", "heart", "asthma", "cancer", "dyslipidemia", "alone", "income"]


COLS = ["age", "male", "bmi", "srh", "edu", "arthritis", "active", "waist",
        "diabetes", "hypertension", "smoker", "depressed",
        "y", "y_any", "wt", "stratum", "cluster", "country", "set", "bmi_measured"]

# ---------------------------------------------------------------- KNHANES
def build_kn(fname, year):
    meta = pyreadstat.read_sav(os.path.join(KN, fname), metadataonly=True, encoding="LATIN1")[1]
    want = ["ID", "age", "sex", "HE_BMI", "HE_wc", "D_1_1", "educ", "DM1_dg", "LQ_1HT",
            "BE3_75", "BE3_76", "BE3_77", "BE3_78", "BE3_85", "BE3_86", "BE3_87", "BE3_88",
            "wt_itvex", "kstrata", "psu", "DE1_dg", "DI1_dg", "BS3_1", "LQ_5HT",
            # extra predictors (not collected in KNHANES 2023 except dyslipidemia, household size, income)
            "DI3_dg", "DI5_dg", "DI6_dg", "DJ4_dg", "DI2_dg", "cfam", "ainc"] + \
           [f"DC{k}_dg" for k in (1, 2, 3, 4, 5, 6, 7, 11, 12)]
    d, _ = pyreadstat.read_sav(os.path.join(KN, fname), usecols=[c for c in want if c in meta.column_names],
                               encoding="LATIN1")
    for c in want:
        if c not in d: d[c] = np.nan
    n0 = len(d)
    d = d[d.age >= 50]
    n1 = len(d)
    d = d[d.LQ_1HT.between(1, 4)]
    W(f"KNHANES {year}: total {n0} -> age50+ {n1} -> outcome observed {len(d)}")

    ec = clean(d.educ, list(range(1, 9)))
    edu = pd.Series(np.nan, index=d.index); edu[ec <= 4] = 0; edu[ec == 5] = 1; edu[ec >= 6] = 2

    def lt(yn, days, hh, mm):
        yn = yn.where(yn.isin([1, 2])); days = days.where(days.between(1, 7))
        hh = hh.where(hh.between(0, 23)); mm = mm.where(mm.between(0, 59))
        dur = (hh.fillna(0) * 60 + mm.fillna(0)).where(~(hh.isna() & mm.isna()))
        o = pd.Series(np.nan, index=yn.index); o[yn == 2] = 0
        ok = (yn == 1) & days.notna() & dur.notna(); o[ok] = days[ok] * dur[ok]
        return o
    mvpa = lt(d.BE3_85, d.BE3_86, d.BE3_87, d.BE3_88) + 2 * lt(d.BE3_75, d.BE3_76, d.BE3_77, d.BE3_78)
    active = (mvpa >= 150).astype(float).where(mvpa.notna())

    cfam = d.cfam.where(d.cfam.between(1, 20))
    extra = dict(
        stroke=clean(d.DI3_dg, [0, 1]).astype(float),
        heart=anyof(d, ["DI5_dg", "DI6_dg"], 1, 0),              # myocardial infarction or angina
        asthma=clean(d.DJ4_dg, [0, 1]).astype(float),
        cancer=anyof(d, [f"DC{k}_dg" for k in (1, 2, 3, 4, 5, 6, 7, 11, 12)], 1, 0),
        dyslipidemia=clean(d.DI2_dg, [0, 1]).astype(float),
        alone=(cfam == 1).astype(float).where(cfam.notna()),
        income=wrank(d.ainc.where(d.ainc > 0) / np.sqrt(cfam), d.wt_itvex),   # equivalised, ranked within year
    )
    return pd.DataFrame(dict(
        **extra,
        age=d.age.astype(float), male=clean(d.sex, [1, 2]).map({1: 1.0, 2: 0.0}),
        bmi=d.HE_BMI.astype(float), waist=d.HE_wc.astype(float),
        srh=clean(d.D_1_1, [1, 2, 3, 4, 5]).astype(float), edu=edu,
        arthritis=clean(d.DM1_dg, [0, 1]).astype(float), active=active,
        diabetes=clean(d.DE1_dg, [0, 1]).astype(float), hypertension=clean(d.DI1_dg, [0, 1]).astype(float),
        smoker=clean(d.BS3_1, [1, 2, 3, 8]).map({1: 1.0, 2: 1.0, 3: 0.0, 8: 0.0}),
        depressed=(clean(d.LQ_5HT, [1, 2, 3, 4]) >= 2).astype(float).where(clean(d.LQ_5HT, [1, 2, 3, 4]).notna()),
        y=(d.LQ_1HT >= 3).astype(int), y_any=(d.LQ_1HT >= 2).astype(int),
        wt=d.wt_itvex.astype(float), stratum=f"KN{year}_" + d.kstrata.astype(str),
        cluster=f"KN{year}_" + d.psu.astype(str), country="Korea", bmi_measured=1.0,
    ))

kn19, kn21, kn23 = build_kn("HN19_all.sav", 2019), build_kn("HN21_all.sav", 2021), build_kn("HN23_ALL.sav", 2023)
dev = pd.concat([kn19, kn21], ignore_index=True)
dev["wt"] = dev["wt"] / 2.0            # two pooled survey years
dev["set"] = "KN_dev"; kn23["set"] = "KN_2023"

# ---------------------------------------------------------------- NHANES
rd = lambda f: pd.read_sas(os.path.join(NH, f + ".xpt"), format="xport")
n = (rd("DEMO_L")[["SEQN", "RIDSTATR", "RIDAGEYR", "RIAGENDR", "DMDEDUC2", "WTMEC2YR", "SDMVPSU", "SDMVSTRA",
                    "DMDHHSIZ", "INDFMPIR"]]
     .merge(rd("BMX_L")[["SEQN", "BMXBMI", "BMXWAIST"]], on="SEQN", how="left")
     .merge(rd("HUQ_L")[["SEQN", "HUQ010"]], on="SEQN", how="left")
     .merge(rd("MCQ_L")[["SEQN", "MCQ160A", "MCQ010", "MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E", "MCQ160F",
                         "MCQ220"]], on="SEQN", how="left")
     .merge(rd("FNQ_L")[["SEQN", "FNQ440"]], on="SEQN", how="left")
     .merge(rd("DIQ_L")[["SEQN", "DIQ010"]], on="SEQN", how="left")
     .merge(rd("BPQ_L")[["SEQN", "BPQ020", "BPQ080"]], on="SEQN", how="left")
     .merge(rd("SMQ_L")[["SEQN", "SMQ020", "SMQ040"]], on="SEQN", how="left")
     .merge(rd("DPQ_L")[["SEQN", "DPQ020"]], on="SEQN", how="left")
     .merge(rd("PAQ_L")[["SEQN", "PAD790Q", "PAD790U", "PAD800", "PAD810Q", "PAD810U", "PAD820"]], on="SEQN", how="left"))
n0 = len(n); n = n[(n.RIDSTATR == 2) & (n.RIDAGEYR >= 50)]; n1 = len(n)
n = n[n.FNQ440.between(1, 4)]
W(f"NHANES 2021-23: total {n0} -> MEC-examined age50+ {n1} -> outcome observed {len(n)}")
for c in ["PAD790U", "PAD810U"]:
    n[c] = n[c].apply(lambda v: v.decode().strip() if isinstance(v, bytes) else v)
UF = {"D": 7.0, "W": 1.0, "M": 12.0 / 52.0, "Y": 1.0 / 52.0}
def nh_min(q, u, m):
    q = q.astype(float).where(~q.isin([7777, 9999])).mask(lambda s: s.abs() < 1e-6, 0.0)
    m = m.astype(float).where(~m.isin([7777, 9999])).mask(lambda s: s.abs() < 1e-6, 0.0)
    uf = u.map(UF); o = pd.Series(np.nan, index=q.index); o[q == 0] = 0
    ok = (q > 0) & m.notna() & uf.notna(); o[ok] = q[ok] * uf[ok] * m[ok]
    return o
mvpa = nh_min(n.PAD790Q, n.PAD790U, n.PAD800) + 2 * nh_min(n.PAD810Q, n.PAD810U, n.PAD820)
for c in ["DIQ010", "BPQ020", "SMQ020", "SMQ040", "DPQ020", "MCQ010", "MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E",
          "MCQ160F", "MCQ220", "BPQ080", "DMDHHSIZ"]:
    n[c] = n[c].round()                                    # xport stores 0 as 5.4e-79
smk = pd.Series(np.nan, index=n.index); smk[n.SMQ020 == 2] = 0; smk[n.SMQ040 == 3] = 0; smk[n.SMQ040.isin([1, 2])] = 1
dq = clean(n.DPQ020, [0, 1, 2, 3])
e = clean(n.DMDEDUC2, [1, 2, 3, 4, 5]); edu = pd.Series(np.nan, index=n.index)
edu[e.isin([1, 2])] = 0; edu[e == 3] = 1; edu[e.isin([4, 5])] = 2
nh = pd.DataFrame(dict(
    stroke=clean(n.MCQ160F, [1, 2]).map({1: 1.0, 2: 0.0}),
    heart=anyof(n, ["MCQ160B", "MCQ160C", "MCQ160D", "MCQ160E"], 1, 2),   # heart failure, CHD, angina, MI
    asthma=clean(n.MCQ010, [1, 2]).map({1: 1.0, 2: 0.0}),
    cancer=clean(n.MCQ220, [1, 2]).map({1: 1.0, 2: 0.0}),
    dyslipidemia=clean(n.BPQ080, [1, 2]).map({1: 1.0, 2: 0.0}),
    alone=(n.DMDHHSIZ == 1).astype(float).where(n.DMDHHSIZ.between(1, 20)),
    income=wrank(n.INDFMPIR, n.WTMEC2YR),                 # income-to-poverty ratio, ranked within cohort
    age=n.RIDAGEYR.astype(float), male=clean(n.RIAGENDR, [1, 2]).map({1: 1.0, 2: 0.0}),
    bmi=n.BMXBMI.astype(float), waist=n.BMXWAIST.astype(float),
    srh=clean(n.HUQ010, [1, 2, 3, 4, 5]).astype(float), edu=edu,
    arthritis=clean(n.MCQ160A, [1, 2]).map({1: 1.0, 2: 0.0}),
    active=(mvpa >= 150).astype(float).where(mvpa.notna()),
    diabetes=clean(n.DIQ010, [1, 2, 3]).map({1: 1.0, 2: 0.0, 3: 0.0}),
    hypertension=clean(n.BPQ020, [1, 2]).map({1: 1.0, 2: 0.0}), smoker=smk,
    depressed=(dq >= 1).astype(float).where(dq.notna()),
    y=(n.FNQ440 >= 3).astype(int), y_any=(n.FNQ440 >= 2).astype(int),
    wt=n.WTMEC2YR.astype(float), stratum="NH_" + n.SDMVSTRA.astype(int).astype(str),
    cluster="NH_" + n.SDMVSTRA.astype(int).astype(str) + "_" + n.SDMVPSU.astype(int).astype(str),
    country="USA", set="NHANES", bmi_measured=1.0))

# ---------------------------------------------------------------- PNS 2019
pos = {"V0024": (3, 7), "UPA_PNS": (10, 9), "V0025A": (33, 1), "C006": (108, 1), "C008": (117, 3),
       "G070": (337, 1), "G071": (338, 1), "J001": (370, 1), "P00104": (607, 5), "P00404": (617, 3),
       "P034": (673, 1), "P035": (674, 1), "P03701": (675, 2), "P03702": (677, 2), "P036": (679, 2),
       "Q079": (958, 1), "W001": (1336, 1), "W00101": (1337, 5), "W00103": (1347, 5),
       "W00201": (1352, 5), "W00203": (1362, 5), "V00291": (1426, 14), "VDD004A": (1514, 1),
       "N016": (570, 1), "P050": (711, 1), "Q00201": (807, 1), "Q03001": (849, 1),
       "Q068": (934, 1), "Q06306": (920, 1), "Q074": (944, 1), "Q120": (1031, 1), "Q060": (911, 1),
       "V0022": (29, 2), "VDF003": (1527, 8)}
p = pd.read_fwf(os.path.join(PN, "data", "PNS_2019.txt"), colspecs=[(a - 1, a - 1 + w) for a, w in pos.values()],
                names=list(pos), dtype=str)
for c in p:
    if c not in ("V0024", "UPA_PNS"): p[c] = pd.to_numeric(p[c], errors="coerce")
n0 = len(p); p = p[(p.V0025A == 1) & (p.C008 >= 50)]; n1 = len(p)
mob = p[["G070", "G071"]].where(p[["G070", "G071"]].isin([1, 2, 3, 4])).max(axis=1)
p = p[mob.notna()]; mob = mob[mob.notna()]
W(f"PNS 2019: total persons {n0} -> selected resident age50+ {n1} -> outcome observed {len(p)}")
for c in ["W00101", "W00103", "W00201", "W00203", "P00104"]:
    if p[c].median() > 300: p[c] = p[c] / 10.0           # implied decimal (SAS 5.1)
mw = p[["W00101", "W00103"]].mean(axis=1); mh = p[["W00201", "W00203"]].mean(axis=1)
bmi_meas = (mw / (mh / 100) ** 2).where(p.W001 == 1)
bmi_self = p.P00104 / (p.P00404.where(p.P00404.between(100, 230)) / 100) ** 2
bmi_meas = bmi_meas.where(bmi_meas.between(12, 70)); bmi_self = bmi_self.where(bmi_self.between(12, 70))
ve = clean(p.VDD004A, [1, 2, 3, 4, 5, 6, 7]); edu = pd.Series(np.nan, index=p.index)
edu[ve <= 4] = 0; edu[ve == 5] = 1; edu[ve >= 6] = 2
dur = (p.P03701.where(p.P03701.between(0, 24)).fillna(0) * 60 + p.P03702.where(p.P03702.between(0, 59)).fillna(0))
dur = dur.where(~(p.P03701.isna() & p.P03702.isna()))
vigorous = p.P036.isin([3, 4, 6, 9, 10, 12, 13, 15])
mvpa = pd.Series(np.nan, index=p.index); mvpa[p.P034 == 2] = 0
ok = (p.P034 == 1) & p.P035.between(0, 7) & dur.notna()
mvpa[ok] = p.P035[ok] * dur[ok] * np.where(vigorous[ok], 2.0, 1.0)
yn = lambda s: clean(s, [1, 2]).map({1: 1.0, 2: 0.0})
pn = pd.DataFrame(dict(
    stroke=yn(p.Q068), heart=yn(p.Q06306), asthma=yn(p.Q074), cancer=yn(p.Q120), dyslipidemia=yn(p.Q060),
    alone=(p.V0022 == 1).astype(float).where(p.V0022.between(1, 30)),
    income_raw=p.VDF003.astype(float),                     # household income per capita; ranked after weight filter
    age=p.C008.astype(float), male=clean(p.C006, [1, 2]).map({1: 1.0, 2: 0.0}),
    bmi=bmi_meas, bmi_self=bmi_self, waist=np.nan,
    srh=clean(p.J001, [1, 2, 3, 4, 5]).astype(float), edu=edu,
    arthritis=clean(p.Q079, [1, 2]).map({1: 1.0, 2: 0.0}),
    active=(mvpa >= 150).astype(float).where(mvpa.notna()),
    diabetes=clean(p.Q03001, [1, 2]).map({1: 1.0, 2: 0.0}),
    hypertension=clean(p.Q00201, [1, 2]).map({1: 1.0, 2: 0.0}),
    smoker=clean(p.P050, [1, 2, 3]).map({1: 1.0, 2: 1.0, 3: 0.0}),
    depressed=(clean(p.N016, [1, 2, 3, 4]) >= 2).astype(float).where(clean(p.N016, [1, 2, 3, 4]).notna()),
    y=(mob >= 3).astype(int), y_any=(mob >= 2).astype(int),
    wt=p.V00291.astype(float) / 1.0, stratum="PN_" + p.V0024, cluster="PN_" + p.UPA_PNS,
    country="Brazil", set="PNS", bmi_measured=(p.W001 == 1).astype(float)))
n_before = len(pn); pn = pn[pn.wt.notna()]
pn["income"] = wrank(pn.pop("income_raw"), pn.wt)
W(f"PNS 2019: dropped {n_before - len(pn)} selected residents without a selected-resident weight (V00291) -> {len(pn)}")

# ---------------------------------------------------------------- report and save
for name, df in [("KN_dev", dev), ("KN_2023", kn23), ("NHANES", nh), ("PNS", pn)]:
    wprev = np.average(df.y, weights=df.wt)
    W(f"\n[{name}] n={len(df)}  events={int(df.y.sum())}  crude prev={df.y.mean():.3f}  weighted prev={wprev:.3f}")
    for c in ["age", "male", "bmi", "srh", "edu", "arthritis", "active", "waist", "diabetes", "hypertension", "smoker", "depressed"] + EXTRA + (["bmi_self"] if name == "PNS" else []):
        W(f"   {c:10s} missing {df[c].isna().mean()*100:5.1f}%   mean {df[c].mean():.2f}")
    df.reset_index(drop=True).to_parquet(os.path.join(OUT, f"{name}.parquet"))
W("\nPNS measured-BMI subsample (W001==1): n=%d events=%d" % ((pn.bmi.notna()).sum(), pn.y[pn.bmi.notna()].sum()))
log.close()
