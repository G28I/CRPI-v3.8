# Phase 7.10.11 — Identity-Aware Forecasting Top-K & Bootstrap Report (`P7-R15`)

## 1. Unit & Synthetic Verification Summary (`TOP_K_IDENTITY_VERIFICATION.csv`)

All 8 mandatory identity and resampling verification cases pass:
- `TOPK-01`: Exact Top-10 `player_id` set on monotonic scores.
- `TOPK-02`: Row-order permutation invariance (`top_k_player_ids` unchanged after random shuffle).
- `TOPK-03`: Boundary ties resolved deterministically by ascending `player_id` (`has_boundary_tie = True`).
- `TOPK-04`: Duplicate `player_id` rows rejected with `ValueError`.
- `TOPK-05`: Null `player_id` rows rejected with `ValueError`.
- `TOPK-06`: Fewer than `K = 10` valid unique players rejected with `ValueError`.
- `TOPK-07`: `NaN` and `Inf` scores filtered cleanly before computing Top-10 membership.
- `TOPK-08`: Paired bootstrap explicitly suppresses duplicate-row Top-10 CIs (`SUPPRESSED_WITH_REPLACEMENT_DUPLICATE_ROWS`) while executing `top_k_player_ids()` strictly over without-replacement `80%` unique-player subsamples.

## 2. Live Recalculated Paired Comparison Changes (`CORRECTED_PAIRED_BASELINE_COMPARISONS.csv`)

Live recomputation (`B = 1,000` paired draws) over `primary_state.parquet` (`2025` & `2026`, Batting & Bowling, `target_hp_impact` & `target_all_impact`, `72` model comparisons, `80` `perf_rows`):
- **Observed Boundary Tie Sensitivity Corrected:** `top10_boundary_tie_present = True` detected whenever tied scores (especially constant within-role priors `pred_role_mean` and tree leaves `Shallow GBR`) spanned the Top-10 boundary:
  - Example (`2025 Batting target_hp_impact`, Role-Mean Prior): positional `argsort` previously reported `delta_top10_overlap = -1` and `[-2.0, 3.0]`; deterministic `top_k_player_ranking_detail()` corrects observed `delta_top10_overlap = 0` (`top10_boundary_tie_present = True`), suppresses duplicate-row bootstrap CI, and reports `83/104` unique-player subsample CI `[-1.0, 2.0]`.
  - Example (`2025 Batting target_hp_impact`, Shallow GBR): positional `argsort` reported `delta_top10_overlap = +2`; deterministic tie-breaking corrects observed `delta_top10_overlap = +1` (`top10_boundary_tie_present = True`, `83/104` subsample CI `[0.0, 3.0]`).
  - Example (`2025 Bowling target_all_impact`, Role-Mean Prior): corrected `delta_top10_overlap = -1` (`top10_boundary_tie_present = True`, `110/138` subsample CI `[-1.0, 1.0]`).
  - Example (`2025 Bowling target_hp_impact`, Lasso): row-with-replacement duplicate-row CI `"[0.0, 5.0]"` suppressed as `SUPPRESSED_WITH_REPLACEMENT_DUPLICATE_ROWS`; unique `98/123` subsample CI is `"[1.0, 4.0]"`.
- **Track B Scientific Conclusion Unchanged:** Across all `36 / 36` `target_all_impact` comparisons against **Conventional Career SR/Econ**, **0 / 36** show statistically distinct MAE or Spearman correlation improvement (`statistically_distinct_from_conv_at_95pct = False`).

## 3. Clearance Gate (`P7-R15`)

- Remaining `np.argsort`-based Top-K overlap logic in forecasting evaluation: **0**.
- **P7-R15 Status:** **CLOSED & VERIFIED**.
