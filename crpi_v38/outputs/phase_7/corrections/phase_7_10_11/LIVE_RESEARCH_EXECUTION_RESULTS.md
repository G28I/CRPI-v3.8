# Phase 7.10.11 — Live Computational Test & Execution Report (`P7-R12`)

## 1. Marker Reclassification & Test Architecture

Misclassified CSV/JSON inspection tests in `crpi_v38/tests/test_phase7_research_verification.py` (`test_phase7_10_hardcoded_audit_and_live_sensitivity_recomputation`, `test_phase7_10_temporal_and_paired_forecasting_verification`, and `test_phase7_10_extended_bootstrap_10_replicate_parity`, plus `test_phase5_deliverables_existence`) were stripped of false `tier3_computational_research` labels and classified strictly as **`@pytest.mark.tier4_artifact_integrity`**.

A new multi-tier regression module `crpi_v38/tests/test_phase7_10_11_residual_integrity.py` implements genuinely executable computational tests across Tiers 1, 2, and 3 without mutating historical submission files or committed research CSVs:

| Execution Tier / Marker | Count | Exact Scope & Modules Executed | Observed Result |
|---|---:|---|---|
| **Tier 1 (`tier1_unit`, `synthetic_ci`)** | 8 | Exact arithmetic (`test_cricket_arithmetic.py`), 10 undefined correlation/CI edge cases (`stat_utils`), 7 Top-K player ID & tie-breaking cases | **PASS** (included in `18/18` `-m synthetic_ci`) |
| **Tier 2 (`tier2_synthetic_integration`, `synthetic_ci`)** | 6 | Legacy temporal blocking + explicit opt-in labeling, causal role stripping & negative controls, fixed/dynamic bootstrap parity, live Phase 5 smoothing/tier sensitivity on synthetic corpora | **PASS** (included in `18/18` `-m synthetic_ci`) |
| **All Zero-Data CI (`-m synthetic_ci -v`)** | 18 | Executed both locally (`80.15s`) and inside isolated temp workspace with `CRPI_STRICT_DATA_DIR=1` & `requirements-lock.txt` (`44.59s`) | **`18 passed, 135 deselected` (`exit 0`)** |
| **Tier 3 Live Computational (`-m tier3_computational_research -v`)** | 4 | Live Model C score parity (`<= 1e-13`), live fixed- & dynamic-role bootstrap replicate parity (`<= 1e-12`, `0` rank/ID/qual mismatches), live inner/outer chronological splits + perturbation + negative control + paired bootstrap eval, live Phase 5 sensitivities/LOCO written solely to `tmp_path` confirming `133/133` `final_submission/` unchanged | **`4 passed, 149 deselected` (`422.60s`)** |
| **Tier 4 Artifact Integrity (`-m tier4_artifact_integrity -v`)** | 10 | SHA-256 bit-identity across all `133/133` `final_submission/` files (and `raw_data`, `processed_data`, `outputs_root`, `55/57` remaining `pipeline_script` files + authorized `P7-R11` CLI entry closure checks), schema/manifest checks, and separate dashboard builder historical read-only test | **`10 passed, 143 deselected` (`5.76s`)** |
| **Tier 5 Extended Bootstrap Stress (`run_phase7_10_8_bootstrap_extended_parity.py`)** | 10 reps | Full `primary_state.parquet` 10-replicate naive-vs-vectorized parity across multiplicity/duplicate extremes | **`10 / 10 passed` (`max_score_diff = 4.97e-14`, `0` rank/ID diffs, `46.2s`)** |

## 2. Authoritative Commands Executed

```bash
python -m pytest -m synthetic_ci -v
python -m pytest -m tier3_computational_research -v
python -m pytest -m tier4_artifact_integrity -v
python crpi_v38/research/phase_7/corrections/run_phase7_10_8_bootstrap_extended_parity.py
```

## 3. Clearance Gate (`P7-R12`)

- Misclassified artifact-only tests holding `tier3_computational_research`: **0**.
- Full `153`-test AST inventory recorded in `LIVE_COMPUTATIONAL_TEST_INVENTORY.csv` and `AUTHORITATIVE_TEST_INVENTORY.csv`.
- **P7-R12 Status:** **CLOSED & VERIFIED**.
