# Changelog — CRPI v3.8

All notable scientific validations, bugfixes, and engineering governance releases are documented chronologically.

---

## [3.8.7] — Phase 7: Independent Scientific Validation & Franchise Intelligence Enhancement (`feat/phase-7-franchise-grade-scientific-validation`)

### Added
- **Phase 7.0 Data Governance & IP Protection:** Audited all `447` baseline files on `main`, confirmed `G28I/CRPI-v3.8` public visibility exposure (`CRPI-01`), verified zero secrets leaked, and codified open-source vs proprietary provenance (`DATA_GOVERNANCE_REGISTER.csv`, `REPOSITORY_EXPOSURE_AUDIT.md`).
- **Phase 7.1 Clean-Room Mathematical Audit:** Independent zero-shared-import scalar implementation (`independent_reference.py`) verifying Policy A Model C batting (`max_diff = 3.55e-14`), bowling (`max_diff = 2.13e-14`), `195,210` delivery legality/run/wicket accounting (`0` diffs), and zero rank shifts across `881` batters / `640` bowlers.
- **Phase 7.2 Temporal Leakage Audit:** Quantified lookahead leakage from fitting `determine_player_roles()` across `2022–2026` on OOT splits (`max_score_diff = 6.10` Bat / `4.83` Bowl; `max_delta = 10.87 / 34.94` under 2025–2026 perturbation) and validated causal chronological invariance (`0.0` delta).
- **Phase 7.3 Fast Exact Baseline-Aware Bootstrap (`1,000` Replicates):** Vectorized exact baseline-aware & dynamic-role bootstrap (`<= 2.84e-14` parity with pandas replicate reference, `200x+` speedup) comparing conditional P6.2.3 vs fixed-role and dynamic-role baseline-aware CIs plus Monte Carlo convergence diagnostics.
- **Phase 7.4 Dynamic Par, Construct Validity & Shrinkage Audit:** Evaluated 5 causal dynamic par models vs fixed `172/165/155` tier constants (`trailing_tier` `-1.23` runs MAE improvement), revealed adversity-vs-WP-leverage inverse correlation ($\rho = -0.27\text{ to }-0.38$), replaced hardcoded Phase 5 sensitivity outputs (`DEF-P7-01`) with a real 36-cell interaction sweep & dynamic smoothing (`10/10` overlap for `k in {15,30,60}`), and computed variance-ratio Empirical Bayes `kp` (`15.79` Bat / `53.33` Bowl).
- **Phase 7.5 Competition Calibration & LOCO:** Documented `+0.061` IPL HP vs `-0.104` Emerging HP residual bias, weak paired within-player crossover correlation ($\rho = 0.16$ Bat / $0.13$ Bowl), and verified 0 ICC World Cups in Policy A (`Exclude T20I Asia Cups` = `788` matches).
- **Phase 7.6 Dual-Track Predictive Validity:** Separated Track A retrospective value ($\rho = 0.32\text{–}0.48$ vs naive averages) from Track B walk-forward forecasting (`Ridge`/`Lasso`/`EB k=300` generalize on all-delivery impact $\rho = +0.18\text{ to }+0.30$; unregularized single-season HP impact near zero; `GBR depth=2` rejected for small-N overfitting).
- **Phase 7.7 Tactical Player Intelligence:** Generated observable ball-by-ball splits (`270` qualified players) across phase share, pace/spin or RHB/LHB matchups, and setting (`Inn1`) vs chasing (`Inn2`) execution alongside reliability-gated shortlists.
- **Phase 7.8 Engineering & CI Standardization:** Added root `.gitignore`, `pyproject.toml`, pinned `requirements-lock.txt`, GitHub Actions `.github/workflows/ci.yml`, `test_phase7_synthetic_ci.py` (clean CI without proprietary data), and untracked `46` cached `.pyc` artifacts.

### Fixed
- `DEF-P7-03` (`pressure_engine.py`): Corrected unseen-phase lookup fallback for binary probability metrics (`0.05` outs/wickets, `0.30` dot, `1.3` run rates).
- `DEF-P7-04` (`pressure_engine.py`): Guarded `len(ref_sorted) == 0` in `normalize_pressure_expanding()` to eliminate divide-by-zero `RuntimeWarning` and `NaN` on sparse inputs.
- `DEF-P7-05` & `DEF-P7-06` (`crpi_scoring.py`): Fixed canonical `'wide'/'Overstep'/'other'` fallback checks, omitted `is_wicket`/`total_delivery_runs` scalar-get fallback `AttributeError`, and aligned resilience docstring (`20` balls).
- `DEF-P7-07` (`config.py`): Made `RAW_DATA_PATHS` module-import lazy-safe via `find_data_file_or_default` so pure-math tests import without proprietary `Data/*.csv`.
- `DEF-P7-08` (`tests/`): Relocated non-pytest exploratory `test_bowler_*.py` scripts to `crpi_v38/research/archive/` eliminating ~45s pytest collection side-effect.
- **Zero Drift Guarantee:** Verified 100% unchanged `0.0` numerical diff on historical Policy A Model C rankings and 100% intact SHA-256 checksums across all frozen submission deliverables.

---

## [3.8.6] — Phases 1 through 6.2.3 (Locked Competition Release — `585ea00`)
- Initial competition submission for Rajasthan Royals SupeRR Selector Season 2 (Round 1): Policy A ETL (`826` matches), Model C scoring lock (`kp=5.0`, `m=1.00`, `60/20/-20`), bootstrap retention denominator disambiguation (`N=1,000` unconditional vs `N=eligible` conditional), 20 player dossiers, executive methodology report, and interactive dashboard.
