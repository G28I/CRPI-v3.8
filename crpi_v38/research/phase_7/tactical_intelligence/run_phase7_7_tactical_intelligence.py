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
from crpi_v38.src.crpi_scoring import (
    calculate_batting_crpi,
    calculate_bowling_crpi,
    compute_bowling_economy,
    compute_bowling_tactical_impact,
)

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "tactical_intelligence"


def compute_player_intelligence_matrix(df: pd.DataFrame, out_dir: Path = OUT_DIR):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    # primary_pressure_baseline.parquet already carries pace_or_spin, batting_type, and bowling_type
    m_df = df

    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False)

    # Primary uncertainty source: Phase 7.3 dynamic-role baseline-aware bootstrap
    p7_boot = pd.read_csv(OUTPUTS_DIR / "phase_7" / "bootstrap" / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv")
    p7_boot_map = p7_boot.set_index(["discipline", "player_id"]).to_dict("index")

    # Historical fixed-role comparison metrics (Phase 6.2.3)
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
        p7b = p7_boot_map.get(("Batting", pid), {})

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
            "bootstrap_source": "Phase 7.3 Dynamic-Role Baseline-Aware (1,000 reps)",
            "uncond_retention_pct": round(float(p7b["dr_ba_uncond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_uncond_top10_pct")) else np.nan,
            "cond_retention_pct": round(float(p7b["dr_ba_cond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_cond_top10_pct")) else np.nan,
            "qual_prob_pct": round(float(p7b["dr_ba_eval_pct"]), 1) if pd.notna(p7b.get("dr_ba_eval_pct")) else np.nan,
            "median_rank": float(p7b["dr_ba_median_rank"]) if pd.notna(p7b.get("dr_ba_median_rank")) else np.nan,
            "ci_90_low": float(p7b["dr_ba_ci90_low"]) if pd.notna(p7b.get("dr_ba_ci90_low")) else np.nan,
            "ci_90_high": float(p7b["dr_ba_ci90_high"]) if pd.notna(p7b.get("dr_ba_ci90_high")) else np.nan,
            "role_switch_pct": round(float(p7b["dr_ba_role_switch_pct"]), 1) if pd.notna(p7b.get("dr_ba_role_switch_pct")) else np.nan,
            "p6_fixed_uncond_retention_pct": round(float(dm["unconditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("unconditional_top10_probability")) else np.nan,
            "p6_fixed_cond_retention_pct": round(float(dm["conditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("conditional_top10_probability")) else np.nan,
            "p6_fixed_median_rank": float(bu.get("median_rank", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_low": float(bu.get("rank_ci_90_low", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_high": float(bu.get("rank_ci_90_high", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "historical_p6_fixed_role_reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY",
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
        # Do NOT filter out illegal deliveries before numerator calculations (wides/no-balls carry bowler-chargeable runs)
        sub = m_df[(m_df["bowler_id"] == pid) & (m_df["is_high_pressure"])]
        sub_legal = sub[sub["is_legal"].astype(bool)]
        bu = boot_bowl.loc[pid] if pid in boot_bowl.index else {}
        dm = denom_map.get(("Bowling", pid), {})
        p7b = p7_boot_map.get(("Bowling", pid), {})

        rhb_sub = sub[sub["batting_type"].astype(str).str.upper().str.contains("RHB|RIGHT", na=False)]
        lhb_sub = sub[sub["batting_type"].astype(str).str.upper().str.contains("LHB|LEFT", na=False)]
        inn1 = sub[sub["innings"] == 1]
        inn2 = sub[sub["innings"] == 2]

        # Preserve legal-ball-based phase exposure percentages
        pp_b = int((sub_legal["phase"] == "powerplay").sum())
        mid_b = int((sub_legal["phase"] == "middle").sum())
        dth_b = int((sub_legal["phase"] == "death").sum())
        n_b = max(1, len(sub_legal))

        def econ_of(s):
            val = compute_bowling_economy(s, min_legal_balls=15)
            return round(float(val), 2) if pd.notna(val) else np.nan

        def bowl_imp_of(s):
            val = compute_bowling_tactical_impact(s, min_legal_balls=15)
            return round(float(val), 1) if pd.notna(val) else np.nan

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
            "bootstrap_source": "Phase 7.3 Dynamic-Role Baseline-Aware (1,000 reps)",
            "uncond_retention_pct": round(float(p7b["dr_ba_uncond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_uncond_top10_pct")) else np.nan,
            "cond_retention_pct": round(float(p7b["dr_ba_cond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_cond_top10_pct")) else np.nan,
            "qual_prob_pct": round(float(p7b["dr_ba_eval_pct"]), 1) if pd.notna(p7b.get("dr_ba_eval_pct")) else np.nan,
            "median_rank": float(p7b["dr_ba_median_rank"]) if pd.notna(p7b.get("dr_ba_median_rank")) else np.nan,
            "ci_90_low": float(p7b["dr_ba_ci90_low"]) if pd.notna(p7b.get("dr_ba_ci90_low")) else np.nan,
            "ci_90_high": float(p7b["dr_ba_ci90_high"]) if pd.notna(p7b.get("dr_ba_ci90_high")) else np.nan,
            "role_switch_pct": round(float(p7b["dr_ba_role_switch_pct"]), 1) if pd.notna(p7b.get("dr_ba_role_switch_pct")) else np.nan,
            "p6_fixed_uncond_retention_pct": round(float(dm["unconditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("unconditional_top10_probability")) else np.nan,
            "p6_fixed_cond_retention_pct": round(float(dm["conditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("conditional_top10_probability")) else np.nan,
            "p6_fixed_median_rank": float(bu.get("median_rank", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_low": float(bu.get("rank_ci_90_low", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_high": float(bu.get("rank_ci_90_high", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "historical_p6_fixed_role_reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY",
            "reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "pp_share_pct": round(pp_b / n_b * 100.0, 1),
            "mid_share_pct": round(mid_b / n_b * 100.0, 1),
            "death_share_pct": round(dth_b / n_b * 100.0, 1),
            "vs_pace_or_rhb_balls": int(rhb_sub["is_legal"].astype(bool).sum()),
            "vs_pace_or_rhb_rate": econ_of(rhb_sub),
            "vs_pace_or_rhb_impact": bowl_imp_of(rhb_sub),
            "vs_spin_or_lhb_balls": int(lhb_sub["is_legal"].astype(bool).sum()),
            "vs_spin_or_lhb_rate": econ_of(lhb_sub),
            "vs_spin_or_lhb_impact": bowl_imp_of(lhb_sub),
            "inn1_balls": int(inn1["is_legal"].astype(bool).sum()),
            "inn1_impact": bowl_imp_of(inn1),
            "inn2_balls": int(inn2["is_legal"].astype(bool).sum()),
            "inn2_impact": bowl_imp_of(inn2),
        })

    mat = pd.DataFrame(rows)
    mat.to_csv(out_dir / "PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv", index=False)

    # Reliability-aware shortlist analysis using Phase 7.3 dynamic-role baseline-aware retention + deterministic tie-breaking
    short_rows = []
    for disc in ["Batting", "Bowling"]:
        sub = mat[mat["discipline"] == disc].copy()
        rel_sorted = sub.sort_values(
            ["uncond_retention_pct", "crpi_score", "player_id"],
            ascending=[False, False, True],
            na_position="last",
        ).head(15)
        for rank_rel, (_, rr) in enumerate(rel_sorted.iterrows(), start=1):
            ci_str = (
                f"[{rr['ci_90_low']:.0f}, {rr['ci_90_high']:.0f}]"
                if pd.notna(rr["ci_90_low"]) and pd.notna(rr["ci_90_high"])
                else "NA"
            )
            short_rows.append({
                "discipline": disc,
                "reliability_order": rank_rel,
                "point_rank": int(rr["qualified_rank"]),
                "player_id": int(rr["player_id"]),
                "player_name": rr["player_name"],
                "role": rr["role"],
                "crpi_score": rr["crpi_score"],
                "hp_matches": rr["hp_matches"],
                "hp_balls": rr["hp_balls"],
                "bootstrap_source": rr["bootstrap_source"],
                "uncond_retention_pct": rr["uncond_retention_pct"],
                "cond_retention_pct": rr["cond_retention_pct"],
                "qual_prob_pct": rr["qual_prob_pct"],
                "median_rank": rr["median_rank"],
                "ci_90": ci_str,
                "role_switch_pct": rr["role_switch_pct"],
                "p6_fixed_uncond_retention_pct": rr["p6_fixed_uncond_retention_pct"],
                "historical_p6_fixed_role_reliability_tier": rr["historical_p6_fixed_role_reliability_tier"],
                "dynamic_reliability_classification": rr["dynamic_reliability_classification"],
                "reliability_tier": rr["reliability_tier"],
            })
    pd.DataFrame(short_rows).to_csv(out_dir / "RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv", index=False)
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
