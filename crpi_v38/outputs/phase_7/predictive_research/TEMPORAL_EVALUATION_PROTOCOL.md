# TEMPORAL_EVALUATION_PROTOCOL.md — Strictly Nested Leakage-Free Forecasting Protocol

**Stage:** Phase 7.6 / Updated per Phase 7.10.4 & 7.10.5 (`P7-R04`, `P7-R05`)  
**Reference Implementation:** [chronological_forecasting.py](../../../research/phase_7/forecasting/chronological_forecasting.py)

---

## 1. Strictly Isolated Inner & Outer Chronological Folds

1. **Independent Nested Fitting (`P7-R04` Closed):** `build_inner_fold(raw_df, tr_end)` and `build_outer_fold(raw_df, tr_end, te_yr)` each invoke `fit_historical_state(raw_df, cutoff_year)` independently from raw match-state records. Inner splits (`<= 2023 -> 2024` for Fold 1; `<= 2024 -> 2025` for Fold 2) never read outer-cutoff roles, lookups, or percentiles.
2. **Causal Pressure & Baseline Mapping:** `compute_dynamic_par_and_chase`, `normalize_pressure_expanding`, and expanding year-prior hierarchical lookups are frozen at each `cutoff_year` before transforming target deliveries (`transform_target_deliveries`), assigning `"Middle Order"` / `"Provisional"` fallbacks to unseen future rookies.
3. **Historically Frozen Priors & Predictions (`P7-R05` Closed):** `fit_and_freeze_predictions()` computes outer role-mean priors (`out_role_means`), `StandardScaler`, medians, and linear/GBR model weights exclusively on the historically eligible cohort (`hist_all_balls >= 100`) and freezes predictions prior to reading any future participation or target column.
4. **Paired Uncertainty & Coverage Accounting:** `evaluate_with_paired_bootstrap()` applies future qualification gates afterward, reports complete prediction-to-evaluation attrition (`FORECASTING_COVERAGE_REPORT.csv`), and runs `1,000` paired player-level bootstrap draws against `Baseline: Conventional Career SR/Econ`.
