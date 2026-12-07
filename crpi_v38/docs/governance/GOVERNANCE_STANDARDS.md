# CRPI v3.8 — Data Governance & Intellectual Property Standards

## 1. Critical Finding (`CRPI-01`)
- The upstream repository `https://github.com/G28I/CRPI-v3.8` (`main@585ea00`) is publicly visible (`isPrivate: false`), while `Data/*.csv` derives from Rajasthan Royals' proprietary SupeRR Selector Season 2 challenge dataset lacking an open-source redistribution license.
- **Public Push & PR Moratorium:** Until repository visibility is converted to `PRIVATE` or proprietary competition CSVs and derived data files are sanitized from public git history, no competition-derived Phase 7 artifacts are pushed to the public remote (`feat/phase-7-franchise-grade-scientific-validation` remains strictly local).
- Detailed asset classifications, licensing checks (Cricsheet ODC-By / CC BY 4.0 vs RR challenge corpus), and remediation options reside in `crpi_v38/outputs/phase_7/governance/`.

## 2. Analytical Guardrails
- **Track Separation:** CRPI Model C is a retrospective pressure reliability evaluator (Track A), distinct from heavy-shrinkage regularized prospective forecasting (Track B).
- **Non-Auction Scope:** Outputs characterize on-field T20 crisis execution reliability and contextual matchups only; financial pricing, purse allocation, or contract bidding inferences are explicitly excluded.
