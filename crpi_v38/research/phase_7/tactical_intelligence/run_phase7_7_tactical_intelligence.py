"""
run_phase7_7_tactical_intelligence.py
Phase 7.7 — Franchise Decision-Support & Data-Grounded Tactical Matchup Intelligence.
Strictly extracted from observable ball_by_ball features (pace vs spin, batter handedness,
phase effectiveness, chasing vs defending, venue consistency) with zero fabricated player traits.
"""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR, OUTPUTS_DIR
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "tactical_intelligence"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def compute_player_intelligence_matrix(df: pd.DataFrame):
    # primary_pressure_baseline.parquet already carries pace_or_spin, batting_type, and bowling_type
    m_df = df

    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False)
    boot_bat = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "corrected_model_c_bootstrap_batters.csv").set_index("player_id")
    boot_bowl = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "corrected_model_c_bootstrap_bowlers.csv").set_index("player_id")
    denom_df = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "bootstrap_retention_denominator_reconciliation.csv")
    denom_map = denom_df.set_index(["discipline", "player_id"]).to_dict("index")

    rows = []
    # 1. Qualified Batters Tactical Profile
    qb = bat_c[bat_c["is_qualified"]].sort_values("qualified_rank")
    for _, r in qb.iterrows():
        pid = r["player_id"]
        sub = m_df[(m_df["striker_id"] == pid) & (m_df["is_high_pressure"]) & (m_df["is_batter_ball_faced"])]
        bu = boot_bat.loc[pid] if pid in boot_bat.index else {}
        dm = denom_map.get(("Batting", pid), {})

        # Matchup: vs Pace vs Spin
        pace_sub = sub[sub["pace_or_spin"].astype(str).str.lower().str.contains("pace|fast|seam|medium", na=False)]
        spin_sub = sub[sub["pace_or_spin"].astype(str).str.lower().str.contains("spin|slow|break|orthodox|chinaman|leg", na=False)]
        # Context: Chase (Inn 2) vs Defend Setting (Inn 1)
        inn1 = sub[sub["innings"] == 1]
        inn2 = sub[sub["innings"] == 2]
        # Phase shares
        pp_b = int((sub["phase"] == "powerplay").sum())
        mid_b = int((sub["phase"] == "middle").sum())
        dth_b = int((sub["phase"] == "death").sum())
        n_b = max(1, len(sub))

        def sr_of(s):
            return round(float(s["batter_runs"].sum() / len(s) * 100.0), 1) if len(s) >= 15 else np.nan

        def imp_of(s):
            if len(s) < 15:
                return np.nan
            exp_r = s["expected_batter_runs"].fillna(0)
            exp_o = s["expected_batter_out"].fillna(0)
            add = (s["batter_runs"] - exp_r) - 10.0 * (s["is_batter_out_int"] - exp_o)
            return round(float(add.sum() / len(s) * 100.0), 1)

        handed = sub["batting_type"].dropna().mode()
        hand_str = str(handed.iloc[0]) if len(handed) else "Unknown"

        rows.append({
            "discipline": "Batting",
            "qualified_rank": int(r["qualified_rank"]),
            "player_id": pid,
            "player_name": r["player_name"],
            "role": r["role"],
            "handed_or_style": hand_str,
            "crpi_score": round(float(r["crpi_score"]), 2),
            "hp_balls": int(r["hp_balls"]),
            "hp_matches": int(r["hp_matches"]),
            "uncond_retention_pct": round(float(dm.get("unconditional_top10_probability", 0.0)) * 100.0, 1),
            "cond_retention_pct": round(float(dm.get("conditional_top10_probability", 0.0)) * 100.0, 1),
            "median_rank": float(bu.get("median_rank", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "ci_90_low": float(bu.get("rank_ci_90_low", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "ci_90_high": float(bu.get("rank_ci_90_high", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "pp_share_pct": round(pp_b / n_b * 100.0, 1),
            "mid_share_pct": round(mid_b / n_b * 100.0, 1),
            "death_share_pct": round(dth_b / n_b * 100.0, 1),
            "vs_pace_or_rhb_balls": len(pace_sub),
            "vs_pace_or_rhb_rate": sr_of(pace_sub),
            "vs_pace_or_rhb_impact": imp_of(pace_sub),
            "vs_spin_or_lhb_balls": len(spin_sub),
            "vs_spin_or_lhb_rate": sr_of(spin_sub),
            "vs_spin_or_lhb_impact": imp_of(spin_sub),
            "inn1_balls": len(inn1),
            "inn1_impact": imp_of(inn1),
            "inn2_balls": len(inn2),
            "inn2_impact": imp_of(inn2),
        })

    # 2. Qualified Bowlers Tactical Profile
    qw = bowl_c[bowl_c["is_qualified"]].sort_values("qualified_rank")
    for _, r in qw.iterrows():
        pid = r["player_id"]
        sub = m_df[(m_df["bowler_id"] == pid) & (m_df["is_high_pressure"]) & (m_df["is_legal"])]
        bu = boot_bowl.loc[pid] if pid in boot_bowl.index else {}
        dm = denom_map.get(("Bowling", pid), {})

        rhb_sub = sub[sub["batting_type"].astype(str).str.upper().str.contains("RHB|RIGHT", na=False)]
        lhb_sub = sub[sub["batting_type"].astype(str).str.upper().str.contains("LHB|LEFT", na=False)]
        inn1 = sub[sub["innings"] == 1]
        inn2 = sub[sub["innings"] == 2]

        pp_b = int((sub["phase"] == "powerplay").sum())
        mid_b = int((sub["phase"] == "middle").sum())
        dth_b = int((sub["phase"] == "death").sum())
        n_b = max(1, len(sub))

        def econ_of(s):
            return round(float(s["bowler_runs_conceded"].sum() / len(s) * 6.0), 2) if len(s) >= 15 else np.nan

        def bowl_imp_of(s):
            if len(s) < 15:
                return np.nan
            is_n = s["extras_type"].isin(["byes", "legbyes", "Penalty"])
            dir_b = max(1, int((s["is_legal"] & (~is_n)).sum()))
            prev = np.where(is_n, 0.0, (s["expected_bowler_runs"].fillna(0) - s["bowler_runs_conceded"]) + 10.0 * (s["is_bowler_wkt_int"] - s["expected_bowler_wkt"].fillna(0)))
            return round(float(prev.sum() / dir_b * 100.0), 1)

        btype = sub["bowling_type"].dropna().mode()
        bstyle = str(btype.iloc[0]) if len(btype) else "Unknown"

        rows.append({
            "discipline": "Bowling",
            "qualified_rank": int(r["qualified_rank"]),
            "player_id": pid,
            "player_name": r["player_name"],
            "role": r["role"],
            "handed_or_style": bstyle,
            "crpi_score": round(float(r["crpi_score"]), 2),
            "hp_balls": int(r["hp_balls"]),
            "hp_matches": int(r["hp_matches"]),
            "uncond_retention_pct": round(float(dm.get("unconditional_top10_probability", 0.0)) * 100.0, 1),
            "cond_retention_pct": round(float(dm.get("conditional_top10_probability", 0.0)) * 100.0, 1),
            "median_rank": float(bu.get("median_rank", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "ci_90_low": float(bu.get("rank_ci_90_low", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "ci_90_high": float(bu.get("rank_ci_90_high", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "pp_share_pct": round(pp_b / n_b * 100.0, 1),
            "mid_share_pct": round(mid_b / n_b * 100.0, 1),
            "death_share_pct": round(dth_b / n_b * 100.0, 1),
            "vs_pace_or_rhb_balls": len(rhb_sub),
            "vs_pace_or_rhb_rate": econ_of(rhb_sub),
            "vs_pace_or_rhb_impact": bowl_imp_of(rhb_sub),
            "vs_spin_or_lhb_balls": len(lhb_sub),
            "vs_spin_or_lhb_rate": econ_of(lhb_sub),
            "vs_spin_or_lhb_impact": bowl_imp_of(lhb_sub),
            "inn1_balls": len(inn1),
            "inn1_impact": bowl_imp_of(inn1),
            "inn2_balls": len(inn2),
            "inn2_impact": bowl_imp_of(inn2),
        })

    mat = pd.DataFrame(rows)
    mat.to_csv(OUT_DIR / "PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv", index=False)

    # Reliability-aware shortlist analysis: Top 10 Point Estimate vs Reliability Shortlist vs Sample-Qualified Role Leaders
    short_rows = []
    for disc in ["Batting", "Bowling"]:
        sub = mat[mat["discipline"] == disc].copy()
        # Sort by composite of retention, median rank, and CRPI score (reliability-first)
        rel_sorted = sub.sort_values(["uncond_retention_pct", "crpi_score"], ascending=[False, False]).head(15)
        for rank_rel, (_, rr) in enumerate(rel_sorted.iterrows(), start=1):
            short_rows.append({
                "discipline": disc,
                "reliability_order": rank_rel,
                "point_rank": int(rr["qualified_rank"]),
                "player_name": rr["player_name"],
                "role": rr["role"],
                "crpi_score": rr["crpi_score"],
                "hp_matches": rr["hp_matches"],
                "hp_balls": rr["hp_balls"],
                "uncond_retention_pct": rr["uncond_retention_pct"],
                "median_rank": rr["median_rank"],
                "ci_90": f"[{rr['ci_90_low']:.0f}, {rr['ci_90_high']:.0f}]",
                "reliability_tier": rr["reliability_tier"],
            })
    pd.DataFrame(short_rows).to_csv(OUT_DIR / "RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv", index=False)
    return mat


def main():
    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    mat = compute_player_intelligence_matrix(df)
    print("Generated tactical intelligence matrix rows:", len(mat))
    print("\nTop 10 Batters Tactical Splits (vs Pace / vs Spin / Inn1 / Inn2):")
    print(mat[(mat["discipline"] == "Batting") & (mat["qualified_rank"] <= 10)][
        ["qualified_rank", "player_name", "role", "handed_or_style", "vs_pace_or_rhb_impact", "vs_spin_or_lhb_impact", "inn1_impact", "inn2_impact"]
    ].rename(columns={"vs_pace_or_rhb_impact": "vs_pace_imp", "vs_spin_or_lhb_impact": "vs_spin_imp"}).to_string(index=False))
    print("\nTop 10 Bowlers Tactical Splits (vs RHB / vs LHB):")
    print(mat[(mat["discipline"] == "Bowling") & (mat["qualified_rank"] <= 10)][
        ["qualified_rank", "player_name", "role", "handed_or_style", "pp_share_pct", "death_share_pct", "vs_pace_or_rhb_impact", "vs_spin_or_lhb_impact"]
    ].rename(columns={"vs_pace_or_rhb_impact": "vs_rhb_imp", "vs_spin_or_lhb_impact": "vs_lhb_imp"}).to_string(index=False))


if __name__ == "__main__":
    main()
