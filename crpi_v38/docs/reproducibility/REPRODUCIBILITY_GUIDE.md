# CRPI v3.8 — Reproducibility Guide (Updated Stage 3)

## 1. Python & Environment Setup

- **Supported Python Version:** `>= 3.12` (GitHub Actions CI tested on `3.12` and `3.13`; locally verified on `3.14`).
- **Core Scoring & Validation (Locked):**
```bash
python -m venv .venv
# Linux / macOS: source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements-lock.txt
python -m pip install -e . --no-deps
python -m pip check
```

- **Optional Browser Validation (Playwright + Chromium):**
```bash
python -m pip install "playwright>=1.50.0"
python -m playwright install chromium
# Linux only (if system shared libraries are missing):
# python -m playwright install-deps chromium
```

## 2. Dataset Isolation Boundaries

- **Raw Data (`CRPI_STRICT_DATA_DIR=1`):** When `CRPI_STRICT_DATA_DIR=1` is set, `find_data_file()`, `find_data_file_or_default()`, and `load_raw_data()` resolve raw CSVs **exclusively** from `CRPI_DATA_DIR` and never fall back to `Data/` or any project-relative path. If `CRPI_DATA_DIR` is unset or missing required files, data loading raises `FileNotFoundError`.
- **Processed Parquet Data (`PROCESSED_DATA_DIR`):** Stored under `crpi_v38/data/processed/`. Zero-data `@pytest.mark.synthetic_ci` tests do not read `PROCESSED_DATA_DIR`; full-data `@pytest.mark.requires_data` tests explicitly require authorized `.parquet` artifacts.

## 3. Running Automated Verification

### Strict Isolated Data-Free CI Mode (Zero Proprietary Datasets)
```bash
python -u crpi_v38/research/phase_7/corrections/run_phase7_10_9_isolated_ci_verify.py
```

### Full Local Suite (With Authorized Local Dataset Mounted)
```bash
python -m pytest crpi_v38/tests -v --tb=short
```
