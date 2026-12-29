"""
chronological_engine.py
Authoritative shared chronological state-fitting & causal temporal validation module for CRPI v3.8.

Closes P7-R11 & P7-R13 at the architectural root:
  - Explicitly strips any precomputed full-window tactical role or pressure columns before cutting history.
  - Fits tactical roles, dynamic par expected-remaining runs, empirical pressure percentiles, and
    4-level hierarchical expected baselines strictly inside `year <= cutoff_year`.
  - Transforms target deliveries (`> cutoff_year`) exclusively using that frozen historical state.
  - Provides causal historical rank-stability evaluation replacing contaminated legacy dataframe slices.
"""

from typing import Any, Dict, List, Optional, Tuple
import numpy as np
import pandas as pd

from .config import BURN_IN_YEAR, DEFAULT_SMOOTHING_K, PRESSURE_PERCENTILE_DEFAULT
from .crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from .etl_utils import determine_player_roles
from .pressure_engine import (
    build_hierarchical_lookups,
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
)
from .stat_utils import safe_kendall, safe_spearman, top_k_player_ids

ERR_BENCHMARK = {
    ("powerplay", "normal"): 7.6,
    ("powerplay", "warning"): 6.8,
    ("powerplay", "critical"): 5.5,
    ("middle", "normal"): 8.2,
    ("middle", "warning"): 7.4,
    ("middle", "critical"): 6.2,
    ("death", "normal"): 10.4,
    ("death", "warning"): 9.2,
    ("death", "critical"): 7.8,
}
TIER_PAR_MAP = {"IPL": 172.0, "T20I": 165.0, "Emerging": 155.0}

# Full list of precomputed cross-season/global artifacts stripped prior to strict causal slicing
PRECOMPUTED_FITTED_COLS = [
    "batter_role",
    "bowler_role",
    "expected_remaining_runs",
    "projected_final_score",
    "par_score",
    "par_deficit",
    "raw_pressure_inn1",
    "raw_pressure_inn2",
    "pressure_percentile",
    "pressure_index",
    "is_high_pressure",
    "is_low_pressure",
    "is_medium_pressure",
    "expected_team_runs",
    "expected_batter_runs",
    "expected_bowler_runs",
    "expected_batter_out",
    "expected_bowler_wkt",
    "expected_dot",
    "expected_runs",
]


def _fit_lookup_tables(ref_slice: pd.DataFrame, src_col: str, k: float, fallback: float):
    if len(ref_slice) == 0:
        return {}, {}, {}, {}
    l0 = ref_slice.groupby("phase")[src_col].mean().to_dict()

    l1_grp = ref_slice.groupby(["comp_tier", "phase"])[src_col].agg(["sum", "count"])
    l1_parent = np.array([l0.get(p, fallback) for p in l1_grp.index.get_level_values("phase")], dtype=float)
    l1_dict = ((l1_grp["sum"] + k * l1_parent) / (l1_grp["count"] + k)).to_dict()

    l2_grp = ref_slice.groupby(["comp_tier", "innings", "phase"])[src_col].agg(["sum", "count"])
    l2_parent = np.array([l1_dict.get((t, p), l0.get(p, fallback)) for t, i, p in l2_grp.index], dtype=float)
    l2_dict = ((l2_grp["sum"] + k * l2_parent) / (l2_grp["count"] + k)).to_dict()

    l3_grp = ref_slice.groupby(["comp_tier", "innings", "phase", "resource_state"])[src_col].agg(["sum", "count"])
    l3_parent = np.array(
        [l2_dict.get((t, i, p), l1_dict.get((t, p), l0.get(p, fallback))) for t, i, p, rs in l3_grp.index],
        dtype=float,
    )
    l3_dict = ((l3_grp["sum"] + k * l3_parent) / (l3_grp["count"] + k)).to_dict()
    return l0, l1_dict, l2_dict, l3_dict


def _prepare_base_cols(df: pd.DataFrame, strip_precomputed_fitted: bool = True) -> pd.DataFrame:
    """Normalize required arithmetic columns and strip any precomputed future-fitted roles/baselines."""
    out = df.copy()
    if strip_precomputed_fitted:
        drop_cols = [c for c in PRECOMPUTED_FITTED_COLS if c in out.columns]
        if drop_cols:
            out = out.drop(columns=drop_cols)

    if "team_runs" not in out.columns and "total_delivery_runs" in out.columns:
        out["team_runs"] = out["total_delivery_runs"]
    if "batter_runs" not in out.columns and "runs" in out.columns:
        out["batter_runs"] = out["runs"]
    if "is_batter_ball_faced" not in out.columns:
        out["is_batter_ball_faced"] = ~out["extras_type"].isin(["wide"])
    if "is_legal" not in out.columns:
        out["is_legal"] = ~out["extras_type"].isin(["wide", "Overstep", "other"])
    if "is_legal_int" not in out.columns:
        out["is_legal_int"] = out["is_legal"].astype(int)
    if "is_dot" not in out.columns:
        out["is_dot"] = ((out["total_delivery_runs"] == 0) & out["is_legal"]).astype(int)
    if "is_batter_out_int" not in out.columns:
        out["is_batter_out_int"] = out["is_batter_out"].astype(int)
    if "is_bowler_wkt_int" not in out.columns:
        out["is_bowler_wkt_int"] = out["is_bowler_wicket"].astype(int) if "is_bowler_wicket" in out.columns else 0
    if "bowler_chargeable_runs" not in out.columns:
        out["bowler_chargeable_runs"] = out["bowler_runs_conceded"]
    if "is_burnin" not in out.columns:
        out["is_burnin"] = out["year"] <= BURN_IN_YEAR
    return out


def fit_historical_state(
    raw_df: pd.DataFrame,
    cutoff_year: int,
    smoothing_k: int = DEFAULT_SMOOTHING_K,
    pressure_threshold: float = PRESSURE_PERCENTILE_DEFAULT,
) -> Dict[str, Any]:
    """
    Fit complete historical state strictly from observations with year <= cutoff_year:
      - tactical roles (determine_player_roles)
      - burn-in expected remaining runs tables
      - historical causal pressure reference percentiles per innings
      - 4-level hierarchical expected performance lookup tables
    """
    hist = _prepare_base_cols(raw_df[raw_df["year"] <= cutoff_year].copy(), strip_precomputed_fitted=True)
    if len(hist) == 0:
        raise ValueError(f"Insufficient historical training data: zero observations with year <= {cutoff_year}")
    if len(hist) == 0:
        raise ValueError(f"Empty historical slice at cutoff_year={cutoff_year}")

    br, wr = determine_player_roles(hist)
    br_sorted = {k: br[k] for k in sorted(br.keys())}
    wr_sorted = {k: wr[k] for k in sorted(wr.keys())}
    hist["batter_role"] = hist["striker_id"].map(br_sorted).fillna("Middle Order")
    hist["bowler_role"] = hist["bowler_id"].map(wr_sorted).fillna("Provisional")

    hist_p = build_hierarchical_lookups(
        normalize_pressure_expanding(compute_dynamic_par_and_chase(hist), threshold=pressure_threshold),
        smoothing_k=smoothing_k,
    )

    if "is_primary" in hist_p.columns:
        burnin_inn1 = hist_p[(hist_p["innings"] == 1) & (hist_p["is_burnin"]) & (hist_p["is_primary"])].copy()
        prim_hist = hist_p[hist_p["is_primary"]].copy()
    else:
        burnin_inn1 = hist_p[(hist_p["innings"] == 1) & (hist_p["is_burnin"])].copy()
        prim_hist = hist_p.copy()

    if len(burnin_inn1) == 0:
        burnin_inn1 = hist_p[hist_p["innings"] == 1].copy()

    burnin_inn1["remaining_runs"] = burnin_inn1["inn1_total"] - burnin_inn1["pre_runs"]
    burnin_inn1["balls_bin"] = (burnin_inn1["balls_remaining"] // 12) * 12
    exp_rem_raw = burnin_inn1.groupby(["resource_state", "balls_bin"])["remaining_runs"].mean().to_dict()
    global_rem_raw = burnin_inn1.groupby("balls_bin")["remaining_runs"].mean().to_dict()
    exp_rem_table = {k: float(exp_rem_raw[k]) for k in sorted(exp_rem_raw.keys())}
    global_rem_table = {k: float(global_rem_raw[k]) for k in sorted(global_rem_raw.keys())}

    ref_pressure_sorted = {}
    for inn in (1, 2):
        vals = prim_hist[prim_hist["innings"] == inn][f"raw_pressure_inn{inn}"].dropna().values
        ref_pressure_sorted[inn] = np.sort(vals)

    metric_configs = [
        ("expected_team_runs", "team_runs", None, None, None, 1.3),
        ("expected_batter_runs", "batter_runs", "is_batter_ball_faced", "is_batter_ball_faced", np.nan, 1.3),
        ("expected_bowler_runs", "bowler_chargeable_runs", "is_legal", "is_legal", 0.0, 1.3),
        ("expected_batter_out", "is_batter_out_int", "is_batter_ball_faced", "is_batter_ball_faced", np.nan, 0.05),
        ("expected_bowler_wkt", "is_bowler_wkt_int", "is_legal", "is_legal", 0.0, 0.05),
        ("expected_dot", "is_dot", "is_legal", "is_legal", 0.0, 0.30),
    ]
    frozen_lookups = {}
    for col_name, src_col, ref_filter, _, _, fb in metric_configs:
        ref_slice = prim_hist[prim_hist[ref_filter]] if ref_filter is not None else prim_hist
        frozen_lookups[col_name] = _fit_lookup_tables(ref_slice, src_col, float(smoothing_k), fallback=fb)

    return {
        "cutoff_year": int(cutoff_year),
        "smoothing_k": int(smoothing_k),
        "pressure_threshold": float(pressure_threshold),
        "batter_roles": br_sorted,
        "bowler_roles": wr_sorted,
        "exp_rem_table": exp_rem_table,
        "global_rem_table": global_rem_table,
        "ref_pressure_sorted": ref_pressure_sorted,
        "frozen_lookups": frozen_lookups,
        "metric_configs": metric_configs,
        "hist_transformed": hist_p,
    }


def transform_historical_deliveries(state: Dict[str, Any]) -> pd.DataFrame:
    """Return causally fitted and transformed historical deliveries (<= cutoff_year)."""
    return state["hist_transformed"].copy()


def transform_target_deliveries(raw_fut: pd.DataFrame, state: Dict[str, Any]) -> pd.DataFrame:
    """
    Transform out-of-time target deliveries (> cutoff_year) strictly using frozen historical state.
    Precomputed global roles/pressure columns are stripped before mapping frozen historical parameters.
    """
    fut = _prepare_base_cols(raw_fut.copy(), strip_precomputed_fitted=True)
    if len(fut) == 0:
        # Preserve complete transformed schema and compatible dtypes for valid empty target seasons
        float_cols = [
            "balls_bin", "expected_remaining_runs", "projected_final_score", "par_score",
            "par_deficit", "raw_pressure_inn1", "err_benchmark", "raw_pressure_inn2",
            "pressure_percentile", "pressure_index", "expected_batter_runs",
            "expected_batter_out", "expected_bowler_runs", "expected_bowler_wkt",
            "expected_team_runs", "expected_runs",
        ]
        bool_cols = ["is_high_pressure", "is_low_pressure", "is_medium_pressure"]
        str_cols = ["batter_role", "bowler_role"]
        for c in float_cols:
            if c not in fut.columns:
                fut[c] = pd.Series(dtype="float64", index=fut.index)
        for c in bool_cols:
            if c not in fut.columns:
                fut[c] = pd.Series(dtype="bool", index=fut.index)
        for c in str_cols:
            if c not in fut.columns:
                fut[c] = pd.Series(dtype="object", index=fut.index)
        return fut

    fut["batter_role"] = fut["striker_id"].map(state["batter_roles"]).fillna("Middle Order")
    fut["bowler_role"] = fut["bowler_id"].map(state["bowler_roles"]).fillna("Provisional")

    fut["balls_bin"] = (fut["balls_remaining"] // 12) * 12
    fut["expected_remaining_runs"] = [
        state["exp_rem_table"].get((rs, bb), state["global_rem_table"].get(bb, bb * 1.3))
        for rs, bb in zip(fut["resource_state"], fut["balls_bin"])
    ]
    fut["projected_final_score"] = fut["pre_runs"] + fut["expected_remaining_runs"]
    fut["par_score"] = fut["comp_tier"].map(TIER_PAR_MAP).fillna(165.0)
    fut["par_deficit"] = fut["par_score"] - fut["projected_final_score"]

    progress_factor = (120.0 - fut["balls_remaining"]) / 120.0
    wkt_factor = 1.0 + (fut["pre_wickets"] / 8.0)
    resource_penalty = fut["resource_state"].map({"normal": 0.0, "warning": 0.5, "critical": 1.2}).fillna(0.0)
    p1_raw = np.maximum(0.0, fut["par_deficit"] / 20.0) * wkt_factor * progress_factor + resource_penalty + 0.5 * (fut["pre_wickets"] / 10.0)
    fut["raw_pressure_inn1"] = np.where(fut["innings"] == 1, p1_raw, np.nan)

    fut["err_benchmark"] = [ERR_BENCHMARK.get((p, rs), 8.0) for p, rs in zip(fut["phase"], fut["resource_state"])]
    rrr_ratio = np.clip(fut["required_run_rate"] / fut["err_benchmark"], 0.2, 5.0)
    wkt_mult = (1.0 + fut["pre_wickets"] / 10.0) ** 1.3
    urg_mult = (120.0 / np.maximum(12.0, fut["balls_remaining"])) ** 0.35
    fut["raw_pressure_inn2"] = np.where(fut["innings"] == 2, rrr_ratio * wkt_mult * urg_mult, np.nan)

    fut["pressure_percentile"] = np.nan
    for inn in (1, 2):
        mask = fut["innings"] == inn
        if not mask.any():
            continue
        ref_sorted = state["ref_pressure_sorted"][inn]
        vals = fut.loc[mask, f"raw_pressure_inn{inn}"].values
        ranks = np.searchsorted(ref_sorted, vals, side="right")
        fut.loc[mask, "pressure_percentile"] = (ranks / len(ref_sorted)) * 100.0 if len(ref_sorted) > 0 else 50.0

    thresh = state["pressure_threshold"]
    fut["pressure_index"] = fut["pressure_percentile"]
    fut["is_high_pressure"] = fut["pressure_percentile"] >= thresh
    fut["is_low_pressure"] = fut["pressure_percentile"] < 30.0
    fut["is_medium_pressure"] = (~fut["is_high_pressure"]) & (~fut["is_low_pressure"])

    for col_name, _, _, target_filter, illegal_val, fb in state["metric_configs"]:
        l0, l1, l2, l3 = state["frozen_lookups"][col_name]
        lookup_vals = [
            l3.get((t, i, p, rs), l2.get((t, i, p), l1.get((t, p), l0.get(p, fb))))
            for t, i, p, rs in zip(fut["comp_tier"], fut["innings"], fut["phase"], fut["resource_state"])
        ]
        s = pd.Series(lookup_vals, index=fut.index)
        if target_filter is not None:
            fut[col_name] = np.where(fut[target_filter], s, illegal_val)
        else:
            fut[col_name] = s

    fut["expected_runs"] = fut["expected_team_runs"]
    return fut


def run_causal_temporal_rank_stability(
    raw_state_df: pd.DataFrame,
    early_cutoff: int = 2024,
    use_tier_multiplier: bool = False,
) -> pd.DataFrame:
    """
    Causal Historical CRPI Rank-Stability Evaluation (authoritative replacement for legacy sliced backtests).
    Fits roles, dynamic par, pressure distributions, and lookups strictly on year <= early_cutoff,
    transforms subsequent years exclusively via frozen historical state, and compares CRPI rank order
    using identity-aware Top-10 overlap and undefined-safe Spearman/Kendall correlations.
    """
    state = fit_historical_state(raw_state_df, cutoff_year=early_cutoff)
    early_t = transform_historical_deliveries(state)
    bat_early = calculate_batting_crpi(
        early_t, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=use_tier_multiplier
    )
    bowl_early = calculate_bowling_crpi(
        early_t, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=use_tier_multiplier
    )
    qb_e = bat_early[bat_early["is_qualified"]].copy()
    qw_e = bowl_early[bowl_early["is_qualified"]].copy()

    windows = [
        ("2025–2026 Combined Late", raw_state_df[raw_state_df["year"] >= early_cutoff + 1]),
        ("2025 Single Season", raw_state_df[raw_state_df["year"] == 2025]),
        ("2026 Single Season", raw_state_df[raw_state_df["year"] == 2026]),
    ]
    rows = []
    for label, raw_slice in windows:
        if len(raw_slice) == 0:
            continue
        late_t = transform_target_deliveries(raw_slice, state)
        min_b = 50 if "Combined" in label else 25
        min_m = 5 if "Combined" in label else 3
        bat_late = calculate_batting_crpi(
            late_t, min_balls_qualify=min_b, min_matches_qualify=min_m, use_tier_multiplier=use_tier_multiplier
        )
        bowl_late = calculate_bowling_crpi(
            late_t, min_balls_qualify=min_b, min_matches_qualify=min_m, use_tier_multiplier=use_tier_multiplier
        )
        qb_l = bat_late[bat_late["is_qualified"]].copy()
        qw_l = bowl_late[bowl_late["is_qualified"]].copy()

        for disc, df_e, df_l in [("Batting", qb_e, qb_l), ("Bowling", qw_e, qw_l)]:
            m = df_e.merge(df_l, on="player_id", suffixes=("_early", "_late"))
            sp = safe_spearman(m["crpi_final_early"], m["crpi_final_late"], min_samples=3)
            kd = safe_kendall(m["crpi_final_early"], m["crpi_final_late"], min_samples=3)
            t10_overlap = (
                len(
                    top_k_player_ids(df_e, "crpi_final", k=10).intersection(
                        top_k_player_ids(df_l, "crpi_final", k=10)
                    )
                )
                if len(df_e) >= 10 and len(df_l) >= 10
                else np.nan
            )
            rows.append({
                "window": label,
                "discipline": disc,
                "evaluation_type": "CAUSAL_TEMPORAL_RANK_STABILITY",
                "provenance_classification": "CAUSAL_CHRONOLOGICAL_STATE_FIT",
                "cutoff_year": early_cutoff,
                "common_qualified_n": int(len(m)),
                "spearman_rho": sp["rho"],
                "spearman_p": sp["p_value"],
                "spearman_status": sp["status"],
                "kendall_tau": kd["tau"],
                "kendall_status": kd["status"],
                "top10_overlap": t10_overlap,
            })

    return pd.DataFrame(rows)
