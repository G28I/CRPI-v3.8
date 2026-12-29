# Phase 7.10.11 — Legacy Temporal Leakage Closure Report (`P7-R11`)

## 1. Objective & Root Cause Eliminated

Legacy validation functions (`validation.py::run_temporal_backtest` and `phase5_validation_engine.py::run_temporal_and_oot_validation`) and their active entry points (`04_validation_output.py` and `05_phase5_validator.py`) previously sliced precomputed `primary_pressure_baseline.parquet` across years (`year <= 2024` vs `year >= 2025`) without stripping future-window player tactical roles, par projections, empirical pressure percentiles, or expected-performance lookup tables.

Additionally, `etl_utils.py::reconstruct_match_state()` writes career-wide 2022–2026 `batter_role` and `bowler_role` directly into `primary_state.parquet`.

## 2. Authoritative Chronological Remediation

1. **Single Authoritative Causal Engine (`crpi_v38/src/chronological_engine.py`):**
   - Explicitly strips all 20 precomputed fitted/role/baseline columns (`PRECOMPUTED_FITTED_COLS`, including `batter_role` and `bowler_role`) in `_prepare_base_cols(..., strip_precomputed_fitted=True)` prior to any temporal split.
   - Fits tactical roles, dynamic par expected-remaining runs, empirical expanding pressure percentiles, and 4-level hierarchical lookups strictly on `year <= cutoff_year` via `fit_historical_state()`.
   - Transforms evaluation windows strictly via frozen historical state (`transform_target_deliveries()`).
   - Shared cleanly by both `research/phase_7/forecasting/chronological_forecasting.py` and `src/` causal temporal evaluation (`run_causal_temporal_rank_stability()`).

2. **Legacy Path Blocking & Explicit Opt-In:**
   - `crpi_v38/src/validation.py::run_temporal_backtest(df, allow_legacy_contaminated_reproduction=False)` now raises `RuntimeError("LEGACY CONTAMINATED TEMPORAL PATH BLOCKED (P7-R11)...")` by default.
   - `crpi_v38/src/phase5_validation_engine.py::run_temporal_and_oot_validation(df, allow_legacy_contaminated_reproduction=False)` now raises `RuntimeError("LEGACY CONTAMINATED TEMPORAL WORKFLOW BLOCKED (P7-R11)...")` by default.
   - When explicitly invoked with `allow_legacy_contaminated_reproduction=True`, outputs are explicitly classified and labeled `LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE`.

3. **Active CLI Entry Points Corrected (`04_validation_output.py` & `05_phase5_validator.py`):**
   - Default execution loads `primary_state.parquet` and executes strictly causal `run_causal_temporal_backtest()` / `run_causal_temporal_oot_validation()`, saving causal outputs without touching historical submission files.
   - Historical contaminated reproduction requires explicit `--legacy-repro` CLI opt-in and writes exclusively to designated legacy reproduction / scratch directories.

## 3. Observed Verification Results (`primary_state.parquet`, Cutoff = 2024)

Executed live causal rank-stability evaluation (`Model C`, `kp = 5.0`, tier multiplier `1.00`):

| Window | Discipline | Evaluation Type | Common Qualified `n` | Spearman `rho` (`p`) | Kendall `tau` | Top-10 Overlap |
|---|---|---|---:|---:|---:|---:|
| 2025–2026 Combined Late | Batting | `CAUSAL_TEMPORAL_RANK_STABILITY` | 79 | `+0.0303` (`0.7909`) | `+0.0191` | `0 / 10` |
| 2025–2026 Combined Late | Bowling | `CAUSAL_TEMPORAL_RANK_STABILITY` | 89 | `+0.1391` (`0.1935`) | `+0.0970` | `1 / 10` |
| 2025 Single Season | Batting | `CAUSAL_TEMPORAL_RANK_STABILITY` | 82 | `+0.1542` (`0.1665`) | `+0.1093` | `0 / 10` |
| 2025 Single Season | Bowling | `CAUSAL_TEMPORAL_RANK_STABILITY` | 90 | `+0.0222` (`0.8353`) | `+0.0167` | `0 / 10` |
| 2026 Single Season | Batting | `CAUSAL_TEMPORAL_RANK_STABILITY` | 57 | `-0.2244` (`0.0933`) | `-0.1454` | `0 / 10` |
| 2026 Single Season | Bowling | `CAUSAL_TEMPORAL_RANK_STABILITY` | 64 | `+0.0066` (`0.9585`) | `+0.0010` | `1 / 10` |

**Classification Separation:** Causal CRPI rank stability (`CAUSAL_TEMPORAL_RANK_STABILITY`) is kept strictly distinct from prospective next-season target forecasting (`chronological_forecasting.py`) and explicitly separated from `LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE`.

## 4. Clearance Status (`P7-R11`)

- Active contaminated temporal workflows by default: **0**.
- Unlabelled legacy temporal outputs: **0**.
- Historical submission modifications (`crpi_v38/outputs/final_submission/`): **0**.
- **P7-R11 Status:** **CLOSED & VERIFIED**.
