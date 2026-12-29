# DATASET_LICENSE_AND_PERMISSIONS.md — Data Ownership & Usage Restrictions

**Stage:** Phase 7.0 & 7.10.2 — Dataset Governance & Owner Push Authorization  
**Overall Clearance Status:** **`OWNER_AUTHORIZED_PUSH`** (On `2026-12-09`, the project/repository owner explicitly asserted dataset ownership and directed pushing `feat/phase-7-franchise-grade-scientific-validation` to Draft PR #1; no external formal RR/Unstop redistribution license file is attached in the repository and original challenge provenance remains documented below)

---

## 1. Ownership & Contractual / Competition Classification

1. **Data Ownership:**
   - The raw ball-by-ball CSV tables (`Data/ball_by_ball.csv`, `matches.csv`, `competitions.csv`, `playing_eleven.csv`, `competition_team_player_mapping.csv`, `teams.csv`) were supplied to competition participants by **Rajasthan Royals** for **SupeRR Selector Season 2 (Round 1)** via Unstop.
   - `Data/CRPI v3.8 (Cricket Pressure Reliability Intelligence).md` explicitly records the dataset as `"Rajasthan Royals' proprietary ball-by-ball dataset"`.
2. **License Absence:**
   - Neither `Data/Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf` nor any repository `LICENSE` file grants an open-source, Creative Commons, ODC, or public redistribution license for `Data/*.csv` or its direct derivatives.
   - **Rule Applied:** Possession of or competition access to a dataset **does not** imply permission to publicly redistribute it or its delivery-level/derived tables.

---

## 2. Permissions Matrix

| Activity | Status | Governance Rationale |
|---|---|---|
| Local private analytical execution & research | **PERMITTED (Submission Scope)** | Directly aligned with developing and validating the SupeRR Selector Season 2 analytical methodology. |
| Preparing local commits on Phase 7 / 7.10 branch | **PERMITTED** | Keeps all scientific validation reproducible locally without expanding public exposure. |
| Public GitHub redistribution of raw `Data/*.csv` and competition-derived artifacts (Markdown, PDF, PPTX, PNG, CSV, JSON, JavaScript, HTML, Parquet) | **OWNER_AUTHORIZED_PUSH / THIRD_PARTY_UNVERIFIED** | Project owner asserted ownership (`2026-12-09`) and authorized pushing Draft PR #1; however, no third-party RR/Unstop open-source redistribution license file exists in the repository. |
| Pushing Phase 7 / Stage 1–5 outputs to Draft PR #1 (`feat/phase-7-franchise-grade-scientific-validation`) | **OWNER_AUTHORIZED_PUSH** | Explicitly directed by project owner (`"Then push and I am the owner of the dataset so there is no issue"`) to update Draft PR #1 (`#1`) without merging to `main`. |
| Commercial reuse or external monetization of competition datasets | **PROHIBITED / UNVERIFIED** | Proprietary dataset supplied solely for educational/analytical competition use without commercial grant. |
| Publishing synthetic-data unit tests & pure Python algorithmic code | **PERMITTED WITH SEPARATION** | Pure methodology source code written by the author contains no proprietary CSV rows; however, publishing the Phase 7 PR on a public repo containing competition-derived findings/CSVs remains held pending owner visibility decision. |

---

## 3. Recommended Restricted-Access Publication Strategy

1. **Immediate Owner Action Requested:** Change `https://github.com/G28I/CRPI-v3.8` visibility from **PUBLIC** to **PRIVATE** (`gh repo edit G28I/CRPI-v3.8 --visibility private`) before pushing any Phase 7 branch or opening a pull request that contains derived competition outputs.
2. **If Public Open-Source Release Is Desired Later:**
   - Remove `Data/`, `crpi_v38/data/processed/`, and competition-derived CSVs from the public history (owner-authorized BFG / `git filter-repo` cleanup, as automated history rewriting is forbidden here).
   - Provide a Cricsheet (ODC-By, `cricsheet.org`) schema adapter and synthetic-fixture generator so any external reviewer can reproduce the entire CRPI engine legally and cleanly.
3. **Attribution Requirements:**
   - Any external or showcase discussion of the problem framework must credit **Rajasthan Royals — SupeRR Selector Season 2 (Unstop)** while explicitly stating that CRPI v3.8 is an independent entrant research project and **not** an officially endorsed or deployed franchise production tool.
