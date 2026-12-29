# DATA_GOVERNANCE_REMEDIATION_PLAN.md — Phase 7.10.2 & Stage 5 Reconciled Action Plan

**Repository Visibility (`gh repo view`):** `PUBLIC` (`isPrivate: false`)  
**Owner Push Status (`P7-R02`):** **`OWNER_AUTHORIZED_PUSH`** (Project owner asserted dataset ownership on `2026-12-09` and authorized pushing `feat/phase-7-franchise-grade-scientific-validation` to Draft PR #1; third-party RR/Unstop open-source redistribution license remains absent in-repo).

---

## 1. Distinction: Owner Push Authorization vs. Third-Party Redistribution Licensing
- **Owner Push Authorization:** The repository owner explicitly directed pushing the feature branch to Draft PR #1 (`#1`) without merging to `main` or rewriting Git history.
- **Third-Party Redistribution Rights:** Neither `Data/Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf` nor any repository `LICENSE` file grants third-party public redistribution rights. Automated history rewriting (`git filter-repo` / `BFG`), visibility changes (`gh repo edit`), and force-pushes remain **prohibited** without explicit owner execution/approval.
- Deleting `Data/` in a forward commit removes files from `HEAD` only, **not** from `main@585ea00` or PR #1 commit history already stored on GitHub.

---

## 2. Two Authorized Owner Remediation Paths

### Option A — Private Operational Repository (Recommended for Franchise Confidentiality)
1. **Owner executes:** Change `https://github.com/G28I/CRPI-v3.8` visibility from **PUBLIC** to **PRIVATE** (`Settings -> Change visibility -> Make private`).
2. **Audit clones/forks:** Confirm no unauthorized public forks exist; note prior public commits cannot be recalled if third parties cloned earlier.
3. **Merge & archival:** Once `isPrivate: true` is confirmed, review and merge Draft PR #1 (`#1`) and enforce `.gitignore` on future binary Parquet regenerations.

### Option B — Public Open-Source Portfolio Repository (Requires Owner History Purge)
1. **Owner executes full-history purge across ALL Git refs:** Remove **every** restricted raw and derivative inventory artifact across **all applicable formats** — **Markdown, PDF, PPTX, PNG, CSV, JSON, JavaScript, HTML, and Parquet** — including:
   - Raw datasets & problem documents: `Data/*.csv`, `Data/*.md`, `Data/*.pdf`
   - Processed datasets: `crpi_v38/data/processed/*.parquet`
   - Historical submission derivatives: `crpi_v38/outputs/final_submission/CRPI_V3_8_MASTER_FINAL_REPORT.md`, `.pdf`, `.pptx`, `charts/*.png`, `dashboard/index.html`, `dashboard/dashboard_data.json`, `dashboard/dashboard_data.js`, `player_dossiers/*.md`, `*.csv`
   - Phase 7 competition-derived artifacts: `crpi_v38/outputs/phase_7/` CSV, JSON, JavaScript, HTML, Markdown, PDF, PPTX, and PNG derivatives containing player/match outputs.
2. **Preserve open codebase & pure methodology:** Keep `crpi_v38/src/`, `crpi_v38/tests/`, pure algorithmic audits, synthetic fixtures, `pyproject.toml`, `requirements-lock.txt`, and synthetic CI workflow (`CRPI_STRICT_DATA_DIR=1`).
3. **Verify zero residual refs:** Confirm all branches, tags, and reachable blobs pass automated checks for every restricted format before keeping the repository `PUBLIC`.

---

## 3. Explicit Owner Decision Required
Before merging PR #1 (`#1`) or declaring public-redistribution governance closed, the owner should confirm either **Option A (set repository `PRIVATE`)** or **Option B (owner-executed full-history purge across all restricted formats: Markdown, PDF, PPTX, PNG, CSV, JSON, JavaScript, HTML, and Parquet)**.
