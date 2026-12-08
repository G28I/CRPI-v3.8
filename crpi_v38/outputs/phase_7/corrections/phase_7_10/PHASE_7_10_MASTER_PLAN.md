# CRPI v3.8 — Phase 7.10 Master Correction & Governance Plan

**Project:** Cricket Pressure Reliability Intelligence (CRPI v3.8)  
**Branch:** `feat/phase-7-franchise-grade-scientific-validation`  
**Reviewed PR Commit:** `48125b89e28400474c1a86aa32b2167aeababf31`  
**Historical Baseline SHA:** `585ea00a46012ca14b13c56f336af3ee034103eb`  
**Existing Draft PR:** https://github.com/G28I/CRPI-v3.8/pull/1 (`PUBLIC` repo — remote push blocked under `CRPI-01` / `P7-R02` until owner resolves visibility/redistribution)  

---

## 1. Authoritative Historical Locks (Zero Deviation)

| Parameter | Locked Value |
|---|---|
| Primary Model | Model C (`kp = 5.0`, uniform competition multiplier `m_tier = 1.00`) |
| Weights | `60%` Impact, `20%` Resilience, `-20%` MAD Repeatability |
| Primary Population | Policy A (`826` matches, `195,210` regular deliveries, `60,219` HP at `Q >= 70.0`) |
| Qualified Counts | `129` Batters, `141` Bowlers (`270` records, `214` distinct players) |
| Top 10 Lists & Baseline Package | Exact `133` files at commit `585ea00a46012ca14b13c56f336af3ee034103eb` under `crpi_v38/outputs/final_submission/` |

---

## 2. Ten Independent Review Findings & Dependency-Ordered Remediation Architecture

1. **`P7-R01` (Critical) -> Stage 7.10.1:** Restore `crpi_v38/outputs/final_submission/` completely to `585ea00a46012ca14b13c56f336af3ee034103eb` (`0` diff, `0` added PNGs, read-only use in `build_phase7_dashboard.py`, remove `/dashboard/` exclusions from immutability audits).
2. **`P7-R02` (Critical / BLOCKER) -> Stage 7.10.2:** Reconcile actual exposure on `main`, feature branch, PR #1, git history, caches, and dashboards; classify every asset into raw vs processed vs derived vs pure code; withhold pushing additional restricted outputs while repo remains `PUBLIC` with unresolved data rights.
3. **`P7-R03` (High) -> Stage 7.10.3:** Audit repo-wide for hardcoded statistical metrics; replace hardcoded smoothing, resilience, and Top-20 competition tier constants in `crpi_v38/src/phase5_validation_engine.py` with genuine executable calculations; publish historical errata.
4. **`P7-R04` (High) -> Stage 7.10.4:** Eliminate nested inner-fold and combined-frame temporal leakage in `run_phase7_6_predictive_validity.py` by implementing `fit_historical_state()`, `transform_deliveries_with_state()`, `build_inner_fold()`, and `build_outer_fold()` independently at every historical cutoff, verified via 5 perturbation tests (`Test A–E`).
5. **`P7-R05` (High) -> Stage 7.10.5:** Remove future-qualified filtering before computing role means, scalers, imputations, and shrinkage priors; generate frozen predictions across all historically eligible players before joining observed future outcomes, reporting prediction vs evaluation coverage separately.
6. **`P7-R06` (Medium) -> Stage 7.10.6:** Trace and test exact historical parameter combinations behind `PHASE_5_1_FINAL_STATISTICAL_AUDIT.md` (`n=82/90/58/64`, `+0.1457/+0.0253/-0.1639/+0.0087`) and classify transparently (`HISTORICAL RESULT — REPRODUCED` or `HISTORICAL RESULT — NOT REPRODUCED`).
7. **`P7-R07` (Medium) -> Stage 7.10.7:** Re-run forecasting after `P7-R04`/`P7-R05` fixes with conventional baselines and paired bootstrap CIs (`B = 1,000` paired draws) for `ΔMAE`, `ΔRMSE`, `ΔSpearman rho`, `ΔKendall tau`, and `ΔTop-10 overlap`; enforce honest scientific wording across all reports and dashboards.
8. **`P7-R08` (Medium) -> Stage 7.10.8:** Reorganize test suite into Tiers 1–5 and extend clean-room bootstrap numerical/rank/qualification/population parity checks from 2 to **10 deterministic replicates** spanning duplicate draws, role switches, sparse roles, qualification boundary flips, and extreme multiplicity.
9. **`P7-R09` (Medium) -> Stage 7.10.9:** Enforce locked dependencies cleanly across supported Python versions in `.github/workflows/ci.yml` and remove `Data/` silent fallback when `CRPI_STRICT_DATA_DIR=1` / `CRPI_DATA_DIR` is active, verified in an isolated data-free temporary workspace.
10. **`P7-R10` (Medium) -> Stage 7.10.10:** Regenerate downstream artifacts & `professional_release/dashboard/` strictly after upstream fixes, remove `file:///c:/Users/ramak/...` absolute workstation paths from Phase 7 markdown, mark superseded pre-7.10 reports transparently, reconcile every governance document, and keep PR #1 blocked from pushing/merging if `P7-R02` remains unresolved.
