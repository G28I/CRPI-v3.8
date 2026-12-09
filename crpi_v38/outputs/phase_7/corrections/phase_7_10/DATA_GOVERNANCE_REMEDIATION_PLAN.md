# DATA_GOVERNANCE_REMEDIATION_PLAN.md — Phase 7.10.2 Corrective Action Plan

**Governance Status (`P7-R02`):** **`BLOCKED`** (Awaiting Project Owner Action)

---

## 1. Why Governance Cannot Be Marked Clear Automatically
- Making automated history rewrites (`git filter-repo` / `BFG`), changing GitHub repository visibility (`gh repo edit`), force-pushing, or deleting `main@585ea00` history is **explicitly prohibited** without direct owner action.
- Merely deleting `Data/` in a forward commit removes files from `HEAD`, **not** from `main@585ea00` or PR #1 commit `48125b89` already stored in public GitHub object history.

---

## 2. Two Authorized Owner Remediation Paths

### Option A — Private Operational Repository (Recommended for Franchise Confidentiality)
1. **Owner executes:** Change `https://github.com/G28I/CRPI-v3.8` visibility from **PUBLIC** to **PRIVATE** (`Settings -> Change visibility -> Make private`).
2. **Audit clones/forks:** Confirm no unauthorized public forks exist; note prior public commits cannot be recalled if third parties cloned earlier.
3. **Resume push/PR review:** Once `isPrivate: true` is confirmed, push Phase 7.10 corrective commits to `feat/phase-7-franchise-grade-scientific-validation`, update Draft PR #1, verify private CI runs, and review for merge.
4. **Add `.gitignore` enforcement:** Avoid committing new regenerated binary parquets unless explicitly desired inside private archival releases.

### Option B — Public Open-Source Portfolio Repository (Requires Owner History Purge)
1. **Owner executes fresh mirror/purge:** Remove `Data/`, `crpi_v38/data/processed/`, `crpi_v38/outputs/final_submission/dashboard/dashboard_data.*`, player dossiers, and all competition-derived CSV/JSON/HTML artifacts across **all Git refs and history** (`git filter-repo --invert-paths ...`).
2. **Preserve open codebase & pure methodology:** Keep `crpi_v38/src/`, `crpi_v38/tests/`, pure algorithmic audits, synthetic fixtures, `pyproject.toml`, `requirements-lock.txt`, and synthetic CI workflow.
3. **Optional public reproducibility:** Wire a Cricsheet (ODC-By licensed) loader adapter so external users supply legally redistributable open T20 ball-by-ball JSON/CSV locally.

---

## 3. Explicit Owner Decision Required
Before any Phase 7.10 local commits are pushed to `origin` or merged into `main`, please confirm either **Option A (set repository PRIVATE)** or **Option B (owner-executed history purge of proprietary files)**.
