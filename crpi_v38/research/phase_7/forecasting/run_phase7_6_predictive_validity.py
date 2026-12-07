"""
run_phase7_6_predictive_validity.py
Phase 7.6 — Independent Reproduction of OOT Correlations + Track A Retrospective Value
+ Track B Chronological Walk-Forward Forecasting (Zero Leakage, Honest Benchmarks).
"""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import spearmanr, kendalltau
from sklearn.linear_model import Ridge, Lasso
from sklearn.ensemble import GradientBoostingRegressor

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.src.etl_utils import determine_player_roles
from crpi_v38.src.pressure_engine import (
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
    build_hierarchical_lookups,
)
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "predictive_research"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def reproduce_reported_oot(full_base: pd.DataFrame):
    """
    Reproduce single-season 2025 & 2026 OOT correlations under multiple threshold & feature variants
    to pinpoint exact sample counts (n=82, 90, 58, 64) and compare with strict leakage-safe splits.
    """
    rows = []
    configs = [
        ("Reported Variant: Train<=2024 (>=50b/5m) -> Test 2025 (>=10b/1m or >=20b)", 2024, 2025, 50, 5, 20, 2),
        ("Reported Variant: Train<=2024 (>=50b/5m) -> Test 2025 (>=15b/2m)", 2024, 2025, 50, 5, 15, 2),
        ("Reported Variant: Train<=2024 (>=50b/5m) -> Test 2025 (>=10b/1m)", 2024, 2025, 50, 5, 10, 1),
        ("Reported Variant: Train<=2024 (>=50b/5m) -> Test 2026 (>=10b/1m)", 2024, 2026, 50, 5, 10, 1),
        ("Reported Variant: Train<=2025 (>=50b/5m) -> Test 2026 (>=10b/1m)", 2025, 2026, 50, 5, 10, 1),
        ("Reported Variant: Train<=2024 (>=30b/3m) -> Test 2025 (>=10b/1m)", 2024, 2025, 30, 3, 10, 1),
        ("Reported Variant: Train<=2024 (>=30b/3m) -> Test 2026 (>=10b/1m)", 2024, 2026, 30, 3, 10, 1),
        ("Reported Variant: Train<=2025 (>=50b/5m) -> Test 2026 (>=15b/1m)", 2025, 2026, 50, 5, 15, 1),
    ]
    for label, tr_end, te_yr, tr_b, tr_m, te_b, te_m in configs:
        tr_df = full_base[full_base["year"] <= tr_end]
        te_df = full_base[full_base["year"] == te_yr]

        tr_bat = calculate_batting_crpi(tr_df, min_balls_qualify=tr_b, min_matches_qualify=tr_m, use_tier_multiplier=False)
        te_bat = calculate_batting_crpi(te_df, min_balls_qualify=te_b, min_matches_qualify=te_m, use_tier_multiplier=False)
        mb = tr_bat[tr_bat["is_qualified"]].merge(te_bat[te_bat["is_qualified"]], on="player_id", suffixes=("_tr", "_te"))

        tr_bowl = calculate_bowling_crpi(tr_df, min_balls_qualify=tr_b, min_matches_qualify=tr_m, use_tier_multiplier=False)
        te_bowl = calculate_bowling_crpi(te_df, min_balls_qualify=te_b, min_matches_qualify=te_m, use_tier_multiplier=False)
        mw = tr_bowl[tr_bowl["is_qualified"]].merge(te_bowl[te_bowl["is_qualified"]], on="player_id", suffixes=("_tr", "_te"))

        rb, pb = spearmanr(mb["crpi_score_tr"], mb["crpi_score_te"]) if len(mb) >= 3 else (np.nan, np.nan)
        tb, _ = kendalltau(mb["crpi_score_tr"], mb["crpi_score_te"]) if len(mb) >= 3 else (np.nan, np.nan)
        rw, pw = spearmanr(mw["crpi_score_tr"], mw["crpi_score_te"]) if len(mw) >= 3 else (np.nan, np.nan)
        tw, _ = kendalltau(mw["crpi_score_tr"], mw["crpi_score_te"]) if len(mw) >= 3 else (np.nan, np.nan)

        t10_b = len(set(tr_bat[tr_bat["is_qualified"]].head(10)["player_id"]).intersection(set(te_bat[te_bat["is_qualified"]].head(10)["player_id"])))
        t10_w = len(set(tr_bowl[tr_bowl["is_qualified"]].head(10)["player_id"]).intersection(set(te_bowl[te_bowl["is_qualified"]].head(10)["player_id"])))
        rows.append({
            "config_label": label,
            "n_bat": len(mb), "bat_spearman_rho": round(float(rb), 4), "bat_pval": round(float(pb), 4), "bat_tau": round(float(tb), 4), "bat_top10_overlap": t10_b,
            "n_bowl": len(mw), "bowl_spearman_rho": round(float(rw), 4), "bowl_pval": round(float(pw), 4), "bowl_tau": round(float(tw), 4), "bowl_top10_overlap": t10_w,
        })
    return rows


def evaluate_track_a_retrospective(df: pd.DataFrame):
    """
    Track A: Evaluate CRPI as a retrospective contextual framework vs conventional unconditioned stats
    on all 129 batters and 141 bowlers (2022-2026).
    """
    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False)

    # Conventional stats per player over full Policy A primary deliveries
    bf = df[df["is_batter_ball_faced"]]
    conv_bat = bf.groupby("striker_id").agg(
        total_balls=("batter_balls_faced", "sum"),
        total_runs=("batter_runs", "sum"),
        total_outs=("is_batter_out_int", "sum"),
    )
    conv_bat["conv_sr"] = conv_bat["total_runs"] / np.maximum(1, conv_bat["total_balls"]) * 100.0
    conv_bat["conv_avg"] = conv_bat["total_runs"] / np.maximum(1, conv_bat["total_outs"])

    qb = bat_c[bat_c["is_qualified"]].merge(conv_bat, left_on="player_id", right_index=True)
    rho_bat_sr, _ = spearmanr(qb["crpi_score"], qb["conv_sr"])
    rho_bat_avg, _ = spearmanr(qb["crpi_score"], qb["conv_avg"])

    bw = df[df["is_legal"] & df["bowler_id"].notna()]
    conv_bowl = bw.groupby("bowler_id").agg(
        total_balls=("is_legal_int", "sum"),
        total_runs=("bowler_runs_conceded", "sum"),
        total_wkts=("is_bowler_wkt_int", "sum"),
    )
    conv_bowl["conv_econ"] = conv_bowl["total_runs"] / np.maximum(1, conv_bowl["total_balls"]) * 6.0
    conv_bowl["conv_sr"] = conv_bowl["total_balls"] / np.maximum(1, conv_bowl["total_wkts"])

    qw = bowl_c[bowl_c["is_qualified"]].merge(conv_bowl, left_on="player_id", right_index=True)
    rho_bowl_econ, _ = spearmanr(qw["crpi_score"], -qw["conv_econ"])  # negative econ = better
    rho_bowl_sr, _ = spearmanr(qw["crpi_score"], -qw["conv_sr"])

    return {
        "batting_n": len(qb),
        "batting_crpi_vs_conv_sr_spearman": round(float(rho_bat_sr), 4),
        "batting_crpi_vs_conv_avg_spearman": round(float(rho_bat_avg), 4),
        "bowling_n": len(qw),
        "bowling_crpi_vs_neg_conv_econ_spearman": round(float(rho_bowl_econ), 4),
        "bowling_crpi_vs_neg_conv_sr_spearman": round(float(rho_bowl_sr), 4),
    }


def extract_strictly_historical_features(train_df: pd.DataFrame, future_df: pd.DataFrame):
    """
    Build clean player-level feature matrix purely from train_df and out-of-time targets purely from future_df.
    Two clear prediction targets per discipline:
      - Target A: Future High-Pressure (Q>=70) context-adjusted impact rate (runs/100b)
      - Target B: Future Overall context-adjusted impact rate across ALL deliveries (higher signal-to-noise!)
    """
    # Batting
    bf_tr = train_df[train_df["is_batter_ball_faced"]].copy()
    bf_tr["add"] = (bf_tr["batter_runs"] - bf_tr["expected_batter_runs"].fillna(0)) - 10.0 * (bf_tr["is_batter_out_int"] - bf_tr["expected_batter_out"].fillna(0))
    bat_crpi_tr = calculate_batting_crpi(train_df, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    all_b_feats = bf_tr.groupby("striker_id").agg(
        hist_all_balls=("batter_balls_faced", "sum"),
        hist_all_runs=("batter_runs", "sum"),
        hist_all_added=("add", "sum"),
        hist_all_boundaries=("batter_runs", lambda s: ((s == 4) | (s == 6)).sum()),
        hist_all_dots=("batter_runs", lambda s: (s == 0).sum()),
    )
    all_b_feats["hist_all_impact_rate"] = all_b_feats["hist_all_added"] / np.maximum(1, all_b_feats["hist_all_balls"]) * 100.0
    all_b_feats["hist_all_sr"] = all_b_feats["hist_all_runs"] / np.maximum(1, all_b_feats["hist_all_balls"]) * 100.0
    all_b_feats["hist_boundary_pct"] = all_b_feats["hist_all_boundaries"] / np.maximum(1, all_b_feats["hist_all_balls"]) * 100.0
    all_b_feats["hist_dot_pct"] = all_b_feats["hist_all_dots"] / np.maximum(1, all_b_feats["hist_all_balls"]) * 100.0

    bat_tr_feat = bat_crpi_tr.merge(all_b_feats, left_on="player_id", right_index=True, how="inner")

    bf_fu = future_df[future_df["is_batter_ball_faced"]].copy()
    bf_fu["add"] = (bf_fu["batter_runs"] - bf_fu["expected_batter_runs"].fillna(0)) - 10.0 * (bf_fu["is_batter_out_int"] - bf_fu["expected_batter_out"].fillna(0))
    fu_b_all = bf_fu.groupby("striker_id").agg(fu_all_balls=("batter_balls_faced", "sum"), fu_all_added=("add", "sum"))
    fu_b_hp = bf_fu[bf_fu["is_high_pressure"]].groupby("striker_id").agg(fu_hp_balls=("batter_balls_faced", "sum"), fu_hp_added=("add", "sum"))
    fu_b = fu_b_all.join(fu_b_hp, how="left").fillna(0)
    fu_b["target_all_impact"] = fu_b["fu_all_added"] / np.maximum(1, fu_b["fu_all_balls"]) * 100.0
    fu_b["target_hp_impact"] = np.where(fu_b["fu_hp_balls"] > 0, fu_b["fu_hp_added"] / np.maximum(1, fu_b["fu_hp_balls"]) * 100.0, np.nan)

    bat_merged = bat_tr_feat.merge(fu_b, left_on="player_id", right_index=True, how="inner")

    # Bowling
    bw_tr = train_df[train_df["bowler_id"].notna()].copy()
    is_n = bw_tr["extras_type"].isin(["byes", "legbyes", "Penalty"])
    bw_tr["dir"] = (bw_tr["is_legal"] & (~is_n)).astype(int)
    bw_tr["prev"] = np.where(is_n, 0.0, (bw_tr["expected_bowler_runs"].fillna(0) - bw_tr["bowler_runs_conceded"]) + 10.0 * (bw_tr["is_bowler_wkt_int"] - bw_tr["expected_bowler_wkt"].fillna(0)))
    bowl_crpi_tr = calculate_bowling_crpi(train_df, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=False)

    all_w_feats = bw_tr.groupby("bowler_id").agg(
        hist_all_balls=("is_legal_int", "sum"),
        hist_all_dir=("dir", "sum"),
        hist_all_runs=("bowler_runs_conceded", "sum"),
        hist_all_wkts=("is_bowler_wkt_int", "sum"),
        hist_all_prev=("prev", "sum"),
    )
    all_w_feats["hist_all_impact_rate"] = all_w_feats["hist_all_prev"] / np.maximum(1, all_w_feats["hist_all_dir"]) * 100.0
    all_w_feats["hist_all_econ"] = all_w_feats["hist_all_runs"] / np.maximum(1, all_w_feats["hist_all_balls"]) * 6.0
    bowl_tr_feat = bowl_crpi_tr.merge(all_w_feats, left_on="player_id", right_index=True, how="inner")

    bw_fu = future_df[future_df["bowler_id"].notna()].copy()
    is_nf = bw_fu["extras_type"].isin(["byes", "legbyes", "Penalty"])
    bw_fu["dir"] = (bw_fu["is_legal"] & (~is_nf)).astype(int)
    bw_fu["prev"] = np.where(is_nf, 0.0, (bw_fu["expected_bowler_runs"].fillna(0) - bw_fu["bowler_runs_conceded"]) + 10.0 * (bw_fu["is_bowler_wkt_int"] - bw_fu["expected_bowler_wkt"].fillna(0)))
    fu_w_all = bw_fu.groupby("bowler_id").agg(fu_all_balls=("is_legal_int", "sum"), fu_all_dir=("dir", "sum"), fu_all_prev=("prev", "sum"))
    fu_w_hp = bw_fu[bw_fu["is_high_pressure"]].groupby("bowler_id").agg(fu_hp_balls=("is_legal_int", "sum"), fu_hp_dir=("dir", "sum"), fu_hp_prev=("prev", "sum"))
    fu_w = fu_w_all.join(fu_w_hp, how="left").fillna(0)
    fu_w["target_all_impact"] = fu_w["fu_all_prev"] / np.maximum(1, fu_w["fu_all_dir"]) * 100.0
    fu_w["target_hp_impact"] = np.where(fu_w["fu_hp_dir"] > 0, fu_w["fu_hp_prev"] / np.maximum(1, fu_w["fu_hp_dir"]) * 100.0, np.nan)

    bowl_merged = bowl_tr_feat.merge(fu_w, left_on="player_id", right_index=True, how="inner")
    return bat_merged, bowl_merged


def run_walkforward_forecasting(primary_state: pd.DataFrame):
    """
    Strict leakage-free walk-forward forecasting experiments:
    Fold 1: Train <=2024 -> Predict 2025
    Fold 2: Train <=2025 -> Predict 2026
    Uses role assignment fitted strictly on train_end!
    """
    baseline_rows = []
    exp_rows = []

    for tr_end, te_yr in [(2024, 2025), (2025, 2026)]:
        hist_raw = primary_state[primary_state["year"] <= tr_end].copy()
        fut_raw = primary_state[primary_state["year"] == te_yr].copy()
        br, wr = determine_player_roles(hist_raw)
        hist_raw["batter_role"] = hist_raw["striker_id"].map(br).fillna("Middle Order")
        hist_raw["bowler_role"] = hist_raw["bowler_id"].map(wr).fillna("Provisional")
        fut_raw["batter_role"] = fut_raw["striker_id"].map(br).fillna("Middle Order")
        fut_raw["bowler_role"] = fut_raw["bowler_id"].map(wr).fillna("Provisional")

        comb = pd.concat([hist_raw, fut_raw], ignore_index=True)
        comb = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(comb)))
        if "is_batter_out_int" not in comb.columns:
            comb["is_batter_out_int"] = comb["is_batter_out"].astype(int)
        if "is_bowler_wkt_int" not in comb.columns:
            comb["is_bowler_wkt_int"] = comb["is_bowler_wicket"].astype(int)

        tr_clean = comb[comb["year"] <= tr_end].copy()
        te_clean = comb[comb["year"] == te_yr].copy()

        bat_m, bowl_m = extract_strictly_historical_features(tr_clean, te_clean)

        # Evaluate both Target A (future HP impact, min 20 future HP balls & >=50 hist all balls) and Target B (future ALL impact, min 60 future all balls & >=100 hist all balls)
        for disc, mdf in [("Batting", bat_m), ("Bowling", bowl_m)]:
            for target_col, min_hist_b, min_fu_b, fu_col in [
                ("target_hp_impact", 100, 20, "fu_hp_balls"),
                ("target_all_impact", 100, 60, "fu_all_balls"),
            ]:
                sub = mdf[(mdf["hist_all_balls"] >= min_hist_b) & (mdf[fu_col] >= min_fu_b) & mdf[target_col].notna()].copy()
                if len(sub) < 20:
                    continue

                y = sub[target_col].values
                # Role mean null baseline
                role_means = sub.groupby("role")["hist_all_impact_rate"].mean().to_dict()
                y_role_null = sub["role"].map(role_means).fillna(0.0).values

                # Heavy Empirical Bayes shrunk historical ALL impact rate (n / (n + 300) toward role mean)
                n_h = sub["hist_all_balls"].values
                y_eb_all = (n_h / (n_h + 300.0)) * sub["hist_all_impact_rate"].values + (300.0 / (n_h + 300.0)) * y_role_null

                # Historical CRPI Score (standardized only for rank ordering -> scale to target via linear fit inside sub or report correlation)
                # Note: fit linear calibration slope from training target proxy (prior-year split inside <= tr_end) to stay strictly OOT!
                # Even simpler & cleaner: train Ridge/GBR on internal time split (<=tr_end-1 -> tr_end) inside training window!
                tr_inner_hist = tr_clean[tr_clean["year"] <= (tr_end - 1)]
                tr_inner_val = tr_clean[tr_clean["year"] == tr_end]
                tr_ib, tr_iw = extract_strictly_historical_features(tr_inner_hist, tr_inner_val)
                inner_df = tr_ib if disc == "Batting" else tr_iw
                inner_sub = inner_df[(inner_df["hist_all_balls"] >= 60) & (inner_df[fu_col] >= 20) & inner_df[target_col].notna()].copy()

                feat_cols = ["hist_all_impact_rate", "impact_rate", "resilience", "mad", "crpi_score"]
                if disc == "Batting":
                    feat_cols += ["hist_all_sr", "hist_boundary_pct", "hist_dot_pct"]
                else:
                    feat_cols += ["hist_all_econ"]

                X_in = inner_sub[feat_cols].fillna(0.0).values
                y_in = inner_sub[target_col].values
                X_te = sub[feat_cols].fillna(0.0).values

                # Fit Ridge, Lasso, GBR purely on inner <= tr_end data -> predict unseen te_yr!
                ridge = Ridge(alpha=500.0).fit(X_in, y_in)
                lasso = Lasso(alpha=1.0, max_iter=5000).fit(X_in, y_in)
                gbr = GradientBoostingRegressor(max_depth=2, n_estimators=40, learning_rate=0.05, random_state=42).fit(X_in, y_in)

                # Linearly calibrated Historical CRPI from inner split
                crpi_cal = Ridge(alpha=10.0).fit(inner_sub[["crpi_score"]].fillna(50.0).values, y_in)
                pred_crpi = crpi_cal.predict(sub[["crpi_score"]].fillna(50.0).values)

                conv_col = "hist_all_sr" if disc == "Batting" else "hist_all_econ"
                conv_cal = Ridge(alpha=10.0).fit(inner_sub[[conv_col]].fillna(0.0).values, y_in)
                pred_conv = conv_cal.predict(sub[[conv_col]].fillna(0.0).values)

                preds = {
                    "Baseline: Role-Mean Prior (Constant)": y_role_null,
                    "Baseline: Conventional Raw SR/Econ": pred_conv,
                    "Baseline: Historical CRPI Model C": pred_crpi,
                    "Baseline: Empirical Bayes Heavy Shrink (k=300 balls)": y_eb_all,
                    "Experimental: Ridge (alpha=500)": ridge.predict(X_te),
                    "Experimental: Lasso (alpha=1.0)": lasso.predict(X_te),
                    "Experimental: Shallow GBR (depth=2)": gbr.predict(X_te),
                }

                # Bootstrap CI for Spearman rho on test predictions
                rng = np.random.default_rng(42)
                for m_name, y_hat in preds.items():
                    mae = float(np.mean(np.abs(y - y_hat)))
                    rmse = float(np.sqrt(np.mean((y - y_hat) ** 2)))
                    rho, p_val = spearmanr(y, y_hat) if np.std(y_hat) > 1e-9 else (0.0, 1.0)
                    tau, _ = kendalltau(y, y_hat) if np.std(y_hat) > 1e-9 else (0.0, 1.0)

                    # 500-rep bootstrap CI on OOT Spearman rho
                    boot_rhos = []
                    n_s = len(y)
                    for _ in range(500):
                        idx = rng.integers(0, n_s, size=n_s)
                        if np.std(y_hat[idx]) > 1e-9 and np.std(y[idx]) > 1e-9:
                            boot_rhos.append(float(spearmanr(y[idx], y_hat[idx])[0]))
                    ci_lo = float(np.percentile(boot_rhos, 2.5)) if boot_rhos else np.nan
                    ci_hi = float(np.percentile(boot_rhos, 97.5)) if boot_rhos else np.nan

                    top10_true = set(np.argsort(-y)[:10])
                    top10_pred = set(np.argsort(-y_hat)[:10])
                    row_out = {
                        "fold": f"Train<= {tr_end} -> Test {te_yr}",
                        "discipline": disc,
                        "target": target_col,
                        "n_eval": len(sub),
                        "model": m_name,
                        "mae": round(mae, 2),
                        "rmse": round(rmse, 2),
                        "spearman_rho": round(float(rho), 4),
                        "rho_95ci_low": round(ci_lo, 4),
                        "rho_95ci_high": round(ci_hi, 4),
                        "spearman_pval": round(float(p_val), 4),
                        "kendall_tau": round(float(tau), 4),
                        "top10_overlap": len(top10_true.intersection(top10_pred)),
                    }
                    if m_name.startswith("Baseline"):
                        baseline_rows.append(row_out)
                    else:
                        exp_rows.append(row_out)

    return baseline_rows, exp_rows


def main():
    primary_state = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    primary_base = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")

    repro_rows = reproduce_reported_oot(primary_base)
    track_a = evaluate_track_a_retrospective(primary_base)
    base_rows, exp_rows = run_walkforward_forecasting(primary_state)

    pd.DataFrame(repro_rows).to_csv(OUT_DIR / "reported_oot_reproduction.csv", index=False)
    pd.DataFrame(base_rows).to_csv(OUT_DIR / "BASELINE_MODEL_COMPARISON.csv", index=False)
    pd.DataFrame(exp_rows).to_csv(OUT_DIR / "EXPERIMENTAL_MODEL_RESULTS.csv", index=False)
    with open(OUT_DIR / "track_a_retrospective.json", "w", encoding="utf-8") as f:
        json.dump(track_a, f, indent=2)

    print("Track A Retrospective:", json.dumps(track_a, indent=2))
    print("\nOOT Reproduction variants:")
    print(pd.DataFrame(repro_rows)[["config_label", "n_bat", "bat_spearman_rho", "n_bowl", "bowl_spearman_rho"]].to_string(index=False))
    print("\nWalk-Forward Target Summary (All + HP):")
    all_wf = pd.DataFrame(base_rows + exp_rows)
    print(all_wf[["fold", "discipline", "target", "n_eval", "model", "mae", "spearman_rho", "rho_95ci_low", "rho_95ci_high"]].to_string(index=False))


if __name__ == "__main__":
    main()
