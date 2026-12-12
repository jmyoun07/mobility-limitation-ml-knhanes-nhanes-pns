### Supplementary Table S6. Clinical utility at the development-fixed threshold and net benefit

| Set | Cohort | Threshold | Sensitivity | Specificity | Flagged per 1000 | Cases found per 1000 | Assessed per case | Net benefit at 0.05 | at 0.10 | at 0.20 | at 0.30 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Core | Korea dev. | 0.129 | 0.80 | 0.68 | 395 | 120 | 3.3 | 0.115 / 0.109 / 0.106 | 0.091 / 0.077 / 0.056 | 0.058 / 0.038 / −0.062 | 0.035 / 0.014 / −0.214 |
| Core | Korea 2023 | 0.129 | 0.76 | 0.71 | 352 | 95 | 3.7 | 0.087 / 0.081 / 0.079 | 0.066 / 0.052 / 0.028 | 0.041 / 0.023 / −0.094 | 0.026 / 0.012 / −0.250 |
| Core | USA | 0.129 | 0.85 | 0.57 | 491 | 119 | 4.1 | 0.102 / 0.089 / 0.095 | 0.077 / 0.040 / 0.045 | 0.041 / −0.001 / −0.075 | 0.020 / −0.012 / −0.228 |
| Core | Brazil, measured BMI | 0.129 | 0.72 | 0.73 | 316 | 74 | 4.3 | 0.070 / 0.057 / 0.055 | 0.047 / 0.028 / 0.003 | 0.023 / 0.002 / −0.122 | 0.010 / −0.001 / −0.282 |
| Core | Brazil, self-reported BMI | 0.129 | 0.72 | 0.75 | 298 | 77 | 3.9 | 0.072 / 0.060 / 0.059 | 0.052 / 0.031 / 0.007 | 0.029 / 0.007 / −0.117 | 0.016 / −0.002 / −0.277 |
| Extended | Korea dev. | 0.128 | 0.80 | 0.69 | 383 | 120 | 3.2 | 0.116 / 0.109 / 0.106 | 0.093 / 0.077 / 0.056 | 0.060 / 0.038 / −0.062 | 0.036 / 0.014 / −0.214 |
| Extended | USA | 0.128 | 0.85 | 0.65 | 422 | 120 | 3.5 | 0.106 / 0.089 / 0.095 | 0.086 / 0.040 / 0.045 | 0.055 / −0.001 / −0.075 | 0.033 / −0.012 / −0.228 |
| Extended | Brazil, measured BMI | 0.128 | 0.73 | 0.74 | 308 | 75 | 4.1 | 0.069 / 0.057 / 0.055 | 0.052 / 0.028 / 0.003 | 0.024 / 0.002 / −0.122 | 0.015 / −0.001 / −0.282 |
| Extended | Brazil, self-reported BMI | 0.128 | 0.73 | 0.77 | 283 | 77 | 3.7 | 0.073 / 0.060 / 0.059 | 0.054 / 0.031 / 0.007 | 0.032 / 0.007 / −0.117 | 0.019 / −0.002 / −0.277 |
| Full | Korea dev. | 0.131 | 0.80 | 0.71 | 366 | 120 | 3.0 | 0.117 / 0.109 / 0.106 | 0.095 / 0.077 / 0.056 | 0.062 / 0.038 / −0.062 | 0.040 / 0.014 / −0.214 |
| Full | USA | 0.131 | 0.83 | 0.69 | 381 | 116 | 3.3 | 0.108 / 0.089 / 0.095 | 0.086 / 0.040 / 0.045 | 0.056 / −0.001 / −0.075 | 0.036 / −0.012 / −0.228 |
| Full | Brazil, measured BMI | 0.131 | 0.71 | 0.76 | 285 | 73 | 3.9 | 0.068 / 0.057 / 0.055 | 0.050 / 0.028 / 0.003 | 0.025 / 0.002 / −0.122 | 0.012 / −0.001 / −0.282 |
| Full | Brazil, self-reported BMI | 0.131 | 0.71 | 0.79 | 265 | 75 | 3.5 | 0.074 / 0.060 / 0.059 | 0.055 / 0.031 / 0.007 | 0.033 / 0.007 / −0.117 | 0.020 / −0.002 / −0.277 |

Threshold chosen in development out-of-fold predictions to give 80% sensitivity, then applied unchanged. Net benefit shown as model / age–sex model / assess all.

### Supplementary Table S7. Mean absolute SHAP value (log-odds) by predictor and cohort

**Core model**

| Predictor | Korea (development) | Korea 2023 | USA | Brazil (measured BMI) | Brazil (self-reported BMI) |
| --- | --- | --- | --- | --- | --- |
| Age | 0.726 | 0.679 | 0.650 | 0.774 | 0.762 |
| Male sex | 0.278 | 0.278 | 0.280 | 0.283 | 0.280 |
| BMI | 0.241 | 0.241 | 0.619 | 0.407 | 0.379 |
| Self-rated health | 0.551 | 0.558 | 0.743 | 0.660 | 0.674 |

**Full model**

| Predictor | Korea (development) | USA | Brazil (measured BMI) | Brazil (self-reported BMI) |
| --- | --- | --- | --- | --- |
| Age | 0.668 | 0.599 | 0.712 | 0.702 |
| Self-rated health | 0.449 | 0.606 | 0.538 | 0.549 |
| Depressed mood | 0.323 | 0.307 | 0.312 | 0.311 |
| BMI | 0.217 | 0.557 | 0.367 | 0.342 |
| Arthritis | 0.198 | 0.296 | 0.176 | 0.178 |
| Male sex | 0.197 | 0.199 | 0.201 | 0.199 |
| Physically active | 0.174 | 0.411 | 0.214 | 0.234 |
| Education | 0.083 | 0.114 | 0.092 | 0.093 |
| Current smoking | 0.083 | 0.087 | 0.088 | 0.084 |
| Diabetes | 0.068 | 0.073 | 0.064 | 0.065 |
| Hypertension | 0.033 | 0.034 | 0.034 | 0.034 |

SHAP values computed exactly for the logistic model with the development data as background (βj × deviation from the development mean on the standardised input scale).

### Supplementary Table S8. Performance of all algorithms in every cohort

| Set | Cohort | Algorithm | AUC (95% CI) | ΔAUC vs LR (95% CI) | Calibration intercept | Calibration slope | Brier |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Core | Korea dev. | Logistic regression | 0.816 (0.802–0.830) | reference | 0.00 | 1.07 | 0.102 |
| Core | Korea dev. | Random forest | 0.819 (0.806–0.833) | +0.004 (−0.002, 0.010) | 0.00 | 1.08 | 0.102 |
| Core | Korea dev. | XGBoost | 0.821 (0.808–0.834) | +0.006 (0.002, 0.010) | 0.00 | 1.00 | 0.101 |
| Core | Korea dev. | LightGBM | 0.822 (0.809–0.834) | +0.006 (0.001, 0.011) | 0.00 | 0.99 | 0.101 |
| Core | Korea dev. | Hist. gradient boosting | 0.819 (0.806–0.832) | +0.004 (−0.001, 0.008) | 0.00 | 0.99 | 0.102 |
| Core | Korea dev. | Stacking | 0.822 (0.810–0.834) | +0.007 (0.003, 0.011) | 0.01 | 1.05 | 0.103 |
| Core | Korea dev. | Multilayer perceptron | 0.794 (0.781–0.808) | −0.022 (−0.027, −0.016) | −0.05 | 1.05 | 0.107 |
| Core | Korea dev. | Support vector machine | 0.731 (0.711–0.750) | −0.085 (−0.100, −0.070) | −0.02 | 0.96 | 0.113 |
| Core | Korea 2023 | Logistic regression | 0.807 (0.784–0.828) | reference | −0.13 | 1.01 | 0.090 |
| Core | Korea 2023 | Random forest | 0.810 (0.789–0.830) | +0.004 (−0.005, 0.013) | −0.13 | 1.12 | 0.090 |
| Core | Korea 2023 | XGBoost | 0.814 (0.793–0.833) | +0.007 (0.000, 0.015) | −0.13 | 1.02 | 0.089 |
| Core | Korea 2023 | LightGBM | 0.813 (0.792–0.832) | +0.006 (−0.001, 0.014) | −0.13 | 1.00 | 0.089 |
| Core | Korea 2023 | Hist. gradient boosting | 0.810 (0.787–0.830) | +0.003 (−0.004, 0.011) | −0.13 | 1.00 | 0.089 |
| Core | Korea 2023 | Stacking | 0.814 (0.792–0.834) | +0.007 (0.001, 0.013) | −0.10 | 1.10 | 0.089 |
| Core | Korea 2023 | Multilayer perceptron | 0.808 (0.787–0.827) | +0.001 (−0.004, 0.007) | −0.15 | 1.00 | 0.091 |
| Core | Korea 2023 | Support vector machine | 0.720 (0.689–0.744) | −0.088 (−0.111, −0.065) | −0.16 | 1.06 | 0.098 |
| Core | USA | Logistic regression | 0.801 (0.782–0.820) | reference | −0.55 | 0.85 | 0.107 |
| Core | USA | Random forest | 0.786 (0.767–0.808) | −0.015 (−0.026, −0.005) | −0.35 | 1.26 | 0.104 |
| Core | USA | XGBoost | 0.797 (0.779–0.817) | −0.004 (−0.011, 0.004) | −0.59 | 0.95 | 0.107 |
| Core | USA | LightGBM | 0.797 (0.778–0.818) | −0.004 (−0.012, 0.004) | −0.58 | 0.95 | 0.107 |
| Core | USA | Hist. gradient boosting | 0.793 (0.774–0.815) | −0.007 (−0.015, 0.000) | −0.58 | 0.93 | 0.108 |
| Core | USA | Stacking | 0.800 (0.781–0.820) | −0.001 (−0.008, 0.005) | −0.37 | 1.01 | 0.102 |
| Core | USA | Multilayer perceptron | 0.787 (0.770–0.809) | −0.013 (−0.021, −0.006) | −0.42 | 0.96 | 0.106 |
| Core | USA | Support vector machine | 0.761 (0.738–0.784) | −0.040 (−0.057, −0.025) | −0.18 | 1.10 | 0.104 |
| Core | Brazil, measured BMI | Logistic regression | 0.802 (0.777–0.826) | reference | −0.30 | 0.88 | 0.081 |
| Core | Brazil, measured BMI | Random forest | 0.768 (0.739–0.800) | −0.034 (−0.045, −0.023) | −0.34 | 1.05 | 0.083 |
| Core | Brazil, measured BMI | XGBoost | 0.776 (0.749–0.804) | −0.027 (−0.034, −0.018) | −0.35 | 0.85 | 0.084 |
| Core | Brazil, measured BMI | LightGBM | 0.773 (0.745–0.803) | −0.029 (−0.038, −0.020) | −0.37 | 0.83 | 0.085 |
| Core | Brazil, measured BMI | Hist. gradient boosting | 0.771 (0.744–0.800) | −0.031 (−0.039, −0.022) | −0.37 | 0.84 | 0.085 |
| Core | Brazil, measured BMI | Stacking | 0.781 (0.754–0.809) | −0.021 (−0.029, −0.014) | −0.27 | 1.03 | 0.082 |
| Core | Brazil, measured BMI | Multilayer perceptron | 0.791 (0.764–0.816) | −0.012 (−0.017, −0.006) | −0.32 | 0.88 | 0.082 |
| Core | Brazil, measured BMI | Support vector machine | 0.674 (0.634–0.709) | −0.129 (−0.161, −0.100) | −0.31 | 0.98 | 0.087 |
| Core | Brazil, self-reported BMI | Logistic regression | 0.813 (0.806–0.820) | reference | −0.21 | 0.93 | 0.079 |
| Core | Brazil, self-reported BMI | Random forest | 0.794 (0.785–0.801) | −0.019 (−0.023, −0.016) | −0.24 | 1.16 | 0.081 |
| Core | Brazil, self-reported BMI | XGBoost | 0.801 (0.793–0.808) | −0.012 (−0.014, −0.009) | −0.25 | 0.96 | 0.081 |
| Core | Brazil, self-reported BMI | LightGBM | 0.799 (0.791–0.806) | −0.014 (−0.017, −0.011) | −0.25 | 0.93 | 0.081 |
| Core | Brazil, self-reported BMI | Hist. gradient boosting | 0.798 (0.789–0.805) | −0.015 (−0.018, −0.013) | −0.26 | 0.95 | 0.081 |
| Core | Brazil, self-reported BMI | Stacking | 0.803 (0.795–0.810) | −0.010 (−0.012, −0.008) | −0.20 | 1.15 | 0.080 |
| Core | Brazil, self-reported BMI | Multilayer perceptron | 0.809 (0.801–0.815) | −0.004 (−0.006, −0.003) | −0.21 | 0.95 | 0.080 |
| Core | Brazil, self-reported BMI | Support vector machine | 0.705 (0.694–0.715) | −0.108 (−0.115, −0.100) | −0.26 | 1.25 | 0.086 |
| Extended | Korea dev. | Logistic regression | 0.825 (0.812–0.838) | reference | 0.00 | 1.01 | 0.101 |
| Extended | Korea dev. | Random forest | 0.828 (0.815–0.841) | +0.003 (−0.002, 0.009) | 0.00 | 1.21 | 0.101 |
| Extended | Korea dev. | XGBoost | 0.830 (0.817–0.843) | +0.006 (0.001, 0.010) | 0.00 | 1.01 | 0.099 |
| Extended | Korea dev. | LightGBM | 0.830 (0.818–0.843) | +0.006 (0.001, 0.010) | 0.00 | 0.99 | 0.099 |
| Extended | Korea dev. | Hist. gradient boosting | 0.827 (0.814–0.840) | +0.003 (−0.002, 0.007) | 0.00 | 0.99 | 0.100 |
| Extended | Korea dev. | Stacking | 0.830 (0.817–0.843) | +0.005 (0.002, 0.009) | 0.00 | 1.04 | 0.101 |
| Extended | Korea dev. | Multilayer perceptron | 0.812 (0.799–0.826) | −0.012 (−0.018, −0.007) | −0.09 | 1.15 | 0.103 |
| Extended | Korea dev. | Support vector machine | 0.738 (0.718–0.756) | −0.087 (−0.103, −0.072) | −0.01 | 1.04 | 0.112 |
| Extended | USA | Logistic regression | 0.834 (0.816–0.851) | reference | −0.37 | 0.90 | 0.098 |
| Extended | USA | Random forest | 0.826 (0.811–0.844) | −0.008 (−0.017, 0.001) | −0.25 | 1.60 | 0.099 |
| Extended | USA | XGBoost | 0.833 (0.817–0.849) | −0.001 (−0.008, 0.006) | −0.29 | 0.98 | 0.096 |
| Extended | USA | LightGBM | 0.832 (0.817–0.849) | −0.002 (−0.009, 0.005) | −0.28 | 1.01 | 0.096 |
| Extended | USA | Hist. gradient boosting | 0.829 (0.812–0.846) | −0.005 (−0.013, 0.003) | −0.27 | 0.97 | 0.097 |
| Extended | USA | Stacking | 0.835 (0.819–0.853) | +0.001 (−0.005, 0.007) | −0.20 | 1.15 | 0.095 |
| Extended | USA | Multilayer perceptron | 0.839 (0.822–0.857) | +0.005 (0.000, 0.010) | −0.15 | 1.15 | 0.094 |
| Extended | USA | Support vector machine | 0.710 (0.676–0.740) | −0.124 (−0.149, −0.098) | −0.04 | 1.49 | 0.104 |
| Extended | Brazil, measured BMI | Logistic regression | 0.814 (0.789–0.837) | reference | −0.24 | 0.93 | 0.079 |
| Extended | Brazil, measured BMI | Random forest | 0.786 (0.761–0.814) | −0.028 (−0.041, −0.016) | −0.40 | 1.30 | 0.082 |
| Extended | Brazil, measured BMI | XGBoost | 0.794 (0.770–0.821) | −0.020 (−0.028, −0.011) | −0.33 | 0.91 | 0.082 |
| Extended | Brazil, measured BMI | LightGBM | 0.789 (0.765–0.816) | −0.025 (−0.034, −0.016) | −0.33 | 0.89 | 0.083 |
| Extended | Brazil, measured BMI | Hist. gradient boosting | 0.790 (0.765–0.817) | −0.024 (−0.032, −0.016) | −0.35 | 0.90 | 0.082 |
| Extended | Brazil, measured BMI | Stacking | 0.799 (0.775–0.825) | −0.015 (−0.024, −0.007) | −0.25 | 1.08 | 0.080 |
| Extended | Brazil, measured BMI | Multilayer perceptron | 0.811 (0.786–0.834) | −0.003 (−0.008, 0.002) | −0.18 | 1.04 | 0.079 |
| Extended | Brazil, measured BMI | Support vector machine | 0.686 (0.653–0.723) | −0.129 (−0.159, −0.099) | −0.30 | 1.23 | 0.087 |
| Extended | Brazil, self-reported BMI | Logistic regression | 0.828 (0.821–0.834) | reference | −0.13 | 0.98 | 0.077 |
| Extended | Brazil, self-reported BMI | Random forest | 0.813 (0.805–0.820) | −0.015 (−0.019, −0.012) | −0.29 | 1.43 | 0.080 |
| Extended | Brazil, self-reported BMI | XGBoost | 0.820 (0.813–0.827) | −0.008 (−0.010, −0.005) | −0.20 | 1.02 | 0.078 |
| Extended | Brazil, self-reported BMI | LightGBM | 0.817 (0.810–0.824) | −0.011 (−0.013, −0.008) | −0.19 | 0.99 | 0.079 |
| Extended | Brazil, self-reported BMI | Hist. gradient boosting | 0.817 (0.809–0.824) | −0.011 (−0.014, −0.009) | −0.21 | 1.00 | 0.079 |
| Extended | Brazil, self-reported BMI | Stacking | 0.822 (0.815–0.829) | −0.006 (−0.008, −0.003) | −0.16 | 1.20 | 0.078 |
| Extended | Brazil, self-reported BMI | Multilayer perceptron | 0.826 (0.819–0.832) | −0.002 (−0.004, −0.001) | −0.07 | 1.11 | 0.077 |
| Extended | Brazil, self-reported BMI | Support vector machine | 0.711 (0.702–0.719) | −0.117 (−0.126, −0.109) | −0.25 | 1.48 | 0.088 |
| Full | Korea dev. | Logistic regression | 0.834 (0.821–0.847) | reference | 0.00 | 1.00 | 0.099 |
| Full | Korea dev. | Random forest | 0.833 (0.821–0.846) | 0.000 (−0.005, 0.005) | 0.00 | 1.26 | 0.100 |
| Full | Korea dev. | XGBoost | 0.838 (0.826–0.851) | +0.005 (0.001, 0.009) | 0.00 | 1.01 | 0.098 |
| Full | Korea dev. | LightGBM | 0.839 (0.826–0.851) | +0.006 (0.001, 0.010) | 0.00 | 1.00 | 0.098 |
| Full | Korea dev. | Hist. gradient boosting | 0.836 (0.823–0.849) | +0.003 (−0.002, 0.007) | 0.00 | 1.00 | 0.098 |
| Full | Korea dev. | Stacking | 0.837 (0.825–0.850) | +0.004 (0.000, 0.007) | 0.00 | 1.04 | 0.100 |
| Full | Korea dev. | Multilayer perceptron | 0.820 (0.807–0.833) | −0.014 (−0.019, −0.009) | −0.07 | 1.16 | 0.102 |
| Full | Korea dev. | Support vector machine | 0.749 (0.730–0.766) | −0.085 (−0.101, −0.070) | −0.01 | 1.01 | 0.110 |
| Full | USA | Logistic regression | 0.839 (0.820–0.855) | reference | −0.26 | 0.90 | 0.096 |
| Full | USA | Random forest | 0.824 (0.809–0.843) | −0.014 (−0.024, −0.005) | −0.23 | 1.56 | 0.099 |
| Full | USA | XGBoost | 0.838 (0.823–0.855) | −0.001 (−0.008, 0.006) | −0.21 | 1.00 | 0.094 |
| Full | USA | LightGBM | 0.835 (0.820–0.852) | −0.004 (−0.010, 0.004) | −0.20 | 1.03 | 0.095 |
| Full | USA | Hist. gradient boosting | 0.831 (0.814–0.848) | −0.008 (−0.017, 0.000) | −0.21 | 0.97 | 0.096 |
| Full | USA | Stacking | 0.839 (0.824–0.857) | 0.000 (−0.005, 0.007) | −0.16 | 1.15 | 0.094 |
| Full | USA | Multilayer perceptron | 0.840 (0.824–0.858) | +0.002 (−0.002, 0.006) | −0.21 | 1.13 | 0.094 |
| Full | USA | Support vector machine | 0.726 (0.703–0.756) | −0.112 (−0.134, −0.090) | −0.02 | 1.46 | 0.107 |
| Full | Brazil, measured BMI | Logistic regression | 0.812 (0.788–0.835) | reference | −0.19 | 0.88 | 0.079 |
| Full | Brazil, measured BMI | Random forest | 0.786 (0.763–0.816) | −0.026 (−0.039, −0.014) | −0.34 | 1.19 | 0.081 |
| Full | Brazil, measured BMI | XGBoost | 0.794 (0.770–0.821) | −0.018 (−0.027, −0.010) | −0.25 | 0.88 | 0.082 |
| Full | Brazil, measured BMI | LightGBM | 0.788 (0.764–0.816) | −0.024 (−0.033, −0.015) | −0.28 | 0.85 | 0.083 |
| Full | Brazil, measured BMI | Hist. gradient boosting | 0.790 (0.767–0.816) | −0.023 (−0.031, −0.014) | −0.26 | 0.87 | 0.082 |
| Full | Brazil, measured BMI | Stacking | 0.801 (0.777–0.828) | −0.012 (−0.020, −0.003) | −0.19 | 1.04 | 0.080 |
| Full | Brazil, measured BMI | Multilayer perceptron | 0.811 (0.788–0.836) | −0.001 (−0.005, 0.003) | −0.18 | 0.95 | 0.079 |
| Full | Brazil, measured BMI | Support vector machine | 0.654 (0.619–0.693) | −0.158 (−0.191, −0.127) | −0.33 | 0.99 | 0.087 |
| Full | Brazil, self-reported BMI | Logistic regression | 0.830 (0.824–0.837) | reference | −0.08 | 0.95 | 0.076 |
| Full | Brazil, self-reported BMI | Random forest | 0.817 (0.809–0.823) | −0.014 (−0.017, −0.010) | −0.23 | 1.32 | 0.079 |
| Full | Brazil, self-reported BMI | XGBoost | 0.824 (0.817–0.830) | −0.007 (−0.009, −0.005) | −0.13 | 0.99 | 0.078 |
| Full | Brazil, self-reported BMI | LightGBM | 0.820 (0.812–0.826) | −0.011 (−0.013, −0.008) | −0.15 | 0.96 | 0.078 |
| Full | Brazil, self-reported BMI | Hist. gradient boosting | 0.819 (0.812–0.826) | −0.011 (−0.013, −0.008) | −0.13 | 0.98 | 0.078 |
| Full | Brazil, self-reported BMI | Stacking | 0.827 (0.820–0.834) | −0.003 (−0.005, −0.001) | −0.12 | 1.18 | 0.077 |
| Full | Brazil, self-reported BMI | Multilayer perceptron | 0.830 (0.824–0.836) | 0.000 (−0.001, 0.001) | −0.08 | 1.01 | 0.077 |
| Full | Brazil, self-reported BMI | Support vector machine | 0.688 (0.677–0.698) | −0.142 (−0.151, −0.133) | −0.28 | 1.21 | 0.086 |

Korea development values are out-of-fold predictions from nested cross-validation. AUC confidence intervals used 1000 bootstrap samples for logistic regression and 300 for other algorithms; ΔAUC used 500 paired bootstrap samples. The extended and full sets could not be evaluated in Korea 2023 (arthritis not collected).

### Supplementary Table S11. Subgroup AUC (95% CI) of the core model

| Subgroup | Korea dev. | Korea 2023 | USA | Brazil, measured BMI | Brazil, self-reported BMI |
| --- | --- | --- | --- | --- | --- |
| Women | 0.808 (0.791–0.824); n 3882, events 723 | 0.802 (0.778–0.831); n 2004, events 303 | 0.814 (0.791–0.840); n 2010, events 319 | 0.779 (0.747–0.810); n 1501, events 199 | 0.814 (0.804–0.822); n 20798, events 2763 |
| Men | 0.806 (0.780–0.834); n 2885, events 294 | 0.797 (0.753–0.838); n 1507, events 135 | 0.777 (0.744–0.805); n 1693, events 200 | 0.812 (0.772–0.850); n 1459, events 104 | 0.791 (0.778–0.801); n 17587, events 1309 |
| Age 50–64 | 0.793 (0.764–0.823); n 3363, events 230 | 0.756 (0.705–0.808); n 1767, events 106 | 0.820 (0.788–0.851); n 1698, events 207 | 0.807 (0.765–0.846); n 1739, events 114 | 0.801 (0.790–0.813); n 22459, events 1468 |
| Age 65+ | 0.765 (0.747–0.783); n 3404, events 787 | 0.771 (0.743–0.800); n 1744, events 332 | 0.795 (0.769–0.821); n 2005, events 312 | 0.759 (0.722–0.794); n 1221, events 189 | 0.794 (0.785–0.803); n 15926, events 2604 |
| BMI <30 | 0.812 (0.796–0.827); n 6354, events 882 | 0.802 (0.774–0.826); n 3272, events 364 | 0.785 (0.755–0.816); n 2106, events 186 | 0.804 (0.771–0.835); n 2242, events 209 | 0.813 (0.805–0.821); n 30266, events 2863 |
| BMI ≥30 | 0.788 (0.721–0.854); n 313, events 79 | 0.810 (0.726–0.887); n 160, events 34 | 0.791 (0.762–0.816); n 1536, events 300 | 0.785 (0.743–0.823); n 718, events 94 | 0.795 (0.782–0.808); n 8108, events 1208 |
| No arthritis | 0.805 (0.786–0.826); n 4974, events 480 | — | 0.776 (0.732–0.818); n 1887, events 114 | 0.798 (0.768–0.827); n 2530, events 206 | 0.808 (0.800–0.815); n 32587, events 2683 |
| Arthritis | 0.755 (0.730–0.780); n 1405, events 448 | — | 0.772 (0.747–0.796); n 1806, events 404 | 0.749 (0.693–0.795); n 430, events 97 | 0.763 (0.750–0.777); n 5798, events 1389 |

— not available (arthritis not collected in Korea 2023). Bootstrap with 500 samples.

### Supplementary Table S12. Sensitivity analysis: outcome defined as any difficulty (level 2 or above)

| Set | Cohort | Events | AUC |
| --- | --- | --- | --- |
| Core | Korea dev. | 3811 | 0.752 |
| Core | Korea 2023 | 1872 | 0.761 |
| Core | USA | 1696 | 0.792 |
| Core | Brazil, measured BMI | 813 | 0.798 |
| Core | Brazil, self-reported BMI | 10558 | 0.801 |
| Extended | Korea dev. | 3811 | 0.762 |
| Extended | USA | 1696 | 0.815 |
| Extended | Brazil, measured BMI | 813 | 0.808 |
| Extended | Brazil, self-reported BMI | 10558 | 0.814 |
| Full | Korea dev. | 3811 | 0.775 |
| Full | USA | 1696 | 0.822 |
| Full | Brazil, measured BMI | 813 | 0.812 |
| Full | Brazil, self-reported BMI | 10558 | 0.818 |

Models were not refitted; the locked models for severe limitation were applied to the broader outcome.
