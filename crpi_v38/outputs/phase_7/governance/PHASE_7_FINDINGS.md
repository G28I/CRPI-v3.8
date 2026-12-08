# PHASE_7_FINDINGS.md — Comprehensive Technical Synthesis (Phases 7.0–7.9)

**Repository:** `https://github.com/G28I/CRPI-v3.8`  
**Branch:** `feat/phase-7-franchise-grade-scientific-validation` (`main@585ea00` baseline)  
**Verification Standard:** Clean-room scalar math (`<= 3.55e-14`), causal perturbation test (`0.0`), 1,000 baseline/role-aware bootstrap replicates (`2.84e-14`), genuine multi-parameter grids, walk-forward forecasting with 95% CIs, Playwright UI validation (`0` console/page errors), and `136/136` automated QA tests.

---

## 1. Critical Governance & Computational Findings

### 1.1 Public Repository Exposure Blocker (`CRPI-01` — Severity: CRITICAL)
- Upstream remote `G28I/CRPI-v3.8` (`main@585ea00`) was confirmed `PUBLIC` via `gh repo view`, containing raw competition datasets (`Data/*.csv`, 200,999 ball-by-ball rows) lacking open redistribution rights alongside derived processed parquets (`~24 MB`).
- Secret scanning verified **0 exposed API keys/tokens/credentials**. Workspace path strings (`257` local paths) were eliminated from all Phase 7 documentation via relative paths.
- **Compliance Outcome:** Zero competition-derived Phase 7 artifacts were pushed to the public remote; work remains isolated locally on `feat/phase-7-franchise-grade-scientific-validation`.

### 1.2 Clean-Room Mathematical Verification & Defect Audits (`Phases 7.1 & 7.8`)
- Independent scalar implementation (`independent_reference.py`) achieved machine-zero agreement across `195,210` primary Policy A deliveries (`0` delivery accounting mismatches), `881` batters (`3.55e-14` vs prod, `7.11e-15` vs locked CSV, `0` rank diffs), and `640` bowlers (`2.13e-14` vs prod, `7.11e-15` vs locked CSV, `0` rank diffs).
- **10 Confirmed Defects Audited & Categorized:**
  - `DEF-P7-01` (High, Legacy Phase 5 script): `phase5_validation_engine.py` hardcoded smoothing overlap `9` & resilience overlaps `7–10`. Replaced genuinely in Phase 7.4 (actual smoothing `k in {15,30,60}` gives `10/10` overlap!).
  - `DEF-P7-02` / `CRPI-06` (Medium, Core Design): `pressure_engine.py:31-32` computes `venue_tier_par`/`match_totals` then leaves both unused, applying fixed `172/165/155` tier par. Documented honestly & evaluated against 5 causal dynamic par architectures (`trailing_tier` improves OOT MAE `31.38 -> 30.15` runs).
  - `DEF-P7-03` (Medium, Fixed): Unseen-phase lookup default `1.3` emitted invalid `>1.0` probabilities -> fixed with `0.05` (outs/wkts) / `0.30` (dot).
  - `DEF-P7-04` (Low-Medium, Fixed): Empty `ref_sorted` divide -> guarded cleanly (`50.0` percentile, `0` RuntimeWarnings) + empty `ref_slice` Arrow/pandas short-circuit fixed cleanly.
  - `DEF-P7-05` & `DEF-P7-10` (Low-Medium, Fixed): Fallback `extras_type` checks corrected to canonical `'wide'/'Overstep'/'other'` alongside omitted `batter_runs`/`is_wicket`/`total_delivery_runs` fallbacks.
  - `DEF-P7-06` (Low, Fixed): Bowling docstring aligned to actual `20`-ball resilience gate.
  - `DEF-P7-07` & `DEF-P7-08` (Medium, Fixed): Lazy-safe `RAW_DATA_PATHS` for CI without `Data/*.csv`; relocated 2 exploratory non-pytest `test_bowler_*.py` files out of `tests/` (`0` collection side-effects).
  - `DEF-P7-09` / `CRPI-03` (High, Remediated in Temporal Validation & Track B): Global `2022–2026` role fitting leaks future classifications into `<= 2024` splits (`191/707` batters, `max_delta = 10.87`; `203/508` bowlers, `max_delta = 34.94` vs exact `0.0` under causal isolation).

### 1.3 True Uncertainty Under Pipeline & Role Re-Fitting (`Phase 7.3`)
- Refitting dynamic player roles, causal `expected_remaining_runs`, expanding `Q>=70`, and hierarchical lookups across all `1,000` match resamples lowered Top-10 cohort retention averages (`36.64% -> 34.08%` Bat; `48.71% -> 44.27%` Bowl) while exposing acute role-boundary fragility (**Kagiso Rabada `55.9%` role switch -> retention drops `23.2% to 5.5%`**; **Tristan Stubbs `38.6%` switch**, **Akeal Hosein Bat `51.3%` switch**; **Sai Kishore `24.6%` gate failure -> `62.8%`**).

### 1.4 Pressure Construct & Empirical Bayes Variance Insights (`Phase 7.4`)
- `Q >= 70.0` strongly isolates high execution adversity (`5.17` vs `0.58` wickets lost, `18.75` vs `6.64` RRR, `6.86%` vs `4.32%` wicket rate). However, `Q` correlates inversely with single-ball win-probability leverage (`rho = -0.38` Inn1, `-0.27` Inn2) because deep trailing deficits sit on flat logistic WP tails.
- True variance-ratio Empirical Bayes yields implied `kp_EB = 15.79` (Bat) and `53.33` (Bowl), demonstrating mathematically why short-sample bowlers exhibit wide uncertainty under Model C `kp = 5.0`.

### 1.5 Competition Residuals & Honest Dual-Track Forecasting (`Phases 7.5 & 7.6`)
- Uniform `m_tier=1.00` produces `+6.08` IPL HP batting residuals vs `-10.37` Emerging (`+1.47` T20I), with weak paired within-player IPL-to-T20I rank agreement (`rho = 0.16` Bat / `0.13` Bowl). LOCO confirms removing Emerging (`30` matches) swaps 2/10 Top batters (`8/10`); IPL-only (`360` matches) retains `5/10` Batters & `3/10` Bowlers.
- **Track A vs Track B:** Model C succeeds retrospectively (`rho = 0.32–0.48` vs raw box averages), whereas next-season HP-only rate prediction fails across all tested methods (`95% CIs` span zero). All-delivery shrunk targets using **Heavy EB (`k=300b`)** or **Ridge/Lasso** generalize positively (`+0.18 to +0.30`), whereas **Shallow GBR (`depth=2`) overfits and is rejected**.
