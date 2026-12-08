# TECHNICAL_METHODOLOGY_REPORT.md — Complete End-to-End Scientific Report (Phase 7)

**Framework:** CRPI v3.8 (Independent Scientific Validation & Franchise Intelligence Upgrade)  
**Locked Historical Benchmark:** `826` standard 20-over matches (`195,210` regular deliveries, `60,219` high-pressure deliveries at `Q >= 70.0`), `129` Batters, `141` Bowlers (`270` records, `214` distinct players), Model C (`kp=5.0, m_tier=1.00, 60/20/-20`).

---

## 1. Clean-Room Computational Parity (`Phase 7.1`)
- Re-implemented every equation from scratch in `crpi_v38/research/phase_7/mathematical_audit/independent_reference.py` with zero imports from `crpi_v38.src.*`:
  - `11/11` synthetic cricket arithmetic, parent-mean smoothing (`k=30`), and raw MAD cases passed.
  - Across `195,210` primary Policy A deliveries: `0` run attribution diffs, `0` wicket attribution mismatches, `0` legality mismatches.
  - Across `881` batters / `640` bowlers: `3.55e-14` (Batting CRPI) & `2.13e-14` (Bowling CRPI) max difference vs production; `7.11e-15` max difference vs locked submission CSVs (`0` rank diffs, `0` ties).
- Audited `9` confirmed code/process/temporal defects (`DEF-P7-01..09`) plus `DEF-P7-10` caught by synthetic CI tests, resolving all production edge and portability issues in Phase 7.8 with `<= 1e-13` Policy A invariance.

## 2. Temporal Leakage Isolation (`Phase 7.2`)
- Demonstrated that fitting `determine_player_roles()` globally across `2022–2026` leaks future role classifications back into historical `<= 2024` splits (`25` batters shifted, `max_score_diff = 6.10`, `rho = 0.9629`; `12` bowlers shifted, `max_score_diff = 4.83`).
- Applying severe adversarial perturbation to `year >= 2025` altered `191/707` batters (`max_delta = 10.87`) and `203/508` bowlers (`max_delta = 34.94`) in original code, vs exact **`0` role shifts & `0.0` delta** under chronological `<= 2024` role fitting.

## 3. Baseline-Aware & Role-Aware 1,000-Replicate Bootstrap (`Phase 7.3`)
- Naive pandas full-pipeline resampling required `47.51 s/rep` (`~13.2 h` serial). Pre-encoding discrete cell/player indices and tracking duplicate draws via integer match multiplicities `mult[m]` compressed `1,000` replicates (Dynamic-Role + Fixed-Role ablation + dynamic par + expanding `Q` + hierarchical `k=30`) into **`354.78 s` (`0.3548 s/rep`)** with verified `2.84e-14` parity (`0` rank diffs).
- Monte Carlo Standard Error converged cleanly (`<= 1.58%`), split-half rank correlation reached `0.9788` (Bat) / `0.9500` (Bowl), and Top-10 cohort retention averages shifted modestly downward (`36.64% -> 34.08%` Bat; `48.71% -> 44.27%` Bowl) with large idiosyncratic role-switch penalties (Rabada `55.9%` switch -> `5.5%`).

## 4. Construct Validity, Dynamic Par, Shrinkage & Competition Tiers (`Phases 7.4–7.5`)
- **Adversity Construct:** `Q >= 70` cleanly elevates execution stress (`mean_pre_wickets = 5.17`, `death = 45.96%`, `mean RRR = 18.75`, `wicket_rate = 6.86%` vs `4.32%` low pressure), whereas win-probability leverage (`|dWP|`) correlates inversely (`-0.38` Inn1, `-0.27` Inn2) because steep deficits approach logistic tails while peak leverage occurs in balanced `30 <= Q < 70` contests.
- **Dynamic Par & EB:** `trailing_tier` improves OOT Innings 1 MAE (`31.38 -> 30.15` runs) and expanding causal remaining runs improves projected score MAE (`18.88 -> 18.59`). Variance-ratio Empirical Bayes implies `kp_EB = 15.79` (Bat) / `53.33` (Bowl), explaining high variance on 13-16 match leaders.
- **Competition Tiers:** Under uniform `m_tier=1.00` + lagged lookups, IPL HP shows `+6.08` mean batting residual vs `-10.37` Emerging HP (`+1.47` T20I); paired within-player IPL vs T20I correlation is low (`rho = 0.1575` Bat `n=54`, `0.1285` Bowl `n=69`).

## 5. Dual-Track Forecasting & Reproducibility (`Phases 7.6–7.8`)
- Track A confirms strong retrospective signal differentiation (`rho = 0.32–0.48` vs raw average/SR/economy).
- Track B strict walk-forward `2025` & `2026` tests reject non-linear trees (`GBR depth=2`) and unregularized single-season HP extrapolation; regularized linear & Heavy EB (`k=300` balls) forecasting all-delivery context impact achieve reproducible generalization (`+0.18 to +0.30`).
- Engineering cleanup removed `46` tracked `.pyc` binaries, moved 2 non-pytest exploratory scripts cleanly, created `.github/workflows/ci.yml` + `pyproject.toml` + `requirements-lock.txt`, and achieved **`136/136` local pass (`8/8` zero-data synthetic CI pass)**.
