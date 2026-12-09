# FORECASTING_TARGET_SPECIFICATION.md — Track B Prospective Target Architecture

**Stage:** Phase 7.6 / Updated per Phase 7.10.4–7.10.7  
**Reference Engine:** [chronological_forecasting.py](../../../research/phase_7/forecasting/chronological_forecasting.py)

---

## 1. Dual Prediction Targets & Evaluation Gates

All predictors and priors are frozen strictly on historically eligible players (`hist_all_balls >= 100` at cutoff `<= tr_end`) before observing future participation:

1. **Target A (`target_hp_impact`):** Future-season realized High-Pressure (`Q >= 70`) context-adjusted runs added (batting) or runs prevented (bowling) per 100 faced/direct deliveries:
   - *Inner calibration gate:* `hist_all_balls >= 60` (`<= tr_end - 1`), `fu_hp_balls >= 15` (`== tr_end`).
   - *Outer evaluation gate (post-prediction):* `fu_hp_balls >= 20` (`== te_yr`).
   - *Signal limitation:* Single-season HP samples average `~30–60` deliveries per player, creating extreme sampling noise (`MAE ~37–46` runs/100b).
2. **Target B (`target_all_impact`):** Future-season realized **all-delivery** context-adjusted runs added/prevented per 100 deliveries across all pressure states:
   - *Inner calibration gate:* `hist_all_balls >= 60` (`<= tr_end - 1`), `fu_all_balls >= 25` (`== tr_end`).
   - *Outer evaluation gate (post-prediction):* `fu_all_balls >= 60` (`== te_yr`).
   - *Empirical finding (`Phase 7.10.7`):* Expanding sample volume drops `MAE` to `20.8–26.8` runs/100b, yet regularized models (`EB k=300`, `Ridge`, `Lasso`) still do **not** beat `Conventional Career SR/Econ` in paired tests (`0/36` cells).
