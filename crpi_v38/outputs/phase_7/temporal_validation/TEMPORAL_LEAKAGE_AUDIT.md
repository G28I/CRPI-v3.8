# TEMPORAL_LEAKAGE_AUDIT.md — Phase 7.2 Temporal Feature Lineage & Perturbation Audit

**Stage:** Phase 7.2 — Temporal Leakage & Feature Provenance Verification  
**Clearance Status:** **PASS WITH DOCUMENTED LIMITATIONS** (Retrospective 2022–2026 analysis valid; original OOT evaluation pipeline confirmed to contain role-assignment lookahead contamination, isolated and fixed in experimental chronological pipeline)

---

## 1. Feature-by-Feature Provenance & Temporal Boundaries

All model inputs were audited to determine the exact earliest point at which every fitted quantity becomes available (`FEATURE_PROVENANCE_REGISTER.csv`):

1. **`batter_role` / `bowler_role` (`etl_utils.py:645`) — CONFIRMED TEMPORAL LEAKAGE FOR OOT CLAIMS:**
   - **Finding:** `determine_player_roles(primary_bbb)` aggregates batting order mode and bowler phase proportions across the **entire 2022–2026 primary dataset**. When `run_temporal_backtest()` (`validation.py`) and `run_temporal_and_oot_validation()` (`phase5_validation_engine.py`) slice `df[df['year'] <= 2024]`, those slices retain future 2025–2026 tactical roles!
   - **Reproducible Quantitative Impact (`ORIGINAL_VS_LEAKAGE_SAFE_COMPARISON.csv`):**
     - **Early 2022–2024 Batting (178 common qualified):** **25 batters** changed tactical role when strictly `<= 2024` history was used (`Tristan Stubbs`: `Finisher` $\to$ `Middle Order`, score `+3.13`; `Rinku Singh`: `Finisher` $\to$ `Middle Order`, score `+2.36`). Max CRPI score delta = **6.10 points**, max rank shift = **71 places**, Spearman $\rho = 0.9629$.
     - **Early 2022–2024 Bowling (170 common qualified):** **12 bowlers** changed tactical role (`Kagiso Rabada`: `Powerplay Specialist` $\to$ `Multi-Phase`, score shifted `55.37 -> 50.54`; `Matt Henry`: `56.41 -> 53.00`). Max CRPI score delta = **4.83 points**, max rank shift = **63 places**, Spearman $\rho = 0.9830$.
2. **`pressure_percentile` & `build_hierarchical_lookups` (`pressure_engine.py`) — YEAR-LEVEL EXPANDING (WITH 2022 BURN-IN EXCEPTION):**
   - **2022 Burn-In (`year <= 2022`):** Uses all completed 2022 primary matches (`exp_rem_table`, `pressure_percentile`, hierarchical means) in-sample. **2022 observations are historical burn-in calibration only and are excluded from genuine out-of-time evaluation.**
   - **2023–2026 (`year > 2022`):** Strictly conditioned on `df['year'] < y`, preventing any future-year lookahead into delivery baselines or crisis cutoffs.
3. **`exp_rem_table` (`compute_dynamic_par_and_chase:36-45`) — STATIC 2022 BURN-IN TABLE:**
   - Fitted once on 2022 (`is_burnin`). In-sample within 2022; fixed historical reference for 2023–2026 (zero post-2022 leakage, though non-adaptive to 2024+ scoring acceleration).
4. **Hyperparameter & Model C Selection:**
   - Model C ($k_p=5.0, m_{\text{tier}}=1.00$), weights (`0.60/0.20/0.20`), and $Q=70$ governance choices were ratified during Phase 6 after examining full 2022–2026 outputs. Consequently, **2025–2026 cannot be framed as untouched model-selection holdouts**; they remain post-hoc exploratory/validation slices for historical behavior.

---

## 2. Future-Data Perturbation Test Results (`FUTURE_PERTURBATION_TEST_RESULTS.csv`)

Deliberately corrupting all `year >= 2025` deliveries (`runs=6`, `is_wicket=True`, `phase='death'`, `batting_order=1`) demonstrates exact invariance vs leakage:

| Pipeline Under Test | Subset Evaluated | Roles Altered by Future Corruption | Max Score $\Delta$ (`<= 2024`) | Invariance Result |
|---|---|---:|---:|:---:|
| Original Full-Window Role Fit | Batting (`707` batters) | **191** | **10.87 points** | **FAIL (Leakage)** |
| Original Full-Window Role Fit | Bowling (`508` bowlers) | **203** | **34.94 points** | **FAIL (Leakage)** |
| **Leakage-Safe Chronological Pipeline** | Batting (`707` batters) | **0** | **0.00 points** | **PASS (Invariant)** |
| **Leakage-Safe Chronological Pipeline** | Bowling (`508` bowlers) | **0** | **0.00 points** | **PASS (Invariant)** |

---

## 3. Governance Conclusion

1. For **Track A (Retrospective Career Evaluation, 2022–2026)**, assigning each player's career role across the locked 826-match sample is methodologically valid because the objective is descriptive evaluation of observed history (`final_submission/` Model C rankings unaffected).
2. For **Track B (Out-of-Time Validation & Forecasting)**, ALL evaluation pipelines must use `run_leakage_safe_feature_pipeline()` partitioning raw state prior to role assignment and fitting cross-sectional Z-score parameters strictly within historical training slices.
