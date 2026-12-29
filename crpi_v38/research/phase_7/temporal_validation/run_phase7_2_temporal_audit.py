"""
run_phase7_2_temporal_audit.py
Phase 7.2 — Temporal Leakage & Feature Provenance Audit + Leakage-Safe Pipeline.
"""

import json
import sys
from pathlib import Path
from typing import Tuple
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.src.stat_utils import safe_spearman
from crpi_v38.src.etl_utils import determine_player_roles
from crpi_v38.src.pressure_engine import (
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
    build_hierarchical_lookups,
)
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "temporal_validation"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_leakage_safe_feature_pipeline(raw_primary_state: pd.DataFrame, cutoff_year: int) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Strictly leakage-safe historical feature construction up to `cutoff_year`.
    Partitions data BEFORE assigning player roles or computing dynamic par / lookups.
    Returns (train_df_with_features, eval_next_year_df_with_frozen_or_prior_transforms)
    """
    hist = raw_primary_state[raw_primary_state["year"] <= cutoff_year].copy()
    fut = raw_primary_state[raw_primary_state["year"] == cutoff_year + 1].copy()

    # 1. Roles fitted strictly on hist (<= cutoff_year)
    bat_roles_h, bowl_roles_h = determine_player_roles(hist)
    hist["batter_role"] = hist["striker_id"].map(bat_roles_h).fillna("Middle Order")
    hist["bowler_role"] = hist["bowler_id"].map(bowl_roles_h).fillna("Provisional")

    if len(fut) > 0:
        fut["batter_role"] = fut["striker_id"].map(bat_roles_h).fillna("Middle Order")
        fut["bowler_role"] = fut["bowler_id"].map(bowl_roles_h).fillna("Provisional")

    # Combine strictly to allow year < y prior transform on future year WITHOUT touching <= cutoff_year
    combined = pd.concat([hist, fut], ignore_index=True)
    combined = compute_dynamic_par_and_chase(combined)
    combined = normalize_pressure_expanding(combined)
    combined = build_hierarchical_lookups(combined)

    hist_out = combined[combined["year"] <= cutoff_year].copy()
    fut_out = combined[combined["year"] == cutoff_year + 1].copy()
    return hist_out, fut_out


def check_role_leakage_impact(primary_state: pd.DataFrame, full_baseline: pd.DataFrame):
    """Compare original 2022-2026 precomputed roles vs strictly <=2024 historical roles."""
    hist_state = primary_state[primary_state["year"] <= 2024].copy()
    bat_roles_24, bowl_roles_24 = determine_player_roles(hist_state)

    orig_early = full_baseline[full_baseline["year"] <= 2024].copy()
    leak_free_early = orig_early.copy()
    leak_free_early["batter_role"] = leak_free_early["striker_id"].map(bat_roles_24).fillna("Middle Order")
    leak_free_early["bowler_role"] = leak_free_early["bowler_id"].map(bowl_roles_24).fillna("Provisional")

    # Compare roles assigned across qualified early players
    orig_bat = calculate_batting_crpi(orig_early, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    safe_bat = calculate_batting_crpi(leak_free_early, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    orig_bowl = calculate_bowling_crpi(orig_early, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    safe_bowl = calculate_bowling_crpi(leak_free_early, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    m_bat = orig_bat[orig_bat["is_qualified"]].merge(safe_bat[safe_bat["is_qualified"]], on="player_id", suffixes=("_orig", "_safe"))
    m_bowl = orig_bowl[orig_bowl["is_qualified"]].merge(safe_bowl[safe_bowl["is_qualified"]], on="player_id", suffixes=("_orig", "_safe"))

    bat_role_changes = m_bat[m_bat["role_orig"] != m_bat["role_safe"]]
    bowl_role_changes = m_bowl[m_bowl["role_orig"] != m_bowl["role_safe"]]

    sp_bat = safe_spearman(m_bat["crpi_score_orig"], m_bat["crpi_score_safe"], min_samples=3)
    sp_bowl = safe_spearman(m_bowl["crpi_score_orig"], m_bowl["crpi_score_safe"], min_samples=3)

    comp_rows = [
        {
            "comparison": "Early 2022-2024 Batting (Full-Window Roles vs Strictly <=2024 Roles)",
            "common_qualified": len(m_bat),
            "role_reclassifications": len(bat_role_changes),
            "max_score_diff": float(np.max(np.abs(m_bat["crpi_score_orig"] - m_bat["crpi_score_safe"]))) if len(m_bat) > 0 else np.nan,
            "max_abs_rank_shift": int(np.max(np.abs(m_bat["qualified_rank_orig"] - m_bat["qualified_rank_safe"]))) if len(m_bat) > 0 else 0,
            "spearman_rho": sp_bat["rho"],
            "spearman_status": sp_bat["status"],
        },
        {
            "comparison": "Early 2022-2024 Bowling (Full-Window Roles vs Strictly <=2024 Roles)",
            "common_qualified": len(m_bowl),
            "role_reclassifications": len(bowl_role_changes),
            "max_score_diff": float(np.max(np.abs(m_bowl["crpi_score_orig"] - m_bowl["crpi_score_safe"]))) if len(m_bowl) > 0 else np.nan,
            "max_abs_rank_shift": int(np.max(np.abs(m_bowl["qualified_rank_orig"] - m_bowl["qualified_rank_safe"]))) if len(m_bowl) > 0 else 0,
            "spearman_rho": sp_bowl["rho"],
            "spearman_status": sp_bowl["status"],
        },
    ]
    return comp_rows, bat_role_changes, bowl_role_changes


def run_future_perturbation_test(primary_state: pd.DataFrame):
    """
    Deliberately corrupt future data (year >= 2025): set runs=6, is_wicket=True, bowler_runs_conceded=6.
    Test 1: Original pipeline design (recompute roles across all years, then compute features + score <=2024).
    Test 2: Leakage-safe chronological pipeline (partition <=2024 BEFORE fitting roles/par/lookups).
    Verify whether historical 2022-2024 predictions/scores remain invariant.
    """
    unperturbed = primary_state.copy()
    perturbed = primary_state.copy()
    fut_mask = perturbed["year"] >= 2025
    perturbed.loc[fut_mask, "runs"] = 6
    perturbed.loc[fut_mask, "batter_runs"] = 6
    perturbed.loc[fut_mask, "total_delivery_runs"] = 6
    perturbed.loc[fut_mask, "bowler_runs_conceded"] = 6
    perturbed.loc[fut_mask, "is_wicket"] = True
    perturbed.loc[fut_mask, "is_batter_out"] = True
    perturbed.loc[fut_mask, "is_batter_out_int"] = 1
    perturbed.loc[fut_mask, "is_bowler_wicket"] = True
    perturbed.loc[fut_mask, "is_bowler_wkt_int"] = 1
    # Shift phase in future to alter bowler phase percentages if roles are leaked from future
    perturbed.loc[fut_mask, "phase"] = "death"
    perturbed.loc[fut_mask, "batting_order"] = 1

    # Original ETL role fitting over full dataset (leaked roles from 2025-2026)
    br_unp, wr_unp = determine_player_roles(unperturbed)
    br_per, wr_per = determine_player_roles(perturbed)

    u_orig = unperturbed.copy()
    u_orig["batter_role"] = u_orig["striker_id"].map(br_unp).fillna("Middle Order")
    u_orig["bowler_role"] = u_orig["bowler_id"].map(wr_unp).fillna("Provisional")
    u_orig = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(u_orig)))

    p_orig = perturbed.copy()
    p_orig["batter_role"] = p_orig["striker_id"].map(br_per).fillna("Middle Order")
    p_orig["bowler_role"] = p_orig["bowler_id"].map(wr_per).fillna("Provisional")
    p_orig = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(p_orig)))

    # Evaluate historical 2022-2024 CRPI under both for original
    orig_u_bat = calculate_batting_crpi(u_orig[u_orig["year"] <= 2024], min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    orig_p_bat = calculate_batting_crpi(p_orig[p_orig["year"] <= 2024], min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    orig_u_bowl = calculate_bowling_crpi(u_orig[u_orig["year"] <= 2024], min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    orig_p_bowl = calculate_bowling_crpi(p_orig[p_orig["year"] <= 2024], min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    mb_o = orig_u_bat.merge(orig_p_bat, on="player_id", suffixes=("_u", "_p"))
    mw_o = orig_u_bowl.merge(orig_p_bowl, on="player_id", suffixes=("_u", "_p"))

    # Now Leakage-Safe pipeline (partition <= 2024 BEFORE fitting roles)
    safe_u_hist, _ = run_leakage_safe_feature_pipeline(unperturbed, cutoff_year=2024)
    safe_p_hist, _ = run_leakage_safe_feature_pipeline(perturbed, cutoff_year=2024)

    safe_u_bat = calculate_batting_crpi(safe_u_hist, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    safe_p_bat = calculate_batting_crpi(safe_p_hist, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    safe_u_bowl = calculate_bowling_crpi(safe_u_hist, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)
    safe_p_bowl = calculate_bowling_crpi(safe_p_hist, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    mb_s = safe_u_bat.merge(safe_p_bat, on="player_id", suffixes=("_u", "_p"))
    mw_s = safe_u_bowl.merge(safe_p_bowl, on="player_id", suffixes=("_u", "_p"))

    perturbation_rows = [
        {
            "pipeline": "Original Design (Full-Dataset Role Fit 2022-2026)",
            "discipline": "Batting (<=2024)",
            "players_compared": len(mb_o),
            "roles_changed_by_future_corruption": int((mb_o["role_u"] != mb_o["role_p"]).sum()),
            "max_historical_score_delta": float(np.max(np.abs(mb_o["crpi_score_u"] - mb_o["crpi_score_p"]))),
            "invariance_pass": bool(np.max(np.abs(mb_o["crpi_score_u"] - mb_o["crpi_score_p"])) < 1e-12),
        },
        {
            "pipeline": "Original Design (Full-Dataset Role Fit 2022-2026)",
            "discipline": "Bowling (<=2024)",
            "players_compared": len(mw_o),
            "roles_changed_by_future_corruption": int((mw_o["role_u"] != mw_o["role_p"]).sum()),
            "max_historical_score_delta": float(np.max(np.abs(mw_o["crpi_score_u"] - mw_o["crpi_score_p"]))),
            "invariance_pass": bool(np.max(np.abs(mw_o["crpi_score_u"] - mw_o["crpi_score_p"])) < 1e-12),
        },
        {
            "pipeline": "Leakage-Safe Chronological Pipeline (<=2024 Isolated)",
            "discipline": "Batting (<=2024)",
            "players_compared": len(mb_s),
            "roles_changed_by_future_corruption": int((mb_s["role_u"] != mb_s["role_p"]).sum()),
            "max_historical_score_delta": float(np.max(np.abs(mb_s["crpi_score_u"] - mb_s["crpi_score_p"]))),
            "invariance_pass": bool(np.max(np.abs(mb_s["crpi_score_u"] - mb_s["crpi_score_p"])) < 1e-12),
        },
        {
            "pipeline": "Leakage-Safe Chronological Pipeline (<=2024 Isolated)",
            "discipline": "Bowling (<=2024)",
            "players_compared": len(mw_s),
            "roles_changed_by_future_corruption": int((mw_s["role_u"] != mw_s["role_p"]).sum()),
            "max_historical_score_delta": float(np.max(np.abs(mw_s["crpi_score_u"] - mw_s["crpi_score_p"]))),
            "invariance_pass": bool(np.max(np.abs(mw_s["crpi_score_u"] - mw_s["crpi_score_p"])) < 1e-12),
        },
    ]
    return perturbation_rows


def build_feature_provenance_register():
    rows = [
        {"feature_name": "batter_role / bowler_role", "source_module": "etl_utils.py:determine_player_roles", "fit_scope_in_production": "Full Policy A (2022-2026)", "leakage_status": "CONFIRMED TEMPORAL LEAKAGE FOR OOT", "safe_fit_boundary": "Chronological expanding window <= T_eval only"},
        {"feature_name": "expected_remaining_runs (Innings 1)", "source_module": "pressure_engine.py:compute_dynamic_par_and_chase", "fit_scope_in_production": "2022 burn-in (uses 2022 inn1_total)", "leakage_status": "IN-SAMPLE 2022 BURN-IN ONLY (no post-2022 leak)", "safe_fit_boundary": "Fit on 2022 burn-in; strictly prior to 2023+"},
        {"feature_name": "venue_tier_par / match_totals", "source_module": "pressure_engine.py:31-32", "fit_scope_in_production": "Full 2022-2026 computed, NEVER USED", "leakage_status": "DEAD CODE (0 actual leak; fixed tier_par used instead)", "safe_fit_boundary": "Historical expanding venue totals <= year-1"},
        {"feature_name": "par_score (172/165/155)", "source_module": "pressure_engine.py:72", "fit_scope_in_production": "Fixed domain heuristic constants", "leakage_status": "No data leakage (heuristic constant)", "safe_fit_boundary": "Historical expanding par or documented heuristic"},
        {"feature_name": "err_benchmark (Chase 9-cell rates)", "source_module": "pressure_engine.py:47-57", "fit_scope_in_production": "Fixed domain heuristic constants", "leakage_status": "No data leakage (heuristic constant)", "safe_fit_boundary": "Historical expanding ERRs or documented heuristic"},
        {"feature_name": "pressure_percentile / is_high_pressure", "source_module": "pressure_engine.py:normalize_pressure_expanding", "fit_scope_in_production": "2022 full-year; 2023-2026 uses year < y", "leakage_status": "YEAR-LEVEL SAFE (within-2022 burn-in exception)", "safe_fit_boundary": "Exclude 2022 from OOT claims; use year < y (or match_date < t)"},
        {"feature_name": "expected_batter_runs / expected_bowler_runs / wkt", "source_module": "pressure_engine.py:build_hierarchical_lookups", "fit_scope_in_production": "2022 full-year; 2023-2026 uses year < y", "leakage_status": "YEAR-LEVEL SAFE (within-2022 burn-in exception)", "safe_fit_boundary": "Exclude 2022 from OOT claims; strictly year < y"},
        {"feature_name": "role_mean_delta / Z-score mu,sigma / role_mu_raw", "source_module": "crpi_scoring.py:213-339", "fit_scope_in_production": "Computed cross-sectionally on scored window", "leakage_status": "RETROSPECTIVE OK; FOR OOT MUST FREEZE ON TRAIN", "safe_fit_boundary": "Freeze role means/stds on historical train slice before scoring future deliveries"},
        {"feature_name": "Model C Selection & Hyperparameters (kp=5, Q=70, weights)", "source_module": "06_phase6_final_submission_builder.py & config.py", "fit_scope_in_production": "Model C selected in Phase 6 after full 2022-2026 review", "leakage_status": "POST-HOC MODEL SELECTION OVERLAP", "safe_fit_boundary": "Do not market 2025-2026 as untouched holdout for Model C selection"},
    ]
    pd.DataFrame(rows).to_csv(OUT_DIR / "FEATURE_PROVENANCE_REGISTER.csv", index=False)


def main():
    primary_state = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    full_baseline = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")

    build_feature_provenance_register()
    comp_rows, bat_rc, bowl_rc = check_role_leakage_impact(primary_state, full_baseline)
    pd.DataFrame(comp_rows).to_csv(OUT_DIR / "ORIGINAL_VS_LEAKAGE_SAFE_COMPARISON.csv", index=False)

    pert_rows = run_future_perturbation_test(primary_state)
    pd.DataFrame(pert_rows).to_csv(OUT_DIR / "FUTURE_PERTURBATION_TEST_RESULTS.csv", index=False)

    print("Original vs Leakage-Safe Role Comparison:")
    print(json.dumps(comp_rows, indent=2))
    print("\nRole changes in <=2024 batting:", len(bat_rc), "bowling:", len(bowl_rc))
    if len(bat_rc) > 0:
        print(bat_rc[["player_name_orig", "role_orig", "role_safe", "crpi_score_orig", "crpi_score_safe"]].head(10).to_string())
    if len(bowl_rc) > 0:
        print(bowl_rc[["player_name_orig", "role_orig", "role_safe", "crpi_score_orig", "crpi_score_safe"]].head(10).to_string())
    print("\nFuture Perturbation Test:")
    print(json.dumps(pert_rows, indent=2))


if __name__ == "__main__":
    main()
