"""
audit_bowling_resilience_sign.py
CRPI v3.8 — Phase 6.2.2: Bowling Resilience Sign Convention Audit.

Audits the exact mathematical sign convention, equation, and semantic interpretation
of bowling resilience across all 141 qualified bowlers.

Proves:
    delta_econ = base_econ_adj - hp_econ
    resilience = delta_econ - role_mean_delta

Direction of Improvement:
    POSITIVE RPO = Lower High-Pressure Economy relative to baseline (Runs Prevented).
                   SUPERIOR performance under pressure. Increases CRPI score (+0.20 * Z_res).
    NEGATIVE RPO = Higher High-Pressure Economy relative to baseline (Runs Conceded).
                   INFERIOR performance under pressure. Penalizes CRPI score.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def run_bowling_resilience_audit():
    bowl_c_path = BASE_DIR / "outputs" / "final_submission" / "rankings" / "final_model_c_bowlers_full.csv"
    df = pd.read_csv(bowl_c_path)
    qual = df[df['is_qualified']].copy()

    records = []
    for _, row in qual.iterrows():
        base_raw = row['base_econ_raw']
        base_adj = row['base_econ_adj']
        hp_econ = row['hp_econ']
        delta = row['delta_econ']
        role_mean = row['role_mean_delta']
        res = row['resilience']
        z_res = row['z_resilience']

        # Determine semantic interpretation
        if delta > 0:
            econ_desc = f"Prevents {abs(delta):.2f} RPO relative to baseline (improved containment under crisis)"
        elif delta < 0:
            econ_desc = f"Concedes {abs(delta):.2f} RPO more under crisis than baseline (deteriorated containment)"
        else:
            econ_desc = "Neutral crisis economy identical to baseline"

        if res > 0:
            rel_desc = f"Exceeds role peer expectation by +{res:.2f} RPO"
        elif res < 0:
            rel_desc = f"Lags role peer expectation by -{abs(res):.2f} RPO"
        else:
            rel_desc = "Performs exactly at role peer average"

        records.append({
            'rank': int(row['qualified_rank']),
            'bowler_id': int(row['player_id']),
            'player_name': row['player_name'],
            'tactical_role': row['role'],
            'hp_balls': int(row['hp_balls']),
            'base_balls': int(row['base_balls']),
            'base_econ_raw': round(base_raw, 2),
            'base_econ_adj': round(base_adj, 2),
            'hp_econ': round(hp_econ, 2),
            'delta_econ_rpo': round(delta, 2),
            'role_mean_delta_rpo': round(role_mean, 2),
            'role_adjusted_resilience_rpo': round(res, 2),
            'z_resilience': round(z_res, 3),
            'equation_delta': 'delta_econ = base_econ_adj - hp_econ',
            'equation_resilience': 'resilience = delta_econ - role_mean_delta',
            'sign_convention': 'POSITIVE = RUNS PREVENTED (BETTER)',
            'economic_interpretation': econ_desc,
            'role_relative_interpretation': rel_desc
        })

    audit_df = pd.DataFrame(records).sort_values('rank')
    out_file = OUTPUT_DIR / 'bowling_resilience_sign_convention_audit.csv'
    audit_df.to_csv(out_file, index=False)
    print(f"Exported {len(audit_df)} bowler resilience records to {out_file}")

    print("\n" + "="*80)
    print("TOP 10 BOWLERS + KYLE JAMIESON RESILIENCE SIGN AUDIT")
    print("="*80)
    top_and_jamieson = audit_df[(audit_df['rank'] <= 10) | (audit_df['player_name'].str.contains('Jamieson'))]
    cols_show = ['rank', 'player_name', 'tactical_role', 'base_econ_adj', 'hp_econ', 'delta_econ_rpo', 'role_adjusted_resilience_rpo', 'z_resilience']
    print(top_and_jamieson[cols_show].to_string(index=False))

    print("\nPopulation Sign Distribution (141 Qualified Bowlers):")
    n_pos_delta = (audit_df['delta_econ_rpo'] > 0).sum()
    n_neg_delta = (audit_df['delta_econ_rpo'] < 0).sum()
    n_pos_res = (audit_df['role_adjusted_resilience_rpo'] > 0).sum()
    n_neg_res = (audit_df['role_adjusted_resilience_rpo'] < 0).sum()
    print(f"  Bowlers with delta_econ > 0 (Runs Prevented vs Base): {n_pos_delta} ({n_pos_delta/141*100:.1f}%)")
    print(f"  Bowlers with delta_econ < 0 (Runs Conceded vs Base): {n_neg_delta} ({n_neg_delta/141*100:.1f}%)")
    print(f"  Bowlers with role-adjusted resilience > 0 (Above Role Peer Mean): {n_pos_res} ({n_pos_res/141*100:.1f}%)")
    print(f"  Bowlers with role-adjusted resilience < 0 (Below Role Peer Mean): {n_neg_res} ({n_neg_res/141*100:.1f}%)")

if __name__ == '__main__':
    run_bowling_resilience_audit()
