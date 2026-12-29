# Top-K Identity & Estimand Specification (`P7-R15`)

## 1. Root Defect Eliminated

Previously, `crpi_v38/research/phase_7/forecasting/chronological_forecasting.py::evaluate_with_paired_bootstrap()` ranked predictions and targets using raw array row indices:

```python
len(set(np.argsort(-y_true)[:10]).intersection(set(np.argsort(-y_hat)[:10])))
```

During row-level bootstrap resampling with replacement (`idx_mat = rng.integers(0, eval_n, size=(n_boot, eval_n))`), duplicated player rows received distinct positional indices and could occupy up to `m_i` distinct Top-10 slots for the same athlete, invalidating both intersection counts and bootstrap Top-10 confidence intervals.

## 2. Authoritative Point Top-K Definition (`stat_utils.top_k_player_ranking_detail`)

1. **Identity & Uniqueness Invariant:** Input frame must contain zero null values in `player_id` and strictly one row per distinct `player_id` (`frame["player_id"].is_unique`). Duplicates or nulls raise `ValueError`.
2. **Non-Finite Filtering:** Non-finite values (`NaN`, `inf`, `-inf`) are excluded before ranking. Fewer than `K` valid unique players raises `ValueError`.
3. **Deterministic Sorting & Tie-Breaking:** Players are ordered by `(score_col DESC, player_id ASC)` using stable sorting. Any tie spanning the rank-`K` boundary sets `top10_boundary_tie_present = True` for explicit downstream disclosure.
4. **Top-K Overlap Metric:** `TopK_overlap(y_true, y_hat) = |TopK_IDs(eval_df, y_true) ∩ TopK_IDs(eval_df, y_hat)|` strictly compares sets of unique `player_id` identities.

## 3. Resampling & Estimand Separation

| Evaluation Component | Resampling Design | Estimand Scope | Top-K Treatment |
|---|---|---|---|
| **Continuous Metrics** (`MAE`, `RMSE`, `Spearman`, `Kendall`) | Paired row-with-replacement bootstrap (`n = eval_n`, `B = 1,000`) | Finite-sample paired delta uncertainty across evaluation pool | Valid (multiplicity weights player prediction loss/rank correlations cleanly) |
| **With-Replacement Paired Bootstrap Top-10 CI** (`delta_top10_95ci`) | Row-with-replacement (`idx_mat`) | Duplicate rows violate distinct-player cardinality | **`SUPPRESSED_WITH_REPLACEMENT_DUPLICATE_ROWS`** (`top10_with_replacement_ci_status = SUPPRESSED_DUPLICATE_PLAYER_ROWS`) |
| **Without-Replacement Subsample Top-10 CI** (`delta_top10_subsample_80pct_95ci`) | Paired `m`-out-of-`n` without replacement (`m = round(0.80 * eval_n)`, `B = 1,000`, `replace=False`) | Sensitivity across unique-player `80%` sub-cohorts (note slightly higher selection fraction `10 / m` vs `10 / n`) | **Active via `top_k_player_ids()`** (`100%` unique `player_id` identities per draw) |
| **CRPI Retrospective Bootstrap Top-10 Retention** (`run_phase7_3_bootstrap.py`, `Phase 6.2.3`) | Stratified match-level block bootstrap (`826` matches with replacement) | Refits/rescores unique aggregated players from resampled match deliveries | Strictly unique per-player records (`player_id` unique by `groupby` prior to Top-10 cut) |
