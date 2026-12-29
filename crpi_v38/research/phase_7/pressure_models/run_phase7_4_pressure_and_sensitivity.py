"""
run_phase7_4_pressure_and_sensitivity.py
Phase 7.4 — Dynamic Par Investigation, Pressure Construct Validity (including OOT Win-Probability Leverage),
Multi-Parameter Interaction Grids, Real Smoothing/Resilience Sensitivities, and Empirical Bayes Review.
"""

import json
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.special import expit

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.src.stat_utils import safe_spearman, top_k_player_ids
from crpi_v38.src.pressure_engine import (
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
    build_hierarchical_lookups,
)
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "sensitivity"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def evaluate_dynamic_par_models(primary_state: pd.DataFrame):
    """
    Compare 6 first-innings expected final score & par formulations strictly using historical expanding information (< year, 2022 burn-in):
    1. Fixed Tier Par (existing: 172/165/155 + 2022 exp_rem_table)
    2. Expanding Historical Competition Par (shrunk k=5 matches to tier par)
    3. Expanding Historical Venue Par (shrunk k=5 matches to tier par)
    4. Recent Trailing Window Tier Par (prior year/2-year tier mean)
    5. Hierarchical Expanding Venue-Competition Prior (Global -> Tier -> Comp -> Venue, k=5 matches each)
    6. Expanding Resource-State Expected Remaining Runs (2022..year-1 + Hierarchical Venue-Comp Par)
    Evaluated on 2023-2026 Innings 1 deliveries & match final score MAE.
    """
    df = primary_state.copy()
    if "is_batter_out_int" not in df.columns:
        df["is_batter_out_int"] = df["is_batter_out"].astype(int)
    if "is_bowler_wkt_int" not in df.columns:
        df["is_bowler_wkt_int"] = df["is_bowler_wicket"].astype(int)

    # First-innings match totals table
    inn1 = df[df["innings"] == 1].copy()
    inn1_totals = inn1.groupby(["match_id", "year", "comp_tier", "comp_name", "venue_id"])["total_delivery_runs"].sum().reset_index()
    inn1_totals.rename(columns={"total_delivery_runs": "inn1_actual"}, inplace=True)

    years = sorted(df["year"].unique())
    tier_default = {"IPL": 172.0, "T20I": 165.0, "Emerging": 155.0}

    # Build lookup dictionaries per evaluation year
    par_maps = {m: {} for m in ["fixed_tier", "exp_comp", "exp_venue", "trailing_tier", "hier_venue_comp"]}
    exp_rem_expanding = {}  # year -> dict((tier, rs, bb) -> val), global(bb -> val)

    for y in years:
        ref = inn1_totals[inn1_totals["year"] <= 2022] if y <= 2022 else inn1_totals[inn1_totals["year"] < y]
        ref_deliv = inn1[inn1["year"] <= 2022] if y <= 2022 else inn1[inn1["year"] < y]
        ref_deliv = ref_deliv.copy()
        ref_deliv["rem_runs"] = ref_deliv["inn1_total"] - ref_deliv["pre_runs"]
        ref_deliv["balls_bin"] = (ref_deliv["balls_remaining"] // 12) * 12

        g_rem = ref_deliv.groupby("balls_bin")["rem_runs"].mean().to_dict()
        t_rs_rem = ref_deliv.groupby(["comp_tier", "resource_state", "balls_bin"])["rem_runs"].mean().to_dict()
        exp_rem_expanding[y] = (t_rs_rem, g_rem)

        g_mean = float(ref["inn1_actual"].mean())
        t_grp = ref.groupby("comp_tier")["inn1_actual"].agg(["sum", "count"])
        t_means = ((t_grp["sum"] + 5.0 * g_mean) / (t_grp["count"] + 5.0)).to_dict()

        c_grp = ref.groupby(["comp_tier", "comp_name"])["inn1_actual"].agg(["sum", "count"])
        c_means = {
            cname: (row["sum"] + 5.0 * t_means.get(tier, g_mean)) / (row["count"] + 5.0)
            for (tier, cname), row in c_grp.iterrows()
        }

        v_grp = ref.groupby(["comp_tier", "venue_id"])["inn1_actual"].agg(["sum", "count"])
        v_means = {
            vid: (row["sum"] + 5.0 * t_means.get(tier, g_mean)) / (row["count"] + 5.0)
            for (tier, vid), row in v_grp.iterrows()
        }

        vc_grp = ref.groupby(["comp_tier", "comp_name", "venue_id"])["inn1_actual"].agg(["sum", "count"])
        vc_means = {}
        for (tier, cname, vid), row in vc_grp.iterrows():
            parent = c_means.get(cname, t_means.get(tier, g_mean))
            vc_means[(cname, vid)] = (row["sum"] + 5.0 * parent) / (row["count"] + 5.0)

        trail_ref = ref[ref["year"] >= (y - 2)] if y > 2022 else ref
        tr_grp = trail_ref.groupby("comp_tier")["inn1_actual"].mean().to_dict()

        # Assign per match in year y
        curr_m = inn1_totals[inn1_totals["year"] == y]
        for _, mrow in curr_m.iterrows():
            mid = mrow["match_id"]
            tier = mrow["comp_tier"]
            cname = mrow["comp_name"]
            vid = mrow["venue_id"]
            t_fb = tier_default.get(tier, 165.0)
            par_maps["fixed_tier"][mid] = t_fb
            par_maps["exp_comp"][mid] = c_means.get(cname, t_means.get(tier, t_fb))
            par_maps["exp_venue"][mid] = v_means.get(vid, t_means.get(tier, t_fb))
            par_maps["trailing_tier"][mid] = tr_grp.get(tier, t_means.get(tier, t_fb))
            par_maps["hier_venue_comp"][mid] = vc_means.get((cname, vid), v_means.get(vid, c_means.get(cname, t_means.get(tier, t_fb))))

    # Compute baseline pressure df from existing production code for reference comparison
    base_p_df = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(df)))
    base_bat = calculate_batting_crpi(base_p_df, use_tier_multiplier=False)
    base_bowl = calculate_bowling_crpi(base_p_df, use_tier_multiplier=False)
    ref_bat_ids = set(base_bat[base_bat["is_qualified"]].head(10)["player_id"])
    ref_bowl_ids = set(base_bowl[base_bowl["is_qualified"]].head(10)["player_id"])
    base_q_bat = base_bat[base_bat["is_qualified"]].set_index("player_id")
    base_q_bowl = base_bowl[base_bowl["is_qualified"]].set_index("player_id")

    oot_inn1_matches = inn1_totals[inn1_totals["year"] >= 2023].copy()
    oot_mask = (base_p_df["innings"] == 1) & (base_p_df["year"] >= 2023)

    rows = []
    # 1..5 test par models on 2023-2026 final total error & downstream CRPI impact
    for model_name in ["fixed_tier", "exp_comp", "exp_venue", "trailing_tier", "hier_venue_comp", "expanding_rem_plus_hier"]:
        mod_df = base_p_df.copy()
        if model_name == "expanding_rem_plus_hier":
            new_par = mod_df["match_id"].map(par_maps["hier_venue_comp"]).fillna(165.0)
            new_rem = [
                exp_rem_expanding[yr][0].get((tr, rs, bb), exp_rem_expanding[yr][1].get(bb, bb * 1.3))
                for yr, tr, rs, bb in zip(mod_df["year"], mod_df["comp_tier"], mod_df["resource_state"], mod_df["balls_bin"])
            ]
            mod_df["expected_remaining_runs"] = np.where(mod_df["innings"] == 1, new_rem, mod_df["expected_remaining_runs"])
            mod_df["projected_final_score"] = mod_df["pre_runs"] + mod_df["expected_remaining_runs"]
        else:
            new_par = mod_df["match_id"].map(par_maps[model_name]).fillna(165.0)

        mod_df["par_score"] = new_par
        mod_df["par_deficit"] = mod_df["par_score"] - mod_df["projected_final_score"]
        progress_factor = (120.0 - mod_df["balls_remaining"]) / 120.0
        wkt_factor = 1.0 + (mod_df["pre_wickets"] / 8.0)
        res_pen = mod_df["resource_state"].map({"normal": 0.0, "warning": 0.5, "critical": 1.2}).fillna(0.0)
        p1_new = np.maximum(0.0, mod_df["par_deficit"] / 20.0) * wkt_factor * progress_factor + res_pen + 0.5 * (mod_df["pre_wickets"] / 10.0)
        mod_df["raw_pressure_inn1"] = np.where(mod_df["innings"] == 1, p1_new, mod_df["raw_pressure_inn1"])
        mod_df = normalize_pressure_expanding(mod_df, threshold=70.0)

        # Match-level 1st innings par MAE (on OOT 2023-2026)
        pred_match_par = oot_inn1_matches["match_id"].map(par_maps["hier_venue_comp"] if model_name == "expanding_rem_plus_hier" else par_maps[model_name])
        match_par_mae = float(np.mean(np.abs(oot_inn1_matches["inn1_actual"] - pred_match_par)))
        match_par_rmse = float(np.sqrt(np.mean((oot_inn1_matches["inn1_actual"] - pred_match_par) ** 2)))

        # Delivery-level projected score MAE on OOT inn1
        proj_mae = float(np.mean(np.abs(mod_df.loc[oot_mask, "inn1_total"] - mod_df.loc[oot_mask, "projected_final_score"])))
        hp_agree = float((mod_df["is_high_pressure"] == base_p_df["is_high_pressure"]).mean())

        m_bat = calculate_batting_crpi(mod_df, use_tier_multiplier=False)
        m_bowl = calculate_bowling_crpi(mod_df, use_tier_multiplier=False)
        mq_bat = m_bat[m_bat["is_qualified"]].set_index("player_id")
        mq_bowl = m_bowl[m_bowl["is_qualified"]].set_index("player_id")

        cb = list(set(base_q_bat.index).intersection(mq_bat.index))
        cw = list(set(base_q_bowl.index).intersection(mq_bowl.index))
        sp_b = safe_spearman(
            base_q_bat.loc[cb, "qualified_rank"] if cb else [],
            mq_bat.loc[cb, "qualified_rank"] if cb else [],
            min_samples=3,
        )
        sp_w = safe_spearman(
            base_q_bowl.loc[cw, "qualified_rank"] if cw else [],
            mq_bowl.loc[cw, "qualified_rank"] if cw else [],
            min_samples=3,
        )
        qb_df_m = m_bat[m_bat["is_qualified"]].copy()
        qw_df_m = m_bowl[m_bowl["is_qualified"]].copy()
        t10_b = len(ref_bat_ids.intersection(top_k_player_ids(qb_df_m, "crpi_score", k=10))) if len(qb_df_m) >= 10 and len(ref_bat_ids) == 10 else np.nan
        t10_w = len(ref_bowl_ids.intersection(top_k_player_ids(qw_df_m, "crpi_score", k=10))) if len(qw_df_m) >= 10 and len(ref_bowl_ids) == 10 else np.nan

        rows.append({
            "par_model": model_name,
            "oot_2023_2026_inn1_par_mae_runs": round(match_par_mae, 3),
            "oot_2023_2026_inn1_par_rmse_runs": round(match_par_rmse, 3),
            "oot_projected_final_score_mae_runs": round(proj_mae, 3),
            "hp_classification_agreement_pct": round(hp_agree * 100, 2),
            "qualified_batters": len(mq_bat),
            "qualified_bowlers": len(mq_bowl),
            "batting_rho_vs_base": round(float(sp_b["rho"]), 5) if np.isfinite(sp_b["rho"]) else np.nan,
            "batting_rho_status": sp_b["status"],
            "bowling_rho_vs_base": round(float(sp_w["rho"]), 5) if np.isfinite(sp_w["rho"]) else np.nan,
            "bowling_rho_status": sp_w["status"],
            "batting_top10_overlap": t10_b,
            "bowling_top10_overlap": t10_w,
        })
    pd.DataFrame(rows).to_csv(OUT_DIR / "DYNAMIC_PAR_COMPARISON.csv", index=False)
    return rows


def evaluate_pressure_construct_and_wp(df: pd.DataFrame):
    """
    Investigate pressure construct validity (Q>=70 vs Q<70 cricket semantics + Win-Probability Leverage).
    Fits a simple L2-regularized logistic win-probability model strictly on <=2024 chase & 1st-innings states,
    evaluates OOT calibration on 2025-2026, and correlates delta-WP swing per delivery with Q percentile.
    """
    # Map match win from matches.csv if not already present
    if "win_team_id" not in df.columns:
        matches = pd.read_csv(ROOT / "Data" / "matches.csv")[["match_id", "win_team_id"]].drop_duplicates()
        m_df = df.merge(matches, on="match_id", how="left")
    else:
        m_df = df.copy()
    m_df["bat_team_won"] = (m_df["batting_team_id"] == m_df["win_team_id"]).astype(float)
    valid_wp = m_df[m_df["win_team_id"].notna()].copy()

    # Construct simple design features per innings separately
    def fit_logistic_l2(X, y, l2=10.0, lr=0.05, steps=300):
        # Standardize features
        mu = X.mean(axis=0)
        sd = np.where(X.std(axis=0) > 1e-6, X.std(axis=0), 1.0)
        Xs = (X - mu) / sd
        Xb = np.column_stack([np.ones(len(Xs)), Xs])
        w = np.zeros(Xb.shape[1])
        for _ in range(steps):
            p = expit(Xb @ w)
            grad = (Xb.T @ (p - y)) / len(y)
            reg = l2 * np.r_[0.0, w[1:]] / len(y)
            w -= lr * (grad + reg)
        return w, mu, sd

    def predict_wp(X, w, mu, sd):
        Xs = (X - mu) / sd
        Xb = np.column_stack([np.ones(len(Xs)), Xs])
        return expit(Xb @ w)

    wp_rows = []
    construct_summary = {}
    for inn in [1, 2]:
        sub = valid_wp[valid_wp["innings"] == inn].copy()
        if inn == 1:
            feats = ["pre_runs", "pre_wickets", "balls_remaining"]
        else:
            feats = ["runs_required", "pre_wickets", "balls_remaining", "required_run_rate"]
        sub = sub.dropna(subset=feats + ["pressure_percentile"])
        train = sub[sub["year"] <= 2024]
        test = sub[sub["year"] >= 2025]

        X_tr, y_tr = train[feats].values.astype(float), train["bat_team_won"].values
        X_te, y_te = test[feats].values.astype(float), test["bat_team_won"].values
        w, mu, sd = fit_logistic_l2(X_tr, y_tr, l2=20.0, lr=0.1, steps=400)
        p_te = np.clip(predict_wp(X_te, w, mu, sd), 1e-6, 1 - 1e-6)
        brier = float(np.mean((p_te - y_te) ** 2))
        logloss = float(-np.mean(y_te * np.log(p_te) + (1 - y_te) * np.log(1 - p_te)))

        # Compute WP Leverage = |WP(+4 runs) - WP(+1 wicket, 0 runs)| evaluated on test
        X_six = X_te.copy()
        if inn == 1:
            X_six[:, 0] += 4.0
            X_six[:, 2] = np.maximum(0.0, X_six[:, 2] - 1.0)
        else:
            X_six[:, 0] = np.maximum(0.0, X_six[:, 0] - 4.0)
            X_six[:, 2] = np.maximum(0.0, X_six[:, 2] - 1.0)

        X_wkt = X_te.copy()
        X_wkt[:, 1] = np.minimum(10.0, X_wkt[:, 1] + 1.0)
        if inn == 1:
            X_wkt[:, 2] = np.maximum(0.0, X_wkt[:, 2] - 1.0)
        else:
            X_wkt[:, 2] = np.maximum(0.0, X_wkt[:, 2] - 1.0)

        wp_swing = np.abs(predict_wp(X_six, w, mu, sd) - predict_wp(X_wkt, w, mu, sd))
        sp_wp = safe_spearman(test["pressure_percentile"].values, wp_swing, min_samples=3)
        p_curr = predict_wp(X_te, w, mu, sd)
        closeness = 1.0 - 2.0 * np.abs(p_curr - 0.5)
        sp_cl = safe_spearman(test["pressure_percentile"].values, closeness, min_samples=3)

        wp_rows.append({
            "innings": inn,
            "oot_deliveries": len(test),
            "oot_wp_brier": round(brier, 4),
            "oot_wp_logloss": round(logloss, 4),
            "spearman_q_vs_wp_leverage": round(float(sp_wp["rho"]), 4) if np.isfinite(sp_wp["rho"]) else None,
            "spearman_q_vs_wp_leverage_status": sp_wp["status"],
            "spearman_q_vs_wp_closeness": round(float(sp_cl["rho"]), 4) if np.isfinite(sp_cl["rho"]) else None,
            "spearman_q_vs_wp_closeness_status": sp_cl["status"],
        })

    # Also compare actual cricket state distributions Q>=70 vs Q<70
    for grp_name, mask in [("High Pressure (Q >= 70)", df["is_high_pressure"]), ("Low Pressure (Q < 30)", df["is_low_pressure"]), ("Moderate (30 <= Q < 70)", df["is_medium_pressure"])]:
        s = df[mask]
        inn2_s = s[s["innings"] == 2]
        inn1_s = s[s["innings"] == 1]
        construct_summary[grp_name] = {
            "deliveries": int(len(s)),
            "pct_of_primary": round(len(s) / len(df) * 100.0, 2),
            "mean_pre_wickets": round(float(s["pre_wickets"].mean()), 2),
            "pct_death_overs": round(float((s["phase"] == "death").mean() * 100.0), 2),
            "mean_inn2_rrr": round(float(inn2_s["required_run_rate"].mean()), 2) if len(inn2_s) else None,
            "mean_inn1_par_deficit": round(float(inn1_s["par_deficit"].mean()), 2) if len(inn1_s) else None,
            "mean_team_runs_per_ball": round(float(s["total_delivery_runs"].mean()), 4),
            "wicket_rate_pct": round(float(s["is_wicket"].mean() * 100.0), 2),
        }

    out = {"wp_leverage_correlation": wp_rows, "cricket_state_contrast": construct_summary}
    with open(OUT_DIR / "pressure_construct_validity.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    return out


def run_real_parameter_sensitivity_and_interactions(df: pd.DataFrame):
    """
    Fix DEF-P7-01 dynamically: run genuine smoothing k, resilience cutoffs, and multi-parameter interaction grids.
    """
    base_bat = calculate_batting_crpi(df, use_tier_multiplier=False, kp=5.0)
    base_bowl = calculate_bowling_crpi(df, use_tier_multiplier=False, kp=5.0)
    qb_ref_df = base_bat[base_bat["is_qualified"]].copy()
    qw_ref_df = base_bowl[base_bowl["is_qualified"]].copy()
    ref_b_t10 = top_k_player_ids(qb_ref_df, "crpi_score", k=10) if len(qb_ref_df) >= 10 else set()
    ref_w_t10 = top_k_player_ids(qw_ref_df, "crpi_score", k=10) if len(qw_ref_df) >= 10 else set()
    qb_ref = qb_ref_df.set_index("player_id")
    qw_ref = qw_ref_df.set_index("player_id")

    # 1. Real Lookup Smoothing k in [15, 30, 60]
    smooth_rows = []
    for k in [15, 30, 60]:
        df_k = build_hierarchical_lookups(df, smoothing_k=k)
        bk = calculate_batting_crpi(df_k, use_tier_multiplier=False, kp=5.0)
        wk = calculate_bowling_crpi(df_k, use_tier_multiplier=False, kp=5.0)
        bk_df = bk[bk["is_qualified"]].copy()
        wk_df = wk[wk["is_qualified"]].copy()
        bk_q = bk_df.set_index("player_id")
        wk_q = wk_df.set_index("player_id")
        cb = list(set(qb_ref.index).intersection(bk_q.index))
        cw = list(set(qw_ref.index).intersection(wk_q.index))
        sp_b = safe_spearman(
            qb_ref.loc[cb, "qualified_rank"] if cb else [],
            bk_q.loc[cb, "qualified_rank"] if cb else [],
            min_samples=3,
        )
        sp_w = safe_spearman(
            qw_ref.loc[cw, "qualified_rank"] if cw else [],
            wk_q.loc[cw, "qualified_rank"] if cw else [],
            min_samples=3,
        )
        smooth_rows.append({
            "smoothing_k": k,
            "batting_rho": round(float(sp_b["rho"]), 6) if np.isfinite(sp_b["rho"]) else np.nan,
            "batting_rho_status": sp_b["status"],
            "bowling_rho": round(float(sp_w["rho"]), 6) if np.isfinite(sp_w["rho"]) else np.nan,
            "bowling_rho_status": sp_w["status"],
            "batting_top10_overlap": len(ref_b_t10.intersection(top_k_player_ids(bk_df, "crpi_score", k=10))) if len(bk_df) >= 10 and len(ref_b_t10) == 10 else np.nan,
            "bowling_top10_overlap": len(ref_w_t10.intersection(top_k_player_ids(wk_df, "crpi_score", k=10))) if len(wk_df) >= 10 and len(ref_w_t10) == 10 else np.nan,
        })

    # 2. Multi-parameter interaction grid: (weights, Q, kp)
    weight_opts = [
        ("60/20/20 (Ref)", {"impact": 0.60, "resilience": 0.20, "repeatability_mad": 0.20}),
        ("50/25/25", {"impact": 0.50, "resilience": 0.25, "repeatability_mad": 0.25}),
        ("70/15/15", {"impact": 0.70, "resilience": 0.15, "repeatability_mad": 0.15}),
    ]
    q_opts = [65.0, 70.0, 75.0]
    kp_opts = [3.0, 5.0, 8.0, 10.0]

    df_by_q = {}
    for q in q_opts:
        dq = df.copy()
        dq["is_high_pressure"] = dq["pressure_percentile"] >= q
        dq["is_low_pressure"] = dq["pressure_percentile"] < 30.0
        df_by_q[q] = dq

    inter_rows = []
    for q in q_opts:
        dq = df_by_q[q]
        for w_label, w_dict in weight_opts:
            for kp in kp_opts:
                bv = calculate_batting_crpi(dq, weights=w_dict, kp=kp, use_tier_multiplier=False)
                wv = calculate_bowling_crpi(dq, weights=w_dict, kp=kp, use_tier_multiplier=False)
                bv_df = bv[bv["is_qualified"]].copy()
                wv_df = wv[wv["is_qualified"]].copy()
                bvq = bv_df.set_index("player_id")
                wvq = wv_df.set_index("player_id")
                cb = list(set(qb_ref.index).intersection(bvq.index))
                cw = list(set(qw_ref.index).intersection(wvq.index))
                sp_b = safe_spearman(
                    qb_ref.loc[cb, "qualified_rank"] if cb else [],
                    bvq.loc[cb, "qualified_rank"] if cb else [],
                    min_samples=3,
                )
                sp_w = safe_spearman(
                    qw_ref.loc[cw, "qualified_rank"] if cw else [],
                    wvq.loc[cw, "qualified_rank"] if cw else [],
                    min_samples=3,
                )
                ob = len(ref_b_t10.intersection(top_k_player_ids(bv_df, "crpi_score", k=10))) if len(bv_df) >= 10 and len(ref_b_t10) == 10 else np.nan
                ow = len(ref_w_t10.intersection(top_k_player_ids(wv_df, "crpi_score", k=10))) if len(wv_df) >= 10 and len(ref_w_t10) == 10 else np.nan
                inter_rows.append({
                    "pressure_Q": q,
                    "weights": w_label,
                    "kp": kp,
                    "bat_qualified": len(bvq),
                    "bowl_qualified": len(wvq),
                    "bat_rho_vs_ref": round(float(sp_b["rho"]), 4) if np.isfinite(sp_b["rho"]) else np.nan,
                    "bat_rho_status": sp_b["status"],
                    "bowl_rho_vs_ref": round(float(sp_w["rho"]), 4) if np.isfinite(sp_w["rho"]) else np.nan,
                    "bowl_rho_status": sp_w["status"],
                    "bat_top10_overlap": ob,
                    "bowl_top10_overlap": ow,
                })

    pd.DataFrame(inter_rows).to_csv(OUT_DIR / "PARAMETER_INTERACTION_RESULTS.csv", index=False)
    return smooth_rows, inter_rows


def evaluate_empirical_bayes_shrinkage(df: pd.DataFrame):
    """
    Phase 7.4.4: Compare fixed-kp=5.0 shrinkage against true variance-ratio Empirical Bayes shrinkage:
    Estimate within-player variance of per-match raw impact/CRPI sigma^2_within and between-player variance tau^2_between per role.
    Implied EB shrinkage parameter kp_EB = sigma^2_within / tau^2_between.
    """
    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)

    # Compute match-level impact variance within players (qualified players with >= 5 matches)
    # Using HP batting_added_delivery & bowling_prevented_delivery per match
    b_hp = df[df["is_high_pressure"] & df["is_batter_ball_faced"] & df["striker_id"].notna()].copy()
    if "expected_batter_runs" in b_hp.columns:
        b_hp["add"] = (b_hp["batter_runs"] - b_hp["expected_batter_runs"].fillna(0)) - 10.0 * (b_hp["is_batter_out"].astype(int) - b_hp["expected_batter_out"].fillna(0))
    else:
        b_hp["add"] = b_hp["batting_added_runs"].fillna(0)
    bm = b_hp.groupby(["striker_id", "match_id"]).agg(b=("batter_balls_faced", "sum"), a=("add", "sum")).reset_index()
    bm = bm[bm["b"] >= 5]
    bm["rate"] = bm["a"] / bm["b"] * 100.0

    # Variance ratio per discipline on standardized impact Z-scale across roles
    eb_rows = []
    for disc, full_df, match_df, id_col in [
        ("Batting", bat_c, bm, "striker_id"),
    ]:
        q = full_df[full_df["is_qualified"]].copy()
        # Player sample variances of match impact rates -> average within-player match variance
        p_vars = match_df.groupby(id_col)["rate"].var(ddof=1).dropna()
        # Normalize to Z-score units: divide by role std of impact_rate
        within_var_med = float(p_vars.median())
        between_var_raw = float(q["impact_rate"].var(ddof=1))
        # One-way random effects approx: observed mean var = tau^2 + sigma^2 / mean(n_m)
        mean_m = float(q["hp_matches"].mean())
        tau2_est = max(1e-4, between_var_raw - within_var_med / max(1.0, mean_m))
        implied_kp = within_var_med / tau2_est

        # Apply implied EB kp
        w_eb = q["hp_matches"] / (q["hp_matches"] + implied_kp)
        crpi_eb = w_eb * q["crpi_raw"] + (1.0 - w_eb) * q["role_mu_raw"]
        score_eb = np.clip(50.0 + 10.0 * crpi_eb, 0.0, 100.0)
        rank_eb = crpi_eb.rank(ascending=False, method="min").astype(int)
        sp_eb = safe_spearman(q["qualified_rank"], rank_eb, min_samples=3)
        t10_overlap = len(set(q.head(10)["player_id"]).intersection(set(q.loc[rank_eb <= 10, "player_id"])))
        eb_rows.append({
            "discipline": disc,
            "median_within_player_match_var": round(within_var_med, 2),
            "between_player_observed_var": round(between_var_raw, 2),
            "estimated_tau2_true": round(tau2_est, 2),
            "implied_data_estimated_kp": round(implied_kp, 2),
            "fixed_kp_model_c": 5.0,
            "spearman_rho_eb_vs_model_c": round(float(sp_eb["rho"]), 5) if np.isfinite(sp_eb["rho"]) else None,
            "spearman_status": sp_eb["status"],
            "top10_overlap_eb_vs_model_c": t10_overlap,
        })

    # Same for bowling
    w_hp = df[df["is_high_pressure"] & df["bowler_id"].notna()].copy()
    is_n = w_hp["extras_type"].isin(["byes", "legbyes", "Penalty"])
    w_hp["dir"] = (w_hp["is_legal"] & (~is_n)).astype(int)
    w_hp["leg"] = w_hp["is_legal"].astype(int)
    w_hp["prev"] = np.where(is_n, 0.0, (w_hp["expected_bowler_runs"].fillna(0) - w_hp["bowler_runs_conceded"]) + 10.0 * (w_hp["is_bowler_wicket"].astype(int) - w_hp["expected_bowler_wkt"].fillna(0)))
    wm = w_hp.groupby(["bowler_id", "match_id"]).agg(l=("leg", "sum"), d=("dir", "sum"), p=("prev", "sum")).reset_index()
    wm = wm[(wm["l"] >= 6) & (wm["d"] > 0)]
    wm["rate"] = wm["p"] / wm["d"] * 100.0

    q_bw = bowl_c[bowl_c["is_qualified"]].copy()
    p_vars_w = wm.groupby("bowler_id")["rate"].var(ddof=1).dropna()
    within_w = float(p_vars_w.median())
    between_w = float(q_bw["impact_rate"].var(ddof=1))
    mean_mw = float(q_bw["hp_matches"].mean())
    tau2_w = max(1e-4, between_w - within_w / max(1.0, mean_mw))
    implied_kp_w = within_w / tau2_w

    w_eb_w = q_bw["hp_matches"] / (q_bw["hp_matches"] + implied_kp_w)
    crpi_eb_w = w_eb_w * q_bw["crpi_raw"] + (1.0 - w_eb_w) * q_bw["role_mu_raw"]
    rank_eb_w = crpi_eb_w.rank(ascending=False, method="min").astype(int)
    sp_eb_w = safe_spearman(q_bw["qualified_rank"], rank_eb_w, min_samples=3)
    t10_w = len(set(q_bw.head(10)["player_id"]).intersection(set(q_bw.loc[rank_eb_w <= 10, "player_id"])))
    eb_rows.append({
        "discipline": "Bowling",
        "median_within_player_match_var": round(within_w, 2),
        "between_player_observed_var": round(between_w, 2),
        "estimated_tau2_true": round(tau2_w, 2),
        "implied_data_estimated_kp": round(implied_kp_w, 2),
        "fixed_kp_model_c": 5.0,
        "spearman_rho_eb_vs_model_c": round(float(sp_eb_w["rho"]), 5) if np.isfinite(sp_eb_w["rho"]) else None,
        "spearman_status": sp_eb_w["status"],
        "top10_overlap_eb_vs_model_c": t10_w,
    })

    pd.DataFrame(eb_rows).to_csv(OUT_DIR / "empirical_bayes_variance_ratio_review.csv", index=False)
    return eb_rows


def main():
    t0 = time.time()
    primary_state = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    primary_base = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")

    par_rows = evaluate_dynamic_par_models(primary_state)
    wp_out = evaluate_pressure_construct_and_wp(primary_base)
    smooth_rows, inter_rows = run_real_parameter_sensitivity_and_interactions(primary_base)
    eb_rows = evaluate_empirical_bayes_shrinkage(primary_base)

    res = {
        "dynamic_par": par_rows,
        "pressure_construct": wp_out,
        "real_smoothing_k": smooth_rows,
        "eb_variance_review": eb_rows,
        "elapsed_sec": round(time.time() - t0, 2),
    }
    with open(OUT_DIR / "phase7_4_summary.json", "w", encoding="utf-8") as f:
        json.dump(res, f, indent=2)

    print("Phase 7.4 finished in", res["elapsed_sec"], "s")
    print("\n--- Dynamic Par Comparison ---")
    print(pd.DataFrame(par_rows).to_string(index=False))
    print("\n--- Real Smoothing k ---")
    print(pd.DataFrame(smooth_rows).to_string(index=False))
    print("\n--- Empirical Bayes Variance Review ---")
    print(pd.DataFrame(eb_rows).to_string(index=False))


if __name__ == "__main__":
    main()
