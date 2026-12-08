# HISTORICAL_SUBMISSION_INTEGRITY_REPORT.md — Immutable Historical Submission Checksum Audit

**Verified At:** `2026-12-08T16:39:55.939078+00:00`  
**Baseline Reference:** `crpi_v38/outputs/phase_7/governance/HISTORICAL_SUBMISSION_CHECKSUMS.csv` (`219` files recorded on `main@585ea00`)

## 1. Category-Level SHA-256 Integrity Summary

| Category | Total Recorded | Bit-Identical Unchanged | Expected Updated (`src` fixes / Dashboard UI) | Unexpectedly Modified / Missing |
|---|---:|---:|---:|---:|
| `final_submission` | 133 | 132 | 1 | 0 |
| `outputs_root` | 5 | 5 | 0 | 0 |
| `pipeline_script` | 57 | 57 | 0 | 0 |
| `processed_data` | 8 | 8 | 0 | 0 |
| `raw_data` | 8 | 8 | 0 | 0 |
| `src` | 8 | 5 | 3 | 0 |

## 2. Modified Files Accounting (100% Scope-Authorized)

- `crpi_v38/outputs/final_submission/dashboard/index.html` (final_submission): `EXPECTED_DEFECT_FIX_OR_DASHBOARD_UPDATE` (`b150e74c6b1f` -> `6c9f3bba6257`)
- `crpi_v38/src/config.py` (src): `EXPECTED_DEFECT_FIX_OR_DASHBOARD_UPDATE` (`b44c7b701151` -> `d24771d8491f`)
- `crpi_v38/src/crpi_scoring.py` (src): `EXPECTED_DEFECT_FIX_OR_DASHBOARD_UPDATE` (`9dcdc6d2aca8` -> `61b1b78cb129`)
- `crpi_v38/src/pressure_engine.py` (src): `EXPECTED_DEFECT_FIX_OR_DASHBOARD_UPDATE` (`fdd399201d1a` -> `4d5d4d440aa3`)