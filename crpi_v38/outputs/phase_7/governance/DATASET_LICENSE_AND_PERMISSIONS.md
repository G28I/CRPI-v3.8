# DATASET_LICENSE_AND_PERMISSIONS.md — Data Ownership & Usage Restrictions

**Stage:** Phase 7.0 — Dataset Governance & Intellectual Property Protection  
**Overall Redistribution Clearance:** `BLOCKED` (Redistribution rights unverified / unresolved)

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
| Public GitHub redistribution of raw `Data/*.csv` | **BLOCKED (UNRESOLVED)** | No public license verified; currently exposed on public `main@585ea00a` and PR #1 (`48125b89`). Requires owner remediation (Option A: make repo `PRIVATE` + audit clones; Option B: owner-authorized history purge). |
| Pushing new Phase 7.10 competition-derived `.parquet` / CSVs / dashboards to a `PUBLIC` remote | **BLOCKED** | Strictly withheld locally while `G28I/CRPI-v3.8` remains `PUBLIC` with unresolved data rights. Notice PR #1 (`48125b89`) previously pushed derived assets publicly at owner prompt before Phase 7.10 froze further public uploads (`P7-R02`). |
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
