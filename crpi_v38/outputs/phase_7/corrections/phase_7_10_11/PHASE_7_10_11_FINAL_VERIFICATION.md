# CRPI v3.8 — Phase 7.10.11 Final Verification Report (`P7-R16`)

## 1. Historical Submission Preservation Verification

- **Locked Historical Baseline Commit:** `585ea00a46012ca14b13c56f336af3ee034103eb`
- **`git diff 585ea00a46012ca14b13c56f336af3ee034103eb HEAD -- crpi_v38/outputs/final_submission/`:** Empty (`0` bytes changed).
- **SHA-256 Audit Summary (`HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md`):**
  - `final_submission`: **133 / 133** `UNCHANGED` (`0` modified, `0` missing, `0` extra files).
  - `raw_data`: **8 / 8** `UNCHANGED`.
  - `processed_data`: **8 / 8** `UNCHANGED`.
  - `outputs_root`: **5 / 5** `UNCHANGED`.
  - `pipeline_script`: **55 / 57** `UNCHANGED` + **2 / 57** authorized `P7-R11` temporal safety entry closures (`crpi_v38/04_validation_output.py`, `crpi_v38/05_phase5_validator.py`).
  - `src`: **3 / 8** `UNCHANGED` + **5 / 8** authorized defect closures (`config.py`, `crpi_scoring.py`, `phase5_validation_engine.py`, `pressure_engine.py`, `validation.py`) plus new shared modules `chronological_engine.py` and `stat_utils.py`.

## 2. Verification Matrix (All Runs Executed After Final Code Changes)

| Check / Command | Scope | Outcome | Measured Runtime / Detail |
|---|---|---|---|
| `python -m compileall -q crpi_v38/src crpi_v38/research crpi_v38/tests crpi_v38/04_validation_output.py crpi_v38/05_phase5_validator.py` | Syntax & bytecode compilation | **PASS (exit 0)** | `0` syntax errors |
| `python -m pytest crpi_v38/tests --collect-only -q` | Complete local test discovery | **PASS (exit 0)** | **153** tests across **14** modules |
| `python -m pytest crpi_v38/tests -v --durations=15` | Complete local verification suite (`PHASE_7_10_11_TEST_RESULTS.txt`) | **PASS (153/153)** | `469.31s` (`0` failed, `0` skipped) |
| `python -m pytest -m synthetic_ci -v` | Local Tier 1 & Tier 2 zero-data suite | **PASS (18/18)** | `80.15s` (`135` deselected) |
| `python -u crpi_v38/research/phase_7/corrections/run_phase7_10_9_isolated_ci_verify.py` | Clean temp workspace, `CRPI_STRICT_DATA_DIR=1`, locked deps | **PASS (18/18)** | `44.59s` (`3` requires_data deselected) |
| `python -m pytest -m tier3_computational_research -v` | Live real-data bootstrap, temporal & sensitivity recomputation | **PASS (4/4)** | `422.60s` (`149` deselected) |
| `python -m pytest -m tier4_artifact_integrity -v` | SHA-256 checksums, manifests, CSV schema & dashboard build checks | **PASS (10/10)** | `5.76s` (`143` deselected) |
| `python crpi_v38/research/phase_7/corrections/run_phase7_10_8_bootstrap_extended_parity.py` | Full-data 10-replicate naive-vs-vectorized stress parity | **PASS (10/10)** | `46.2s`, `max_diff = 4.97e-14`, `0` rank/qual diffs |
| `python -u crpi_v38/research/phase_7/corrections/run_phase7_10_11_invariance.py` | Full `primary_state.parquet` provenance + `84` invariance + `3` neg controls | **PASS (84/84 + 3/3)** | `1084.8s`, `max_diff = 0.0` |
| `python -u crpi_v38/research/phase_7/dashboard_builder/validate_phase7_dashboard.py` | Playwright headless Chromium visual & DOM verification (isolated release) | **PASS (exit 0)** | `0` console/page errors, `5/5` charts loaded |

## 3. Dependency Provenance (`ENVIRONMENT_VERIFICATION_MANIFEST.json`)

- **Direct Locked Runtime Dependencies (`requirements-lock.txt`):** Exact **9** packages (`matplotlib==3.11.2`, `numpy==2.5.3`, `pandas==3.0.6`, `pyarrow==26.0.1`, `pytest==9.1.1`, `python-pptx==1.0.2`, `scikit-learn==1.9.1`, `scipy==1.18.1`, `seaborn==0.13.2`), all **9 / 9** exact-matched locally and in clean-room CI.
- **Full `pip freeze` Local Environment:** **138** total packages (separating those **9** direct locked runtime packages from **129** transitive sub-dependencies and local developer/browser tools such as `playwright`).
