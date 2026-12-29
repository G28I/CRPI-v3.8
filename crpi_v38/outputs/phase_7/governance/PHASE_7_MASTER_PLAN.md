# CRPI v3.8 — Phase 7 Master Research Plan & Governance Charter

**Project:** Cricket Pressure Reliability Intelligence (`CRPI v3.8`)  
**Repository:** `https://github.com/G28I/CRPI-v3.8`  
**Feature Branch:** `feat/phase-7-franchise-grade-scientific-validation`  
**Baseline `main` Commit SHA:** `585ea00a46012ca14b13c56f336af3ee034103eb`  
**Original Competition Initiative:** Rajasthan Royals — SupeRR Selector Season 2 (Round 1)  
**Development Phase:** Phase 7 — Independent Scientific Validation & Franchise-Grade Cricket Intelligence Enhancement

---

## 1. Immutable Historical Submission Locks

To preserve competition submission integrity, the following authoritative historical parameters, datasets, and outputs in `crpi_v38/outputs/final_submission/` (excluding separate Phase 7 refinements) remain strictly immutable and SHA-256 verified:

| Parameter / Artifact | Locked Historical Value |
|---|---|
| Primary Model | Model C |
| Player Shrinkage Parameter | $k_p = 5.0$ |
| Competition Tier Multiplier | Uniform $1.00$ |
| Impact Weight | $60\%$ |
| Resilience Weight | $20\%$ |
| Repeatability MAD Penalty | $20\%$ (directional inversion $-0.20 Z_{\text{MAD}}$) |
| Primary Eligibility Policy | Policy A ($826$ standard 20-over matches, $195,210$ regular deliveries) |
| High-Pressure Deliveries | $60,219$ ($Q \ge 70.0$) |
| Qualified Discipline Records | $270$ ($129$ batters, $141$ bowlers; $214$ distinct human players) |
| Historical Bootstrap Iterations | $1,000$ (Phase 6.2.3 corrected conditional-on-baseline bootstrap) |
| Official Point-Estimate Top 10 | Frozen 10 batters and 10 bowlers |

**Experimental Governance Rule:** All Phase 7 corrections, alternative statistical models, dynamic par investigations, leakage-safe pipelines, and forecasting experiments are executed in isolated directories under `crpi_v38/research/phase_7/` and `crpi_v38/outputs/phase_7/`. No historical submission CSV, ranking order, or report is silently overwritten or modified.

---

## 2. Preliminary Investigation Targets (CRPI-01 to CRPI-09)

Every preliminary risk identified in static repository inspection is systematically investigated, tested, and classified strictly from reproducible empirical evidence:

- **CRPI-01:** Competition dataset exposure & unresolved redistribution rights (Phase 7.0)
- **CRPI-02:** Weak reported future predictive validity (`2025: +0.1457/+0.0253`, `2026: -0.1639/+0.0087`) (Phase 7.6)
- **CRPI-03:** Potential temporal feature leakage (role assignments across 2022–2026, burn-in exception, hyperparameter/model selection on full window) (Phase 7.2)
- **CRPI-04:** Bootstrap conditional on precomputed pressure percentiles and expected baselines (Phase 7.3)
- **CRPI-05:** Fixed model weights ($0.60/0.20/0.20$), thresholds ($Q=70$), and fixed $k_p=5$ vs data-estimated shrinkage (Phase 7.4)
- **CRPI-06:** Fixed competition-tier par (`172/165/155`) vs computed dead variables `venue_tier_par` / `match_totals` (Phase 7.4)
- **CRPI-07:** Cross-competition performance comparability (IPL vs T20I vs Emerging) (Phase 7.5)
- **CRPI-08:** Historical documentation and test-count inconsistencies (`92` / `118` / `126` / `146`) (Phases 7.8 & 7.9)
- **CRPI-09:** Repository organization, tracked bytecode/cache artifacts, eager `config.py` raw data import dependency, and CI/reproducibility (Phases 7.8 & 7.9)

---

## 3. Execution Stages (Phase 7.0 – Phase 7.9)

1. **Phase 7.0:** Dataset Governance, IP Protection, & Repository Exposure Audit (`BLOCKED` on public push if redistribution rights unresolved).
2. **Phase 7.1:** Independent Mathematical Reference & Computational Integrity Audit.
3. **Phase 7.2:** Temporal Leakage & Feature Provenance Verification + Perturbation Tests.
4. **Phase 7.3:** Baseline-Aware & Role-Aware Bootstrap Uncertainty Quantification.
5. **Phase 7.4:** Dynamic Par, Pressure Construct Validity, Multi-Parameter Interaction, & Empirical Bayes Review.
6. **Phase 7.5:** Cross-Competition Residual Calibration & Crossover Validation.
7. **Phase 7.6:** Track A (Retrospective Value) vs Track B (Future Forecasting) Predictive Validity Research.
8. **Phase 7.7:** Franchise Decision-Support & Data-Grounded Tactical Matchup Intelligence.
9. **Phase 7.8:** Independent Clean-Environment Reproducibility, Pinned Env, & Full Test Audit.
10. **Phase 7.9:** Dashboard Refinement, Repository Organization, Reconciliation Docs, & Merge Readiness Package.
