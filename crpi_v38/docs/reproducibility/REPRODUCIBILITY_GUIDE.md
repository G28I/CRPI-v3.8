# CRPI v3.8 — Reproducibility Guide

## 1. Environment Setup

```bash
python -m venv .venv
# Linux / macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements-lock.txt
pip install -e . --no-deps
```

## 2. Running Automated Verification

### Clean CI Mode (Zero Proprietary Competition Data Required)
```bash
# Point CRPI_DATA_DIR to any empty directory or omit proprietary CSVs:
python -m pytest crpi_v38/tests/test_cricket_arithmetic.py crpi_v38/tests/test_phase7_synthetic_ci.py -v
```

### Full Local Suite (With Authorized Local Dataset Mounted in `Data/`)
```bash
python -m pytest crpi_v38/tests -v
```

## 3. Reproducing Phase 7 Research Modules
```bash
python crpi_v38/research/phase_7/mathematical_audit/run_phase7_1_audit.py
python crpi_v38/research/phase_7/temporal_validation/run_phase7_2_temporal_audit.py
python crpi_v38/research/phase_7/uncertainty/run_phase7_3_bootstrap.py --replicates 1000 --workers 4
python crpi_v38/research/phase_7/pressure_models/run_phase7_4_pressure_and_sensitivity.py
python crpi_v38/research/phase_7/competition_calibration/run_phase7_5_calibration.py
python crpi_v38/research/phase_7/forecasting/run_phase7_6_predictive_validity.py
python crpi_v38/research/phase_7/tactical_intelligence/run_phase7_7_tactical_intelligence.py
python crpi_v38/research/phase_7/testing/verify_phase7_8_reproducibility.py
python crpi_v38/research/phase_7/charts/generate_phase7_charts.py
```
