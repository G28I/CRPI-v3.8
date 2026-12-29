# CRPI v3.8 — Stage 1 Independent Defect Reproduction

**Baseline HEAD:** `84206b3a69f2ab29a0d3664d41d6439ad9896658` (following audited commit `6e67a401a6ce1c9e468e6265eb9808eb87093c55`; `84206b3` contains Phase 7.10.11 fixes).

## 1. C1-01 — Bowling Matchup Calculation Defect (`CRITICAL`)
- **Source:** `crpi_v38/research/phase_7/tactical_intelligence/run_phase7_7_tactical_intelligence.py`
- **Reproduced Root Cause:** `sub = m_df[(m_df["bowler_id"] == pid) & (m_df["is_high_pressure"]) & (m_df["is_legal"])]` dropped all illegal deliveries (`wide`, `Overstep`, etc.) before summing `bowler_runs_conceded` and computing tactical impact.
- **Reproduced Counts Against `primary_pressure_baseline.parquet` (141 qualified bowlers):**
  - RHB matchup economy rates affected: **138 / 141**
  - LHB matchup economy rates affected: **130 / 141**
  - Total matchup economy rates affected: **268 / 282**
  - Handedness impact values affected: **268 / 282**
  - Available innings impact values affected: **272 / 281** (`138` Inn1 + `134` Inn2)
- **Exact Reference Reconciliations:**
  - **Sai Kishore (ID 5577):** RHB economy `6.16 -> 6.37`; LHB economy `7.96 -> 8.19` (RHB impact `65.0 -> 61.4`, LHB impact `55.3 -> 51.3`).
  - **Kagiso Rabada (ID 3628):** RHB impact `+26.4 -> +18.4`; LHB impact `-16.0 -> -31.9` (RHB econ `7.75 -> 8.23`, LHB econ `9.40 -> 10.33`).

## 2. C1-02 — Emerging Competition Crossover (`HIGH`)
- **Source:** `crpi_v38/src/crpi_scoring.py::analyze_emerging_crossover()`
- **Reproduced Root Cause:** `w24` and `w25` filtered `is_legal == True` before summing `bowler_runs_conceded`, and used `expected_runs` (team expectation) instead of `expected_bowler_runs` + `expected_bowler_wkt` + neutral extra exclusion (`byes`, `legbyes`, `Penalty`).
- **Reproduced Counts on `primary_pressure_baseline.parquet`:**
  - Total crossover cohort: **44** unique `player_id`s across 2024 & 2025 Emerging tournaments.
  - HP bowling economy affected: **6 / 22** available in 2024, **9 / 24** available in 2025 (note: all-ball emerging bowling has 19/22 and 22/24 with illegal deliveries; HP-only subset has 6/22 and 9/24).
  - `expected_runs == expected_bowler_runs` in Emerging tier: **0.0%** identical (`max_abs_diff = 1.7176` runs/delivery).

## 3. C1-03 — Misleading Statistical Significance (`HIGH`)
- **Source:** `crpi_v38/research/phase_7/forecasting/chronological_forecasting.py::evaluate_with_paired_bootstrap()`
- **Reproduced Root Cause:** `statistically_distinct_from_conv_at_95pct` checked only `d_rho_lo > 0` or `d_mae_hi < 0`, ignoring significant deterioration (`d_rho_hi < 0` or `d_mae_lo > 0`).
- **Reproduced Counts (`72` paired comparison rows):**
  - Spearman CI strictly excluding zero with `False` distinct flag: **7** rows (`Significant deterioration`).
  - MAE CI strictly excluding zero with `False` distinct flag: **4** rows (`Significant deterioration`).
  - Distinct rows before vs after: **`2 -> 11`** (`2` improvement rows + `7` Spearman deterioration rows + `2` non-overlapping MAE deterioration rows; `4` total MAE deterioration rows).
  - **Model C (`Baseline: Historical Model C CRPI`) vs Conventional Career SR/Econ:** `delta_spearman_rho < 0` across **all 8 / 8** evaluated comparisons (`-0.0179` to `-0.3850`), with `2026 target_all_impact` Batting (`[-0.4810, -0.0880]`) and Bowling (`[-0.6755, -0.1048]`) showing **Significant deterioration**.

## 4. C1-04 — Inconsistent Shortlist Uncertainty (`HIGH`)
- **Source:** `run_phase7_7_tactical_intelligence.py` & `build_phase7_dashboard.py`
- **Reproduced Root Cause:** Shortlists previously used Phase 6.2.3 fixed-role retention (`bootstrap_retention_denominator_reconciliation.csv`) rather than Phase 7.3 dynamic-role baseline-aware retention (`CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv`), and dashboard prose attributed Kagiso Rabada's full `23.2% -> 5.5%` drop to role switching.
- **Reproduced Shortlist Changes (Top-15 using DR-BA):**
  - **Batting (2 changed):** Removed `Gareth Delany`, `Dasun Shanaka`; Added `Heinrich Klaasen`, `Mark Chapman`.
  - **Bowling (4 changed):** Removed `Kagiso Rabada`, `Lungi Ngidi`, `Sean Abbott`, `Mohammad Nabi`; Added `Mujeeb Ur Rahman`, `Mohsin Khan`, `Shaheen Afridi`, `Ryan Burl`.
- **Rabada Reconciliation:** `23.2%` (Historical fixed P6.2.3) -> `20.7%` (Baseline-aware fixed-role, `-2.5 pp`) -> `5.5%` (Baseline-aware dynamic-role, `-15.2 pp`, alongside `55.9%` role-switch frequency).

## 5. C1-05 — Hardcoded & Unsupported Report Claims (`HIGH`)
- **Source:** `crpi_v38/src/reporting.py::write_master_methodology_report()` & `crpi_v38/outputs/CRPI_v3_8_Final_Report.md`
- **Reproduced Root Cause:** Hardcoded `"31 players"` instead of computed `44` unique crossover players, plus unsupported calibration-success and cross-epoch stability claims.
