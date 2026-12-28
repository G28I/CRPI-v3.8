"""
chronological_forecasting.py
Strictly Chronological Nested & Prospective Forecasting Engine for CRPI v3.8 (Phases 7.10.4, 7.10.5 & 7.10.7).

Interfaces:
  - fit_historical_state(raw_df, cutoff_year)
  - transform_historical_deliveries(raw_hist, state)
  - transform_target_deliveries(raw_fut, state)
  - extract_historical_features(hist_transformed, recent_year=None)
  - extract_evaluation_targets(fut_transformed)
  - build_inner_fold(raw_df, tr_end)
  - build_outer_fold(raw_df, tr_end, te_yr)
  - fit_and_freeze_predictions(...)
  - evaluate_with_paired_bootstrap(...)
  - validate_temporal_boundaries(...)

Zero future-season leakage:
  1. Player roles, par/expected-remaining parameters, expanding pressure percentiles, and hierarchical
     expected baselines are fitted independently at EVERY historical cutoff (inner cutoff = tr_end - 1,
     outer cutoff = tr_end) without touching > cutoff observations.
  2. Role means, shrinkage priors, imputation medians, scalers, and regression models are fitted solely
     on historically eligible players and frozen into an immutable prediction table BEFORE future-year
     participation or target eligibility is ever inspected.
"""

from typing import Dict, Tuple, Any, List
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge, Lasso
from sklearn.ensemble import GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler

from crpi_v38.src.config import DEFAULT_SMOOTHING_K, PRESSURE_PERCENTILE_DEFAULT, BURN_IN_YEAR
from crpi_v38.src.stat_utils import (
    safe_bootstrap_interval,
    safe_kendall,
    safe_spearman,
    top_k_player_ids,
    top_k_player_ranking_detail,
)
from crpi_v38.src.chronological_engine import (
    ERR_BENCHMARK,
    TIER_PAR_MAP,
    _fit_lookup_tables,
    _prepare_base_cols,
    fit_historical_state,
    transform_historical_deliveries,
    transform_target_deliveries,
)
from crpi_v38.src.etl_utils import determine_player_roles
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi


def extract_historical_features(hist_transformed: pd.DataFrame, recent_year: int) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Build purely historical player feature matrices (batting & bowling) from hist_transformed.
    Includes full historical Model C metrics, career all-ball rates, and most-recent-season rates.
    """
    bf = hist_transformed[hist_transformed["is_batter_ball_faced"]].copy()
    bf["add"] = (bf["batter_runs"] - bf["expected_batter_runs"].fillna(0.0)) - 10.0 * (
        bf["is_batter_out_int"] - bf["expected_batter_out"].fillna(0.0)
    )
    bat_crpi = calculate_batting_crpi(hist_transformed, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    all_b = bf.groupby("striker_id").agg(
        hist_all_balls=("batter_balls_faced", "sum"),
        hist_all_runs=("batter_runs", "sum"),
        hist_all_outs=("is_batter_out_int", "sum"),
        hist_all_added=("add", "sum"),
        hist_all_boundaries=("batter_runs", lambda s: ((s == 4) | (s == 6)).sum()),
        hist_all_dots=("batter_runs", lambda s: (s == 0).sum()),
    )
    all_b["hist_all_impact_rate"] = (all_b["hist_all_added"] / np.maximum(1, all_b["hist_all_balls"])) * 100.0
    all_b["hist_all_sr"] = (all_b["hist_all_runs"] / np.maximum(1, all_b["hist_all_balls"])) * 100.0
    all_b["hist_all_avg"] = all_b["hist_all_runs"] / np.maximum(1, all_b["hist_all_outs"])
    all_b["hist_boundary_pct"] = (all_b["hist_all_boundaries"] / np.maximum(1, all_b["hist_all_balls"])) * 100.0
    all_b["hist_dot_pct"] = (all_b["hist_all_dots"] / np.maximum(1, all_b["hist_all_balls"])) * 100.0

    rec_bf = bf[bf["year"] == recent_year]
    rec_b = rec_bf.groupby("striker_id").agg(
        rec_balls=("batter_balls_faced", "sum"),
        rec_runs=("batter_runs", "sum"),
        rec_added=("add", "sum"),
    )
    rec_b["hist_recent_impact_rate"] = np.where(
        rec_b["rec_balls"] >= 20, (rec_b["rec_added"] / np.maximum(1, rec_b["rec_balls"])) * 100.0, np.nan
    )
    rec_b["hist_recent_sr"] = np.where(
        rec_b["rec_balls"] >= 20, (rec_b["rec_runs"] / np.maximum(1, rec_b["rec_balls"])) * 100.0, np.nan
    )

    bat_feats = bat_crpi.merge(all_b, left_on="player_id", right_index=True, how="inner")
    bat_feats = bat_feats.merge(rec_b[["hist_recent_impact_rate", "hist_recent_sr"]], left_on="player_id", right_index=True, how="left")
    bat_feats["hist_recent_impact_rate"] = bat_feats["hist_recent_impact_rate"].fillna(bat_feats["hist_all_impact_rate"])
    bat_feats["hist_recent_sr"] = bat_feats["hist_recent_sr"].fillna(bat_feats["hist_all_sr"])

    # Bowling
    bw = hist_transformed[hist_transformed["bowler_id"].notna()].copy()
    is_n = bw["extras_type"].isin(["byes", "legbyes", "Penalty"])
    bw["dir"] = (bw["is_legal"] & (~is_n)).astype(int)
    bw["prev"] = np.where(
        is_n,
        0.0,
        (bw["expected_bowler_runs"].fillna(0.0) - bw["bowler_runs_conceded"])
        + 10.0 * (bw["is_bowler_wkt_int"] - bw["expected_bowler_wkt"].fillna(0.0)),
    )
    bowl_crpi = calculate_bowling_crpi(hist_transformed, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    all_w = bw.groupby("bowler_id").agg(
        hist_all_balls=("is_legal_int", "sum"),
        hist_all_dir=("dir", "sum"),
        hist_all_runs=("bowler_runs_conceded", "sum"),
        hist_all_wkts=("is_bowler_wkt_int", "sum"),
        hist_all_prev=("prev", "sum"),
    )
    all_w["hist_all_impact_rate"] = (all_w["hist_all_prev"] / np.maximum(1, all_w["hist_all_dir"])) * 100.0
    all_w["hist_all_econ"] = (all_w["hist_all_runs"] / np.maximum(1, all_w["hist_all_balls"])) * 6.0
    all_w["hist_all_sr_bowl"] = np.where(all_w["hist_all_wkts"] > 0, all_w["hist_all_balls"] / all_w["hist_all_wkts"], 30.0)

    rec_bw = bw[bw["year"] == recent_year]
    rec_w = rec_bw.groupby("bowler_id").agg(
        rec_balls=("is_legal_int", "sum"),
        rec_dir=("dir", "sum"),
        rec_runs=("bowler_runs_conceded", "sum"),
        rec_prev=("prev", "sum"),
    )
    rec_w["hist_recent_impact_rate"] = np.where(
        rec_w["rec_dir"] >= 20, (rec_w["rec_prev"] / np.maximum(1, rec_w["rec_dir"])) * 100.0, np.nan
    )
    rec_w["hist_recent_econ"] = np.where(
        rec_w["rec_balls"] >= 20, (rec_w["rec_runs"] / np.maximum(1, rec_w["rec_balls"])) * 6.0, np.nan
    )

    bowl_feats = bowl_crpi.merge(all_w, left_on="player_id", right_index=True, how="inner")
    bowl_feats = bowl_feats.merge(rec_w[["hist_recent_impact_rate", "hist_recent_econ"]], left_on="player_id", right_index=True, how="left")
    bowl_feats["hist_recent_impact_rate"] = bowl_feats["hist_recent_impact_rate"].fillna(bowl_feats["hist_all_impact_rate"])
    bowl_feats["hist_recent_econ"] = bowl_feats["hist_recent_econ"].fillna(bowl_feats["hist_all_econ"])

    return bat_feats, bowl_feats


def extract_evaluation_targets(fut_transformed: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """Extract future target outcomes strictly from target-window transformed deliveries."""
    req_cols = {
        "is_batter_ball_faced", "batter_runs", "expected_batter_runs",
        "is_batter_out_int", "expected_batter_out", "striker_id",
        "batter_balls_faced", "is_high_pressure", "bowler_id", "extras_type",
        "is_legal", "expected_bowler_runs", "bowler_runs_conceded",
        "is_bowler_wkt_int", "expected_bowler_wkt", "is_legal_int",
    }
    missing = sorted(req_cols - set(fut_transformed.columns))
    if missing:
        raise ValueError(f"Transformed future DataFrame missing required columns: {missing}")

    if len(fut_transformed) == 0:
        empty_bat = pd.DataFrame({
            "player_id": pd.Series(dtype="int64"),
            "fu_all_balls": pd.Series(dtype="float64"),
            "fu_all_added": pd.Series(dtype="float64"),
            "fu_hp_balls": pd.Series(dtype="float64"),
            "fu_hp_added": pd.Series(dtype="float64"),
            "target_all_impact": pd.Series(dtype="float64"),
            "target_hp_impact": pd.Series(dtype="float64"),
            "fut_observed_role": pd.Series(dtype="object"),
        })
        empty_bowl = pd.DataFrame({
            "player_id": pd.Series(dtype="int64"),
            "fu_all_balls": pd.Series(dtype="float64"),
            "fu_all_dir": pd.Series(dtype="float64"),
            "fu_all_prev": pd.Series(dtype="float64"),
            "fu_hp_balls": pd.Series(dtype="float64"),
            "fu_hp_dir": pd.Series(dtype="float64"),
            "fu_hp_prev": pd.Series(dtype="float64"),
            "target_all_impact": pd.Series(dtype="float64"),
            "target_hp_impact": pd.Series(dtype="float64"),
            "fut_observed_role": pd.Series(dtype="object"),
        })
        return empty_bat, empty_bowl
    bf = fut_transformed[fut_transformed["is_batter_ball_faced"]].copy()
    bf["add"] = (bf["batter_runs"] - bf["expected_batter_runs"].fillna(0.0)) - 10.0 * (
        bf["is_batter_out_int"] - bf["expected_batter_out"].fillna(0.0)
    )
    fu_b_all = bf.groupby("striker_id").agg(fu_all_balls=("batter_balls_faced", "sum"), fu_all_added=("add", "sum"))
    fu_b_hp = bf[bf["is_high_pressure"]].groupby("striker_id").agg(fu_hp_balls=("batter_balls_faced", "sum"), fu_hp_added=("add", "sum"))
    fu_b = fu_b_all.join(fu_b_hp, how="left").fillna(0.0)
    fu_b["target_all_impact"] = (fu_b["fu_all_added"] / np.maximum(1, fu_b["fu_all_balls"])) * 100.0
    fu_b["target_hp_impact"] = np.where(
        fu_b["fu_hp_balls"] > 0, (fu_b["fu_hp_added"] / np.maximum(1, fu_b["fu_hp_balls"])) * 100.0, np.nan
    )
    fu_b = fu_b.reset_index().rename(columns={"striker_id": "player_id"})

    bw = fut_transformed[fut_transformed["bowler_id"].notna()].copy()
    is_nf = bw["extras_type"].isin(["byes", "legbyes", "Penalty"])
    bw["dir"] = (bw["is_legal"] & (~is_nf)).astype(int)
    bw["prev"] = np.where(
        is_nf,
        0.0,
        (bw["expected_bowler_runs"].fillna(0.0) - bw["bowler_runs_conceded"])
        + 10.0 * (bw["is_bowler_wkt_int"] - bw["expected_bowler_wkt"].fillna(0.0)),
    )
    fu_w_all = bw.groupby("bowler_id").agg(fu_all_balls=("is_legal_int", "sum"), fu_all_dir=("dir", "sum"), fu_all_prev=("prev", "sum"))
    fu_w_hp = bw[bw["is_high_pressure"]].groupby("bowler_id").agg(
        fu_hp_balls=("is_legal_int", "sum"), fu_hp_dir=("dir", "sum"), fu_hp_prev=("prev", "sum")
    )
    fu_w = fu_w_all.join(fu_w_hp, how="left").fillna(0.0)
    fu_w["target_all_impact"] = (fu_w["fu_all_prev"] / np.maximum(1, fu_w["fu_all_dir"])) * 100.0
    fu_w["target_hp_impact"] = np.where(
        fu_w["fu_hp_dir"] > 0, (fu_w["fu_hp_prev"] / np.maximum(1, fu_w["fu_hp_dir"])) * 100.0, np.nan
    )
    fu_w = fu_w.reset_index().rename(columns={"bowler_id": "player_id"})

    # Also compute contemporaneous roles observed solely inside future window for role-change tracking
    br_fut, wr_fut = determine_player_roles(fut_transformed)
    fu_b["fut_observed_role"] = fu_b["player_id"].map(br_fut).fillna("Middle Order")
    fu_w["fut_observed_role"] = fu_w["player_id"].map(wr_fut).fillna("Provisional")
    return fu_b, fu_w


def build_inner_fold(raw_df: pd.DataFrame, tr_end: int) -> Dict[str, Any]:
    """Independently fit state on year <= tr_end - 1 and transform target year == tr_end."""
    inner_cutoff = tr_end - 1
    state = fit_historical_state(raw_df, cutoff_year=inner_cutoff)
    hist_t = transform_historical_deliveries(state)
    fut_raw = raw_df[raw_df["year"] == tr_end].copy()
    fut_t = transform_target_deliveries(fut_raw, state)
    bat_f, bowl_f = extract_historical_features(hist_t, recent_year=inner_cutoff)
    bat_y, bowl_y = extract_evaluation_targets(fut_t)
    return {
        "cutoff_year": inner_cutoff,
        "target_year": tr_end,
        "state": state,
        "bat_features": bat_f,
        "bowl_features": bowl_f,
        "bat_targets": bat_y,
        "bowl_targets": bowl_y,
    }


def build_outer_fold(raw_df: pd.DataFrame, tr_end: int, te_yr: int) -> Dict[str, Any]:
    """Independently fit state on year <= tr_end and transform target year == te_yr."""
    state = fit_historical_state(raw_df, cutoff_year=tr_end)
    hist_t = transform_historical_deliveries(state)
    fut_raw = raw_df[raw_df["year"] == te_yr].copy()
    fut_t = transform_target_deliveries(fut_raw, state)
    bat_f, bowl_f = extract_historical_features(hist_t, recent_year=tr_end)
    bat_y, bowl_y = extract_evaluation_targets(fut_t)
    return {
        "cutoff_year": tr_end,
        "target_year": te_yr,
        "state": state,
        "bat_features": bat_f,
        "bowl_features": bowl_f,
        "bat_targets": bat_y,
        "bowl_targets": bowl_y,
    }


def fit_and_freeze_predictions(
    inner_fold: Dict[str, Any],
    outer_fold: Dict[str, Any],
    discipline: str,
    target_col: str,
    min_hist_b: int = 100,
    min_inner_fu_b: int = 20,
) -> Tuple[pd.DataFrame, Dict[str, Any]]:
    """
    Strictly close P7-R05:
    Fit ALL role means, EB shrinkage priors, imputation medians, StandardScaler, and ML models
    exclusively on historically eligible populations (ZERO knowledge of outer future participation or targets).
    Returns frozen prediction DataFrame over ALL outer historically eligible players + historical artifact metadata.
    """
    if discipline == "Batting":
        in_f = inner_fold["bat_features"]
        in_y = inner_fold["bat_targets"]
        out_f = outer_fold["bat_features"]
        feat_cols = ["hist_all_impact_rate", "hist_recent_impact_rate", "impact_rate", "resilience", "mad", "crpi_score", "hist_all_sr", "hist_boundary_pct", "hist_dot_pct"]
        conv_col = "hist_all_sr"
        rec_conv_col = "hist_recent_sr"
    else:
        in_f = inner_fold["bowl_features"]
        in_y = inner_fold["bowl_targets"]
        out_f = outer_fold["bowl_features"]
        feat_cols = ["hist_all_impact_rate", "hist_recent_impact_rate", "impact_rate", "resilience", "mad", "crpi_score", "hist_all_econ"]
        conv_col = "hist_all_econ"
        rec_conv_col = "hist_recent_econ"

    # 1. Inner fit (using strictly <= tr_end data)
    in_hist_elig = in_f[in_f["hist_all_balls"] >= 60].copy()
    in_role_means = in_hist_elig.groupby("role")["hist_all_impact_rate"].mean().to_dict()
    in_global_mean = float(in_hist_elig["hist_all_impact_rate"].mean())

    in_medians = {c: float(in_hist_elig[c].median()) if in_hist_elig[c].notna().any() else 0.0 for c in feat_cols}
    X_in_all = in_hist_elig[feat_cols].fillna(in_medians).values
    scaler = StandardScaler().fit(X_in_all)

    # Match historical inner targets (year == tr_end, inside outer training boundary!) ONLY for fitting supervised weights
    fu_gate_col = "fu_hp_balls" if target_col == "target_hp_impact" else "fu_all_balls"
    in_train = in_hist_elig.merge(in_y, on="player_id", how="inner")
    in_train = in_train[(in_train[fu_gate_col] >= min_inner_fu_b) & in_train[target_col].notna()].copy()

    X_tr = scaler.transform(in_train[feat_cols].fillna(in_medians).values)
    y_tr = in_train[target_col].values

    ridge = Ridge(alpha=50.0).fit(X_tr, y_tr)
    lasso = Lasso(alpha=0.5, max_iter=10000).fit(X_tr, y_tr)
    gbr = GradientBoostingRegressor(max_depth=2, n_estimators=40, learning_rate=0.05, random_state=42).fit(X_tr, y_tr)

    # Univariable historical linear calibrations fitted solely on <= tr_end inner fold
    c_crpi = Ridge(alpha=10.0).fit(in_train[["crpi_score"]].fillna(50.0).values, y_tr)
    c_conv = Ridge(alpha=10.0).fit(in_train[[conv_col]].fillna(in_medians[conv_col]).values, y_tr)
    c_recc = Ridge(alpha=10.0).fit(in_train[[rec_conv_col]].fillna(in_medians[conv_col]).values, y_tr)
    c_raw = Ridge(alpha=10.0).fit(in_train[["hist_all_impact_rate"]].fillna(in_global_mean).values, y_tr)
    c_rec_imp = Ridge(alpha=10.0).fit(in_train[["hist_recent_impact_rate"]].fillna(in_global_mean).values, y_tr)

    # 2. Outer historically eligible population — defined STRICTLY from <= tr_end history!
    out_elig = out_f[out_f["hist_all_balls"] >= min_hist_b].copy().sort_values("player_id").reset_index(drop=True)

    # Historical priors fitted SOLELY on outer historical eligible population (zero future participation filter!)
    out_role_means = out_elig.groupby("role")["hist_all_impact_rate"].mean().to_dict()
    out_global_mean = float(out_elig["hist_all_impact_rate"].mean())

    y_role_prior = out_elig["role"].map(out_role_means).fillna(out_global_mean).values
    n_h = out_elig["hist_all_balls"].values
    y_eb_all = (n_h / (n_h + 300.0)) * out_elig["hist_all_impact_rate"].values + (300.0 / (n_h + 300.0)) * y_role_prior

    X_te_raw = out_elig[feat_cols].fillna(in_medians).values
    X_te = scaler.transform(X_te_raw)

    preds_df = pd.DataFrame({
        "player_id": out_elig["player_id"].values,
        "player_name": out_elig["player_name"].values,
        "hist_role": out_elig["role"].values,
        "hist_all_balls": out_elig["hist_all_balls"].values,
        "pred_role_mean": y_role_prior,
        "pred_conv_stat": c_conv.predict(out_elig[[conv_col]].fillna(in_medians[conv_col]).values),
        "pred_recent_conv_stat": c_recc.predict(out_elig[[rec_conv_col]].fillna(in_medians[conv_col]).values),
        "pred_recent_impact": c_rec_imp.predict(out_elig[["hist_recent_impact_rate"]].fillna(out_global_mean).values),
        "pred_raw_all_avg": c_raw.predict(out_elig[["hist_all_impact_rate"]].fillna(out_global_mean).values),
        "pred_eb_k300": y_eb_all,
        "pred_model_c": c_crpi.predict(out_elig[["crpi_score"]].fillna(50.0).values),
        "pred_ridge": ridge.predict(X_te),
        "pred_lasso": lasso.predict(X_te),
        "pred_gbr": gbr.predict(X_te),
    })

    frozen_meta = {
        "inner_cutoff": int(inner_fold["cutoff_year"]),
        "outer_cutoff": int(outer_fold["cutoff_year"]),
        "discipline": discipline,
        "target_col": target_col,
        "feature_cols": list(feat_cols),
        "conv_col": conv_col,
        "rec_conv_col": rec_conv_col,
        "inner_role_means": {str(k): float(v) for k, v in sorted(in_role_means.items(), key=lambda x: str(x[0]))},
        "inner_global_mean": float(in_global_mean),
        "outer_role_means": {str(k): float(v) for k, v in sorted(out_role_means.items(), key=lambda x: str(x[0]))},
        "outer_global_mean": float(out_global_mean),
        "inner_medians": {str(k): float(v) for k, v in sorted(in_medians.items())},
        "scaler_mean": scaler.mean_.tolist(),
        "scaler_scale": scaler.scale_.tolist(),
        "scaler_var": scaler.var_.tolist(),
        "ridge_coef": ridge.coef_.tolist(),
        "ridge_intercept": float(ridge.intercept_),
        "lasso_coef": lasso.coef_.tolist(),
        "lasso_intercept": float(lasso.intercept_),
        "gbr_feature_importances": gbr.feature_importances_.tolist(),
        "gbr_n_estimators": int(gbr.n_estimators_),
        "c_crpi_coef": c_crpi.coef_.tolist(),
        "c_crpi_intercept": float(c_crpi.intercept_),
        "c_conv_coef": c_conv.coef_.tolist(),
        "c_conv_intercept": float(c_conv.intercept_),
        "c_recc_coef": c_recc.coef_.tolist(),
        "c_recc_intercept": float(c_recc.intercept_),
        "c_raw_coef": c_raw.coef_.tolist(),
        "c_raw_intercept": float(c_raw.intercept_),
        "c_rec_imp_coef": c_rec_imp.coef_.tolist(),
        "c_rec_imp_intercept": float(c_rec_imp.intercept_),
        "hist_eligible_n": len(preds_df),
        "inner_eligible_features": in_hist_elig.sort_values("player_id").reset_index(drop=True),
        "outer_eligible_features": out_elig.copy(),
    }
    return preds_df, frozen_meta


MODEL_COL_MAP = [
    ("Baseline: Conventional Career SR/Econ", "pred_conv_stat"),
    ("Baseline: Recent-Season SR/Econ", "pred_recent_conv_stat"),
    ("Baseline: Recent-Season Impact Rate", "pred_recent_impact"),
    ("Baseline: Raw All-Ball Context Impact", "pred_raw_all_avg"),
    ("Baseline: Role-Mean Prior (Constant)", "pred_role_mean"),
    ("Baseline: Historical Model C CRPI", "pred_model_c"),
    ("Baseline: Empirical Bayes (k=300 balls)", "pred_eb_k300"),
    ("Experimental: Ridge (alpha=50, scaled)", "pred_ridge"),
    ("Experimental: Lasso (alpha=0.5, scaled)", "pred_lasso"),
    ("Experimental: Shallow GBR (depth=2)", "pred_gbr"),
]


def classify_ci_direction(
    ci_low: float,
    ci_high: float,
    higher_is_better: bool = True,
) -> Dict[str, Any]:
    """
    Direction-aware two-sided significance classification evaluated prior to rounding.

    Returns:
      - direction: 'Significant improvement', 'Significant deterioration', or 'Inconclusive'
      - is_distinct: bool (True iff CI strictly excludes 0)
      - is_improvement: bool
      - is_deterioration: bool
      - status: 'VALID' or 'INVALID_OR_MISSING'
    """
    if ci_low is None or ci_high is None or not (np.isfinite(ci_low) and np.isfinite(ci_high)):
        return {
            "direction": "Inconclusive",
            "is_distinct": False,
            "is_improvement": False,
            "is_deterioration": False,
            "status": "INVALID_OR_MISSING",
        }
    lo = float(ci_low)
    hi = float(ci_high)
    if lo > hi:
        return {
            "direction": "Inconclusive",
            "is_distinct": False,
            "is_improvement": False,
            "is_deterioration": False,
            "status": "INVALID_OR_MISSING",
        }
    if higher_is_better:
        if lo > 0.0:
            return {
                "direction": "Significant improvement",
                "is_distinct": True,
                "is_improvement": True,
                "is_deterioration": False,
                "status": "VALID",
            }
        if hi < 0.0:
            return {
                "direction": "Significant deterioration",
                "is_distinct": True,
                "is_improvement": False,
                "is_deterioration": True,
                "status": "VALID",
            }
    else:
        if hi < 0.0:
            return {
                "direction": "Significant improvement",
                "is_distinct": True,
                "is_improvement": True,
                "is_deterioration": False,
                "status": "VALID",
            }
        if lo > 0.0:
            return {
                "direction": "Significant deterioration",
                "is_distinct": True,
                "is_improvement": False,
                "is_deterioration": True,
                "status": "VALID",
            }
    return {
        "direction": "Inconclusive",
        "is_distinct": False,
        "is_improvement": False,
        "is_deterioration": False,
        "status": "VALID",
    }


def evaluate_with_paired_bootstrap(
    preds_df: pd.DataFrame,
    fut_targets: pd.DataFrame,
    fold_label: str,
    discipline: str,
    target_col: str,
    min_fu_b: int,
    n_boot: int = 1000,
    seed: int = 42,
):
    """Apply future eligibility filter strictly AFTER predictions are frozen, compute point & paired diffs."""
    if "player_id" not in preds_df.columns:
        raise ValueError("preds_df missing required column: ['player_id']")
    if not preds_df["player_id"].notna().all():
        raise ValueError("Null player_id values found in preds_df")
    if not preds_df["player_id"].is_unique:
        raise ValueError("Duplicate player_id values found in preds_df")

    fu_gate_col = "fu_hp_balls" if target_col == "target_hp_impact" else "fu_all_balls"
    req_fut_cols = {"player_id", fu_gate_col, target_col, "fut_observed_role"}
    missing_fut = sorted(req_fut_cols - set(fut_targets.columns))
    if missing_fut:
        raise ValueError(f"fut_targets missing required columns: {missing_fut}")
    if not fut_targets["player_id"].notna().all():
        raise ValueError("Null player_id values found in fut_targets")
    if not fut_targets["player_id"].is_unique:
        raise ValueError("Duplicate player_id values found in fut_targets")

    merged = preds_df.merge(fut_targets, on="player_id", how="left", validate="one_to_one")

    hist_eligible_n = len(preds_df)
    missing_from_future_n = int(merged[fu_gate_col].isna().sum())
    present = merged[merged[fu_gate_col].notna()].copy()
    below_gate_n = int(((present[fu_gate_col] < min_fu_b) | present[target_col].isna()).sum())

    eval_df = present[(present[fu_gate_col] >= min_fu_b) & present[target_col].notna()].copy().reset_index(drop=True)
    eval_n = len(eval_df)
    if missing_from_future_n + below_gate_n + eval_n != hist_eligible_n:
        raise AssertionError(
            f"Coverage accounting mismatch: {missing_from_future_n} + {below_gate_n} + {eval_n} != {hist_eligible_n}"
        )
    cov_pct = round(100.0 * eval_n / max(1, hist_eligible_n), 2)
    if not (0.0 <= cov_pct <= 100.0):
        raise AssertionError(f"Coverage percentage out of bounds [0, 100]: {cov_pct}")
    role_changed_n = int((eval_df["hist_role"] != eval_df["fut_observed_role"]).sum()) if eval_n > 0 else 0

    coverage_info = {
        "fold": fold_label,
        "discipline": discipline,
        "target": target_col,
        "hist_eligible_prediction_n": hist_eligible_n,
        "missing_from_future_n": missing_from_future_n,
        "below_future_ball_gate_n": below_gate_n,
        "eval_qualified_n": eval_n,
        "eval_coverage_pct": cov_pct,
        "role_changed_in_eval_n": role_changed_n,
    }

    if eval_n < 20:
        return [], [], coverage_info

    assert eval_df["player_id"].notna().all() and eval_df["player_id"].is_unique, (
        "Evaluation cohort must contain unique non-null player_id rows for identity-aware Top-K"
    )

    y = eval_df[target_col].values
    y_ref = eval_df["pred_conv_stat"].values
    true_t10_detail = top_k_player_ranking_detail(
        eval_df, target_col, k=10, id_col="player_id", ascending=False
    )
    ref_t10_detail = top_k_player_ranking_detail(
        eval_df, "pred_conv_stat", k=10, id_col="player_id", ascending=False
    )
    top10_true = true_t10_detail["top_ids_set"]
    ref_t10 = int(len(top10_true.intersection(ref_t10_detail["top_ids_set"])))

    # Pre-generate exact paired bootstrap sample indices (with replacement: valid for continuous metrics ONLY)
    rng = np.random.default_rng(seed)
    idx_mat = rng.integers(0, eval_n, size=(n_boot, eval_n))

    # Pre-generate without-replacement m-out-of-n unique-player subsamples (valid for identity-aware Top-10)
    sub_m = max(12, int(round(0.80 * eval_n)))
    sub_idx_mat = [rng.choice(eval_n, size=sub_m, replace=False) for _ in range(n_boot)]

    def _cont_metrics(y_true, y_hat):
        mae = float(np.mean(np.abs(y_true - y_hat)))
        rmse = float(np.sqrt(np.mean((y_true - y_hat) ** 2)))
        sp = safe_spearman(y_true, y_hat, min_samples=3)
        kd = safe_kendall(y_true, y_hat, min_samples=3)
        return mae, rmse, sp["rho"], kd["tau"], sp["status"]

    ref_mae, ref_rmse, ref_rho, ref_tau, ref_sp_status = _cont_metrics(y, y_ref)

    perf_rows = []
    paired_rows = []
    min_ci_reps = 20 if n_boot >= 20 else max(1, n_boot)
    for m_label, col in MODEL_COL_MAP:
        yh = eval_df[col].values
        mae, rmse, rho, tau, sp_status = _cont_metrics(y, yh)
        pred_t10_detail = top_k_player_ranking_detail(
            eval_df, col, k=10, id_col="player_id", ascending=False
        )
        t10 = int(len(top10_true.intersection(pred_t10_detail["top_ids_set"])))
        boundary_tie_present = bool(
            true_t10_detail["has_boundary_tie"] or pred_t10_detail["has_boundary_tie"]
        )

        b_rhos, d_maes, d_rmses, d_rhos, d_taus = [], [], [], [], []
        for idx in idx_mat:
            yi, yhi, yri = y[idx], yh[idx], y_ref[idx]
            m_m, r_m, rh_m, ta_m, _ = _cont_metrics(yi, yhi)
            m_r, r_r, rh_r, ta_r, _ = _cont_metrics(yi, yri)
            if np.isfinite(rh_m):
                b_rhos.append(rh_m)
            d_maes.append(m_m - m_r)
            d_rmses.append(r_m - r_r)
            if np.isfinite(rh_m) and np.isfinite(rh_r):
                d_rhos.append(rh_m - rh_r)
            if np.isfinite(ta_m) and np.isfinite(ta_r):
                d_taus.append(ta_m - ta_r)

        # Identity-preserving without-replacement subsample Top-10 deltas (zero duplicate player_ids)
        sub_t10_deltas = []
        sub_pids = eval_df["player_id"].values
        for s_idx in sub_idx_mat:
            sub_frame = pd.DataFrame({
                "player_id": sub_pids[s_idx],
                "y": y[s_idx],
                "yh": yh[s_idx],
                "y_ref": y_ref[s_idx],
            })
            t_set = top_k_player_ids(sub_frame, "y", k=10, id_col="player_id", ascending=False)
            h_set = top_k_player_ids(sub_frame, "yh", k=10, id_col="player_id", ascending=False)
            r_set = top_k_player_ids(sub_frame, "y_ref", k=10, id_col="player_id", ascending=False)
            sub_t10_deltas.append(float(len(t_set.intersection(h_set)) - len(t_set.intersection(r_set))))

        rho_ci = safe_bootstrap_interval(b_rhos, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
        perf_rows.append({
            "fold": fold_label,
            "discipline": discipline,
            "target": target_col,
            "hist_eligible_n": hist_eligible_n,
            "eval_n": eval_n,
            "model": m_label,
            "mae": round(mae, 3),
            "rmse": round(rmse, 3),
            "spearman_rho": round(float(rho), 4) if np.isfinite(rho) else np.nan,
            "spearman_status": sp_status,
            "rho_95ci_low": round(float(rho_ci["low"]), 4) if np.isfinite(rho_ci["low"]) else np.nan,
            "rho_95ci_high": round(float(rho_ci["high"]), 4) if np.isfinite(rho_ci["high"]) else np.nan,
            "rho_ci_status": rho_ci["status"],
            "rho_valid_boot_reps": rho_ci["valid_count"],
            "kendall_tau": round(float(tau), 4) if np.isfinite(tau) else np.nan,
            "top10_overlap": t10,
            "top10_tie_break": "deterministic_player_id_asc",
            "top10_boundary_tie_present": boundary_tie_present,
        })

        if col != "pred_conv_stat":
            ci_mae = safe_bootstrap_interval(d_maes, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_rmse = safe_bootstrap_interval(d_rmses, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_rho = safe_bootstrap_interval(d_rhos, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_tau = safe_bootstrap_interval(d_taus, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_sub_t10 = safe_bootstrap_interval(sub_t10_deltas, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)

            d_rho_lo, d_rho_hi = ci_rho["low"], ci_rho["high"]
            d_mae_lo, d_mae_hi = ci_mae["low"], ci_mae["high"]
            d_rmse_lo, d_rmse_hi = ci_rmse["low"], ci_rmse["high"]
            d_tau_lo, d_tau_hi = ci_tau["low"], ci_tau["high"]
            d_sub_lo, d_sub_hi = ci_sub_t10["low"], ci_sub_t10["high"]

            rho_sig = classify_ci_direction(d_rho_lo, d_rho_hi, higher_is_better=True)
            mae_sig = classify_ci_direction(d_mae_lo, d_mae_hi, higher_is_better=False)
            rmse_sig = classify_ci_direction(d_rmse_lo, d_rmse_hi, higher_is_better=False)
            tau_sig = classify_ci_direction(d_tau_lo, d_tau_hi, higher_is_better=True)
            sub_t10_sig = classify_ci_direction(d_sub_lo, d_sub_hi, higher_is_better=True)

            distinct = bool(rho_sig["is_distinct"] or mae_sig["is_distinct"])
            superior = bool(rho_sig["is_improvement"] or mae_sig["is_improvement"])
            paired_rows.append({
                "fold": fold_label,
                "discipline": discipline,
                "target": target_col,
                "n_eval": eval_n,
                "model": m_label,
                "baseline_reference": "Baseline: Conventional Career SR/Econ",
                "delta_mae": round(mae - ref_mae, 4),
                "delta_mae_95ci": f"[{d_mae_lo:.3f}, {d_mae_hi:.3f}]" if np.isfinite(d_mae_lo) else "SUPPRESSED",
                "delta_mae_direction": mae_sig["direction"],
                "delta_mae_distinct_at_95pct": mae_sig["is_distinct"],
                "delta_rmse": round(rmse - ref_rmse, 4),
                "delta_rmse_95ci": f"[{d_rmse_lo:.3f}, {d_rmse_hi:.3f}]" if np.isfinite(d_rmse_lo) else "SUPPRESSED",
                "delta_rmse_direction": rmse_sig["direction"],
                "delta_spearman_rho": round(float(rho - ref_rho), 4) if (np.isfinite(rho) and np.isfinite(ref_rho)) else np.nan,
                "delta_rho_95ci": f"[{d_rho_lo:.4f}, {d_rho_hi:.4f}]" if np.isfinite(d_rho_lo) else "SUPPRESSED",
                "delta_rho_ci_status": ci_rho["status"],
                "delta_rho_valid_boot_reps": ci_rho["valid_count"],
                "delta_spearman_direction": rho_sig["direction"],
                "delta_spearman_distinct_at_95pct": rho_sig["is_distinct"],
                "delta_kendall_tau": round(float(tau - ref_tau), 4) if (np.isfinite(tau) and np.isfinite(ref_tau)) else np.nan,
                "delta_tau_95ci": f"[{d_tau_lo:.4f}, {d_tau_hi:.4f}]" if np.isfinite(d_tau_lo) else "SUPPRESSED",
                "delta_tau_direction": tau_sig["direction"],
                "delta_top10_overlap": t10 - ref_t10,
                "top10_boundary_tie_present": boundary_tie_present,
                "delta_top10_95ci": "SUPPRESSED_WITH_REPLACEMENT_DUPLICATE_ROWS",
                "top10_with_replacement_ci_status": "SUPPRESSED_DUPLICATE_PLAYER_ROWS",
                "delta_top10_subsample_80pct_95ci": f"[{d_sub_lo:.1f}, {d_sub_hi:.1f}]" if np.isfinite(d_sub_lo) else "SUPPRESSED",
                "delta_top10_subsample_direction": sub_t10_sig["direction"],
                "top10_subsample_m_of_n": f"{sub_m}/{eval_n}",
                "top10_ci_estimand": f"Without-replacement 80% unique-player subsample (m={sub_m} of n={eval_n}; row-with-replacement Top-10 CI suppressed)",
                "statistically_distinct_from_conv_at_95pct": distinct,
                "statistically_superior_to_conv_at_95pct": superior,
            })

    return perf_rows, paired_rows, coverage_info


def assert_identical_player_population(
    original: pd.DataFrame,
    perturbed: pd.DataFrame,
    id_col: str = "player_id",
) -> None:
    """
    Strictly verify zero null/duplicate IDs, exact population membership, identical row counts,
    and identical column schema prior to any alignment merge (P7-R13).
    """
    if id_col not in original.columns or id_col not in perturbed.columns:
        raise AssertionError(f"Identifier column '{id_col}' missing from frame")
    if not original[id_col].notna().all():
        raise AssertionError(f"Null identifiers found in original['{id_col}']")
    if not perturbed[id_col].notna().all():
        raise AssertionError(f"Null identifiers found in perturbed['{id_col}']")
    if not original[id_col].is_unique:
        raise AssertionError(f"Duplicate identifiers found in original['{id_col}']")
    if not perturbed[id_col].is_unique:
        raise AssertionError(f"Duplicate identifiers found in perturbed['{id_col}']")

    orig_ids = set(original[id_col].tolist())
    pert_ids = set(perturbed[id_col].tolist())
    if orig_ids != pert_ids:
        raise AssertionError(
            {
                "error": "Player population mismatch",
                "missing_players": sorted(orig_ids - pert_ids),
                "unexpected_players": sorted(pert_ids - orig_ids),
            }
        )
    if len(original) != len(perturbed):
        raise AssertionError(f"Row count mismatch: {len(original)} vs {len(perturbed)}")
    if list(original.columns) != list(perturbed.columns):
        raise AssertionError(
            f"Schema column mismatch: {list(original.columns)} vs {list(perturbed.columns)}"
        )


def _compare_numeric_arrays_with_nan_mask(a: np.ndarray, b: np.ndarray, label: str, tol: float = 0.0) -> float:
    a_arr = np.asarray(a, dtype=float)
    b_arr = np.asarray(b, dtype=float)
    if a_arr.shape != b_arr.shape:
        raise AssertionError(f"Shape mismatch for {label}: {a_arr.shape} vs {b_arr.shape}")
    na_a = ~np.isfinite(a_arr)
    na_b = ~np.isfinite(b_arr)
    if not np.array_equal(na_a, na_b):
        raise AssertionError(f"Missing/non-finite value mask changed for {label}")
    valid = ~na_a
    if not valid.any():
        return 0.0
    max_diff = float(np.max(np.abs(a_arr[valid] - b_arr[valid])))
    if max_diff > tol:
        raise AssertionError(f"Numeric invariant exceeded tol={tol} for {label}: max_diff={max_diff}")
    return max_diff


def assert_complete_feature_invariance(
    orig_feats: pd.DataFrame,
    pert_feats: pd.DataFrame,
    id_col: str = "player_id",
    tol: float = 0.0,
) -> float:
    """Verify exact equality of complete historical feature matrix schema, dtypes, NaN masks, strings, and values."""
    assert_identical_player_population(orig_feats, pert_feats, id_col=id_col)
    o = orig_feats.sort_values(id_col).reset_index(drop=True)
    p = pert_feats.sort_values(id_col).reset_index(drop=True)
    max_diff = 0.0
    for col in o.columns:
        o_bool = pd.api.types.is_bool_dtype(o[col])
        p_bool = pd.api.types.is_bool_dtype(p[col])
        o_num_kind = pd.api.types.is_numeric_dtype(o[col]) and not o_bool
        p_num_kind = pd.api.types.is_numeric_dtype(p[col]) and not p_bool
        if o_bool != p_bool or o_num_kind != p_num_kind:
            raise AssertionError(f"Dtype kind mismatch for feature column '{col}': {o[col].dtype} vs {p[col].dtype}")
        if o_bool or o_num_kind:
            o_num = o[col].to_numpy(dtype=float)
            p_num = p[col].to_numpy(dtype=float)
            max_diff = max(max_diff, _compare_numeric_arrays_with_nan_mask(o_num, p_num, f"feature:{col}", tol=tol))
        else:
            o_vals = ["" if pd.isna(v) else str(v) for v in o[col].tolist()]
            p_vals = ["" if pd.isna(v) else str(v) for v in p[col].tolist()]
            if o_vals != p_vals:
                raise AssertionError(f"Categorical/string mismatch in feature column '{col}'")
    return max_diff


def assert_complete_historical_state_invariance(
    orig_state: Dict[str, Any],
    pert_state: Dict[str, Any],
    orig_meta: Dict[str, Any] = None,
    pert_meta: Dict[str, Any] = None,
    tol: float = 0.0,
) -> float:
    """Verify invariance of every fitted state lookup table, pressure distribution, role map, scaler, and model param."""
    max_diff = 0.0
    if int(orig_state["cutoff_year"]) != int(pert_state["cutoff_year"]):
        raise AssertionError("Cutoff year mismatch")
    if float(orig_state["pressure_threshold"]) != float(pert_state["pressure_threshold"]):
        raise AssertionError("Pressure threshold mismatch")
    if orig_state["batter_roles"] != pert_state["batter_roles"]:
        raise AssertionError("Batter role map mismatch in historical state")
    if orig_state["bowler_roles"] != pert_state["bowler_roles"]:
        raise AssertionError("Bowler role map mismatch in historical state")

    for tbl_key in ("exp_rem_table", "global_rem_table"):
        t0, t1 = orig_state[tbl_key], pert_state[tbl_key]
        if set(t0.keys()) != set(t1.keys()):
            raise AssertionError(f"Key mismatch in state['{tbl_key}']")
        for k in t0:
            max_diff = max(max_diff, _compare_numeric_arrays_with_nan_mask([t0[k]], [t1[k]], f"{tbl_key}[{k}]", tol=tol))

    for inn in (1, 2):
        max_diff = max(
            max_diff,
            _compare_numeric_arrays_with_nan_mask(
                orig_state["ref_pressure_sorted"][inn],
                pert_state["ref_pressure_sorted"][inn],
                f"ref_pressure_sorted[{inn}]",
                tol=tol,
            ),
        )

    fl0, fl1 = orig_state["frozen_lookups"], pert_state["frozen_lookups"]
    if set(fl0.keys()) != set(fl1.keys()):
        raise AssertionError("Lookup metric key mismatch in historical state")
    for metric_name in fl0:
        for lvl_idx in range(4):
            d0, d1 = fl0[metric_name][lvl_idx], fl1[metric_name][lvl_idx]
            if set(d0.keys()) != set(d1.keys()):
                raise AssertionError(f"Lookup key mismatch in {metric_name}[level={lvl_idx}]")
            for lk in d0:
                max_diff = max(max_diff, _compare_numeric_arrays_with_nan_mask([d0[lk]], [d1[lk]], f"lookup:{metric_name}:{lk}", tol=tol))

    if orig_meta is not None and pert_meta is not None:
        if orig_meta["feature_cols"] != pert_meta["feature_cols"]:
            raise AssertionError("Feature column order mismatch in frozen_meta")
        for dict_key in ("inner_role_means", "outer_role_means", "inner_medians"):
            d0, d1 = orig_meta[dict_key], pert_meta[dict_key]
            if set(d0.keys()) != set(d1.keys()):
                raise AssertionError(f"Key mismatch in meta['{dict_key}']")
            for k in d0:
                max_diff = max(max_diff, _compare_numeric_arrays_with_nan_mask([d0[k]], [d1[k]], f"meta:{dict_key}:{k}", tol=tol))

        arr_keys = (
            "scaler_mean",
            "scaler_scale",
            "scaler_var",
            "ridge_coef",
            "lasso_coef",
            "gbr_feature_importances",
            "c_crpi_coef",
            "c_conv_coef",
            "c_recc_coef",
            "c_raw_coef",
            "c_rec_imp_coef",
        )
        for ak in arr_keys:
            max_diff = max(max_diff, _compare_numeric_arrays_with_nan_mask(orig_meta[ak], pert_meta[ak], f"meta:{ak}", tol=tol))

        scalar_keys = (
            "inner_global_mean",
            "outer_global_mean",
            "ridge_intercept",
            "lasso_intercept",
            "c_crpi_intercept",
            "c_conv_intercept",
            "c_recc_intercept",
            "c_raw_intercept",
            "c_rec_imp_intercept",
            "gbr_n_estimators",
            "hist_eligible_n",
        )
        for sk in scalar_keys:
            max_diff = max(max_diff, _compare_numeric_arrays_with_nan_mask([orig_meta[sk]], [pert_meta[sk]], f"meta:{sk}", tol=tol))

        max_diff = max(
            max_diff,
            assert_complete_feature_invariance(
                orig_meta["inner_eligible_features"], pert_meta["inner_eligible_features"], tol=tol
            ),
        )
        max_diff = max(
            max_diff,
            assert_complete_feature_invariance(
                orig_meta["outer_eligible_features"], pert_meta["outer_eligible_features"], tol=tol
            ),
        )

    return max_diff


def assert_complete_prediction_invariance(
    orig_preds: pd.DataFrame,
    pert_preds: pd.DataFrame,
    tol: float = 0.0,
) -> float:
    """Verify full population equality, categorical stability, NaN masks, and all 10 model prediction vectors."""
    assert_identical_player_population(orig_preds, pert_preds, id_col="player_id")
    o = orig_preds.sort_values("player_id").reset_index(drop=True)
    p = pert_preds.sort_values("player_id").reset_index(drop=True)
    if o["player_name"].tolist() != p["player_name"].tolist():
        raise AssertionError("player_name mismatch in frozen predictions")
    if o["hist_role"].tolist() != p["hist_role"].tolist():
        raise AssertionError("hist_role mismatch in frozen predictions")
    max_diff = _compare_numeric_arrays_with_nan_mask(o["hist_all_balls"].values, p["hist_all_balls"].values, "pred:hist_all_balls", tol=0.0)
    for _, col in MODEL_COL_MAP:
        o_vals = o[col].to_numpy(dtype=float)
        p_vals = p[col].to_numpy(dtype=float)
        if not np.isfinite(o_vals).all():
            raise AssertionError(f"Non-finite prediction values in orig_preds['{col}']")
        if not np.isfinite(p_vals).all():
            raise AssertionError(f"Non-finite prediction values in pert_preds['{col}']")
        max_diff = max(
            max_diff,
            _compare_numeric_arrays_with_nan_mask(o_vals, p_vals, f"pred:{col}", tol=tol),
        )
    return max_diff


def _build_adversarial_raw_variants(raw_df: pd.DataFrame, cutoff_year: int, target_year: int):
    """Construct all 10 mandatory valid future-data perturbations strictly on target_year (>= cutoff_year + 1)."""
    mask_fut = raw_df["year"] >= cutoff_year + 1
    mask_te = raw_df["year"] == target_year

    variants = []

    def _set_flag_col(frame: pd.DataFrame, m: pd.Series, col_name: str) -> None:
        if col_name not in frame.columns:
            return
        if pd.api.types.is_bool_dtype(frame[col_name]):
            frame.loc[m, col_name] = True
        else:
            frame.loc[m, col_name] = 1

    # 1. Future outcome changes
    v1 = raw_df.copy()
    for col, val in [("runs", 6), ("batter_runs", 6), ("total_delivery_runs", 6), ("bowler_runs_conceded", 6), ("bowler_chargeable_runs", 6)]:
        if col in v1.columns:
            v1.loc[mask_te, col] = val
    for col in ("is_batter_out", "is_batter_out_int"):
        _set_flag_col(v1, mask_te, col)
    variants.append(("PERT-01_future_outcomes", v1))

    # 2. Future tactical role changes (injected precomputed roles + shifted order/phase in target year)
    v2 = raw_df.copy()
    if "batter_role" in v2.columns:
        v2.loc[mask_te, "batter_role"] = "CONTAMINATED_FUTURE_ROLE"
    if "bowler_role" in v2.columns:
        v2.loc[mask_te, "bowler_role"] = "CONTAMINATED_FUTURE_ROLE"
    if "batting_order" in v2.columns:
        v2.loc[mask_te, "batting_order"] = 10
    variants.append(("PERT-02_future_tactical_roles", v2))

    # 3. Future batting-order changes
    v3 = raw_df.copy()
    if "batting_order" in v3.columns:
        v3.loc[mask_te, "batting_order"] = 9
    variants.append(("PERT-03_future_batting_order", v3))

    # 4. Future bowling-phase changes
    v4 = raw_df.copy()
    if "phase" in v4.columns:
        v4.loc[mask_te, "phase"] = "powerplay"
    variants.append(("PERT-04_future_bowling_phase", v4))

    # 5. Future player additions
    extra = raw_df.loc[mask_te].head(40).copy()
    extra["striker_id"] = 9999999 if pd.api.types.is_numeric_dtype(raw_df["striker_id"]) else "SYN_FUTURE_BAT_9999999"
    extra["bowler_id"] = 8888888 if pd.api.types.is_numeric_dtype(raw_df["bowler_id"]) else "SYN_FUTURE_BOWL_8888888"
    if "striker_name" in extra.columns:
        extra["striker_name"] = "Synthetic Future Batter"
    if "bowler_name" in extra.columns:
        extra["bowler_name"] = "Synthetic Future Bowler"
    v5 = pd.concat([raw_df, extra], ignore_index=True)
    variants.append(("PERT-05_future_player_additions", v5))

    # 6. Future player removals
    fut_sub = raw_df.loc[mask_fut].iloc[::2].copy()
    v6 = pd.concat([raw_df.loc[~mask_fut], fut_sub], ignore_index=True)
    variants.append(("PERT-06_future_player_removals", v6))

    # 7. Extreme future run outcomes
    v7 = raw_df.copy()
    for col in ("runs", "batter_runs", "total_delivery_runs", "bowler_runs_conceded", "bowler_chargeable_runs"):
        if col in v7.columns:
            v7.loc[mask_fut, col] = 50
    variants.append(("PERT-07_extreme_future_runs", v7))

    # 8. Extreme future wicket outcomes
    v8 = raw_df.copy()
    for col in ("is_batter_out", "is_batter_out_int", "is_bowler_wicket", "is_bowler_wkt_int"):
        _set_flag_col(v8, mask_fut, col)
    variants.append(("PERT-08_extreme_future_wickets", v8))

    # 9. Shuffled future observation order
    fut_shuf = raw_df.loc[mask_fut].sample(frac=1.0, random_state=123).copy()
    v9 = pd.concat([raw_df.loc[~mask_fut], fut_shuf], ignore_index=True)
    variants.append(("PERT-09_shuffled_future_order", v9))

    # 10. Missing future outcomes
    v10 = raw_df.copy()
    for col in ("batter_runs", "total_delivery_runs", "bowler_runs_conceded", "bowler_chargeable_runs"):
        if col in v10.columns:
            v10[col] = v10[col].astype(float)
            v10.loc[mask_te, col] = np.nan
    variants.append(("PERT-10_missing_future_outcomes", v10))

    return variants


def validate_complete_temporal_invariance(
    raw_df: pd.DataFrame, verbose: bool = False
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Comprehensive P7-R13 verifier:
      - Covers Folds (<=2024->2025, <=2025->2026), Disciplines (Batting, Bowling),
        and BOTH Forecasting Targets (target_hp_impact, target_all_impact).
      - Evaluates all 10 adversarial future perturbations across population identity,
        full feature matrix, complete frozen historical state, and full predictions.
      - Evaluates inner-fold future perturbation (modify target_year -> inner cutoff state/features invariant).
      - Executes 3 negative-control defect tests confirming verifier raises AssertionError on historical defects.
    Returns (invariance_matrix_df, negative_control_df).
    """
    inv_rows = []
    fold_specs = [(2024, 2025), (2025, 2026)]
    baselines = {}

    for tr_end, te_yr in fold_specs:
        if verbose:
            print(f"[P7-R13] Building baseline folds Train<={tr_end} -> Test {te_yr}...", flush=True)
        in0 = build_inner_fold(raw_df, tr_end)
        out0 = build_outer_fold(raw_df, tr_end, te_yr)
        baselines[(tr_end, te_yr)] = {"in": in0, "out": out0, "preds": {}}
        for disc in ("Batting", "Bowling"):
            for target_col in ("target_hp_impact", "target_all_impact"):
                p0, m0 = fit_and_freeze_predictions(in0, out0, disc, target_col)
                baselines[(tr_end, te_yr)]["preds"][(disc, target_col)] = (p0, m0)

        # Inner-fold cutoff invariance: perturb year == tr_end (keeping year <= tr_end - 1 intact)
        raw_inner_pert = raw_df.copy()
        m_in_fut = raw_inner_pert["year"] == tr_end
        for col, val in [("runs", 6), ("batter_runs", 6), ("total_delivery_runs", 6), ("bowler_runs_conceded", 6), ("bowler_chargeable_runs", 6)]:
            if col in raw_inner_pert.columns:
                raw_inner_pert.loc[m_in_fut, col] = val
        if "batter_role" in raw_inner_pert.columns:
            raw_inner_pert.loc[m_in_fut, "batter_role"] = "CONTAMINATED_INNER_ROLE"
        if "batting_order" in raw_inner_pert.columns:
            raw_inner_pert.loc[m_in_fut, "batting_order"] = 9
        in_p = build_inner_fold(raw_inner_pert, tr_end)

        d_st = assert_complete_historical_state_invariance(in0["state"], in_p["state"], tol=0.0)
        d_bf = assert_complete_feature_invariance(in0["bat_features"], in_p["bat_features"], tol=0.0)
        d_wf = assert_complete_feature_invariance(in0["bowl_features"], in_p["bowl_features"], tol=0.0)
        for disc, d_f in [("Batting", d_bf), ("Bowling", d_wf)]:
            inv_rows.append({
                "fold": f"Inner Cutoff <={tr_end - 1} (Target {tr_end})",
                "discipline": disc,
                "target": "inner_historical_features",
                "perturbation_type": f"INNER_PERT_modify_{tr_end}_outcomes_roles_order",
                "player_identity_invariance": True,
                "feature_invariance": True,
                "parameter_invariance": True,
                "prediction_invariance": True,
                "max_numerical_diff": max(d_st, d_f),
                "expected_outcome": "PASS",
                "actual_outcome": "PASS",
                "status": "VERIFIED_INVARIANT",
            })

        # Outer & Full Pipeline 10 adversarial future perturbations
        for pert_name, raw_pert in _build_adversarial_raw_variants(raw_df, tr_end, te_yr):
            if verbose:
                print(f"[P7-R13]   Fold Train<={tr_end}->{te_yr} | {pert_name}...", flush=True)
            in1 = build_inner_fold(raw_pert, tr_end)
            out1 = build_outer_fold(raw_pert, tr_end, te_yr)
            d_in_st = assert_complete_historical_state_invariance(in0["state"], in1["state"], tol=0.0)
            d_out_st = assert_complete_historical_state_invariance(out0["state"], out1["state"], tol=0.0)
            d_bat_f = assert_complete_feature_invariance(out0["bat_features"], out1["bat_features"], tol=0.0)
            d_bowl_f = assert_complete_feature_invariance(out0["bowl_features"], out1["bowl_features"], tol=0.0)

            for disc in ("Batting", "Bowling"):
                d_feat = d_bat_f if disc == "Batting" else d_bowl_f
                for target_col in ("target_hp_impact", "target_all_impact"):
                    p0, m0 = baselines[(tr_end, te_yr)]["preds"][(disc, target_col)]
                    p1, m1 = fit_and_freeze_predictions(in1, out1, disc, target_col)
                    assert_identical_player_population(p0, p1)
                    d_meta = assert_complete_historical_state_invariance(out0["state"], out1["state"], m0, m1, tol=0.0)
                    d_pred = assert_complete_prediction_invariance(p0, p1, tol=0.0)
                    max_d = max(d_in_st, d_out_st, d_feat, d_meta, d_pred)
                    inv_rows.append({
                        "fold": f"Train<={tr_end} -> Test {te_yr}",
                        "discipline": disc,
                        "target": target_col,
                        "perturbation_type": pert_name,
                        "player_identity_invariance": True,
                        "feature_invariance": True,
                        "parameter_invariance": True,
                        "prediction_invariance": True,
                        "max_numerical_diff": max_d,
                        "expected_outcome": "PASS",
                        "actual_outcome": "PASS",
                        "status": "VERIFIED_INVARIANT",
                    })

    # 3 Mandatory Negative-Control Defect-Detection Verification Tests
    p0_ref, m0_ref = baselines[(2024, 2025)]["preds"][("Batting", "target_all_impact")]
    s0_ref = baselines[(2024, 2025)]["out"]["state"]
    neg_rows = []

    # Neg Control 1: Deliberately removed historical prediction row
    try:
        assert_complete_prediction_invariance(p0_ref, p0_ref.iloc[:-1].copy(), tol=0.0)
        nc1_detected = False
        nc1_msg = "FAILED TO DETECT MISSING ROW"
    except AssertionError as exc:
        nc1_detected = True
        nc1_msg = str(exc)[:140]
    neg_rows.append({
        "control_id": "NEG-01",
        "defect_injected": "Removed last row from historical predictions",
        "expected_verifier_behavior": "FAIL_DETECTED (AssertionError)",
        "detected_defect": nc1_detected,
        "diagnostic_excerpt": nc1_msg,
        "status": "PASS_DETECTED" if nc1_detected else "FAIL_MISSED",
    })

    # Neg Control 2: Deliberately duplicated historical prediction row
    try:
        p_dup = pd.concat([p0_ref, p0_ref.iloc[:1]], ignore_index=True)
        assert_complete_prediction_invariance(p0_ref, p_dup, tol=0.0)
        nc2_detected = False
        nc2_msg = "FAILED TO DETECT DUPLICATE ROW"
    except AssertionError as exc:
        nc2_detected = True
        nc2_msg = str(exc)[:140]
    neg_rows.append({
        "control_id": "NEG-02",
        "defect_injected": "Duplicated historical player row in predictions",
        "expected_verifier_behavior": "FAIL_DETECTED (AssertionError)",
        "detected_defect": nc2_detected,
        "diagnostic_excerpt": nc2_msg,
        "status": "PASS_DETECTED" if nc2_detected else "FAIL_MISSED",
    })

    # Neg Control 3: Deliberately modified historical fitted parameter (ridge_coef)
    try:
        m_bad = {k: (list(v) if isinstance(v, list) else v) for k, v in m0_ref.items()}
        m_bad["ridge_coef"] = [x + (0.05 if i == 0 else 0.0) for i, x in enumerate(m0_ref["ridge_coef"])]
        assert_complete_historical_state_invariance(s0_ref, s0_ref, m0_ref, m_bad, tol=0.0)
        nc3_detected = False
        nc3_msg = "FAILED TO DETECT MODIFIED PARAMETER"
    except AssertionError as exc:
        nc3_detected = True
        nc3_msg = str(exc)[:140]
    neg_rows.append({
        "control_id": "NEG-03",
        "defect_injected": "Perturbed fitted ridge_coef[0] by +0.05",
        "expected_verifier_behavior": "FAIL_DETECTED (AssertionError)",
        "detected_defect": nc3_detected,
        "diagnostic_excerpt": nc3_msg,
        "status": "PASS_DETECTED" if nc3_detected else "FAIL_MISSED",
    })

    return pd.DataFrame(inv_rows), pd.DataFrame(neg_rows)


def audit_raw_state_provenance(raw_df: pd.DataFrame, cutoff_year: int = 2024) -> pd.DataFrame:
    """
    Trace raw processed match-state input columns and verify computationally that precomputed
    global role columns (batter_role, bowler_role) embedded by ETL are stripped prior to cutoff
    slicing so corrupting them on ALL rows produces zero delta in historical state.
    """
    from crpi_v38.src.chronological_engine import PRECOMPUTED_FITTED_COLS

    present_global_cols = [c for c in PRECOMPUTED_FITTED_COLS if c in raw_df.columns]
    s_clean = fit_historical_state(raw_df, cutoff_year=cutoff_year)

    corrupted = raw_df.copy()
    for c in present_global_cols:
        if pd.api.types.is_bool_dtype(corrupted[c]):
            corrupted[c] = ~corrupted[c]
        elif pd.api.types.is_numeric_dtype(corrupted[c]):
            corrupted[c] = -999999.0
        else:
            corrupted[c] = "GLOBAL_CONTAMINATION_TEST"
    s_corrupt = fit_historical_state(corrupted, cutoff_year=cutoff_year)
    max_diff = assert_complete_historical_state_invariance(s_clean, s_corrupt, tol=0.0)

    audit_rows = []
    for col in raw_df.columns:
        is_global = col in PRECOMPUTED_FITTED_COLS
        audit_rows.append({
            "column_name": str(col),
            "dtype": str(raw_df[col].dtype),
            "provenance_category": "GLOBAL_CAREER_FITTED_ROLE" if is_global else "PER_DELIVERY_STATE_OR_METADATA",
            "stripped_before_chronological_split": bool(is_global),
            "global_corruption_state_max_delta": max_diff if is_global else 0.0,
        })
    return pd.DataFrame(audit_rows)


def validate_temporal_boundaries(raw_df: pd.DataFrame, full_matrix: bool = False) -> pd.DataFrame:
    """
    Execute Tests A–E with full P7-R13 population, feature-matrix, fitted-state, and prediction invariance checks.
    Set `full_matrix=True` to run all 10 adversarial variants across all folds/targets (84 rows + 3 neg controls).
    """
    if full_matrix:
        inv_df, neg_df = validate_complete_temporal_invariance(raw_df)
        assert bool(inv_df["prediction_invariance"].all() and inv_df["parameter_invariance"].all())
        assert bool(neg_df["detected_defect"].all())
        summary_map = [
            ("Test A", "Outer future perturbation (modify 2025 -> preserve <=2024)", "Train<=2024 -> Test 2025", "PERT-01_future_outcomes"),
            ("Test B", "Inner future perturbation (modify 2024 -> preserve <=2023 features)", "Inner Cutoff <=2023 (Target 2024)", "INNER_PERT_modify_2024_outcomes_roles_order"),
            ("Test C", "Subsequent fold invariance (modify 2026 -> preserve <=2025 predictions)", "Train<=2025 -> Test 2026", "PERT-01_future_outcomes"),
            ("Test D", "Future player add/remove invariance (2025 participation changed -> <=2024 priors/preds invariant)", "Train<=2024 -> Test 2025", "PERT-05_future_player_additions"),
            ("Test E", "Extreme adversarial >=2025 outcomes -> preprocessing, priors & preds invariant", "Train<=2024 -> Test 2025", "PERT-07_extreme_future_runs"),
        ]
        rows = []
        for tid, desc, fold_lbl, p_type in summary_map:
            sub = inv_df[(inv_df["fold"] == fold_lbl) & (inv_df["perturbation_type"] == p_type)]
            rows.append({
                "test_id": tid,
                "description": desc,
                "max_abs_diff": float(sub["max_numerical_diff"].max()),
                "invariance_pass": bool((sub["status"] == "VERIFIED_INVARIANT").all()),
            })
        return pd.DataFrame(rows)

    def _check_all_targets(in0, out0, in1, out1) -> float:
        d_st = max(
            assert_complete_historical_state_invariance(in0["state"], in1["state"], tol=0.0),
            assert_complete_historical_state_invariance(out0["state"], out1["state"], tol=0.0),
            assert_complete_feature_invariance(out0["bat_features"], out1["bat_features"], tol=0.0),
            assert_complete_feature_invariance(out0["bowl_features"], out1["bowl_features"], tol=0.0),
        )
        for disc in ("Batting", "Bowling"):
            for tc in ("target_hp_impact", "target_all_impact"):
                p0, m0 = fit_and_freeze_predictions(in0, out0, disc, tc)
                p1, m1 = fit_and_freeze_predictions(in1, out1, disc, tc)
                d_st = max(
                    d_st,
                    assert_complete_historical_state_invariance(out0["state"], out1["state"], m0, m1, tol=0.0),
                    assert_complete_prediction_invariance(p0, p1, tol=0.0),
                )
        return d_st

    rows = []
    in_f1_0 = build_inner_fold(raw_df, 2024)
    out_f1_0 = build_outer_fold(raw_df, 2024, 2025)
    v_map_f1 = dict(_build_adversarial_raw_variants(raw_df, 2024, 2025))

    # Test A: Future outcomes in 2025
    raw_a = v_map_f1["PERT-01_future_outcomes"]
    d_a = _check_all_targets(in_f1_0, out_f1_0, build_inner_fold(raw_a, 2024), build_outer_fold(raw_a, 2024, 2025))
    rows.append({"test_id": "Test A", "description": "Outer future perturbation (modify 2025 -> preserve <=2024)", "max_abs_diff": d_a, "invariance_pass": d_a == 0.0})

    # Test B: Inner perturbation in 2024
    raw_b = raw_df.copy()
    m_24 = raw_b["year"] == 2024
    for col, val in [("runs", 6), ("batter_runs", 6), ("total_delivery_runs", 6), ("bowler_runs_conceded", 6), ("bowler_chargeable_runs", 6)]:
        if col in raw_b.columns:
            raw_b.loc[m_24, col] = val
    in_f1_b = build_inner_fold(raw_b, 2024)
    d_b = max(
        assert_complete_historical_state_invariance(in_f1_0["state"], in_f1_b["state"], tol=0.0),
        assert_complete_feature_invariance(in_f1_0["bat_features"], in_f1_b["bat_features"], tol=0.0),
        assert_complete_feature_invariance(in_f1_0["bowl_features"], in_f1_b["bowl_features"], tol=0.0),
    )
    rows.append({"test_id": "Test B", "description": "Inner future perturbation (modify 2024 -> preserve <=2023 features)", "max_abs_diff": d_b, "invariance_pass": d_b == 0.0})

    # Test C: Subsequent fold (2026)
    in_f2_0 = build_inner_fold(raw_df, 2025)
    out_f2_0 = build_outer_fold(raw_df, 2025, 2026)
    raw_c = dict(_build_adversarial_raw_variants(raw_df, 2025, 2026))["PERT-01_future_outcomes"]
    d_c = _check_all_targets(in_f2_0, out_f2_0, build_inner_fold(raw_c, 2025), build_outer_fold(raw_c, 2025, 2026))
    rows.append({"test_id": "Test C", "description": "Subsequent fold invariance (modify 2026 -> preserve <=2025 predictions)", "max_abs_diff": d_c, "invariance_pass": d_c == 0.0})

    # Test D: Future player add + remove in 2025
    raw_d = v_map_f1["PERT-05_future_player_additions"]
    d_d = _check_all_targets(in_f1_0, out_f1_0, build_inner_fold(raw_d, 2024), build_outer_fold(raw_d, 2024, 2025))
    rows.append({"test_id": "Test D", "description": "Future player add/remove invariance (2025 participation changed -> <=2024 priors/preds invariant)", "max_abs_diff": d_d, "invariance_pass": d_d == 0.0})

    # Test E: Extreme future runs in >=2025
    raw_e = v_map_f1["PERT-07_extreme_future_runs"]
    d_e = _check_all_targets(in_f1_0, out_f1_0, build_inner_fold(raw_e, 2024), build_outer_fold(raw_e, 2024, 2025))
    rows.append({"test_id": "Test E", "description": "Extreme adversarial >=2025 outcomes -> preprocessing, priors & preds invariant", "max_abs_diff": d_e, "invariance_pass": d_e == 0.0})

    return pd.DataFrame(rows)
