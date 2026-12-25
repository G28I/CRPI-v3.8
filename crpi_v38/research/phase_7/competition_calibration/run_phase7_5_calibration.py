"""
run_phase7_5_calibration.py
Phase 7.5 — Cross-Competition Performance Calibration & Crossover Audit.
Evaluates IPL vs T20I vs Emerging residuals, paired within-player crossover differentials,
Leave-One-Competition-Out (LOCO) stability, and double-adjustment risks.
"""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import ttest_rel, wilcoxon

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from crpi_v38.src.stat_utils import safe_spearman, top_k_player_ids

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "competition_calibration"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def compute_residual_diagnostics(df: pd.DataFrame):
    """Residual calibration diagnostics across comp_tier and role/phase."""
    rows = []
    # Team runs residuals overall
    for tier in ["IPL", "T20I", "Emerging"]:
        sub = df[df["comp_tier"] == tier]
        hp = sub[sub["is_high_pressure"]]

        bf = sub[sub["is_batter_ball_faced"]]
        bf_hp = hp[hp["is_batter_ball_faced"]]

        bl = sub[sub["is_legal"]]
        bl_hp = hp[hp["is_legal"]]

        rows.append({
            "comp_tier": tier,
            "matches": int(sub["match_id"].nunique()),
            "deliveries": int(len(sub)),
            "hp_deliveries": int(len(hp)),
            "hp_rate_pct": round(len(hp) / max(1, len(sub)) * 100.0, 2),
            "mean_team_runs_per_ball": round(float(sub["team_runs"].mean()), 4),
            "mean_team_residual_all": round(float((sub["team_runs"] - sub["expected_team_runs"]).mean()), 4),
            "mean_batter_residual_all": round(float((bf["batter_runs"] - bf["expected_batter_runs"]).mean()), 4),
            "mean_batter_residual_hp": round(float((bf_hp["batter_runs"] - bf_hp["expected_batter_runs"]).mean()), 4),
            "mean_bowler_run_residual_all": round(float((bl["bowler_chargeable_runs"] - bl["expected_bowler_runs"]).mean()), 4),
            "mean_bowler_run_residual_hp": round(float((bl_hp["bowler_chargeable_runs"] - bl_hp["expected_bowler_runs"]).mean()), 4),
        })

    # Phase breakdown inside each tier
    for tier in ["IPL", "T20I", "Emerging"]:
        for ph in ["powerplay", "middle", "death"]:
            sub = df[(df["comp_tier"] == tier) & (df["phase"] == ph)]
            if len(sub) == 0:
                continue
            bf = sub[sub["is_batter_ball_faced"]]
            bl = sub[sub["is_legal"]]
            rows.append({
                "comp_tier": f"{tier} ({ph})",
                "matches": int(sub["match_id"].nunique()),
                "deliveries": int(len(sub)),
                "hp_deliveries": int(sub["is_high_pressure"].sum()),
                "hp_rate_pct": round(float(sub["is_high_pressure"].mean() * 100.0), 2),
                "mean_team_runs_per_ball": round(float(sub["team_runs"].mean()), 4),
                "mean_team_residual_all": round(float((sub["team_runs"] - sub["expected_team_runs"]).mean()), 4),
                "mean_batter_residual_all": round(float((bf["batter_runs"] - bf["expected_batter_runs"]).mean()), 4),
                "mean_batter_residual_hp": round(float((bf[bf["is_high_pressure"]]["batter_runs"] - bf[bf["is_high_pressure"]]["expected_batter_runs"]).mean()), 4) if bf["is_high_pressure"].any() else np.nan,
                "mean_bowler_run_residual_all": round(float((bl["bowler_chargeable_runs"] - bl["expected_bowler_runs"]).mean()), 4),
                "mean_bowler_run_residual_hp": round(float((bl[bl["is_high_pressure"]]["bowler_chargeable_runs"] - bl[bl["is_high_pressure"]]["expected_bowler_runs"]).mean()), 4) if bl["is_high_pressure"].any() else np.nan,
            })

    res_df = pd.DataFrame(rows)
    res_df.to_csv(OUT_DIR / "COMPETITION_RESIDUAL_DIAGNOSTICS.csv", index=False)
    return res_df


def compute_within_player_crossover(df: pd.DataFrame):
    """
    Paired within-player performance comparison across IPL vs T20I (controlling for player ability).
    """
    rows = []
    # Batting crossover: players with >= 40 HP balls in IPL AND >= 40 HP balls in T20I (or >= 100 regular balls each)
    bf = df[df["is_batter_ball_faced"] & df["comp_tier"].isin(["IPL", "T20I"])].copy()
    bf["bat_add"] = (bf["batter_runs"] - bf["expected_batter_runs"].fillna(0)) - 10.0 * (bf["is_batter_out_int"] - bf["expected_batter_out"].fillna(0))
    hp_bf = bf[bf["is_high_pressure"]].groupby(["striker_id", "striker_name", "comp_tier"]).agg(
        balls=("batter_balls_faced", "sum"),
        runs=("batter_runs", "sum"),
        added=("bat_add", "sum"),
    ).unstack(fill_value=0)

    paired_bat = []
    if ("balls", "IPL") in hp_bf.columns and ("balls", "T20I") in hp_bf.columns:
        mask = (hp_bf[("balls", "IPL")] >= 40) & (hp_bf[("balls", "T20I")] >= 40)
        sub_b = hp_bf[mask]
        for (pid, pname), r in sub_b.iterrows():
            ipl_imp = r[("added", "IPL")] / r[("balls", "IPL")] * 100.0
            t20_imp = r[("added", "T20I")] / r[("balls", "T20I")] * 100.0
            ipl_sr = r[("runs", "IPL")] / r[("balls", "IPL")] * 100.0
            t20_sr = r[("runs", "T20I")] / r[("balls", "T20I")] * 100.0
            paired_bat.append({
                "discipline": "Batting",
                "player_id": pid,
                "player_name": pname,
                "ipl_hp_balls": int(r[("balls", "IPL")]),
                "t20i_hp_balls": int(r[("balls", "T20I")]),
                "ipl_impact_rate": round(float(ipl_imp), 2),
                "t20i_impact_rate": round(float(t20_imp), 2),
                "diff_ipl_minus_t20i": round(float(ipl_imp - t20_imp), 2),
                "ipl_hp_rate_sr_or_econ": round(float(ipl_sr), 2),
                "t20i_hp_rate_sr_or_econ": round(float(t20_sr), 2),
            })

    # Bowling crossover: >= 40 HP legal balls in BOTH IPL and T20I
    wl = df[df["bowler_id"].notna() & df["comp_tier"].isin(["IPL", "T20I"])].copy()
    is_n = wl["extras_type"].isin(["byes", "legbyes", "Penalty"])
    wl["dir"] = (wl["is_legal"] & (~is_n)).astype(int)
    wl["prev"] = np.where(is_n, 0.0, (wl["expected_bowler_runs"].fillna(0) - wl["bowler_runs_conceded"]) + 10.0 * (wl["is_bowler_wkt_int"] - wl["expected_bowler_wkt"].fillna(0)))
    hp_wl = wl[wl["is_high_pressure"]].groupby(["bowler_id", "bowler_name", "comp_tier"]).agg(
        balls=("is_legal_int", "sum"),
        dir_balls=("dir", "sum"),
        runs=("bowler_runs_conceded", "sum"),
        prev=("prev", "sum"),
    ).unstack(fill_value=0)

    paired_bowl = []
    if ("balls", "IPL") in hp_wl.columns and ("balls", "T20I") in hp_wl.columns:
        mask = (hp_wl[("balls", "IPL")] >= 40) & (hp_wl[("balls", "T20I")] >= 40)
        sub_w = hp_wl[mask]
        for (pid, pname), r in sub_w.iterrows():
            ipl_imp = r[("prev", "IPL")] / max(1, r[("dir_balls", "IPL")]) * 100.0
            t20_imp = r[("prev", "T20I")] / max(1, r[("dir_balls", "T20I")]) * 100.0
            ipl_ec = r[("runs", "IPL")] / max(1, r[("balls", "IPL")]) * 6.0
            t20_ec = r[("runs", "T20I")] / max(1, r[("balls", "T20I")]) * 6.0
            paired_bowl.append({
                "discipline": "Bowling",
                "player_id": pid,
                "player_name": pname,
                "ipl_hp_balls": int(r[("balls", "IPL")]),
                "t20i_hp_balls": int(r[("balls", "T20I")]),
                "ipl_impact_rate": round(float(ipl_imp), 2),
                "t20i_impact_rate": round(float(t20_imp), 2),
                "diff_ipl_minus_t20i": round(float(ipl_imp - t20_imp), 2),
                "ipl_hp_rate_sr_or_econ": round(float(ipl_ec), 2),
                "t20i_hp_rate_sr_or_econ": round(float(t20_ec), 2),
            })

    all_cross = pd.DataFrame(paired_bat + paired_bowl)
    all_cross.to_csv(OUT_DIR / "PLAYER_CROSSOVER_ANALYSIS.csv", index=False)

    # Summary paired t-tests
    summary = []
    for disc, sub_list in [("Batting", paired_bat), ("Bowling", paired_bowl)]:
        if len(sub_list) >= 3:
            sdf = pd.DataFrame(sub_list)
            t_stat, p_val = ttest_rel(sdf["ipl_impact_rate"], sdf["t20i_impact_rate"])
            sp_c = safe_spearman(sdf["ipl_impact_rate"], sdf["t20i_impact_rate"], min_samples=3)
            r_corr, r_p = sp_c["rho"], sp_c["p_value"]
            summary.append({
                "discipline": disc,
                "crossover_players_ge40b_each": len(sdf),
                "mean_ipl_impact": round(float(sdf["ipl_impact_rate"].mean()), 2),
                "mean_t20i_impact": round(float(sdf["t20i_impact_rate"].mean()), 2),
                "mean_diff_ipl_minus_t20i": round(float(sdf["diff_ipl_minus_t20i"].mean()), 2),
                "paired_t_pval": round(float(p_val), 4) if np.isfinite(p_val) else np.nan,
                "spearman_ipl_vs_t20i": round(float(r_corr), 4) if np.isfinite(r_corr) else np.nan,
                "spearman_pval": round(float(r_p), 4) if np.isfinite(r_p) else np.nan,
                "spearman_status": sp_c["status"],
            })
    return summary, all_cross


def run_leave_one_competition_out(df: pd.DataFrame):
    """Run Model C across competition subsets (Full, IPL Only, T20I Only, Exclude Emerging, Exclude World Cups)."""
    base_bat = calculate_batting_crpi(df, use_tier_multiplier=False)
    base_bowl = calculate_bowling_crpi(df, use_tier_multiplier=False)
    qb_ref_df = base_bat[base_bat["is_qualified"]].copy()
    qw_ref_df = base_bowl[base_bowl["is_qualified"]].copy()
    qb_ref = qb_ref_df.set_index("player_id")
    qw_ref = qw_ref_df.set_index("player_id")
    top10_b = top_k_player_ids(qb_ref_df, "crpi_score", k=10) if len(qb_ref_df) >= 10 else set()
    top10_w = top_k_player_ids(qw_ref_df, "crpi_score", k=10) if len(qw_ref_df) >= 10 else set()

    scenarios = [
        ("Full Policy A (All 3 Tiers)", df, 120, 10),
        ("Exclude Emerging (IPL + T20I Only)", df[df["comp_tier"] != "Emerging"], 120, 10),
        ("IPL Only (Strict Domestic Pinnacle)", df[df["comp_tier"] == "IPL"], 80, 7),
        ("T20I Only (Asia Cups + Bilaterals)", df[df["comp_tier"] == "T20I"], 80, 7),
        ("Exclude T20I Asia Cups (IPL + Bilaterals + Emg)", df[~(df["comp_tier"].eq("T20I") & df["comp_name"].str.contains("Asia Cup", case=False, na=False))], 120, 10),
    ]

    rows = []
    for label, sub_df, min_b, min_m in scenarios:
        b_res = calculate_batting_crpi(sub_df, min_balls_qualify=min_b, min_matches_qualify=min_m, use_tier_multiplier=False)
        w_res = calculate_bowling_crpi(sub_df, min_balls_qualify=min_b, min_matches_qualify=min_m, use_tier_multiplier=False)
        bq_df = b_res[b_res["is_qualified"]].copy()
        wq_df = w_res[w_res["is_qualified"]].copy()
        bq = bq_df.set_index("player_id")
        wq = wq_df.set_index("player_id")
        cb = list(set(qb_ref.index).intersection(bq.index))
        cw = list(set(qw_ref.index).intersection(wq.index))
        sp_b = safe_spearman(
            qb_ref.loc[cb, "qualified_rank"] if cb else [],
            bq.loc[cb, "qualified_rank"] if cb else [],
            min_samples=3,
        )
        sp_w = safe_spearman(
            qw_ref.loc[cw, "qualified_rank"] if cw else [],
            wq.loc[cw, "qualified_rank"] if cw else [],
            min_samples=3,
        )
        rb, rw = sp_b["rho"], sp_w["rho"]
        ob = len(top10_b.intersection(top_k_player_ids(bq_df, "crpi_score", k=10))) if (len(top10_b) == 10 and len(bq_df) >= 10) else np.nan
        ow = len(top10_w.intersection(top_k_player_ids(wq_df, "crpi_score", k=10))) if (len(top10_w) == 10 and len(wq_df) >= 10) else np.nan
        rows.append({
            "scenario": label,
            "matches": int(sub_df["match_id"].nunique()),
            "qual_gate": f"{min_b}b/{min_m}m",
            "qualified_batters": len(bq),
            "common_batters": len(cb),
            "batting_rho_vs_base": round(float(rb), 4) if np.isfinite(rb) else np.nan,
            "batting_rho_status": sp_b["status"],
            "batting_top10_overlap": ob,
            "qualified_bowlers": len(wq),
            "common_bowlers": len(cw),
            "bowling_rho_vs_base": round(float(rw), 4) if np.isfinite(rw) else np.nan,
            "bowling_rho_status": sp_w["status"],
            "bowling_top10_overlap": ow,
        })
    loco_df = pd.DataFrame(rows)
    loco_df.to_csv(OUT_DIR / "LEAVE_ONE_COMPETITION_OUT_RESULTS.csv", index=False)
    return loco_df


def main():
    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    res_df = compute_residual_diagnostics(df)
    cross_sum, cross_df = compute_within_player_crossover(df)
    loco_df = run_leave_one_competition_out(df)

    with open(OUT_DIR / "crossover_summary.json", "w", encoding="utf-8") as f:
        json.dump(cross_sum, f, indent=2)

    print("=== Residual Diagnostics ===")
    print(res_df.head(6).to_string(index=False))
    print("\n=== Paired Within-Player Crossover (IPL vs T20I) ===")
    print(json.dumps(cross_sum, indent=2))
    print("\n=== Leave-One-Competition-Out (LOCO) ===")
    print(loco_df.to_string(index=False))


if __name__ == "__main__":
    main()
