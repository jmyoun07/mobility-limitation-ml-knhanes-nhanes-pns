# Mobility limitation prediction: KNHANES development, NHANES and PNS external validation

Reproducibility package for the study "Development and external validation of an explainable machine learning-based
prediction model for mobility limitation in adults aged 50 years and older: a multinational cross-sectional study in
Korea, the United States, and Brazil" (submitted to BMC Public Health).

The locked model is a logistic regression with four predictors (age, sex, body mass index, self-rated health),
developed in KNHANES 2019 and 2021, validated temporally in KNHANES 2023, and externally, without refitting, in
NHANES August 2021–August 2023 (USA) and the Pesquisa Nacional de Saúde 2019 (Brazil).

## Locked core model

    logit(p) = -13.106 + 0.0908 x age - 0.568 x male + 0.0952 x BMI + 0.956 x SRH

SRH is self-rated health scored 1 (very good) to 5 (very poor). All three locked models are in
`results/locked_lr_models.json`, with their coefficients on the original scale and the imputation medians. The
extended and full models are also given there.

## Code (`analysis_code/`)

| Script | Purpose |
|---|---|
| `common.py` | Predictor sets, algorithm grid, metrics (bootstrap AUC, calibration, net benefit) |
| `01_build_cohorts.py` | Harmonizes the four cohorts from the raw survey files |
| `02_develop_benchmark.py` | Nested cross-validation of eight algorithms (5 x 3 outer, 3-fold inner) |
| `03_lock_and_validate.py` | Selection rule, locking, temporal and external validation, subgroups, decision curves |
| `04_shap_and_figures.py`, `05_explainability.py` | Exact SHAP for the LR models and Figures 2–8 |
| `06_extended_ml.py` | Post hoc benchmark of 18 algorithms with 11 and 18 predictors |
| `07_fig1_redraw.py` | Figure 1 |

The random seed is 20261120. Aggregate results are in `results/`.
`results/supp_tables_S6-S8_S11-S12.md` contains Supplementary Tables S6, S7, S8, S11, and S12, numbered as in the
article's Supplementary File 2. The final model equations are in Supplementary Table S5.
`results/extended_ml/nested_cv.json` and `results/extended_ml/validation.json` hold the aggregate results of the post hoc
benchmark of 18 algorithms, the source of Supplementary Tables S9 and S10 (`citl` is the calibration intercept).

## Data

The survey microdata cannot be redistributed. Download them from the providers and place them as described at the
top of `01_build_cohorts.py`:

- KNHANES: https://knhanes.kdca.go.kr (registration required); files HN19_all.sav, HN21_all.sav, HN23_ALL.sav
- NHANES 2021–2023: https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx?Cycle=2021-2023 (L-cycle XPT files)
- PNS 2019: https://www.ibge.gov.br/estatisticas/sociais/saude/9160-pesquisa-nacional-de-saude.html (microdata PNS_2019.txt)

## Environment

Python 3.11.4; package versions are pinned in `requirements.txt`.
