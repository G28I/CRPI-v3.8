# CI_CONFIGURATION.md — Clean-Room & Synthetic CI Pipeline Architecture

**Workflow File:** [ci.yml](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/.github/workflows/ci.yml)  
**Project Config:** [pyproject.toml](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/pyproject.toml)  
**Pinned Runtime Lock:** [requirements-lock.txt](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/requirements-lock.txt)

---

## 1. Two-Tier Automated Testing Design (`CRPI-01` Compliant)

Because Rajasthan Royals' proprietary ball-by-ball CSVs (`Data/*.csv`) cannot be publicly redistributed in unrestricted CI logs or runners, CRPI v3.8 strictly separates testing into two markers inside `pyproject.toml`:

1. **`@pytest.mark.synthetic_ci` (Zero Proprietary Data Required):**
   - Modules: `crpi_v38/tests/test_cricket_arithmetic.py` (`4` tests) and `crpi_v38/tests/test_phase7_synthetic_ci.py` (`4` tests).
   - Executes inside GitHub Actions across Python `3.11` & `3.13` with `CRPI_DATA_DIR=/tmp/empty_crpi_data`.
   - Verifies clean module imports (`DEF-P7-07`), edge-case empty-reference / unseen-phase bounds (`DEF-P7-03`, `DEF-P7-04`), canonical raw extras fallbacks (`DEF-P7-05`), clean-room scalar reference parity on multi-year synthetic matches (`<= 1e-12`), and strict zero-leakage future perturbation invariance (`0.0` delta).
2. **`@pytest.mark.requires_data` (Full Authoritative Local Suite):**
   - Covers `122` Phase 2–6.2.3 verification tests + `6` Phase 7 research/dashboard verification tests across `crpi_v38/tests/` (`128` data-dependent + `8` synthetic CI = `136` total).
   - Verifies `0.0 / <= 1e-13` exact reproduction of locked Model C rankings across all `195,210` regular deliveries and `0` unexpected mutations in frozen historical submission checksums.
