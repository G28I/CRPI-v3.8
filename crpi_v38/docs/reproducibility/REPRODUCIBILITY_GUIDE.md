# CRPI v3.8 — Reproducibility Guide (Updated Phase 7.10)

## 1. Environment Setup (Python >= 3.12 Required)

```bash
python -m venv .venv
# Linux / macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
pip install -e . --no-deps
```

## 2. Running Automated Verification

### Strict Isolated Data-Free CI Mode (Zero Proprietary Datasets)
```bash
# Executes lock verification + isolated temp workspace verification (CRPI_STRICT_DATA_DIR=1):
python -u crpi_v38/research/phase_7/corrections/run_phase7_10_9_isolated_ci_verify.py
# Or explicitly inside a clean workspace without Data/ or crpi_v38/data/:
CRPI_DATA_DIR=/tmp/empty_crpi_data CRPI_STRICT_DATA_DIR=1 python -m pytest crpi_v38/tests/test_cricket_arithmetic.py crpi_v38/tests/test_phase7_synthetic_ci.py -m synthetic_ci -v
```

### Full Local Suite (With Authorized Local Dataset Mounted)
```bash
python -m pytest crpi_v38/tests -v --tb=short
```

## 3. Reproducing Phase 7 & Phase 7.10 Audit Modules
```bash
python crpi_v38/research/phase_7/mathematical_audit/run_phase7_1_audit.py
python crpi_v38/research/phase_7/temporal_validation/run_phase7_2_temporal_audit.py
python crpi_v38/research/phase_7/uncertainty/run_phase7_3_bootstrap.py --replicates 1000 --workers 4
python crpi_v38/research/phase_7/pressure_models/run_phase7_4_pressure_and_sensitivity.py
python crpi_v38/research/phase_7/competition_calibration/run_phase7_5_calibration.py
python crpi_v38/research/phase_7/corrections/run_phase7_10_3_hardcoded_audit.py
python crpi_v38/research/phase_7/corrections/run_phase7_10_4_5_6_7_forecasting.py
python crpi_v38/research/phase_7/corrections/run_phase7_10_8_bootstrap_extended_parity.py
python crpi_v38/research/phase_7/tactical_intelligence/run_phase7_7_tactical_intelligence.py
python crpi_v38/research/phase_7/charts/generate_phase7_charts.py
python crpi_v38/research/phase_7/dashboard_builder/build_phase7_dashboard.py
python crpi_v38/research/phase_7/dashboard_builder/validate_phase7_dashboard.py
python crpi_v38/research/phase_7/testing/verify_phase7_8_reproducibility.py
```
