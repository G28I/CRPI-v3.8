# PRESSURE_MODEL_VALIDATION.md — Dynamic Par & Causal Pressure Engine Validation

**Stage:** Phase 7.4 — Pressure Construct, Dynamic Par Alternatives & Parameter Sensitivity  
**Script:** `crpi_v38/research/phase_7/pressure_models/run_phase7_4_pressure_and_sensitivity.py`  
**Backing Data:** [DYNAMIC_PAR_COMPARISON.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/sensitivity/DYNAMIC_PAR_COMPARISON.csv)

---

## 1. Purpose and Audit Context

During Phase 7.1 (`DEF-P7-02` / `CRPI-06`), independent source inspection confirmed that `crpi_v38/src/pressure_engine.py` lines 31–32 compute `venue_tier_par` and `match_totals` across all seasons and discard both unused, assigning fixed static tier par constants (`IPL = 172.0`, `T20I = 165.0`, `Emerging = 155.0`) in Innings 1 while preserving causal expanding-window Innings 1 remaining-runs estimation (`expected_remaining_runs`) and expanding-window `pressure_percentile` (`Q >= 70.0`).

To quantify the empirical impact of that fixed tier-par design against genuine strictly causal alternatives across the 2023–2026 out-of-time evaluation window, five dynamic par architectures were constructed and evaluated alongside the locked Model C `fixed_tier` reference without modifying the frozen historical submission.

---

## 2. Out-of-Time Par Accuracy & Downstream Ranking Comparison (2023–2026)

| Par Model Architecture | Innings 1 Par MAE (runs) | Innings 1 Par RMSE (runs) | Projected Final Score MAE (runs) | HP (`Q>=70`) Agreement (%) | Qual Batters / Bowlers | Bat Spearman $\rho$ vs Base | Bowl Spearman $\rho$ vs Base | Bat Top-10 Overlap | Bowl Top-10 Overlap |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| `fixed_tier` (Historical Reference: 172/165/155) | 31.376 | 40.747 | 18.875 | 100.00 | 129 / 141 | 1.00000 | 1.00000 | 10 / 10 | 10 / 10 |
| `exp_comp` (Causal Expanding Competition Par) | 30.424 | 39.618 | 18.875 | 98.00 | 127 / 139 | 0.95010 | 0.94876 | 7 / 10 | 9 / 10 |
| `exp_venue` (Causal Expanding Venue Par) | 30.904 | 39.935 | 18.875 | 98.00 | 132 / 141 | 0.95849 | 0.95645 | 6 / 10 | 9 / 10 |
| `trailing_tier` (Causal Trailing Tier Mean Par) | **30.145** | **39.409** | 18.875 | 97.90 | 128 / 140 | 0.95035 | 0.94276 | 6 / 10 | 9 / 10 |
| `hier_venue_comp` (Hierarchical Venue -> Comp -> Tier) | 30.887 | 39.914 | 18.875 | 97.86 | 131 / 139 | 0.95423 | 0.95672 | 6 / 10 | 9 / 10 |
| `expanding_rem_plus_hier` (Causal `exp_rem` + Hierarchical Par) | 30.887 | 39.914 | **18.592** | 98.00 | 131 / 141 | 0.96672 | 0.97237 | 6 / 10 | 9 / 10 |

---

## 3. Empirical Conclusions & Analytical Decision

1. **Moderate Out-of-Time Par Error Improvement:** Every strictly causal par formulation improves Innings 1 scoring-environment calibration relative to the fixed `172/165/155` tier constants, led by `trailing_tier` (`30.145` vs `31.376` MAE, `-1.231` runs) and `exp_comp` (`30.424` MAE, `-0.952` runs). Replacing burn-in-only remaining runs with expanding-window causal `expected_remaining_runs` (`expanding_rem_plus_hier`) further cuts projected final score MAE from `18.875` to `18.592` runs (`-0.283` runs).
2. **Boundary Sensitivity at `Q >= 70.0`:** Although `97.86%–98.00%` of deliveries receive identical high-pressure classification across all models, the ~2.0% boundary shift around `Q = 70.0` produces measurable ranking churn among borderline-volume candidates (`6–7/10` batting Top-10 overlap; `9/10` bowling Top-10 overlap; full-field rank correlation `rho = 0.943–0.972`).
3. **Why Fixed Constants Are Retained Historically & Replaced in V4 Candidates:** Historical submission locks keep `fixed_tier` unchanged for complete audit reproducibility (`CRPI-06` documented transparently as unused venue code in `pressure_engine.py`), whereas future CRPI production releases (`v4.0+`) should adopt `expanding_rem_plus_hier` or `trailing_tier` with full causal expanding-year isolation.
