# DATA_FREE_CI_VERIFICATION.md — Phase 7.10.9 Locked Dependencies & Isolated CI Proof

**Finding Addressed:** `P7-R09` (Unpinned CI Packages & Silent Fallback to Local `Data/`)  
**Python Verified Locally:** `3.14.7`  
**Workflow Updated:** [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) (`python-version: ["3.12", "3.13"]`)  
**Package Lock File:** [requirements-lock.txt](../../../../requirements-lock.txt)

---

## 1. Lock-File Verification (`requirements-lock.txt` & `pyproject.toml` >= 3.12)

Because `numpy==2.5.3` and `scipy==1.18.1` declare `Requires-Python: >=3.12`, `pyproject.toml` and `.github/workflows/ci.yml` were aligned to `>=3.12` (`["3.12", "3.13"]`), and `.github/workflows/ci.yml` now installs exclusively via `pip install -r requirements-lock.txt` with programmatic lock checking:

| Package | Locked Version | Installed Local Version | Requires-Python | Exact Match |
|---|---|---|---|---:|
| `matplotlib` | `3.11.2` | `3.11.2` | `>=3.11` | **PASS** |
| `numpy` | `2.5.3` | `2.5.3` | `>=3.12` | **PASS** |
| `pandas` | `3.0.6` | `3.0.6` | `>=3.11` | **PASS** |
| `pyarrow` | `26.0.1` | `26.0.1` | `>=3.11` | **PASS** |
| `pytest` | `9.1.1` | `9.1.1` | `>=3.10` | **PASS** |
| `python-pptx` | `1.0.2` | `1.0.2` | `>=3.8` | **PASS** |
| `scikit-learn` | `1.9.1` | `1.9.1` | `>=3.11` | **PASS** |
| `scipy` | `1.18.1` | `1.18.1` | `>=3.12` | **PASS** |
| `seaborn` | `0.13.2` | `0.13.2` | `>=3.8` | **PASS** |

---

## 2. True Data-Free Workspace Isolation Verification

- **Workspace Constructed:** Clean temporary copy (`crpi_7_10_ci_iso_*`) containing **only** `crpi_v38/src/`, standalone reference/chronological/bootstrap modules, and `test_cricket_arithmetic.py` + `test_phase7_synthetic_ci.py` (`Data/`, `crpi_v38/data/`, and `crpi_v38/outputs/` strictly absent).
- **Strict Resolution Guard (`CRPI_STRICT_DATA_DIR=1`):** Executing `find_data_file('matches.csv')` with `CRPI_DATA_DIR` set to an empty directory cleanly refused fallback to workspace `Data/` and terminated with:
  - `Please verify raw datasets exist or set the 'CRPI_DATA_DIR' environment variable.`
- **Source Bytecode Check:** `python -m compileall -q crpi_v38/src crpi_v38/tests` exited `0`.

### Isolated Synthetic CI Pytest Output
```text
============================= test session starts =============================
platform win32 -- Python 3.14.7, pytest-9.1.1, pluggy-1.6.0
rootdir: C:\Users\ramak\AppData\Local\Temp\crpi_7_10_ci_iso_i_b_qx2f\ws
configfile: pyproject.toml
plugins: anyio-4.15.1, asyncio-1.4.0
asyncio: mode=Mode.STRICT, debug=False, asyncio_default_fixture_loop_scope=None, asyncio_default_test_loop_scope=function
collected 35 items / 3 deselected / 32 selected

crpi_v38\tests\test_cricket_arithmetic.py ......                         [ 18%]
crpi_v38\tests\test_phase7_synthetic_ci.py .......                       [ 40%]
crpi_v38\tests\test_phase7_10_11_residual_integrity.py .....             [ 56%]
crpi_v38\tests\test_stage1_closure_regression.py ......                  [ 75%]
crpi_v38\tests\test_stage2_temporal_forecasting.py .....                 [ 90%]
crpi_v38\tests\test_stage3_isolation_integrity_packaging.py ...          [100%]

====================== 32 passed, 3 deselected in 51.75s ======================
```

**Boundary Statement (`P7-R09`):** Passing isolated synthetic CI proves pure cricket arithmetic, Model C formula alignment, zero-variance/empty-slice edge guards, nested chronological perturbation invariance (`Tests A–E`), and small-sample synthetic bootstrap parity without proprietary data. It does **not** substitute for full-dataset (`826`-match Policy A) verification run locally under `@pytest.mark.requires_data`.
