# CRPI v3.8 — Cricket Pressure Reliability Intelligence

**Project:** Rajasthan Royals | SupeRR Selector Season 2 (Round 1) — Phase 7, 7.10 & 7.10.11 Scientific Validation  
**Branch:** `feat/phase-7-franchise-grade-scientific-validation`  
**Author:** Ramakrishna Chitiprolu  

> [!IMPORTANT]
> **Data Governance & PR Push Notice (`P7-R02` / `CRPI-01`):** Upstream `github.com/G28I/CRPI-v3.8` is `PUBLIC`. On `2026-12-09`, the project/repository owner explicitly affirmed dataset ownership and authorized pushing `feat/phase-7-franchise-grade-scientific-validation` onto Draft PR #1 (`#1`) awaiting merge review. GitHub Actions CI executes solely in an isolated workspace with `CRPI_STRICT_DATA_DIR=1` and zero proprietary datasets.

---

## 1. Authoritative Historical Submission Locks (`133 / 133` Bit-Identical)

All `133 / 133` deliverables under `crpi_v38/outputs/final_submission/` (rankings, competition reports, PDFs, dossiers, PPTX, `phase_6_*` outputs, original charts, and original HTML dashboard) remain **100% SHA-256 bit-identical** to `main@585ea00a`:

- **Primary Model:** **Model C** (`kp = 5.0` match shrinkage, uniform tier multiplier `m_tier = 1.00`)
- **Component Weights:** Situational Impact **60%**, Role-Stratified Resilience **20%**, Match Repeatability MAD **-20%**
- **Policy A Population:** **826** standard 20-over matches (`2022–2026`; IPL `360`, T20I `436`, Emerging Asia Cups `30`), **195,210** regular deliveries (`60,219` high-pressure deliveries at `Q >= 70.0`)
- **Qualified Pool:** **129** Batters & **141** Bowlers (**270** discipline records, **214** distinct human players)

---

## 2. Independent Scientific Validation & Phase 7.10.11 Corrections Summary

1. **Clean-Room Mathematical Parity (`Phase 7.1`):** Zero-shared-import scalar reference engine (`independent_reference.py`) verified `0` delivery accounting mismatches across `195,210` Policy A deliveries, `3.55e-14` Batting & `2.13e-14` Bowling parity (`7.11e-15` vs locked CSVs, `0` rank diffs).
2. **Legacy Temporal Leakage Closure (`P7-R11`):** Authoritative shared `crpi_v38/src/chronological_engine.py` explicitly strips precomputed global roles (`batter_role`, `bowler_role`) from `primary_state.parquet` before temporal splits. Legacy precomputed paths (`validation.py::run_temporal_backtest`, `phase5_validation_engine.py::run_temporal_and_oot_validation`, `reconcile_historical_oot_metrics`) block by default (`RuntimeError`) unless explicitly opted into (`allow_legacy_contaminated_reproduction=True` / `--legacy-repro`) and stamped `LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE`.
3. **Complete State, Feature & Population Invariance (`P7-R04`, `P7-R05`, `P7-R13`):** Nested walk-forward forecasting (`chronological_forecasting.py`) verifies strict `assert_identical_player_population()`, full feature matrix equality, full historical state equality, and full prediction invariance (`0.0` max diff across **84 / 84** adversarial checks spanning both `target_hp_impact` and `target_all_impact`, Folds `2025`/`2026`, Batting & Bowling, plus **3 / 3** negative controls detecting artificially deleted rows, duplicate IDs, and perturbed coefficients).
4. **Undefined Metric Safeguards (`P7-R14`):** Centralized `crpi_v38/src/stat_utils.py` (`safe_spearman`, `safe_kendall`, `safe_bootstrap_interval`) eliminates all `(1.0, 0.0)` and silent `0.0` fallbacks (`10 / 10` edge scenarios passing, returning explicit `NaN` + diagnostic status).
5. **Identity-Aware Forecasting Top-K (`P7-R15`):** Eliminated positional `np.argsort` inside row-with-replacement bootstrap draws; observed Top-10 overlaps use deterministic identity-based `top_k_player_ranking_detail()` (`player_id` ascending tie break + boundary-tie flagging), row-with-replacement Top-10 CIs are explicitly suppressed (`SUPPRESSED_WITH_REPLACEMENT_DUPLICATE_ROWS`), and unique-player `80%` without-replacement subsample CIs are reported separately alongside continuous paired metrics (`0 / 36` `target_all_impact` gains over Conventional Career SR/Econ).
6. **Baseline-Aware Bootstrap & Construct Boundaries (`Phases 7.3–7.5`, `P7-R08`):** `1,000` refitted replicates (`MCSE <= 1.58%`) and `10 / 10` deterministic stress replicates (`<= 4.97e-14`) expose role-switching fragility (**Rabada `23.2% -> 5.5%`**); `Q >= 70` measures execution adversity (`6.86%` wicket rate, `18.75 RPO`) inversely correlated with single-ball WP swing (`rho = -0.38 / -0.27`).
7. **Live Multi-Tier Verification & Locked Data-Free CI (`P7-R09`, `P7-R12`, `P7-R16`, `Stages 1–5`):** Reclassified artifact CSV checks strictly to `@pytest.mark.tier4_artifact_integrity`, added live computational tests under `@pytest.mark.tier3_computational_research`, and expanded `@pytest.mark.synthetic_ci` (`32 passed, 3 deselected` in `CRPI_STRICT_DATA_DIR=1` isolated CI) across **`170` tests in `18` modules** (historical Phase 7.10.11 snapshot was `153` tests across `14` modules and `18/18` synthetic CI).

---

## 3. Quickstart & Verification

```bash
# Install strictly locked runtime (Python >= 3.12)
pip install -r requirements-lock.txt

# Execute isolated zero-proprietary-data CI tests (CRPI_STRICT_DATA_DIR=1)
CRPI_STRICT_DATA_DIR=1 python -m pytest -m synthetic_ci -v

# Execute live full-data computational research tests & artifact integrity checks
python -m pytest -m tier3_computational_research -v
python -m pytest -m tier4_artifact_integrity -v

# Execute extended 10-replicate full-data bootstrap parity stress audit
python crpi_v38/research/phase_7/corrections/run_phase7_10_8_bootstrap_extended_parity.py

# Execute complete local suite (requires mounted datasets)
python -m pytest crpi_v38/tests -v --durations=15
```

Open the separate Phase 7.10 interactive dashboard at [index.html](crpi_v38/outputs/phase_7/professional_release/dashboard/index.html) (`crpi_v38/outputs/final_submission/` remains unmodified). Final validation and merge-readiness deliverables reside under [crpi_v38/outputs/phase_7/corrections/phase_7_10_11/](crpi_v38/outputs/phase_7/corrections/phase_7_10_11/PHASE_7_10_11_MERGE_READINESS_REPORT.md).
