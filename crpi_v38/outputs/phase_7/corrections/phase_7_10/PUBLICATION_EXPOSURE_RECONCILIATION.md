# PUBLICATION_EXPOSURE_RECONCILIATION.md — Phase 7.10.2 (`P7-R02` Governance Record)

**Repository:** `https://github.com/G28I/CRPI-v3.8.git` (`PUBLIC`, `isPrivate: false`)  
**PR Evaluated:** Draft PR #1 (`48125b89e28400474c1a86aa32b2167aeababf31`)  
**Historical Main Baseline:** `585ea00a46012ca14b13c56f336af3ee034103eb`  
**Inventory Data:** [RESTRICTED_ARTIFACT_INVENTORY.csv](RESTRICTED_ARTIFACT_INVENTORY.csv)  
**Final Publication Governance Clearance (`P7-R02`):** **`OWNER_AUTHORIZED_PUSH`** (Project owner declared dataset ownership and explicitly authorized pushing Phase 7.10 remediation commits to Draft PR #1 on `2026-12-09`; note repository remains `PUBLIC` with no separate third-party license file included in-repo)

---

## 1. Honest Reconciliation of Actual Public Exposure

Previous Phase 7 documents (`PHASE_7_FINDINGS.md`, `PHASE_7_MERGE_READINESS_REPORT.md`, `README.md`) stated that no newly generated competition-derived artifacts were pushed to public remotes. That claim was **initially true locally at commit `48125b89`**, but became **false as of `git push origin feat/phase-7-franchise-grade-scientific-validation` and opening Draft PR #1** at explicit repository-owner request (`"Create a pull request and push into it then there I will verify"`).

| Repository Location | Public Exposure Observed | Scope & Count | Reversibility Note |
|---|---|---|---|
| **`origin/main` (`585ea00a`)** | **PUBLIC** | `447` files: `6` raw CSVs (`Data/*.csv`), `2` competition docs, `8` processed `.parquet` files (~24 MB), `133` historical `final_submission/` files, `55` earlier `outputs/` derived files | Cannot be reversed solely by deleting files in new commits; git objects persist in history until owner-authorized history purge or repo privatization |
| **PR #1 (`48125b89`)** | **PUBLIC** (Draft PR is **not** private) | Added `33` newly generated derived analytics files (`CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv`, `PLAYER_CROSSOVER_ANALYSIS.csv`, `PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv`, `RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv`, `professional_release/dashboard/dashboard_data.json/js`), `5` added chart PNGs in `final_submission/` (now restored locally), `66` audit/doc files, `29` source/synthetic files | Objects from commit `48125b89` and earlier Phase 7 commits remain publicly fetched/cached on GitHub until owner changes visibility or sanitizes history |
| **GitHub Actions CI (`runs/48116546037`, `48116682086`)** | **ZERO RESTRICTED CI LEAKAGE** | `0` uploaded workflow artifacts (`total_count: 0`), `0` Actions caches (`total_count: 0`); executed synthetic tests only | Verified clean via `gh api` |
| **Secrets / Credentials Scan** | `0` API keys / tokens exposed | All source, docs, HTML, JSON scanned cleanly | No credential rotation needed for code; git author email metadata present since `585ea00a` |

---

## 2. Classification Matrix Summary (`580` Total Paths Tracked Across `main` & PR #1)

- **Proprietary Raw Competition Data (`RAW_COMPETITION_DATA`, `6` CSVs + `2` IP Docs):** Unresolved third-party redistribution rights (`Rajasthan Royals / SupeRR Selector Season 2`).
- **Processed Competition Data (`PROCESSED_COMPETITION_DATA`, `8` Parquets):** Derived directly from `Data/*.csv`; unresolved redistribution rights.
- **Historical & Derived Competition Outputs (`HISTORICAL_COMPETITION_DERIVED` `138` + `DERIVED_ANALYTICS_ARTIFACT` `88`):** Aggregate player metrics (`270` players, bootstrap matrices, enriched JSON/JS, matchup splits); derived from proprietary competition records.
- **Independently Authored Source Code, Pure Synthetic Fixtures & Non-Data Governance Docs:** Authored Python modules, unit tests, packaging, CI configuration, and audit reports (`AUTHORED_OPEN_CODE` / `AUTHORED_NON_DATA_REPORT`).

---

## 3. Binding Publication Policy Going Forward

Because `G28I/CRPI-v3.8` remains **`PUBLIC`**:
1. Initially under Phase 7.10 preflight, new Phase 7.10 commits were held strictly locally while third-party redistribution rights appeared unresolved (`P7-R02`).
2. On `2026-12-09`, the repository/project owner explicitly affirmed dataset ownership and directed pushing (`"Then push and I am the owner of the dataset so there is no issue"`), authorizing `git push origin feat/phase-7-franchise-grade-scientific-validation` onto Draft PR #1 (`#1`).
3. Making a repository private later **does not** undo prior public git history (`585ea00a` / `48125b89` / updated PR head), and PR #1 remains Draft / Unmerged until explicit owner merge approval.
