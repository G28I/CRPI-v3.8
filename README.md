# CRPI v3.8 — Cricket Pressure Reliability Intelligence

**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1) — Phase 7 & 7.10 Independent Scientific Validation  
**Branch:** `feat/phase-7-franchise-grade-scientific-validation`  
**Author:** Ramakrishna Chitiprolu  

> [!IMPORTANT]
> **Data Governance & Public Exposure Blocker (`P7-R02` / `CRPI-01`):** Upstream `github.com/G28I/CRPI-v38` (`main`) is `PUBLIC` while competition ball-by-ball CSVs (`Data/*.csv`) lack verified open redistribution rights, and Draft PR #1 (`48125b8`) previously uploaded derived analytics assets publicly. All Phase 7.10 remediation commits remain strictly local (**`NOT READY — BLOCKING ISSUES REMAIN`**) pending repository privatization or dataset license clearance by the project owner. GitHub Actions CI executes solely in an isolated workspace with `CRPI_STRICT_DATA_DIR=1` and zero proprietary datasets.

---

## 1. Authoritative Historical Submission Locks (`133 / 133` Bit-Identical)

All `133 / 133` deliverables under `crpi_v38/outputs/final_submission/` (rankings, competition reports, PDFs, dossiers, PPTX, `phase_6_*` outputs, original charts, and original HTML dashboard) remain **100% SHA-256 bit-identical** to `main@585ea00a`:

- **Primary Model:** **Model C** (`kp = 5.0` match shrinkage, uniform tier multiplier `m_tier = 1.00`)
- **Component Weights:** Situational Impact **60%**, Role-Stratified Resilience **20%**, Match Repeatability MAD **-20%**
- **Policy A Population:** **826** standard 20-over matches (`2022–2026`; IPL `360`, T20I `436`, Emerging Asia Cups `30`), **195,210** regular deliveries (`60,219` high-pressure deliveries at `Q >= 70.0`)
- **Qualified Pool:** **129** Batters & **141** Bowlers (**270** discipline records, **214** distinct human players)

---

## 2. Independent Scientific Findings & Phase 7.10 Corrections Summary

1. **Clean-Room Mathematical Parity (`Phase 7.1`):** Zero-shared-import scalar reference engine (`independent_reference.py`) verified `0` delivery accounting mismatches across `195,210` Policy A deliveries, `3.55e-14` Batting & `2.13e-14` Bowling parity (`7.11e-15` vs locked CSVs, `0` rank diffs).
2. **Historical Lock Restoration & Live Phase 5 Computation (`P7-R01`, `P7-R03`):** Restored `final_submission/` identically to `585ea00a` and replaced all hardcoded static values in `phase5_validation_engine.py` with live computations (`10/10` Bat & Bowl smoothing `k in {15,30,60}`; `6/10` Bat Uniform `Q<50`; `8 IPL / 12 T20I` Model C Bowlers).
3. **Nested Chronological Leakage Elimination (`P7-R04`, `P7-R05`):** Rebuilt walk-forward forecasting (`chronological_forecasting.py`) fits tactical roles, baselines, percentiles, scalers, EB role priors, and regression models independently at inner and outer historical cutoffs before inspecting future participation (`Tests A–E = 0.0`).
4. **Baseline-Aware & Role-Aware Bootstrap (`Phase 7.3`, `P7-R08`):** `1,000` refitted replicates (`354.78 s`, `MCSE <= 1.58%`) expose role-switching fragility (**Kagiso Rabada `23.2% -> 5.5%`**), verified across **`10` deterministic stress replicates** (`<= 4.97e-14`, `0` identity/qual/rank diffs).
5. **Construct Boundaries & Cross-Tier Residuals (`Phases 7.4–7.5`):** `Q >= 70` isolates high **execution adversity** (`6.86%` wicket rate, `18.75 RPO`), inversely related to single-ball win-probability leverage (`rho = -0.38 / -0.27`); within-player IPL-to-T20I crossover agreement is weak (`rho = 0.16` Bat, `0.13` Bowl).
6. **Honest Dual-Track Forecasting Verdict (`P7-R06`, `P7-R07`):** Reproduced historical Phase 5.1 OOT figures (`+0.1457/+0.0253/-0.1639/+0.0087`) via `Model D`. Paired leakage-free Track B evaluations against **Conventional Career SR/Econ** find **`0 / 36` all-delivery statistically reliable improvements**; Model C remains strictly a **Track A retrospective intelligence tool**, not a validated point forecaster.
7. **Tactical Matchups (`Phase 7.7`) & Locked Data-Free CI (`P7-R09`):** `270`-player Pace/Spin, RHB/LHB & Inn1/Inn2 splits isolated cleanly in `tactical_intelligence/`; `pyproject.toml` (`>= 3.12`), `requirements-lock.txt`, and `CRPI_STRICT_DATA_DIR=1` verified in an isolated clean temporary workspace (`13/13` synthetic CI pass).

---

## 3. Quickstart & Verification

```bash
# Install strictly locked runtime (Python >= 3.12)
pip install -r requirements-lock.txt

# Execute isolated zero-proprietary-data CI tests (CRPI_STRICT_DATA_DIR=1)
CRPI_STRICT_DATA_DIR=1 python -m pytest crpi_v38/tests/test_cricket_arithmetic.py crpi_v38/tests/test_phase7_synthetic_ci.py -m synthetic_ci -v

# Execute complete local suite (requires mounted datasets)
python -m pytest crpi_v38/tests -v
```

Open the separate Phase 7.10 interactive dashboard at [index.html](crpi_v38/outputs/phase_7/professional_release/dashboard/index.html) (`crpi_v38/outputs/final_submission/` remains unmodified). Audit and governance records reside under [crpi_v38/outputs/phase_7/corrections/phase_7_10/](crpi_v38/outputs/phase_7/corrections/phase_7_10/PHASE_7_10_MERGE_READINESS_REPORT.md).
