# FORECASTING_TARGET_SPECIFICATION.md — Track B Prospective Target Definitions

**Stage:** Phase 7.6 — Forecasting Target Architecture  
**Reference Script:** `crpi_v38/research/phase_7/forecasting/run_phase7_6_predictive_validity.py`

---

## 1. Dual Prediction Targets

1. **Target A (`target_hp_impact`):** Future-season realized High-Pressure (`Q >= 70`) context-adjusted runs added (batting) or runs prevented (bowling) per 100 direct/faced deliveries:
   - *Inclusion rule:* `hist_all_balls >= 100` in training window (`<= tr_end`), `fu_hp_balls >= 20` in future season (`te_yr`).
   - *Statistical challenge:* Mean single-season HP ball volume per player averages ~30–60 deliveries; noise-to-signal ratio exceeds 15x, capping achievable single-season Spearman $\rho$ below ~0.15 across all candidate models.
2. **Target B (`target_all_impact`):** Future-season realized **all-delivery** context-adjusted runs added/prevented per 100 deliveries across low, moderate, and high pressure states combined:
   - *Inclusion rule:* `hist_all_balls >= 100`, `fu_all_balls >= 60`.
   - *Scientific rationale:* Tripling effective sample size per player lowers measurement variance enough to allow heavy Empirical Bayes shrinkage (`k=300`) and regularized linear models (`Ridge`, `Lasso`) to recover reproducible true-skill rank signal ($\rho \approx +0.18\text{–}0.30$ in Bowling and `2026` Batting).
