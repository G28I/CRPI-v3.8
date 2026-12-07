# TEMPORAL_EVALUATION_PROTOCOL.md — Leakage-Free Walk-Forward Forecasting Protocol

**Stage:** Phase 7.6 — Chronological Evaluation Protocol  
**Mandate Alignment:** Phase 7.2 Leakage Remediation (`DEF-P7-09` / `CRPI-03`)

---

## 1. Strictly Causal Walk-Forward Splits

Every Track B forecasting experiment obeys zero-future-knowledge rules:
1. **Role Assignment (`determine_player_roles`):** Fitted **strictly** inside the training window `year <= tr_end` (`<= 2024` for Fold 1; `<= 2025` for Fold 2) and mapped forward onto unseen test-year deliveries (`2025` and `2026`), falling back to `Middle Order` / `Provisional` for unseen rookies.
2. **Dynamic Par, Expanding Percentiles, & Hierarchical Lookups:** Recomputed strictly chronologically over `[hist_raw, fut_raw]` using expanding strictly-prior year windows (`2022 -> 2022`; `2023 -> 2022`; `y >= 2024 -> <= y - 1`) via `pressure_engine`.
3. **Internal Hyperparameter / Linear Calibration Split:** Supervised baselines (`Historical CRPI linear map`, `Conventional SR/Econ linear map`, `Ridge`, `Lasso`, `GBR`) fit coefficients exclusively on an internal sub-split inside `<= tr_end` (`train <= tr_end - 1 -> val = tr_end`), never peeking at test-season labels `te_yr` before generating predictions.
4. **Uncertainty Estimation:** Out-of-time Spearman $\rho$ is accompanied by a `500`-replicate player-level bootstrap 95% confidence interval (`[rho_95ci_low, rho_95ci_high]`) rather than single point estimates.
