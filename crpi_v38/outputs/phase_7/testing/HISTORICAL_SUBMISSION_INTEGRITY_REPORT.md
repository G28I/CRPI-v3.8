# HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md — Immutable Historical Submission Checksum Audit

**Verified At:** `2026-12-28T12:28:28.739870+00:00`  
**Baseline Reference:** `crpi_v38/outputs/phase_7/governance/HISTORICAL_SUBMISSION_CHECKSUMS.csv` (`219` files recorded on `main@585ea00`)

## 1. Category-Level SHA-256 Integrity Summary

| Category | Total Recorded | Bit-Identical Unchanged | Authorized `src` / `P7-R11` Entry Fixes | Unexpectedly Modified / Missing |
|---|---:|---:|---:|---:|
| `final_submission` | 133 | 133 | 0 | 0 |
| `outputs_root` | 5 | 5 | 0 | 0 |
| `pipeline_script` | 57 | 55 | 2 | 0 |
| `processed_data` | 8 | 8 | 0 | 0 |
| `raw_data` | 8 | 8 | 0 | 0 |
| `src` | 8 | 3 | 5 | 0 |

## 2. Modified Files Accounting (100% Scope-Authorized)

- `crpi_v38/src/config.py` (src): `EXPECTED_DEFECT_FIX` (`b44c7b701151` -> `570bb1c65fba`)
- `crpi_v38/src/crpi_scoring.py` (src): `EXPECTED_DEFECT_FIX` (`9dcdc6d2aca8` -> `89d9f407d4d2`)
- `crpi_v38/src/phase5_validation_engine.py` (src): `EXPECTED_DEFECT_FIX` (`a31c70d84d97` -> `4f8d43dfe218`)
- `crpi_v38/src/pressure_engine.py` (src): `EXPECTED_DEFECT_FIX` (`fdd399201d1a` -> `4d5d4d440aa3`)
- `crpi_v38/src/validation.py` (src): `EXPECTED_DEFECT_FIX` (`8c2420efe216` -> `0b448be90ba8`)
- `crpi_v38/04_validation_output.py` (pipeline_script): `EXPECTED_P7_R11_CLOSURE` (`182f85772cd9` -> `bb8e64d15260`)
- `crpi_v38/05_phase5_validator.py` (pipeline_script): `EXPECTED_P7_R11_CLOSURE` (`da2d9d7649ed` -> `7e8f7f21a019`)