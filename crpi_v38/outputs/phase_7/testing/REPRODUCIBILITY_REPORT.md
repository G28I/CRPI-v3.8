# REPRODUCIBILITY_REPORT.md — Clean-Environment Reproducibility & Hygiene Remediation

**Stage:** Phase 7.8 — Software Quality, Dependency Pinning, Test Inventory & Reproducibility  
**Backing Data:** [AUTHORITATIVE_TEST_INVENTORY.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/testing/AUTHORITATIVE_TEST_INVENTORY.csv), [ENVIRONMENT_MANIFEST.json](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/testing/ENVIRONMENT_MANIFEST.json), [NUMERICAL_TOLERANCE_REGISTER.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/testing/NUMERICAL_TOLERANCE_REGISTER.csv), [HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/testing/HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md), [PHASE_7_TEST_RESULTS.txt](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/testing/PHASE_7_TEST_RESULTS.txt)

---

## 1. Engineering Hygiene & Reproducibility Upgrades Completed

1. **Root `.gitignore` & Tracked Bytecode Cleanup:** Created `.gitignore` excluding `__pycache__/`, `*.py[cod]`, `.pytest_cache/`, virtualenvs, and `scratch/`; removed `46` previously tracked `.pyc` binary artifacts from version control index (`git rm -r --cached`).
2. **Test Collection Hygiene (`DEF-P7-08` Resolved):** Relocated non-pytest exploratory scripts (`test_bowler_refined.py`, `test_bowler_rules.py` containing 0 test definitions and full CSV reads on import) to `crpi_v38/research/archive/`, eliminating ~45 seconds of collection overhead.
3. **Production Code Defect Remediation With Zero Policy A Regression:**
   - `crpi_v38/src/config.py`: Lazy-safe `find_data_file_or_default` so CI imports succeed without `Data/*.csv` (`DEF-P7-07`).
   - `crpi_v38/src/pressure_engine.py`: Empty `ref_sorted` guard eliminating divide-by-zero `NaN` (`DEF-P7-04`), empty `ref_slice` short-circuit in `_fit_lookups` preventing Arrow/pandas dtype error, and probability-safe unseen-phase fallbacks (`0.05` outs/wkts, `0.30` dot, `1.3` runs) preventing `> 1.0` predicted probabilities (`DEF-P7-03`).
   - `crpi_v38/src/crpi_scoring.py`: Added canonical `'wide'`, `'Overstep'`, `'other'` extras fallbacks + omitted `batter_runs` / `is_wicket` / `total_delivery_runs` fallbacks (`DEF-P7-05`, `DEF-P7-10`) and aligned resilience docstring (`20` balls, `DEF-P7-06`).
4. **Package & Lock Standardization:** Added `pyproject.toml`, exact `requirements-lock.txt` (`pandas==3.0.6`, `numpy==2.5.3`, `scipy==1.18.1`, `pyarrow==26.0.1`, `scikit-learn==1.9.1`, `matplotlib==3.11.2`, `seaborn==0.13.2`, `pytest==9.1.1`, `python-pptx==1.0.2`), and `.github/workflows/ci.yml`.
5. **100% Authoritative Verification:** Verified all test functions cleanly via AST inventory + full `pytest` run AND confirmed zero-data CI isolation pass (`CRPI_DATA_DIR` pointing to an empty directory) while proving `<= 1e-13` Policy A Model C identity and 100% SHA-256 integrity across frozen historical competition files.
