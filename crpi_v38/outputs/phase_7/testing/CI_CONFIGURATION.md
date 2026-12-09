# CI_CONFIGURATION.md — Locked Dependencies & Isolated Synthetic CI Pipeline

**Workflow File:** [ci.yml](../../../../.github/workflows/ci.yml)  
**Project Config:** [pyproject.toml](../../../../pyproject.toml)  
**Pinned Runtime Lock:** [requirements-lock.txt](../../../../requirements-lock.txt)

---

## 1. Locked Runtime & Truly Isolated Data-Free CI (`P7-R09` Closed)

1. **Supported Python Matrix (`>= 3.12`):** `numpy==2.5.3` and `scipy==1.18.1` in `requirements-lock.txt` declare `Requires-Python: >=3.12`. Both `pyproject.toml` and `.github/workflows/ci.yml` enforce `python-version: ["3.12", "3.13"]` and install **exclusively** via `pip install -r requirements-lock.txt` followed by programmatic `importlib.metadata` version lock verification across all 9 locked packages.
2. **True Data-Free Isolation (`CRPI_STRICT_DATA_DIR=1`):**
   - `crpi_v38/src/config.py` (`find_data_file`) suppresses all fallback paths to `PROJECT_ROOT / "Data"` and `BASE_DIR / "Data"` whenever `CRPI_STRICT_DATA_DIR=1` is set.
   - CI copies **only** pure source files (`crpi_v38/src/`), pure test modules (`test_cricket_arithmetic.py`, `test_phase7_synthetic_ci.py`), and required standalone modules (`independent_reference.py`, `chronological_forecasting.py`, `benchmark_phase7_3_bootstrap.py`) into `$RUNNER_TEMP/crpi_ci_workspace` containing **zero `Data/`, zero `data/processed/`, and zero `outputs/`**, verifies `find_data_file("matches.csv")` raises `FileNotFoundError`, and executes `-m synthetic_ci` (Tier 1 & Tier 2 tests).
3. **Full Local Verification (`@pytest.mark.requires_data`):**
   - Executes Tier 3 (live sensitivity/forecasting/extended parity checks) and Tier 4 (133/133 `final_submission` SHA-256 immutability & Playwright UI validation) in the local workspace where proprietary datasets reside. Synthetic CI success proves code, arithmetic, and leakage-invariance correctness only, not full-dataset competition verification.
