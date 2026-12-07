# DATASET_PROVENANCE.md — CRPI v3.8 Data Lineage & Origin Register

**Stage:** Phase 7.0 — Dataset Governance & Intellectual Property Protection  
**Repository:** `https://github.com/G28I/CRPI-v3.8` (`main` baseline SHA `585ea00a46012ca14b13c56f336af3ee034103eb`)  
**Clearance Status:** `BLOCKED` (for public redistribution / derived dataset publication on a public repository)

---

## 1. Original Competition Source Entities

The competition dataset packaged under `Data/` originates from the **Rajasthan Royals — SupeRR Selector Season 2 (Round 1)** analytics challenge hosted on **Unstop**. Although the competition prompt mentions seven conceptual data tables, the delivered archive binds player identity attributes into `competition_team_player_mapping.csv`, resulting in six CSV datasets plus the problem statement PDF and author-written methodology specification:

| File Path | Format | Rows | Columns | Temporal Span | Provenance Summary |
|---|---|---:|---:|---|---|
| `Data/ball_by_ball.csv` | CSV | 200,999 | 33 | Matches Jan 2022 – Nov 2026 | Proprietary ball-by-ball competition delivery records (`match_id`, `innings`, `overid`, striker/bowler IDs, runs, extras, wickets, pitch/speed/stroke metadata). |
| `Data/matches.csv` | CSV | 883 | 22 | `2022-01-22` to `2026-11-01` | Match fixture metadata, venue IDs, toss, revised overs (`first_inn_revised_overs`, `second_inn_revised_overs`), DLS `revised_target`, knockouts, winners. |
| `Data/competitions.csv` | CSV | 141 | 4 | Seasons 2022 to 2026 | Competition taxonomy across IPL (2022–2026), T20I series/World Cups (2022–2026), `Mens T20 Emerging Teams Asia Cup 2024`, and `Asia Cup Rising Stars 2025`. |
| `Data/playing_eleven.csv` | CSV | 28,381 | 9 | 883 fixture scope | Playing XI participation, `batting_order`, `is_captain`, `is_wk`, Impact Player flags (`is_impact`, `is_impact_off`). |
| `Data/competition_team_player_mapping.csv` | CSV | 6,413 | 6 | 2022–2026 | Canonical player-to-team-to-competition identifier register (`player_id`, `player_name`, `team_id`). |
| `Data/teams.csv` | CSV | 353 | 3 | 2022–2026 | Competition team IDs and team names. |
| `Data/Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf` | PDF (254,082 B) | 2 pages | N/A | Challenge Spec | Official challenge brief issued by Rajasthan Royals / SupeRR Selector Season 2 on Unstop. |
| `Data/CRPI v3.8 (Cricket Pressure Reliability Intelligence).md` | Markdown | 560 lines | N/A | Pre-pipeline spec | Author's CRPI v3.8 Master Plan; line 24 states `"The analysis will use Rajasthan Royals' proprietary ball-by-ball dataset..."`. |

---

## 2. Derived Datasets Tracked in Git Baseline (`main@585ea00a`)

From `Data/*.csv`, stages 01–06 generated and tracked the following derived competition artifacts in commit `585ea00a46012ca14b13c56f336af3ee034103eb`:
1. **Processed Delivery-Level Parquets (`crpi_v38/data/processed/*.parquet`, 8 files):** Including `master_state.parquet`, `primary_state.parquet`, `pressure_baseline.parquet`, `primary_pressure_baseline.parquet`, `supplementary_state.parquet`, `supplementary_pressure_baseline.parquet`, `master_pressure_baseline.parquet`, and `super_overs.parquet`. These files preserve row-level ball-by-ball proprietary records alongside reconstructed pressure percentiles and expected baselines.
2. **Aggregate Player & Sensitivity Tables (`crpi_v38/outputs/*.csv`, `phase4_experimental/`, `phase5_experimental/`, `final_submission/rankings/`, `phase_6_2*`):** Aggregated player rankings, bootstrap uncertainty intervals, exposure shares, and match-level diagnostics derived strictly from `Data/*.csv`.
3. **Interactive Dashboard Embedded Data (`crpi_v38/outputs/final_submission/dashboard/dashboard_data.json` & `.js`, `index.html`):** Contains derived Model C metrics, bootstrap distributions, and sensitivity tables across all 270 qualified player records.
4. **Player Evidence Dossiers (`crpi_v38/outputs/final_submission/player_dossiers/*.md`, 20 files):** Qualitative and statistical dossiers referencing competition matches and player records.

---

## 3. Alternative Open-Licensed Benchmark for Reproducible CI

Because the Rajasthan Royals competition dataset carries unresolved public redistribution rights, independent continuous integration and public reproducibility **must not depend on `Data/*.csv`**. Two verified alternatives exist:
1. **Deterministic Synthetic Cricket Fixtures (Zero Licensing Overhead):** Programmatically generated schema-matched ball-by-ball fixtures inside `tests/` for CI validation of cricket arithmetic, pressure indices, lookups, shrinkage, bootstrap parity, and leakage checks.
2. **Cricsheet Open Match Data (Open Data Commons Attribution License, ODC-By):** Publicly available ball-by-ball CSV/JSON/YAML T20 match records from `cricsheet.org`, usable independently with proper ODC-By attribution (`cricsheet.org`), without mixing proprietary competition IDs or schemas.
