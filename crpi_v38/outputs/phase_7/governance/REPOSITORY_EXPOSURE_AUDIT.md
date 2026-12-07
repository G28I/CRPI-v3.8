# REPOSITORY_EXPOSURE_AUDIT.md — Security, Exposure & Publication Audit

**Audit Timestamp:** `2026-12-07`  
**Repository:** `https://github.com/G28I/CRPI-v3.8`  
**Baseline SHA Verified:** `585ea00a46012ca14b13c56f336af3ee034103eb`  
**Observed Remote Visibility (`gh repo view`):** `PUBLIC` (`isPrivate: false`)  
**Total Tracked Files on `main`:** `447`  
**Audit Verdict:** `FAIL / BLOCKED FOR PUBLIC PUSH` (**CRPI-01 Critical**)

---

## 1. Automated Scan Results Across Repository

### 1.1 Secrets, Credentials & Environment Audit
- Scanned all non-binary source, markdown, HTML, JSON, and config files for GitHub tokens (`ghp_`, `gho_`, `ghs_`, `ghr_`, `github_pat_`), AWS keys (`AKIA...`), private key PEM headers, and inline `api_key`/`password`/`token` assignments:
  - **Result:** `0` API keys, tokens, passwords, or private keys detected inside tracked files.
- **Email Addresses Exposed in Git Metadata:** `git config` / initial commit `585ea00a` author metadata contains `ramakrishnachitiprolu08@gmail.com`. No other personal credentials stored.
- **Local Workstation Paths Leaked in Docs (257 occurrences):** Early Phase 2–4 markdown reports and file-URI links embed local Windows paths (`c:/Users/ramak/OneDrive/Desktop/rr_auction/...`). Zero security exploit impact, but breaks portable cross-machine markdown links (**CRPI-09**).

### 1.2 Competition Data & Derivative Exposure on Public `main`
Because initial commit `585ea00a` was pushed to a `PUBLIC` GitHub repository without a `.gitignore`:
- **8 files in `Data/`** (200,999 ball-by-ball CSV rows, 883 matches, 28,381 playing XI rows, problem statement PDF) are currently publicly accessible on `main`.
- **8 processed `.parquet` datasets** in `crpi_v38/data/processed/` (~24 MB combined binary/tabular ball-by-ball state & pressure tables) are tracked on `main`.
- **Embedded JSON/JS (`dashboard_data.json` / `.js` = 639 KB each)** and `20` player dossiers are tracked on `main`.

### 1.3 Engineering Hygiene Exposure (`CRPI-09`)
- **Compiled Python Bytecode Tracked:** `35` `.pyc` files under `crpi_v38/__pycache__/` and `crpi_v38/tests/__pycache__/` (including orphaned `test_dashboard_integrity.cpython-314-pytest-9.1.1.pyc`) are tracked in `585ea00a`.
- **Missing `.gitignore`:** No root `.gitignore` exists on `main`.
- **Root Session Clutter:** Temporary session scratch files (`scratch/`, `scratch_full_prompt.txt`, `scratch_user_req.txt`, `full_user_request_10.txt`, `latest_user_request.txt`) and ad-hoc root scripts (`audit_*.py`, `inspect_*.py`, `check_*.py`) were committed directly to `main`.

---

## 2. Phase 7 Publication & PR Blocker Decision

In strict compliance with Section 3 (*GitHub Development Governance*):
1. `G28I/CRPI-v3.8` was verified as **PUBLIC** with **unresolved redistribution rights** for the proprietary Rajasthan Royals competition datasets.
2. **Action Taken:** All Phase 7 development, experiments, audits, and deliverables are developed and cleanly committed locally on branch `feat/phase-7-franchise-grade-scientific-validation`. **Zero newly generated competition-derived artifacts or branch refs are pushed to the public remote**, and no PR is opened on the public remote while exposure remains unresolved.
3. **Resolution Path for Project Owner:** Either switch `G28I/CRPI-v3.8` visibility to `PRIVATE`, push `feat/phase-7-franchise-grade-scientific-validation`, and open the Draft PR — OR authorize purging restricted data from public history before publishing a sanitized PR containing synthetic-data CI only.
