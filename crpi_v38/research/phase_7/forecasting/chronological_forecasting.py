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
        "outer_role_means": out_role_means,
        "outer_global_mean": out_global_mean,
        "inner_medians": in_medians,
        "scaler_mean": scaler.mean_.tolist(),
        "ridge_coef": ridge.coef_.tolist(),
        "ridge_intercept": float(ridge.intercept_),
        "hist_eligible_n": len(preds_df),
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
    fu_gate_col = "fu_hp_balls" if target_col == "target_hp_impact" else "fu_all_balls"
    merged = preds_df.merge(fut_targets, on="player_id", how="left")

    hist_eligible_n = len(preds_df)
    missing_from_future_n = int(merged[fu_gate_col].isna().sum())
    present = merged[merged[fu_gate_col].notna()].copy()
    below_gate_n = int(((present[fu_gate_col] < min_fu_b) | present[target_col].isna()).sum())

    eval_df = present[(present[fu_gate_col] >= min_fu_b) & present[target_col].notna()].copy().reset_index(drop=True)
    eval_n = len(eval_df)
    role_changed_n = int((eval_df["hist_role"] != eval_df["fut_observed_role"]).sum()) if eval_n > 0 else 0

    coverage_info = {
        "fold": fold_label,
        "discipline": discipline,
        "target": target_col,
        "hist_eligible_prediction_n": hist_eligible_n,
        "missing_from_future_n": missing_from_future_n,
        "below_future_ball_gate_n": below_gate_n,
        "eval_qualified_n": eval_n,
        "eval_coverage_pct": round(100.0 * eval_n / max(1, hist_eligible_n), 2),
        "role_changed_in_eval_n": role_changed_n,
    }

    if eval_n < 20:
        return [], [], coverage_info

    y = eval_df[target_col].values
    y_ref = eval_df["pred_conv_stat"].values
    top10_true = set(np.argsort(-y)[:10])

    # Pre-generate exact paired bootstrap sample indices
    rng = np.random.default_rng(seed)
    idx_mat = rng.integers(0, eval_n, size=(n_boot, eval_n))

    def _metrics(y_true, y_hat):
        mae = float(np.mean(np.abs(y_true - y_hat)))
        rmse = float(np.sqrt(np.mean((y_true - y_hat) ** 2)))
        sp = safe_spearman(y_true, y_hat, min_samples=3)
        kd = safe_kendall(y_true, y_hat, min_samples=3)
        t10 = len(set(np.argsort(-y_true)[:10]).intersection(set(np.argsort(-y_hat)[:10])))
        return mae, rmse, sp["rho"], kd["tau"], sp["status"], t10

    ref_mae, ref_rmse, ref_rho, ref_tau, ref_sp_status, ref_t10 = _metrics(y, y_ref)

    perf_rows = []
    paired_rows = []
    min_ci_reps = 20 if n_boot >= 20 else max(1, n_boot)
    for m_label, col in MODEL_COL_MAP:
        yh = eval_df[col].values
        mae, rmse, rho, tau, sp_status, t10 = _metrics(y, yh)

        b_rhos, d_maes, d_rmses, d_rhos, d_taus, d_t10s = [], [], [], [], [], []
        for idx in idx_mat:
            yi, yhi, yri = y[idx], yh[idx], y_ref[idx]
            m_m, r_m, rh_m, ta_m, _, t_m = _metrics(yi, yhi)
            m_r, r_r, rh_r, ta_r, _, t_r = _metrics(yi, yri)
            if np.isfinite(rh_m):
                b_rhos.append(rh_m)
            d_maes.append(m_m - m_r)
            d_rmses.append(r_m - r_r)
            if np.isfinite(rh_m) and np.isfinite(rh_r):
                d_rhos.append(rh_m - rh_r)
            if np.isfinite(ta_m) and np.isfinite(ta_r):
                d_taus.append(ta_m - ta_r)
            d_t10s.append(float(t_m - t_r))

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
        })

        if col != "pred_conv_stat":
            ci_mae = safe_bootstrap_interval(d_maes, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_rmse = safe_bootstrap_interval(d_rmses, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_rho = safe_bootstrap_interval(d_rhos, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_tau = safe_bootstrap_interval(d_taus, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
            ci_t10 = safe_bootstrap_interval(d_t10s, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)

            d_rho_lo, d_rho_hi = ci_rho["low"], ci_rho["high"]
            d_mae_lo, d_mae_hi = ci_mae["low"], ci_mae["high"]
            d_rmse_lo, d_rmse_hi = ci_rmse["low"], ci_rmse["high"]
            d_tau_lo, d_tau_hi = ci_tau["low"], ci_tau["high"]
            d_t10_lo, d_t10_hi = ci_t10["low"], ci_t10["high"]

            distinct = bool(
                (np.isfinite(d_rho_lo) and np.isfinite(d_rho_hi) and d_rho_lo > 0 and d_rho_hi > 0)
                or (np.isfinite(d_mae_lo) and np.isfinite(d_mae_hi) and d_mae_lo < 0 and d_mae_hi < 0)
            )
            paired_rows.append({
                "fold": fold_label,
                "discipline": discipline,
                "target": target_col,
                "n_eval": eval_n,
                "model": m_label,
                "baseline_reference": "Baseline: Conventional Career SR/Econ",
                "delta_mae": round(mae - ref_mae, 4),
                "delta_mae_95ci": f"[{d_mae_lo:.3f}, {d_mae_hi:.3f}]" if np.isfinite(d_mae_lo) else "SUPPRESSED",
                "delta_rmse": round(rmse - ref_rmse, 4),
                "delta_rmse_95ci": f"[{d_rmse_lo:.3f}, {d_rmse_hi:.3f}]" if np.isfinite(d_rmse_lo) else "SUPPRESSED",
                "delta_spearman_rho": round(float(rho - ref_rho), 4) if (np.isfinite(rho) and np.isfinite(ref_rho)) else np.nan,
                "delta_rho_95ci": f"[{d_rho_lo:.4f}, {d_rho_hi:.4f}]" if np.isfinite(d_rho_lo) else "SUPPRESSED",
                "delta_rho_ci_status": ci_rho["status"],
                "delta_rho_valid_boot_reps": ci_rho["valid_count"],
                "delta_kendall_tau": round(float(tau - ref_tau), 4) if (np.isfinite(tau) and np.isfinite(ref_tau)) else np.nan,
                "delta_tau_95ci": f"[{d_tau_lo:.4f}, {d_tau_hi:.4f}]" if np.isfinite(d_tau_lo) else "SUPPRESSED",
                "delta_top10_overlap": t10 - ref_t10,
                "delta_top10_95ci": f"[{d_t10_lo:.1f}, {d_t10_hi:.1f}]" if np.isfinite(d_t10_lo) else "SUPPRESSED",
                "statistically_distinct_from_conv_at_95pct": distinct,
            })

    return perf_rows, paired_rows, coverage_info


def validate_temporal_boundaries(raw_df: pd.DataFrame) -> pd.DataFrame:
    """
    Execute all 5 mandatory automated perturbation tests (Tests A–E) across Fold 1 & Fold 2:
      - Test A: Outer future perturbation (modify 2025 -> <=2024 state & frozen 2025 preds unchanged)
      - Test B: Inner future perturbation (modify 2024 -> <=2023 state & inner features unchanged)
      - Test C: Subsequent fold invariance (modify 2026 -> <=2025 state & frozen 2026 preds unchanged)
      - Test D: Add/remove future-season players -> priors, coefficients & existing predictions unchanged
      - Test E: Extreme future batting/bowling outcomes -> historical preprocessing & predictions unchanged
    """
    rows = []

    def _compare_preds(p0: pd.DataFrame, p1: pd.DataFrame, m0: Dict, m1: Dict) -> float:
        common = p0.merge(p1, on="player_id", suffixes=("_0", "_1"))
        pred_cols = [c for _, c in MODEL_COL_MAP]
        max_p = max(float(np.max(np.abs(common[c + "_0"] - common[c + "_1"]))) for c in pred_cols)
        max_c = float(np.max(np.abs(np.array(m0["ridge_coef"]) - np.array(m1["ridge_coef"]))))
        max_rm = max(abs(m0["outer_role_means"].get(k, 0.0) - m1["outer_role_means"].get(k, 0.0)) for k in m0["outer_role_means"])
        return max(max_p, max_c, max_rm)

    # Fold 1 baseline
    in_f1_0 = build_inner_fold(raw_df, 2024)
    out_f1_0 = build_outer_fold(raw_df, 2024, 2025)
    p_bat1_0, m_bat1_0 = fit_and_freeze_predictions(in_f1_0, out_f1_0, "Batting", "target_all_impact")
    p_bowl1_0, m_bowl1_0 = fit_and_freeze_predictions(in_f1_0, out_f1_0, "Bowling", "target_all_impact")

    # Test A: Modify 2025 outcomes severely while preserving <=2024
    raw_A = raw_df.copy()
    mask_2025 = raw_A["year"] == 2025
    for col, val in [("runs", 6), ("batter_runs", 6), ("total_delivery_runs", 6), ("bowler_runs_conceded", 6), ("bowler_chargeable_runs", 6)]:
        if col in raw_A.columns:
            raw_A.loc[mask_2025, col] = val
    for col, val in [("is_batter_out", True), ("is_batter_out_int", 1)]:
        if col in raw_A.columns:
            raw_A.loc[mask_2025, col] = val
    in_f1_A = build_inner_fold(raw_A, 2024)
    out_f1_A = build_outer_fold(raw_A, 2024, 2025)
    assert float(np.max(np.abs(out_f1_0["bat_targets"].sort_values("player_id")["target_all_impact"].values - out_f1_A["bat_targets"].sort_values("player_id")["target_all_impact"].values))) > 1.0
    p_bat1_A, m_bat1_A = fit_and_freeze_predictions(in_f1_A, out_f1_A, "Batting", "target_all_impact")
    p_bowl1_A, m_bowl1_A = fit_and_freeze_predictions(in_f1_A, out_f1_A, "Bowling", "target_all_impact")
    d_A = max(_compare_preds(p_bat1_0, p_bat1_A, m_bat1_0, m_bat1_A), _compare_preds(p_bowl1_0, p_bowl1_A, m_bowl1_0, m_bowl1_A))
    rows.append({"test_id": "Test A", "description": "Outer future perturbation (modify 2025 -> preserve <=2024)", "max_abs_diff": d_A, "invariance_pass": d_A == 0.0})

    # Test B: Modify 2024 observations while preserving <=2023 -> check inner cutoff <=2023 state & features
    raw_B = raw_df.copy()
    mask_2024 = raw_B["year"] == 2024
    for col, val in [("runs", 6), ("batter_runs", 6), ("total_delivery_runs", 6), ("bowler_runs_conceded", 6), ("bowler_chargeable_runs", 6)]:
        if col in raw_B.columns:
            raw_B.loc[mask_2024, col] = val
    for col, val in [("is_bowler_wicket", True), ("is_bowler_wkt_int", 1)]:
        if col in raw_B.columns:
            raw_B.loc[mask_2024, col] = val
    in_f1_B = build_inner_fold(raw_B, 2024)
    d_B_role = float(in_f1_0["state"]["batter_roles"] != in_f1_B["state"]["batter_roles"] or in_f1_0["state"]["bowler_roles"] != in_f1_B["state"]["bowler_roles"])
    d_B_feat = max(
        float(np.max(np.abs(
            in_f1_0["bat_features"].sort_values("player_id")["crpi_score"].values
            - in_f1_B["bat_features"].sort_values("player_id")["crpi_score"].values
        ))),
        float(np.max(np.abs(
            in_f1_0["bowl_features"].sort_values("player_id")["crpi_score"].values
            - in_f1_B["bowl_features"].sort_values("player_id")["crpi_score"].values
        ))),
    )
    fut_changed = float(np.max(np.abs(
        in_f1_0["bat_targets"].sort_values("player_id")["target_all_impact"].values
        - in_f1_B["bat_targets"].sort_values("player_id")["target_all_impact"].values
    )))
    assert fut_changed > 1.0, "Perturbing 2024 should alter 2024 future evaluation targets"
    rows.append({"test_id": "Test B", "description": "Inner future perturbation (modify 2024 -> preserve <=2023 features)", "max_abs_diff": max(d_B_role, d_B_feat), "invariance_pass": (d_B_role == 0.0 and d_B_feat == 0.0)})

    # Test C: Subsequent fold (Train<=2025 -> Test 2026) under modified 2026 outcomes
    in_f2_0 = build_inner_fold(raw_df, 2025)
    out_f2_0 = build_outer_fold(raw_df, 2025, 2026)
    p_bat2_0, m_bat2_0 = fit_and_freeze_predictions(in_f2_0, out_f2_0, "Batting", "target_all_impact")
    p_bowl2_0, m_bowl2_0 = fit_and_freeze_predictions(in_f2_0, out_f2_0, "Bowling", "target_all_impact")

    raw_C = raw_df.copy()
    mask_2026 = raw_C["year"] == 2026
    for col, val in [("runs", 0), ("batter_runs", 0), ("total_delivery_runs", 0), ("bowler_runs_conceded", 0), ("bowler_chargeable_runs", 0)]:
        if col in raw_C.columns:
            raw_C.loc[mask_2026, col] = val
    for col, val in [("is_batter_out", True), ("is_batter_out_int", 1)]:
        if col in raw_C.columns:
            raw_C.loc[mask_2026, col] = val
    in_f2_C = build_inner_fold(raw_C, 2025)
    out_f2_C = build_outer_fold(raw_C, 2025, 2026)
    assert float(np.max(np.abs(out_f2_0["bat_targets"].sort_values("player_id")["target_all_impact"].values - out_f2_C["bat_targets"].sort_values("player_id")["target_all_impact"].values))) > 1.0
    p_bat2_C, m_bat2_C = fit_and_freeze_predictions(in_f2_C, out_f2_C, "Batting", "target_all_impact")
    p_bowl2_C, m_bowl2_C = fit_and_freeze_predictions(in_f2_C, out_f2_C, "Bowling", "target_all_impact")
    d_C = max(_compare_preds(p_bat2_0, p_bat2_C, m_bat2_0, m_bat2_C), _compare_preds(p_bowl2_0, p_bowl2_C, m_bowl2_0, m_bowl2_C))
    rows.append({"test_id": "Test C", "description": "Subsequent fold invariance (modify 2026 -> preserve <=2025 predictions)", "max_abs_diff": d_C, "invariance_pass": d_C == 0.0})

    # Test D: Remove half of 2025 future rows + add unseen synthetic future player rows in 2025
    fut_sub = raw_df[raw_df["year"] == 2025].iloc[::2].copy()
    fut_extra = fut_sub.head(20).copy()
    fut_extra["striker_id"] = 9999999
    fut_extra["bowler_id"] = 8888888
    raw_D = pd.concat([raw_df[raw_df["year"] <= 2024], fut_sub, fut_extra], ignore_index=True)
    in_f1_D = build_inner_fold(raw_D, 2024)
    out_f1_D = build_outer_fold(raw_D, 2024, 2025)
    p_bat1_D, m_bat1_D = fit_and_freeze_predictions(in_f1_D, out_f1_D, "Batting", "target_all_impact")
    p_bowl1_D, m_bowl1_D = fit_and_freeze_predictions(in_f1_D, out_f1_D, "Bowling", "target_all_impact")
    d_D = max(_compare_preds(p_bat1_0, p_bat1_D, m_bat1_0, m_bat1_D), _compare_preds(p_bowl1_0, p_bowl1_D, m_bowl1_0, m_bowl1_D))
    rows.append({"test_id": "Test D", "description": "Future player add/remove invariance (2025 participation changed -> <=2024 priors/preds invariant)", "max_abs_diff": d_D, "invariance_pass": d_D == 0.0})

    # Test E: Extreme adversarial future runs (+50 per ball, 100% wickets) in >=2025
    raw_E = raw_df.copy()
    mask_fut = raw_E["year"] >= 2025
    for col, val in [("runs", 50), ("batter_runs", 50), ("total_delivery_runs", 50), ("bowler_runs_conceded", 50), ("bowler_chargeable_runs", 50)]:
        if col in raw_E.columns:
            raw_E.loc[mask_fut, col] = val
    for col, val in [("is_batter_out", True), ("is_batter_out_int", 1), ("is_bowler_wicket", True), ("is_bowler_wkt_int", 1)]:
        if col in raw_E.columns:
            raw_E.loc[mask_fut, col] = val
    in_f1_E = build_inner_fold(raw_E, 2024)
    out_f1_E = build_outer_fold(raw_E, 2024, 2025)
    assert float(np.max(np.abs(out_f1_0["bat_targets"].sort_values("player_id")["target_all_impact"].values - out_f1_E["bat_targets"].sort_values("player_id")["target_all_impact"].values))) > 10.0
    p_bat1_E, m_bat1_E = fit_and_freeze_predictions(in_f1_E, out_f1_E, "Batting", "target_all_impact")
    p_bowl1_E, m_bowl1_E = fit_and_freeze_predictions(in_f1_E, out_f1_E, "Bowling", "target_all_impact")
    d_E = max(_compare_preds(p_bat1_0, p_bat1_E, m_bat1_0, m_bat1_E), _compare_preds(p_bowl1_0, p_bowl1_E, m_bowl1_0, m_bowl1_E))
    rows.append({"test_id": "Test E", "description": "Extreme adversarial >=2025 outcomes -> preprocessing, priors & preds invariant", "max_abs_diff": d_E, "invariance_pass": d_E == 0.0})

    return pd.DataFrame(rows)
