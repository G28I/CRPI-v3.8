# PHASE_7_FINDINGS.md — Comprehensive Scientific Synthesis (Reconciled via Phase 7.10)

**Repository:** `https://github.com/G28I/CRPI-v3.8` (`PUBLIC` — updated Draft PR #1 per explicit owner push authorization on `2026-12-09`)  
**Branch:** `feat/phase-7-franchise-grade-scientific-validation` (`main@585ea00` baseline)  
**Supersession Note:** Pre-7.10 claims on zero remote exposure, historical dashboard exemptions, and Track B forecasting generalization have been corrected per [PHASE_7_10_FINDINGS_AND_CORRECTIONS.md](../corrections/phase_7_10/PHASE_7_10_FINDINGS_AND_CORRECTIONS.md).

---

## 1. Key Scientific & Governance Findings

### 1.1 Repository Exposure & Publication Blocker (`P7-R02` / `CRPI-01` — Severity: CRITICAL / BLOCKED)
- Upstream remote `G28I/CRPI-v3.8` (`main@585ea00`) is confirmed `PUBLIC` via `gh repo view`, containing raw competition datasets (`Data/*.csv`, 200,999 ball-by-ball rows) lacking open redistribution rights alongside derived processed parquets.
- Furthermore, draft PR #1 (`48125b8`) publicly uploaded derived analytics artifacts (`bootstrap/`, `competition_calibration/`, `tactical_intelligence/`, dashboard JSON/charts) prior to Phase 7.10 remediation ([PUBLICATION_EXPOSURE_RECONCILIATION.md](../corrections/phase_7_10/PUBLICATION_EXPOSURE_RECONCILIATION.md)). Deleting files or privatizing the repo later does not erase prior public git history on PR #1.
- **Compliance Outcome:** During Phase 7.10 remediation, commits were held locally until the repository/project owner explicitly asserted dataset ownership and directed pushing to Draft PR #1 (`2026-12-09`), leaving `main` untouched pending owner merge approval.

### 1.2 Clean-Room Verification & Historical Submission Preservation (`P7-R01`, `P7-R03`, `Phases 7.1 & 7.8`)
- Independent scalar implementation (`independent_reference.py`) achieved machine-zero agreement across `195,210` primary Policy A deliveries (`0` delivery accounting mismatches), `881` batters (`3.55e-14` vs prod, `7.11e-15` vs locked CSV, `0` rank diffs), and `640` bowlers (`2.13e-14` vs prod, `7.11e-15` vs locked CSV, `0` rank diffs).
- **133 / 133 Historical Preservation Verified:** Phase 7.10.1 restored `crpi_v38/outputs/final_submission/` bit-identically to commit `585ea00a` (`git diff` empty; `build_phase7_dashboard.py` treats historical directory strictly read-only and outputs solely to `crpi_v38/outputs/phase_7/professional_release/dashboard/`).
- **Phase 5 Hardcoded Results Eliminated (`P7-R03`):** Legacy static outputs in `crpi_v38/src/phase5_validation_engine.py` were replaced with live computations: actual Model C smoothing `k in {15, 30, 60}` yields `10/10` Bat & `10/10` Bowl (`rho >= 0.9997`), Uniform `Q<50` yields `6/10` Bat (`0.9428`), and Model C Top-20 Bowlers derive primary HP volume from `8 IPL / 12 T20I` (errata documented in [HISTORICAL_RESEARCH_ERRATA.md](../corrections/phase_7_10/HISTORICAL_RESEARCH_ERRATA.md)).

### 1.3 Nested Temporal Isolation & Prior Invariance (`P7-R04` & `P7-R05`)
- Rebuilt walk-forward forecasting in [chronological_forecasting.py](../../../research/phase_7/forecasting/chronological_forecasting.py) fits `determine_player_roles()`, pressure distributions, lookups, scalers, EB role means, and model parameters independently at every inner (`<= tr_end - 1`) and outer (`<= tr_end`) boundary **before** reading future outcomes.
- All 5 adversarial perturbation tests (**Tests A–E**) achieve exact **`0.0` numerical delta** across `primary_state.parquet`.

### 1.4 True Uncertainty & 10-Replicate Parity (`Phase 7.3` & `P7-R08`)
- Baseline-aware and dynamic-role `1,000`-replicate bootstrap lowered Top-10 cohort averages (`36.64% -> 34.08%` Bat; `48.71% -> 44.27%` Bowl) while surfacing acute role-boundary fragility (`Kagiso Rabada 55.9%` switch -> `23.2% -> 5.5%`; `Sai Kishore 24.6%` gate failure -> `62.8%`).
- Clean-room parity verification was extended from `2` to **`10` deterministic stress replicates**, passing with `0` identity/qualification/rank mismatches and max score deviation **`4.97e-14`** (`<= 1e-12`).

### 1.5 Honest Construct Boundaries & Negative Forecasting Findings (`Phases 7.4–7.7`, `P7-R06`, `P7-R07`)
- **Construct Boundary:** `Q >= 70.0` isolates **execution adversity** (`6.86%` vs `4.32%` wicket rate, `18.75 RPO` Inn2 RRR), which differs fundamentally from **single-ball win-probability leverage** (`rho = -0.38` Inn1, `-0.27` Inn2).
- **Exact Phase 5.1 OOT Trace (`P7-R06`):** Reproduced historical numbers (`n=82/90/58/64`: `+0.1457/+0.0253/-0.1639/+0.0087`) to 4 decimal places using `Model D` on `primary_pressure_baseline.parquet` (`<= 2024 >=50b/5m -> test >=25b/3m`).
- **Negative Paired Forecasting Result (`P7-R07`):** Re-running Track B cleanly against `Baseline: Conventional Career SR/Econ` shows **`0 / 36` `target_all_impact` comparisons** achieving statistically distinct 95% superiority (`EB k=300` $\Delta\rho \in [-0.165, +0.133]$; `Model C` trails by `-0.295` / `-0.385` in `2026`). Shallow `GBR (depth=2)` overfits and is rejected. Rank divergence between Model C and averages (`rho = 0.32–0.48`) shows differing conditioning rules, not verified predictive gain; Model C stays strictly a **Track A retrospective framework**.
