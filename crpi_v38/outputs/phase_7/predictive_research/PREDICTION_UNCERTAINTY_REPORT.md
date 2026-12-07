# PREDICTION_UNCERTAINTY_REPORT.md — Error Magnitudes & Rank-Interval Precision (Track B)

**Stage:** Phase 7.6 — Prospective Error & Confidence Interval Audit  
**Backing Data:** [BASELINE_MODEL_COMPARISON.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/predictive_research/BASELINE_MODEL_COMPARISON.csv), [EXPERIMENTAL_MODEL_RESULTS.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/predictive_research/EXPERIMENTAL_MODEL_RESULTS.csv)

---

## 1. Forecast MAE & Confidence Width Findings

| Forecast Target | Fold `N` Range | Typical Model MAE (runs/100b) | Typical RMSE (runs/100b) | Typical Spearman 95% CI Span | Decision-Maker Takeaway |
|---|---:|---:|---:|---:|---|
| **Target A (`target_hp_impact`)** | `93–123` | `37.45–46.64` | `49.24–60.39` | `~0.37 to 0.43` width (all span `0.0` in CRPI/ML) | **Very high irreducible match variance.** Single-season future HP impact swings by `±40` runs/100b (~40 SR points), making single-season HP predictions non-actionable alone. |
| **Target B (`target_all_impact`)** | `118–138` | `20.80–28.95` | `28.16–36.11` | `~0.33 to 0.38` width | **Predictable modest signal.** Regularized models achieve ~40% lower MAE (`21–26` runs/100b) and positive `95% CI` lower bounds (`> 0.0`) on `2025` & `2026` Bowling and `2026` Batting. |

**Critical Uncertainty Safeguard:** Shallow Gradient Boosted Trees (`GBR max_depth=2`) consistently yielded *higher* RMSE (`29.0–36.1`) and worse OOT correlation (`-0.065` Batting 2026, `+0.041` Batting 2025) than simple shrunk linear predictors (`Ridge`, `Lasso`, `EB k=300`), demonstrating classic small-N variance overfitting. Complex non-linear ML must **not** be promoted over simple hierarchical shrinkage baselines on ~100-player panels.
