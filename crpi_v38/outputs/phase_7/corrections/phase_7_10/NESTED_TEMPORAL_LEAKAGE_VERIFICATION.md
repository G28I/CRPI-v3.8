# NESTED_TEMPORAL_LEAKAGE_VERIFICATION.md — Phase 7.10.4 & 7.10.5 Verification Report

**Findings Addressed:** `P7-R04` (Nested Inner-Split Role Lookahead) & `P7-R05` (Future-Dependent Forecasting Eligibility Prior)  
**Engine Implementation:** `crpi_v38/research/phase_7/forecasting/chronological_forecasting.py`  
**Verification Runner:** `crpi_v38/research/phase_7/corrections/run_phase7_10_4_5_6_7_forecasting.py`  
**Evidence Tables:** [FUTURE_PERTURBATION_TEST_RESULTS.csv](FUTURE_PERTURBATION_TEST_RESULTS.csv), [HISTORICAL_PRIOR_INVARIANCE_RESULTS.csv](HISTORICAL_PRIOR_INVARIANCE_RESULTS.csv), [FORECASTING_COVERAGE_REPORT.csv](FORECASTING_COVERAGE_REPORT.csv)

---

## 1. Defects Confirmed in Reviewed PR `48125b8`

1. **`P7-R04` (Nested Inner-Split Leakage):** Legacy `run_phase7_6_predictive_validity.py` computed outer `year <= tr_end` player roles and features first, then sliced `tr_inner_hist = df[year <= tr_end - 1]` to fit inner hyperparameters (`2022–2023 -> 2024` inside Fold 1, `2022–2024 -> 2025` inside Fold 2). Roles observed in `tr_end` contaminated `<= tr_end - 1` representations.
2. **`P7-R05` (Future-Filtered Forecasting Prior):** Legacy calibration filtered the outer training population using `(mdf[fu_col] >= min_fu_b) & mdf[target_col].notna()` *before* computing role-mean Empirical Bayes priors (`role_means`), conditioning a nominally historical prior on who participated and qualified in the unseen future season.

---

## 2. Leakage-Free Chronological Architecture (`chronological_forecasting.py`)

Both outer (`<= tr_end -> te_yr`) and inner (`<= tr_end - 1 -> tr_end`) folds now execute an identical, isolated sequence:

1. `fit_historical_state(raw_df, cutoff_year)`: Slices raw deliveries `year <= cutoff_year`, determines tactical roles via `determine_player_roles()` solely inside that slice, constructs expanding causal pressure parameters (`compute_dynamic_par_and_chase`, `normalize_pressure_expanding`), and learns hierarchical run/out/wicket expectation lookups strictly without touching `> cutoff_year`.
2. `transform_historical_deliveries(state)` / `transform_target_deliveries(fut_raw, state)`: Maps the frozen historical state (`batter_roles`, `bowler_roles`, `exp_rem_table`, lookup tables, pressure cutoffs) onto target-season deliveries with unseen-rookie role fallbacks (`Middle Order` / `Provisional`).
3. `extract_historical_features()` / `extract_evaluation_targets()`: Separates predictor extraction from contemporaneous target extraction (`fu_hp_balls`, `fu_all_balls`, `target_hp_impact`, `target_all_impact`, `fut_observed_role`).
4. `fit_and_freeze_predictions()`: Fits inner scalers, medians, Ridge/Lasso/GBR coefficients exclusively inside `<= tr_end`, fits outer role means (`out_role_means`) and global means (`out_global_mean`) exclusively across the **outer historically eligible cohort (`hist_all_balls >= 100`)**, and freezes an immutable prediction table **before** `fut_targets` is inspected.
5. `evaluate_with_paired_bootstrap()`: Joins frozen predictions to realized future outcomes afterward and reports both prediction universe coverage and evaluation cohort counts (`eval_qualified_n`, `missing_from_future_n`, `below_future_ball_gate_n`, `role_changed_in_eval_n`).

---

## 3. Automated Adversarial Perturbation Verification (Tests A–E)

Executed against full `primary_state.parquet` (`826` matches, `195,210` deliveries) by `validate_temporal_boundaries()`:

| Test ID | Perturbation Scenario | Checked Quantities | Max Abs Delta (`max_abs_diff`) | Result |
|---|---|---|---:|---:|
| **Test A** | Severe perturbation of `2025` runs & dismissals while preserving `<= 2024` | Outer predictions, `ridge_coef`, `outer_role_means` for `<= 2024 -> 2025` | **`0.0`** | **PASS** |
| **Test B** | Severe perturbation of `2024` runs & wickets while preserving `<= 2023` | Inner cutoff `<= 2023` `batter_roles`, `bowler_roles`, `crpi_score` (while confirming 2024 targets change `> 1.0`) | **`0.0`** | **PASS** |
| **Test C** | Zeroing `2026` runs with 100% dismissals while preserving `<= 2025` | Fold 2 (`<= 2025 -> 2026`) priors, coefficients, frozen predictions | **`0.0`** | **PASS** |
| **Test D** | Removing 50% of `2025` rows & injecting unseen player IDs `9999999` / `8888888` | `outer_role_means`, regression coefficients & existing player predictions | **`0.0`** | **PASS** |
| **Test E** | Extreme `+50 runs/ball`, `100% wickets` across all `>= 2025` deliveries | All `<= 2024` preprocessing, priors, coefficients & frozen predictions | **`0.0`** | **PASS** |

---

## 4. Prediction Coverage vs Future Participation (`FORECASTING_COVERAGE_REPORT.csv`)

| Fold & Discipline | Target | Hist Eligible (`N`) | Missing Future (`N`) | Below Future Gate (`N`) | Eval Qualified (`N`) | Eval Coverage (%) | Role Changed in Future (`N`) |
|---|---|---:|---:|---:|---:|---:|---:|
| `Train<= 2024 -> Test 2025` Batting | `target_hp_impact` (`>=20b`) | 241 | 63 | 74 | 104 | 43.15% | 42 |
| `Train<= 2024 -> Test 2025` Batting | `target_all_impact` (`>=60b`) | 241 | 63 | 41 | 137 | 56.85% | 44 |
| `Train<= 2024 -> Test 2025` Bowling | `target_hp_impact` (`>=20b`) | 245 | 69 | 53 | 123 | 50.20% | 35 |
| `Train<= 2024 -> Test 2025` Bowling | `target_all_impact` (`>=60b`) | 245 | 69 | 38 | 138 | 56.33% | 38 |
| `Train<= 2025 -> Test 2026` Batting | `target_hp_impact` (`>=20b`) | 291 | 111 | 87 | 93 | 31.96% | 32 |
| `Train<= 2025 -> Test 2026` Batting | `target_all_impact` (`>=60b`) | 291 | 111 | 62 | 118 | 40.55% | 35 |
| `Train<= 2025 -> Test 2026` Bowling | `target_hp_impact` (`>=20b`) | 305 | 134 | 59 | 112 | 36.72% | 37 |
| `Train<= 2025 -> Test 2026` Bowling | `target_all_impact` (`>=60b`) | 305 | 134 | 51 | 120 | 39.34% | 35 |

**Clearance Status (`P7-R04` & `P7-R05`):** **PASS — CLOSED.** Zero outer or inner lookahead leakage and exact invariance to future participation verified across all five perturbation checks (`0.0` numerical delta). Note that `31.96%–56.85%` evaluation coverage reflects natural T20 player turnover and minimum sample gates, underscoring why prospective forecasts cannot extrapolate uniformly to un-retained future non-participants.
