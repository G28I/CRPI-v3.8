"""
reconcile_score_transformation_final.py
CRPI v3.8 — Phase 6.2.2: Final Mathematical Score Transformation Reconciliation.

Reconciles the mathematical relationship between Model D (experimental tier-weighted)
and Model C (locked primary uniform tier = 1.00) across all 270 qualified players (129 batters, 141 bowlers).

Proves that:
    Score_C = 50.0 + (Score_D - 50.0) / m_{tier, i}
where m_{tier, i} is the player's true individual delivery-weighted tier multiplier:
    m_{tier, i} = sum_{j in HP deliveries} TierMultiplier_j / N_{hp_balls, i}

Demonstrates why the Phase 6.2.1 report text's published formula with a constant 0.85 denominator:
    Score_C = 50.0 + (Score_D - 50.0) / 0.85
was a typographic erratum that mistakenly substituted the bootstrap bug's clipped lower bound (0.85)
for the player's true individual point-estimate multiplier m_{tier, i}.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

# Set paths
BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

bat_c_path = BASE_DIR / "outputs" / "final_submission" / "rankings" / "final_model_c_batters_full.csv"
bowl_c_path = BASE_DIR / "outputs" / "final_submission" / "rankings" / "final_model_c_bowlers_full.csv"

bat_d_path = BASE_DIR / "outputs" / "phase4_experimental" / "phase4_batter_rankings.csv"
bowl_d_path = BASE_DIR / "outputs" / "phase4_experimental" / "phase4_bowler_rankings.csv"

def reconcile_discipline(c_path: Path, d_path: Path, discipline: str) -> pd.DataFrame:
    df_c = pd.read_csv(c_path)
    df_d = pd.read_csv(d_path)

    # Filter qualified
    df_c_qual = df_c[df_c['is_qualified']].copy() if 'is_qualified' in df_c.columns else df_c.copy()
    df_d_qual = df_d[df_d['is_qualified']].copy() if 'is_qualified' in df_d.columns else df_d.copy()

    merged = pd.merge(
        df_c_qual,
        df_d_qual,
        on='player_id',
        suffixes=('_c', '_d')
    )

    player_name = merged['player_name_c'] if 'player_name_c' in merged.columns else merged['player_id']
    role_col = 'batter_role_c' if 'batter_role_c' in merged.columns else ('bowler_role_c' if 'bowler_role_c' in merged.columns else 'role_c')
    tactical_role = merged[role_col] if role_col in merged.columns else merged.get('role', 'Unknown')

    hp_balls = merged['hp_balls_d']
    tier_mult_sum = merged['tier_mult_sum_d']
    m_tier = tier_mult_sum / hp_balls

    score_d = merged['crpi_score_d']
    score_c = merged['crpi_score_c']

    # Exact mathematical formula
    score_c_calc = 50.0 + (score_d - 50.0) / m_tier
    abs_err = np.abs(score_c - score_c_calc)
    rel_err = abs_err / score_c

    # Erroneous formula with fixed 0.85
    score_085 = 50.0 + (score_d - 50.0) / 0.85
    diff_085 = np.abs(score_c - score_085)

    res = pd.DataFrame({
        'player_id': merged['player_id'],
        'player_name': player_name,
        'discipline': discipline,
        'tactical_role': tactical_role,
        'hp_balls': hp_balls,
        'ipl_hp_balls': merged.get('ipl_hp_balls_d', np.nan),
        't20i_hp_balls': merged.get('t20i_hp_balls_d', np.nan),
        'emerging_hp_balls': merged.get('emerging_hp_balls_d', np.nan),
        'tier_mult_sum_d': tier_mult_sum,
        'individual_tier_mult': m_tier,
        'model_d_crpi_score': score_d,
        'model_c_crpi_score': score_c,
        'model_c_calculated_score': score_c_calc,
        'absolute_error': abs_err,
        'relative_error': rel_err,
        'erroneous_085_formula_score': score_085,
        'discrepancy_vs_085_formula': diff_085,
        'reconciliation_status': np.where(abs_err <= 1e-12, 'EXACT MATCH (<= 1e-12)', 'DISCREPANCY'),
        'rank_model_c': merged.get('rank_c', range(1, len(merged) + 1)),
        'rank_model_d': merged.get('rank_d', range(1, len(merged) + 1)),
    })
    return res

def main():
    print("Reconciling Batters (129)...")
    bat_res = reconcile_discipline(bat_c_path, bat_d_path, "Batting")
    print(f"Batters: max absolute error = {bat_res['absolute_error'].max():.3e}")

    print("Reconciling Bowlers (141)...")
    bowl_res = reconcile_discipline(bowl_c_path, bowl_d_path, "Bowling")
    print(f"Bowlers: max absolute error = {bowl_res['absolute_error'].max():.3e}")

    full_res = pd.concat([bat_res, bowl_res], ignore_index=True)
    out_file = OUTPUT_DIR / "score_transformation_final_reconciliation.csv"
    full_res.to_csv(out_file, index=False)
    print(f"Exported {len(full_res)} records to {out_file}")

    # Display audit of the 5 specific requested players
    named_players = ['Matthew Wade', 'Sai Kishore', 'Akeal Hosein', 'Naman Dhir', 'Abrar Ahmed']
    print("\n" + "="*80)
    print("NAMED CANDIDATE RECONCILIATION SUMMARY")
    print("="*80)
    for name in named_players:
        sub = full_res[full_res['player_name'].str.contains(name, case=False, na=False)]
        for _, row in sub.iterrows():
            print(f"Player: {row['player_name']} ({row['discipline']} - {row['tactical_role']})")
            print(f"  HP Balls: {row['hp_balls']:.0f} (IPL: {row['ipl_hp_balls']:.0f}, T20I: {row['t20i_hp_balls']:.0f}, Emerging: {row['emerging_hp_balls']:.0f})")
            print(f"  Delivery-Weighted Tier Multiplier (m_tier): {row['individual_tier_mult']:.6f}")
            print(f"  Model D Score: {row['model_d_crpi_score']:.4f}")
            print(f"  Model C Score (Authoritative): {row['model_c_crpi_score']:.4f}")
            print(f"  Model C Calculated (50 + (D - 50)/m_tier): {row['model_c_calculated_score']:.4f}")
            print(f"  Absolute Discrepancy: {row['absolute_error']:.2e}")
            print(f"  Phase 6.2.1 Erroneous Formula (50 + (D - 50)/0.85): {row['erroneous_085_formula_score']:.4f}")
            print(f"  Erroneous Discrepancy: {row['discrepancy_vs_085_formula']:.4f}")
            print(f"  Status: {row['reconciliation_status']}\n")

if __name__ == "__main__":
    main()
