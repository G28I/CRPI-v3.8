# CRPI v3.8 — Software Architecture & Module Separation

## Directory Layout

- **`crpi_v38/src/` (Core Production Modules):**
  - `config.py`: Lazy-safe dataset resolver (`CRPI_DATA_DIR` support), locked Model C constants, paths.
  - `etl_utils.py`: Innings state reconstruction, Policy A qualification, delivery accounting, player role assignment.
  - `pressure_engine.py`: Innings 1/2 raw pressure, expanding-window normalization, 4-level hierarchical lookups (`k=30`).
  - `crpi_scoring.py`: Batting and bowling CRPI calculation, ARIA diagnostics, Model A/B/C/D evaluation.
  - `validation.py` & `phase5_validation_engine.py`: Temporal backtesting and validation harnesses (with Phase 7 dynamic replacements noted in `CONFIRMED_DEFECT_REGISTER.csv`).
- **`crpi_v38/01..06_*.py`:** Sequential reproducible pipeline scripts regenerating locked competition tables.
- **`crpi_v38/research/phase_7/` (Isolated Validation & Research Modules):**
  - `governance/`: Repository & IP exposure auditing (`Phase 7.0`).
  - `mathematical_audit/`: Clean-room scalar reference implementation (`Phase 7.1`).
  - `temporal_validation/`: Causal feature provenance & perturbation tests (`Phase 7.2`).
  - `uncertainty/`: Exact match-multiplicity vectorized 1,000-replicate bootstrap (`Phase 7.3`).
  - `pressure_models/`: Dynamic par & WP-leverage construct checks (`Phase 7.4`).
  - `competition_calibration/`: Residual bias, paired crossover & LOCO evaluation (`Phase 7.5`).
  - `forecasting/`: Track A/B leakage-free walk-forward prediction benchmark (`Phase 7.6`).
  - `tactical_intelligence/`: Observable matchup & phase evidence matrices (`Phase 7.7`).
  - `testing/` & `charts/`: Reproducibility, CI & visualization generators (`Phases 7.8–7.9`).
- **`crpi_v38/outputs/final_submission/`:** Immutable historical Rajasthan Royals submission release (`122` non-dashboard files verified SHA-256 locked).
- **`crpi_v38/outputs/phase_7/`:** Complete Phase 7 validation reports, tables, charts, and upgraded intelligence dashboard.
