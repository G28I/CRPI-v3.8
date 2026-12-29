# MATHEMATICAL_AUDIT_REPORT.md — Phase 7.1 Independent Mathematical Verification

**Stage:** Phase 7.1 — Independent Mathematical & Computational Audit  
**Clearance Status:** **PASS WITH DOCUMENTED LIMITATIONS** (Core Policy A Model C scoring arithmetic verified to machine precision; 8 implementation/engineering/edge defects confirmed in auxiliary & validation pipelines)  
**Clean-Room Reference Engine:** `crpi_v38/research/phase_7/mathematical_audit/independent_reference.py`

---

## 1. Independent Verification Architecture

To eliminate shared-assumption bias, CRPI v3.8's critical equations were implemented from scratch in pure Python scalar code (`independent_reference.py`) without importing any module from `crpi_v38.src.*`, and verified against both:
1. **11 hand-calculated synthetic verification cases** (normal fours, wides, `'Overstep'` and `'other'` no-balls with/without byes, legbyes neutral extras, non-striker run-outs vs bowler wickets, 4-level hierarchical parent-mean smoothing, raw unscaled MAD).
2. **Full 195,210-delivery Policy A primary dataset** across all `881` batters (`129` qualified) and `640` bowlers (`141` qualified).

---

## 2. Clean-Room Parity Results (195,210 Deliveries, Model C)

| Verification Dimension | Production Value / Scope | Clean-Room Reference Max Difference | Result |
|---|---|---:|:---:|
| Delivery Legality & Extras Accounting | 195,210 Policy A deliveries | 0 delivery mismatches (`0` runs, `0` legal, `0` wicket) | **PASS** |
| Batting Impact Rate (All 881 Batters) | `crpi_scoring.calculate_batting_crpi` | `2.91e-13` | **PASS** |
| Batting Resilience (All 881 Batters) | `delta_sr - role_mean_delta` | `0.0` | **PASS** |
| Batting Match MAD (All 881 Batters) | Unscaled median absolute dev | `7.11e-14` | **PASS** |
| Batting Model C CRPI Score (`kp=5.0, m=1.00`) | All 881 batters + 129 qualified CSV | `3.55e-14` vs prod, `7.11e-15` vs `final_model_c_batters_full.csv`, `0` rank diffs | **PASS** |
| Bowling Impact Rate (All 640 Bowlers) | `N_impact = N_legal - N_byes` | `1.28e-13` | **PASS** |
| Bowling Resilience (All 640 Bowlers) | `base_econ_adj - hp_econ - role_mean_delta` | `0.0` | **PASS** |
| Bowling Match MAD (All 640 Bowlers) | Qualified match rate dispersion | `8.53e-14` | **PASS** |
| Bowling Model C CRPI Score (`kp=5.0, m=1.00`) | All 640 bowlers + 141 qualified CSV | `2.13e-14` vs prod, `7.11e-15` vs `final_model_c_bowlers_full.csv`, `0` rank diffs | **PASS** |

---

## 3. Confirmed Computational, Engineering, and Documentation Defects

While Model C's historical primary rankings on Policy A are **100% mathematically sound**, Phase 7.1 confirmed **8 genuine defects** across validation, sparse edge cases, engineering structure, and documentation (`CONFIRMED_DEFECT_REGISTER.csv`):

1. **`DEF-P7-01` [HIGH — Confirmed computational defect]:** `crpi_v38/src/phase5_validation_engine.py` lines `709–761` & `796–805` hardcode static values inside `smoothing_df` (`overlap = 9`), `resilience_df` (`overlap = 7/8/9/10`, `rho = 0.942/0.951`), and `comp_rows` Top-20 counts (`14/6/0`, `13/7/0`) rather than dynamically executing those sensitivity perturbations. (Note: `crpi_v38/src/validation.py` properly computes `k` smoothing dynamically).
2. **`DEF-P7-02` [MEDIUM — Confirmed computational defect / CRPI-06]:** `crpi_v38/src/pressure_engine.py` lines `31–32` compute `venue_tier_par` and `match_totals` across all seasons and discard both unused, assigning fixed `tier_par_map = {'IPL': 172.0, 'T20I': 165.0, 'Emerging': 155.0}` at line `72–73`.
3. **`DEF-P7-03` [MEDIUM — Confirmed computational defect]:** `crpi_v38/src/pressure_engine.py` lines `225, 230, 263` default unseen `phase` fallback to `1.3` across ALL 6 lookup metrics, yielding invalid `> 1.0` predicted probabilities (`1.3`) for `expected_batter_out`, `expected_bowler_wkt`, and `expected_dot` on sparse synthetic tables lacking a phase in earlier years.
4. **`DEF-P7-04` [LOW-MEDIUM — Confirmed computational defect]:** `crpi_v38/src/pressure_engine.py` line `153` divides `ranks / len(ref_sorted)` without guarding `len(ref_sorted) == 0`, triggering `RuntimeWarning: invalid value encountered in divide` and `NaN` percentiles on sparse datasets without burn-in/prior-year matches.
5. **`DEF-P7-05` [LOW-MEDIUM — Confirmed computational defect]:** `crpi_v38/src/crpi_scoring.py` synthetic fallback lines `75` and `412` filter `'wides'` and `['wides', 'noballs']` instead of the canonical dataset encoding (`'wide'`, `'Overstep'`, `'other'`), miscounting wides as balls faced when called directly on raw schemas without Stage 01 booleans.
6. **`DEF-P7-06` [LOW — Documentation discrepancy]:** `crpi_v38/src/crpi_scoring.py` line `391` docstring says `n_base < 24` while implementation at lines `379 & 548` enforces `resilience_min_balls = 20`.
7. **`DEF-P7-07` [MEDIUM — Engineering deficiency]:** `crpi_v38/src/config.py` lines `82–89` resolve `RAW_DATA_PATHS` eagerly on module import, raising `FileNotFoundError` in any clean CI workspace lacking proprietary `Data/*.csv`.
8. **`DEF-P7-08` [MEDIUM — Engineering deficiency]:** `crpi_v38/tests/test_bowler_refined.py` and `test_bowler_rules.py` execute full raw CSV loading at module import time during pytest collection, adding ~45s collection latency and failing without raw CSVs.
