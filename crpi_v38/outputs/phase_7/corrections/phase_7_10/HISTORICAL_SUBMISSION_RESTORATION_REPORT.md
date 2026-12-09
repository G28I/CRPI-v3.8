# HISTORICAL_SUBMISSION_RESTORATION_REPORT.md — Phase 7.10.1 (`P7-R01` Closure)

**Restored Directory:** `crpi_v38/outputs/final_submission/`  
**Historical Baseline Reference:** Commit `585ea00a46012ca14b13c56f336af3ee034103eb`  
**Checksum Evidence:** [HISTORICAL_SUBMISSION_CHECKSUM_VERIFICATION.csv](HISTORICAL_SUBMISSION_CHECKSUM_VERIFICATION.csv)  

---

## 1. Confirmed Violation in PR Commit `48125b8` (`P7-R01`)
1. `crpi_v38/outputs/final_submission/dashboard/index.html` had been overwritten (`700` diff lines).
2. `5` Phase 7 chart PNG files had been added under `crpi_v38/outputs/final_submission/dashboard/charts/`.
3. `crpi_v38/research/phase_7/dashboard_builder/build_phase7_dashboard.py` copied charts and wrote HTML into `final_submission/dashboard/` and ran `git show f1c3a49:...`.
4. `crpi_v38/tests/test_phase7_research_verification.py` and `verify_phase7_8_reproducibility.py` explicitly skipped `/dashboard/` checks.

---

## 2. Restoration Actions Completed
1. Executed `git checkout 585ea00a46012ca14b13c56f336af3ee034103eb -- crpi_v38/outputs/final_submission/` and removed `crpi_v38/outputs/final_submission/dashboard/charts/`.
2. Refactored `build_phase7_dashboard.py` to treat `crpi_v38/outputs/final_submission/dashboard/` strictly as read-only input (`index.html`, `dashboard_data.json`), removed `git show f1c3a49:...`, and write upgraded dashboard artifacts exclusively under `crpi_v38/outputs/phase_7/professional_release/dashboard/`.
3. Updated `validate_phase7_dashboard.py` to validate the upgraded dashboard and historical read-only dashboard separately.
4. Removed `/dashboard/` exclusions from both `crpi_v38/tests/test_phase7_research_verification.py` (`test_historical_submission_immutability_checksums`) and `verify_phase7_8_reproducibility.py`.

---

## 3. Verification Proof
- **Baseline & Current File Count:** `133` tracked baseline files (`585ea00`) vs `133` disk files (`0` missing, `0` extra).
- **`git diff 585ea00a46012ca14b13c56f336af3ee034103eb HEAD -- crpi_v38/outputs/final_submission/`:** Empty (`0` changed lines/bytes after commit).
- **Checksum Audit:** `133/133` files match both `585ea00a` Git object IDs and baseline SHA-256 checksums (`HISTORICAL_SUBMISSION_CHECKSUM_VERIFICATION.csv`).
- **Clearance Decision (`P7-R01`):** **PASS**.
