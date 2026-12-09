# HISTORICAL_RESEARCH_ERRATA.md — Phase 7.10.3 & 7.10.6 Scientific Errata Register

**Purpose:** Document unsupported hardcoded outputs found in legacy Phase 5 code (`crpi_v38/src/phase5_validation_engine.py`) and clarify provenance differences between preserved historical documents and corrected live computations. **No locked historical competition ranking (`crpi_v38/outputs/final_submission/`) is altered or overwritten.**

---

## 1. Errata Ledger — Hardcoded Phase 5 Sensitivity & Tier Outcomes (`P7-R03`)

In legacy `crpi_v38/src/phase5_validation_engine.py`, `run_pressure_and_baseline_sensitivities()` (Part B smoothing `k in {15,30,60}` and Part C resilience baseline specs) and `run_competition_calibration_and_burnin()` (Top-20 competition tier counts) returned static Python literals instead of calling `build_hierarchical_lookups()` or recalculating `calculate_batting_crpi()` / `calculate_bowling_crpi()`. After replacing all static literals with genuine executable computation ([HARDCODED_RESULTS_AUDIT.csv](HARDCODED_RESULTS_AUDIT.csv)), the following historical report claims are superseded for active analytical use:

| Historical Document Affected | Historical Hardcoded Claim | Live Recomputed Result (Model D / Model C) | Errata Note |
|---|---|---|---|
| `PHASE_5_VALIDATION_REPORT.md` (§1, `phase5_smoothing_sensitivity.csv`) | `k=15` and `k=60` yield `9/10` Top-10 overlap | **`10/10` Bat & `10/10` Bowl** at both `k=15` and `k=60` ($\rho \ge 0.9997$) | Parent-mean lookup smoothing is even more invariant across Top-10 rankings than legacy hardcoded text claimed. |
| `PHASE_5_VALIDATION_REPORT.md` (§6B, `phase5_resilience_sensitivity.csv`) | Rigid `Q < 30`: `7/8` overlap, $\rho=0.942/0.951$ | **`8/10` Bat, `10/10` Bowl**, $\rho=0.9663/0.9984$ (Model D); **`8/10`, `10/10`, $\rho=0.9658/0.9985$** (Model C) | Rigid `Q < 30` has zero Top-10 impact on Bowling (`10/10`) and mildly shifts Batting (`8/10`). |
| `PHASE_5_VALIDATION_REPORT.md` (§6B, `phase5_resilience_sensitivity.csv`) | Uniform `Q < 50`: `9/9` overlap, $\rho=0.978/0.982$ | **`6/10` Bat, `10/10` Bowl**, $\rho=0.9426/0.9808$ (Model D); **`6/10`, `9/10`, $\rho=0.9428/0.9807$** (Model C) | Uniform `Q < 50` causes substantial Batting Top-10 displacement (`6/10`), contrary to the hardcoded `9/10` claim. |
| `PHASE_5_VALIDATION_REPORT.md` (§6B, `phase5_resilience_sensitivity.csv`) | Un-smoothed `k_res = 0`: `10/10` overlap, $\rho=0.998/0.999$ | **`9/10` Bat, `10/10` Bowl**, $\rho=0.9730/0.9997$ (Model D); **`9/10`, `10/10`, $\rho=0.9742/0.9997$** (Model C) | Removing sparse resilience smoothing shifts 1 borderline Batting Top-10 rank (`9/10`). |
| `phase5_competition_calibration.csv` | Bowlers Top-20 counts: `13 IPL / 7 T20I / 0 Emg` | **`8 IPL / 12 T20I / 0 Emg`** primary HP share (`13 / 16 / 2` multi-league exposure in Model C) | Majority of Top-20 bowlers actually derive their largest HP delivery share from T20I rather than IPL; Batters Top-20 under Model C is `13 IPL / 7 T20I / 0 Emg` (`14/6/0` in Model D). |

---

## 2. Historical Submission Boundary Integrity (`CRPI_V3_8_MASTER_FINAL_REPORT.md`)
- Historical files under `crpi_v38/outputs/final_submission/` and `crpi_v38/outputs/phase5_experimental/` are retained unmodified as historical records.
- Corrected Phase 5 engine methods now execute genuine parameter sweeps across synthetic and full-data tests (`run_phase7_10_3_hardcoded_audit.py`).
- Exact reconciliation of historical OOT correlation metrics (`PHASE_5_1_FINAL_STATISTICAL_AUDIT.md:118–121`) is separately recorded in [HISTORICAL_PREDICTIVE_METRIC_RECONCILIATION.csv](HISTORICAL_PREDICTIVE_METRIC_RECONCILIATION.csv).
