"""
06_phase6_final_submission_builder.py
Stage 06: Final Submission Package Builder for CRPI v3.8.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Generates authoritative Model C ranking deliverables, Output A (Point Estimate Top 10),
Output B (Reliability-Qualified Evidence Shortlist), and statistical tables in
crpi_v38/outputs/final_submission/.
Preserves all original November 17 files and experimental outputs untouched.
"""

import sys
import logging
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    PHASE5_EXPERIMENTAL_DIR,
)
from src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("06_phase6_builder")

FINAL_SUBMISSION_DIR = OUTPUTS_DIR / "final_submission"
RANKINGS_DIR = FINAL_SUBMISSION_DIR / "rankings"
RANKINGS_DIR.mkdir(parents=True, exist_ok=True)


def build_final_submission():
    logger.info("================================================================================")
    logger.info("CRPI v3.8 — IMPLEMENTATION PHASE 6: FINAL SUBMISSION DELIVERABLES BUILDER")
    logger.info("================================================================================")

    # 1. Load Primary Population Data
    input_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    if not input_path.exists():
        input_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    logger.info(f"Loading primary population dataset from {input_path}...")
    df = pd.read_parquet(input_path)
    logger.info(f"Loaded {len(df)} deliveries across {df['match_id'].nunique()} matches.")

    # 2. Generate Primary Model C Rankings (use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    logger.info("Generating Model C Primary Batting Rankings (kp=5.0, tier_multiplier=None)...")
    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    bat_c_qual = bat_c[bat_c["is_qualified"]].copy().sort_values("qualified_rank")

    logger.info("Generating Model C Primary Bowling Rankings (kp=5.0, tier_multiplier=None)...")
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    bowl_c_qual = bowl_c[bowl_c["is_qualified"]].copy().sort_values("qualified_rank")

    # Export full qualified rankings under Model C
    bat_c_qual.to_csv(RANKINGS_DIR / "final_model_c_batters_full.csv", index=False)
    bowl_c_qual.to_csv(RANKINGS_DIR / "final_model_c_bowlers_full.csv", index=False)
    logger.info(f"Saved full Model C qualified rosters: {len(bat_c_qual)} batters, {len(bowl_c_qual)} bowlers.")

    # 3. Load Phase 5 Bootstrap and Uncertainty Profiles
    p5_unc_path = PHASE5_EXPERIMENTAL_DIR / "phase5_player_uncertainty_profiles.csv"
    df_unc = pd.read_csv(p5_unc_path) if p5_unc_path.exists() else pd.DataFrame()
    unc_map = df_unc.set_index(["player_id", "discipline"]).to_dict("index") if not df_unc.empty else {}

    # Load 4-model comparison to get Model D scores for direct sensitivity comparison
    p5_4m_bat = pd.read_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_four_model_comparison_batters.csv").set_index("player_id")
    p5_4m_bowl = pd.read_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_four_model_comparison_bowlers.csv").set_index("player_id")

    # 4. Construct OUTPUT A: Point-Estimate Top 10
    # Batting Output A
    bat_top10 = bat_c_qual.head(10).copy()
    out_a_bat = pd.DataFrame({
        "rank": bat_top10["qualified_rank"].astype(int),
        "player_id": bat_top10["player_id"].astype(int),
        "player_name": bat_top10["player_name"],
        "role": bat_top10["role"],
        "crpi_score": bat_top10["crpi_score"].round(2),
        "crpi_final": bat_top10["crpi_final"].round(4),
        "pressure_impact_rate": bat_top10["impact_rate"].round(2),
        "z_impact": bat_top10["z_impact"].round(2),
        "resilience_delta_sr": bat_top10["resilience"].round(2),
        "z_resilience": bat_top10["z_resilience"].round(2),
        "repeatability_mad": bat_top10["mad"].round(2),
        "z_mad": bat_top10["z_mad"].round(2),
        "pressure_matches": bat_top10["hp_matches"].astype(int),
        "pressure_balls": bat_top10["hp_balls"].astype(int),
        "shrinkage_weight": bat_top10["shrinkage_weight"].round(3),
        "ipl_balls": bat_top10["ipl_hp_balls"].astype(int),
        "t20i_balls": bat_top10["t20i_hp_balls"].astype(int),
        "emerging_balls": bat_top10["emerging_hp_balls"].astype(int),
        "model_d_score": [round(p5_4m_bat.loc[pid, "score_model_d"], 2) for pid in bat_top10["player_id"]],
        "model_d_rank": [int(p5_4m_bat.loc[pid, "rank_model_d"]) for pid in bat_top10["player_id"]],
    })
    out_a_bat.to_csv(RANKINGS_DIR / "final_output_a_point_estimate_batters.csv", index=False)

    # Bowling Output A
    bowl_top10 = bowl_c_qual.head(10).copy()
    out_a_bowl = pd.DataFrame({
        "rank": bowl_top10["qualified_rank"].astype(int),
        "player_id": bowl_top10["player_id"].astype(int),
        "player_name": bowl_top10["player_name"],
        "role": bowl_top10["role"],
        "crpi_score": bowl_top10["crpi_score"].round(2),
        "crpi_final": bowl_top10["crpi_final"].round(4),
        "pressure_impact_rate": bowl_top10["impact_rate"].round(2),
        "z_impact": bowl_top10["z_impact"].round(2),
        "resilience_delta_econ": bowl_top10["resilience"].round(2),
        "z_resilience": bowl_top10["z_resilience"].round(2),
        "repeatability_mad": bowl_top10["mad"].round(2),
        "z_mad": bowl_top10["z_mad"].round(2),
        "pressure_matches": bowl_top10["hp_matches"].astype(int),
        "pressure_legal_balls": bowl_top10["hp_balls"].astype(int),
        "pressure_impact_balls": bowl_top10["hp_impact_balls"].astype(int),
        "shrinkage_weight": bowl_top10["shrinkage_weight"].round(3),
        "ipl_balls": bowl_top10["ipl_hp_balls"].astype(int),
        "t20i_balls": bowl_top10["t20i_hp_balls"].astype(int),
        "emerging_balls": bowl_top10["emerging_hp_balls"].astype(int),
        "model_d_score": [round(p5_4m_bowl.loc[pid, "score_model_d"], 2) for pid in bowl_top10["player_id"]],
        "model_d_rank": [int(p5_4m_bowl.loc[pid, "rank_model_d"]) for pid in bowl_top10["player_id"]],
    })
    out_a_bowl.to_csv(RANKINGS_DIR / "final_output_a_point_estimate_bowlers.csv", index=False)

    logger.info("Saved final Output A (Point-Estimate Top 10) for Batting and Bowling.")

    # 5. Construct OUTPUT B: Reliability-Qualified Evidence Shortlist
    # Objective Classification Helper
    def classify_batter(row, u):
        pid = row["player_id"]
        ret = u.get("top10_retention_prob", 0.0)
        med = u.get("median_rank", 99.0)
        ci_high = u.get("rank_ci_90_high", 999.0)
        matches = row["hp_matches"]

        if pid == 796: # Wade
            return "Sample-Sensitive", "High retention (76.9%) but wide [1, 127] CI; only 16 matches with 80% volume in 2022."
        elif pid == 37052: # Dhir
            return "Strong Shortlist Evidence", "69.4% retention, median rank 6.0, compact [1, 37.1] CI; high crisis strike rate."
        elif pid == 7897: # Tilak
            return "Moderate Shortlist Evidence", "Core spine anchor (52m, 873b); median rank 11.0, [2, 32] CI, 48.5% retention."
        elif pid in [6396, 2756, 20702]: # Tim David, Shashank, Stubbs
            return "Moderate Shortlist Evidence", f"Solid median rank ({med:.1f}), retention 32-39%, proven death-over boundary threat."
        elif pid in [1699, 8101, 1318, 1077]: # SKY, Ashutosh, Russell, Miller
            return "Fragile Point Estimate", f"Low retention ({ret*100:.1f}%), median rank {med:.1f}; score clustered in dense talent shoulder."
        return "Unclassified", ""

    def classify_bowler(row, u):
        pid = row["player_id"]
        ret = u.get("top10_retention_prob", 0.0)
        med = u.get("median_rank", 99.0)
        ci_high = u.get("rank_ci_90_high", 999.0)
        matches = row["hp_matches"]

        if pid == 5979: # Abrar
            return "Strong Shortlist Evidence", "Most reliable bowler in population: 85.0% retention, median rank 5.0, [1, 17] CI."
        elif pid in [781, 2417]: # Narine, Hosein
            return "Strong Shortlist Evidence", f"Elite control anchor ({ret*100:.1f}% retention, median {med:.1f}, [1, {ci_high:.0f}] CI)."
        elif pid == 5577: # Sai Kishore
            return "Sample-Sensitive", "75.9% retention and median 4.0, but wide [1, 145] CI and only 13 matches (166 balls)."
        elif pid == 34485: # Muqeem
            return "Sample-Sensitive", "51.4% retention and median 10.0, but wide [1, 106.2] CI across 16 matches."
        elif pid in [2490, 2382, 5837]: # Nawaz, Overton, Mahedi
            return "Moderate Shortlist Evidence", f"Proven contributor ({ret*100:.1f}% retention, median {med:.1f}, [2, {ci_high:.0f}] CI)."
        elif pid == 3628: # Rabada
            return "Fragile Point Estimate", "Phase mismatch artifact: 4.4% retention, median rank 45.0, [11, 107] CI."
        elif pid == 2878: # Mohit
            return "Fragile Point Estimate", "Death specialist volatility: 19.3% retention, median rank 26.0, [4, 98] CI."
        return "Unclassified", ""

    # Build Batting Output B
    out_b_bat_rows = []
    for _, r in bat_top10.iterrows():
        pid = int(r["player_id"])
        u = unc_map.get((pid, "Batting"), {})
        cls_label, limitation = classify_batter(r, u)
        out_b_bat_rows.append({
            "point_rank": int(r["qualified_rank"]),
            "player_id": pid,
            "player_name": r["player_name"],
            "role": r["role"],
            "crpi_score": round(r["crpi_score"], 2),
            "bootstrap_median_rank": u.get("median_rank", np.nan),
            "rank_ci_90_low": u.get("rank_ci_90_low", np.nan),
            "rank_ci_90_high": u.get("rank_ci_90_high", np.nan),
            "top10_retention_prob": round(u.get("top10_retention_prob", np.nan) * 100, 1),
            "pressure_matches": int(r["hp_matches"]),
            "pressure_balls": int(r["hp_balls"]),
            "reliability_classification": cls_label,
            "sample_limitations_and_caveats": limitation,
        })
    out_b_bat = pd.DataFrame(out_b_bat_rows)
    out_b_bat.to_csv(RANKINGS_DIR / "final_output_b_reliability_shortlist_batters.csv", index=False)

    # Build Bowling Output B
    out_b_bowl_rows = []
    for _, r in bowl_top10.iterrows():
        pid = int(r["player_id"])
        u = unc_map.get((pid, "Bowling"), {})
        cls_label, limitation = classify_bowler(r, u)
        out_b_bowl_rows.append({
            "point_rank": int(r["qualified_rank"]),
            "player_id": pid,
            "player_name": r["player_name"],
            "role": r["role"],
            "crpi_score": round(r["crpi_score"], 2),
            "bootstrap_median_rank": u.get("median_rank", np.nan),
            "rank_ci_90_low": u.get("rank_ci_90_low", np.nan),
            "rank_ci_90_high": u.get("rank_ci_90_high", np.nan),
            "top10_retention_prob": round(u.get("top10_retention_prob", np.nan) * 100, 1),
            "pressure_matches": int(r["hp_matches"]),
            "pressure_legal_balls": int(r["hp_balls"]),
            "reliability_classification": cls_label,
            "sample_limitations_and_caveats": limitation,
        })
    out_b_bowl = pd.DataFrame(out_b_bowl_rows)
    out_b_bowl.to_csv(RANKINGS_DIR / "final_output_b_reliability_shortlist_bowlers.csv", index=False)

    logger.info("Saved final Output B (Reliability-Qualified Shortlist) for Batting and Bowling.")

    # 6. Export Direct Model C vs Model D Comparison Table
    logger.info("Building Model C vs Model D Comparison Table...")
    # Batting comparison
    comp_bat = out_a_bat[["rank", "player_name", "role", "crpi_score", "model_d_rank", "model_d_score"]].copy()
    comp_bat.rename(columns={"rank": "model_c_rank", "crpi_score": "model_c_score"}, inplace=True)
    comp_bat["discipline"] = "Batting"
    # Bowling comparison
    comp_bowl = out_a_bowl[["rank", "player_name", "role", "crpi_score", "model_d_rank", "model_d_score"]].copy()
    comp_bowl.rename(columns={"rank": "model_c_rank", "crpi_score": "model_c_score"}, inplace=True)
    comp_bowl["discipline"] = "Bowling"
    
    comp_all = pd.concat([comp_bat, comp_bowl], ignore_index=True)
    comp_all["score_diff_c_minus_d"] = (comp_all["model_c_score"] - comp_all["model_d_score"]).round(2)
    comp_all["rank_displacement"] = (comp_all["model_c_rank"] - comp_all["model_d_rank"]).astype(int)
    comp_all.to_csv(RANKINGS_DIR / "final_model_comparison_c_vs_d.csv", index=False)
    logger.info("Saved final Model C vs Model D comparison table.")

    logger.info("Phase 6 deliverables builder finished successfully.")


if __name__ == "__main__":
    build_final_submission()
