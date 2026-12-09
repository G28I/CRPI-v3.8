# PREDICTION_UNCERTAINTY_REPORT.md — Error Magnitudes, Paired Deltas & Rank Uncertainty (Track B)

**Stage:** Phase 7.6 / Updated per Phase 7.10.4–7.10.7  
**Backing Data:** [BASELINE_MODEL_COMPARISON.csv](BASELINE_MODEL_COMPARISON.csv), [EXPERIMENTAL_MODEL_RESULTS.csv](EXPERIMENTAL_MODEL_RESULTS.csv), [PAIRED_BASELINE_COMPARISON_RESULTS.csv](../corrections/phase_7_10/PAIRED_BASELINE_COMPARISON_RESULTS.csv)

---

## 1. Forecast Error Magnitudes & Paired Difference Summary (`1,000` Bootstrap Resamples)

| Forecast Target | Fold `N_eval` (`Cov %`) | Typical MAE (runs/100b) | Typical RMSE (runs/100b) | Best Linear / Conv Spearman $\rho$ | Paired vs Conv Career SR/Econ (`Target B`) | Analytical Takeaway |
|---|---|---|---|---:|---|---|
| **Target A (`target_hp_impact`, `>=20b`)** | `93–123` (`32.0%–50.2%`) | `37.45–46.35` | `48.86–60.01` | `-0.1105 to +0.1699` | `2/36` cells `> 0` (`2026 Bat Ridge/Lasso` only); `0/18` in `2025` | **High irreducible single-season HP noise:** `±40` runs/100b swings make single-season HP point prediction unactionable. |
| **Target B (`target_all_impact`, `>=60b`)** | `118–138` (`39.3%–56.9%`) | `20.78–28.13` | `28.14–35.75` | `+0.1577 to +0.2971` | **`0/36` cells statistically distinct** (`Delta rho` spans `0.0` everywhere) | **Null superiority result:** Conventional Career SR/Econ already matches context-adjusted ML/EB accuracy (`MAE ~21–26`). |

**Key Structural Risks Quantified:**
1. **Attrition & Gate Selection Bias (`FORECASTING_COVERAGE_REPORT.csv`):** Between `43.2%` and `68.0%` of historically eligible (`>=100` balls) batters/bowlers drop out of next-season evaluation via tournament non-participation (`63–134` missing players) or below-threshold usage (`38–87` players). All forecasting predictions are frozen *before* applying future evaluation gates so future non-participants never contaminate training priors.
2. **Non-Linear Overfitting (`GBR`):** Shallow boosted trees (`max_depth=2`) consistently fail to beat simple career statistics (`2026 Bat` $\Delta\text{RMSE} = +3.507$ `[+0.225, +7.964]`, $\Delta\rho = -0.2659$ `[-0.451, -0.071]` worse than Conventional Career SR).
