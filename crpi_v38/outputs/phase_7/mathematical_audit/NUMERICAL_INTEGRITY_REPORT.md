# NUMERICAL_INTEGRITY_REPORT.md — Boundary, Precision, Zero-Division & Determinism Audit

**Stage:** Phase 7.1 — Independent Mathematical & Computational Audit  
**Authoritative Verification:** Executed cleanly via `crpi_v38/research/phase_7/mathematical_audit/run_phase7_1_audit.py`

## Summary of Numerical Boundary Probes

| Numerical Check | Input Condition | Observed Result | Risk Assessment |
|---|---|---|---|
| **Floating-Point Parity (IEEE-754)** | Full 195,210 Policy A deliveries | Clean-room scalar `independent_reference.py` agrees within `<= 3.55e-14` on CRPI scores and `7.11e-15` vs locked submission CSVs. | **PASS** |
| **Score Clipping & Boundary Ties** | 129 batters + 141 bowlers (`is_qualified == True`) | Minimum/maximum scores fall strictly inside `(0, 100)`; `0` boundary-clipped players and `0` score ties among all 270 qualified records. | **PASS** |
| **Zero Direct-Impact Match Denominator** | Bowler matches with `>= 6` legal balls & `0` direct impact balls | Count = `0` across all 195,210 Policy A deliveries (`max(1, imp)` fallback never triggered cleanly in real data, though synthetic edge case should exclude or guard). | **PASS** (Minor synthetic guard note) |
| **Empty DataFrame Guard** | `pd.DataFrame()` passed to `calculate_batting_crpi` / `calculate_bowling_crpi` | Returns empty `DataFrame` without exception. | **PASS** |
| **Sparse Role & Outlier Clipping** | Synthetic extreme `batter_runs = 100` on 1 ball (`sigma` small / extreme Z-score) | `np.clip(50 + 10*final, 0, 100)` bounds outputs strictly inside `[0.0, 100.0]`; `0` NaN values. | **PASS** |
| **Empty Prior-Year Normalization** | 2023 delivery with 0 prior burn-in rows in `normalize_pressure_expanding` | Emits NumPy `RuntimeWarning: invalid value encountered in divide` and produces `NaN` percentiles (`DEF-P7-04`). | **DEFECT CONFIRMED** |
| **Unseen Phase Lookup Default** | Missing `death` phase in 2022 training slice for `build_hierarchical_lookups` | Assigns probability `1.3` (`> 1.0`) to `expected_bowler_wkt` on unseen phase (`DEF-P7-03`). | **DEFECT CONFIRMED** |
| **Raw Schema Wide Fallback** | Input with `extras_type='wide'` omitting `is_batter_ball_faced` | Counts wide ball as faced (`hp_balls=2` instead of `1`) because fallback checks `'wides'` (`DEF-P7-05`). | **DEFECT CONFIRMED** |
| **Deterministic Repeatability** | Repeated execution on identical parquet | Identical bit-for-bit floating-point arrays (`max diff = 0.0`). | **PASS** |
