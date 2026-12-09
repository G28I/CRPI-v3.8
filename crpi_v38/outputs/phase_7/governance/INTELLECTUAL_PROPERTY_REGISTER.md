
# INTELLECTUAL_PROPERTY_REGISTER.md — CRPI v3.8 IP & Branding Register

**Stage:** Phase 7.0 — Dataset Governance & Intellectual Property Protection

| Asset Category | Specific Asset / Artifact | Owner / Origin | Classification | Governance & Disclaimer Requirement |
|---|---|---|---|---|
| Competition Challenge Assets | `Round 1 Problem Statement _ SupeRR Selector Season 2.docx.pdf`, RR Crown Logo, SupeRR Selector branding | Rajasthan Royals / Unstop | Proprietary Third-Party IP | Used strictly for challenge reference; **no license to redistribute**. Do not imply official RR adoption or franchise endorsement. |
| Raw & Derived Competition Data | `Data/*.csv`, `crpi_v38/data/processed/*.parquet`, `crpi_v38/outputs/**/*.csv` | Supplied by Rajasthan Royals | Restricted Competition Data | Public redistribution **BLOCKED** pending explicit written permission. |
| CRPI Software & Research Code | `crpi_v38/src/*.py`, `crpi_v38/tests/*.py`, `crpi_v38/research/phase_7/*.py` | Project Author (Ramakrishna Chitiprolu) | Original Analytical Code | Original code authored for CRPI v3.8. Must remain decoupled from hardcoded raw CSV assumptions for clean CI portability. |
| Open Data Benchmark Alternative | Cricsheet Ball-by-Ball Data (optional benchmark recommendation) | Cricsheet (`cricsheet.org`) | Open Data Commons Attribution (ODC-By) | Requires explicit attribution to Cricsheet if ingested in an external open-source benchmark suite. Not currently ingested in `Data/`. |
| Historical Final Submission | `crpi_v38/outputs/final_submission/*` (excluding Phase 7 additions) | Author Submission Archive | Frozen Historical Release | Preserved immutably with verified SHA-256 checksums (`HISTORICAL_SUBMISSION_CHECKSUMS.csv`). |
