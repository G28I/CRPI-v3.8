# Phase 7.10.11 — Complete Historical State & Prediction Invariance Report (`P7-R13`)

## 1. Raw Match-State Input Provenance Trace (`primary_state.parquet`)

- Total input columns inspected: `80` (deliveries: `195,210`).
- Precomputed multi-season columns embedded by `etl_utils.reconstruct_match_state()` and explicitly stripped by `chronological_engine._prepare_base_cols(..., strip_precomputed_fitted=True)` prior to any temporal split: `['batter_role', 'bowler_role']`.
- Verification: Corrupting all precomputed role columns across 100% of historical and future deliveries produces **`0.0` maximum numerical difference** across historical state lookup tables, role maps, pressure percentiles, and expected-remaining tables.
- Remaining delivery/match state columns (including `inn1_total` / `target` / `required_run_rate` evaluated strictly within historical cutoff `year <= cutoff_year` or contemporaneously for Innings 2 chase context inside `target_year`) carry zero cross-cutoff future leakage.

## 2. Adversarial Invariance Coverage Summary (`COMPLETE_TEMPORAL_INVARIANCE_RESULTS.csv`)

- Total invariance checks executed on `primary_state.parquet`: **`84`** (`4` inner-fold cutoff checks + `10` future perturbations × `2` folds × `2` disciplines × `2` targets = `80` full-pipeline checks).
- Disciplines covered: **Batting & Bowling**.
- Targets covered: **`target_hp_impact` & `target_all_impact`**.
- Folds covered: **`Train <= 2024 -> Test 2025` & `Train <= 2025 -> Test 2026`** (plus inner cutoffs `<= 2023` & `<= 2024`).
- Maximum observed numerical delta across ALL `84` checks (populations, schemas, NaN masks, complete feature matrices, all fitted state tables/maps, Ridge/Lasso/GBR/univariable baselines, scalers, imputations, and all 10 prediction columns): **`0.0e+00`** (`100% VERIFIED_INVARIANT`).

## 3. Negative-Control Defect Detection (`NEGATIVE_CONTROL_TEST_RESULTS.csv`)

- **`NEG-01`** (Removed last row from historical predictions): status = **`PASS_DETECTED`** (`{'error': 'Player population mismatch', 'missing_players': [42811], 'unexpected_players': []}`)
- **`NEG-02`** (Duplicated historical player row in predictions): status = **`PASS_DETECTED`** (`Duplicate identifiers found in perturbed['player_id']`)
- **`NEG-03`** (Perturbed fitted ridge_coef[0] by +0.05): status = **`PASS_DETECTED`** (`Numeric invariant exceeded tol=0.0 for meta:ridge_coef: max_diff=0.050000000000000044`)

## 4. Clearance Gate (`P7-R13`)

- Runtime: `1084.8s` on full `primary_state.parquet`.
- Valid future perturbations preserving exact historical populations, state, features & predictions: **84 / 84 PASS (0.0 delta)**.
- Negative-control defect detections: **3 / 3 PASS_DETECTED**.
- **P7-R13 Status:** **CLOSED & VERIFIED**.
