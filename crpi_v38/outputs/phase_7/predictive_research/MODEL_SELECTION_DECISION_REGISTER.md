# MODEL_SELECTION_DECISION_REGISTER.md — Promotion vs Rejection Register (Phase 7.6 / 7.10.7)

**Stage:** Phase 7.6 / Quantitative Governance Updated per Phase 7.10.7 (`P7-R07`)

| Candidate Framework | Track / Role | Empirical Summary (Leakage-Free `2025` & `2026` + Track A) | Decision Status | Governing Rationale |
|---|---|---|---|---|
| **Model C (`kp=5.0, m=1.00, 60/20/20`)** | **Track A Retrospective Evaluator** | Deterministic (`7.11e-15`), `10/10` smoothing-invariant; trails conv SR/Econ prospectively (`Delta rho = -0.295 / -0.385` in `2026`) | **RETAINED STRICTLY FOR TRACK A** | Preserved historical competition benchmark for retrospective adversity-context auditing; **not** a next-season forecaster. |
| **Conventional Career SR / Economy** | Track B Simple Baseline | Target B $\rho = +0.1663\text{ to }+0.2839$; unmatched across `36/36` paired Target B tests | **RETAINED AS BENCHMARK** | Unbeaten at 95% confidence by any CRPI variant or ML model on all-delivery prospective evaluation. |
| **Heavy Empirical Bayes (`k=300`, All-Delivery)** | Exploratory Linear Shrinkage | Target B $\rho = +0.1964\text{ to }+0.2188$; paired `Delta rho` vs Conv spans zero (`[-0.165, +0.133]`) in all 4 folds | **EXPLORATORY ONLY — NOT SUPERIOR** | Transparent variance stabilizer for noisy T20 samples, but delivers no verified gain over simple career SR/Econ. |
| **Ridge (`alpha=50`) & Lasso (`alpha=0.5`)** | Exploratory Linear Multi-Feature | Target B $\rho = +0.1577\text{ to }+0.2971$ (0/4 superior vs Conv); Target A isolated `2026 Bat` edge (`2/72` total cells) not robust across `2025` | **EXPLORATORY BENCHMARK** | Useful to confirm weak additive linear signal in ~100-player T20 panels; insufficient for promoted forecasting superiority. |
| **Role-Mean Prior (Constant Baseline)** | Null Benchmark | Target B $\rho = -0.0344\text{ to }+0.1416$; higher MAE than Conv across folds | **BENCHMARK ONLY** | Establishes positional mean reference floor. |
| **Shallow Gradient Boosting (`GBR depth=2`)** | Exploratory Non-Linear ML | Target B `2026 Bat` $\rho = -0.0646$, RMSE `35.752` (worse than Conv by `+3.507`) | **REJECTED** | Overfits small ~100-player seasonal panels and fails parsimony criteria. |
