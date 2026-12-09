# REPRODUCIBILITY_REPORT.md — Clean-Environment Reproducibility & Hygiene Remediation

**Stage:** Phase 7.8 & Phase 7.10.9 — Dependency Pinning, Test Inventory & Data-Free CI  
**Backing Data:** [AUTHORITATIVE_TEST_INVENTORY.csv](AUTHORITATIVE_TEST_INVENTORY.csv), [ENVIRONMENT_MANIFEST.json](ENVIRONMENT_MANIFEST.json), [NUMERICAL_TOLERANCE_REGISTER.csv](NUMERICAL_TOLERANCE_REGISTER.csv), [HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md](HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md), [PHASE_7_TEST_RESULTS.txt](PHASE_7_TEST_RESULTS.txt), [DATA_FREE_CI_VERIFICATION.md](../corrections/phase_7_10/DATA_FREE_CI_VERIFICATION.md)

---

## 1. Engineering Hygiene & Reproducibility Upgrades Completed

1. **Root `.gitignore` & Tracked Bytecode Cleanup:** Excluded `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, virtualenvs, and `scratch/`; removed `46` previously tracked `.pyc` binaries from git index.
2. **Test Collection & Tier Architecture (`DEF-P7-08` & `P7-R08` Resolved):** Relocated non-pytest exploratory scripts cleanly out of `tests/`; structured `crpi_v38/tests/` into explicit Tiers 1–5 markers inside `pyproject.toml` (`tier1_unit`, `tier2_synthetic_integration`, `tier3_computational_research`, `tier4_artifact_integrity`, `tier5_full_reproduction`).
3. **Production Defect Remediation With Zero Policy A Regression:**
   - `crpi_v38/src/config.py`: Lazy-safe `RAW_DATA_PATHS` + **`CRPI_STRICT_DATA_DIR=1`** blocking silent `Data/` fallback (`DEF-P7-07`, `P7-R09`).
   - `crpi_v38/src/pressure_engine.py`: Empty `ref_sorted` / `ref_slice` guards (`DEF-P7-04`) and probability-safe unseen-phase fallbacks (`0.05` / `0.30` / `1.3`, `DEF-P7-03`).
   - `crpi_v38/src/crpi_scoring.py`: Canonical `'wide'/'Overstep'/'other'` extras fallbacks + omitted column guards (`DEF-P7-05`, `DEF-P7-10`) + `resilience_cutoff_mode` parameterization (`P7-R03`).
   - `crpi_v38/src/phase5_validation_engine.py`: Replaced all hardcoded sensitivity/tier literals with executable computations (`P7-R03`).
4. **Locked Python >= 3.12 Runtime & Isolated CI:** `pyproject.toml` (`requires-python = ">=3.12"` matching `numpy==2.5.3` and `scipy==1.18.1` in `requirements-lock.txt`) and `.github/workflows/ci.yml` (`python-version: ["3.12", "3.13"]`) enforce `pip install -r requirements-lock.txt` and isolated clean-temp synthetic pytest execution (`CRPI_STRICT_DATA_DIR=1`).
5. **100% Authoritative Verification:** Verified complete suite locally alongside `13/13` isolated data-free CI execution (`DATA_FREE_CI_VERIFICATION.md`) and exact `133/133` SHA-256 preservation of historical competition deliverables under `crpi_v38/outputs/final_submission/`.
