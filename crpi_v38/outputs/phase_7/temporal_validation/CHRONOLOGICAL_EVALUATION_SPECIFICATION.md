# CHRONOLOGICAL_EVALUATION_SPECIFICATION.md — Strict Leakage-Safe Protocol

**Stage:** Phase 7.2 / Track B Protocol Standard  
**Script Reference:** `crpi_v38/research/phase_7/temporal_validation/run_phase7_2_temporal_audit.py`

## Strictly Enforced Chronological Partition Rules

1. **Historical Burn-In Window (`2022`, $N=211$ Primary Matches approx.):** Used solely to seed first-innings `exp_rem_table`, baseline percentile distributions, and initial hierarchical priors. Excluded from pure out-of-time evaluation targets whenever chronological walk-forward metrics are computed.
2. **Pre-Split Raw Boundary:** Chronological cutoff (`T_train_end`) MUST be applied to raw `primary_state.parquet` **before** calling `determine_player_roles()`, fitting hierarchical lookups, or computing role Z-score standardizations ($\mu_{\text{role}}, \sigma_{\text{role}}, \mu_{\text{role, raw}}$).
3. **Walk-Forward Role Mapping for Future Deliveries:** Future players evaluated during `T > T_train_end` inherit their **strictly historical** role learned in `<= T_train_end` (falling back cleanly to global role defaults `"Middle Order"` / `"Provisional"` if unseen historically), eliminating target-period role leakage.
4. **Epistemological Labels:**
   - Evaluation on `2022–2026` as one cohort = **Retrospective Descriptive Cricket Intelligence**.
   - Evaluation predicting `2025` from `2022–2024` (or `2026` from `2022–2025`) **under Model C / fixed hyperparameters chosen in Phase 6** = **Post-Hoc Exploratory Out-of-Time Generalization Check** (not untouched holdout proof).
   - Genuine **Experimental Forecasting Models (Phase 7.6 Track B)** must tune regularization/hyperparameters purely inside `<= T_train_end` walk-forward folds.
