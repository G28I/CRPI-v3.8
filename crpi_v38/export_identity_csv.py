import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np

from test_no_resample_identity import (
    score_batting_replicate, score_bowling_replicate,
    bat_match_hp, bat_match_base, bowl_match_hp, bowl_match_base,
    bat_saved, bowl_saved
)

bat_calc = score_batting_replicate(bat_match_hp, bat_match_base)
bowl_calc = score_bowling_replicate(bowl_match_hp, bowl_match_base)

records = []

# Batters
q_bat_calc = bat_calc[bat_calc['is_qualified']].copy()
m_bat = pd.merge(q_bat_calc, bat_saved, on='player_id', suffixes=('_act', '_exp'))

for _, row in m_bat.iterrows():
    diff_score = abs(row['crpi_score_act'] - row['crpi_score_exp'])
    diff_rank = abs(row['qualified_rank_act'] - row['qualified_rank_exp'])
    passed = (diff_score < 1e-4) and (diff_rank == 0)
    records.append({
        'discipline': 'Batting',
        'player_id': int(row['player_id']),
        'player_name': row['player_name_exp'],
        'role': row['role_exp'],
        'hp_balls_expected': float(row['hp_balls_exp']),
        'hp_balls_actual': float(row['hp_balls_act']),
        'hp_balls_diff': abs(row['hp_balls_act'] - row['hp_balls_exp']),
        'hp_matches_expected': int(row['hp_matches_exp']),
        'hp_matches_actual': int(row['hp_matches_act']),
        'hp_matches_diff': abs(row['hp_matches_act'] - row['hp_matches_exp']),
        'impact_rate_expected': float(row['impact_rate_exp']),
        'impact_rate_actual': float(row['impact_rate_act']),
        'impact_rate_diff': abs(row['impact_rate_act'] - row['impact_rate_exp']),
        'resilience_expected': float(row['resilience_exp']),
        'resilience_actual': float(row['resilience_act']),
        'resilience_diff': abs(row['resilience_act'] - row['resilience_exp']),
        'mad_expected': float(row['mad_exp']),
        'mad_actual': float(row['mad_act']),
        'mad_diff': abs(row['mad_act'] - row['mad_exp']),
        'z_impact_expected': float(row['z_impact_exp']),
        'z_impact_actual': float(row['z_impact_act']),
        'z_impact_diff': abs(row['z_impact_act'] - row['z_impact_exp']),
        'z_resilience_expected': float(row['z_resilience_exp']),
        'z_resilience_actual': float(row['z_resilience_act']),
        'z_resilience_diff': abs(row['z_resilience_act'] - row['z_resilience_exp']),
        'z_mad_expected': float(row['z_mad_exp']),
        'z_mad_actual': float(row['z_mad_act']),
        'z_mad_diff': abs(row['z_mad_act'] - row['z_mad_exp']),
        'crpi_raw_expected': float(row['crpi_raw_exp']),
        'crpi_raw_actual': float(row['crpi_raw_act']),
        'crpi_raw_diff': abs(row['crpi_raw_act'] - row['crpi_raw_exp']),
        'role_mu_raw_expected': float(row['role_mu_raw_exp']),
        'role_mu_raw_actual': float(row['role_mu_raw_act']),
        'role_mu_raw_diff': abs(row['role_mu_raw_act'] - row['role_mu_raw_exp']),
        'shrinkage_weight_expected': float(row['shrinkage_weight_exp']),
        'shrinkage_weight_actual': float(row['shrinkage_weight_act']),
        'shrinkage_weight_diff': abs(row['shrinkage_weight_act'] - row['shrinkage_weight_exp']),
        'crpi_shrunk_expected': float(row['crpi_shrunk_exp']),
        'crpi_shrunk_actual': float(row['crpi_shrunk_act']),
        'crpi_shrunk_diff': abs(row['crpi_shrunk_act'] - row['crpi_shrunk_exp']),
        'crpi_final_expected': float(row['crpi_final_exp']),
        'crpi_final_actual': float(row['crpi_final_act']),
        'crpi_final_diff': abs(row['crpi_final_act'] - row['crpi_final_exp']),
        'crpi_score_expected': float(row['crpi_score_exp']),
        'crpi_score_actual': float(row['crpi_score_act']),
        'crpi_score_diff': diff_score,
        'qualified_rank_expected': int(row['qualified_rank_exp']),
        'qualified_rank_actual': int(row['qualified_rank_act']),
        'rank_diff': int(diff_rank),
        'tolerance': 1e-4,
        'status': 'PASS' if passed else 'FAIL'
    })

# Bowlers
q_bowl_calc = bowl_calc[bowl_calc['is_qualified']].copy()
m_bowl = pd.merge(q_bowl_calc, bowl_saved, on='player_id', suffixes=('_act', '_exp'))

for _, row in m_bowl.iterrows():
    diff_score = abs(row['crpi_score_act'] - row['crpi_score_exp'])
    diff_rank = abs(row['qualified_rank_act'] - row['qualified_rank_exp'])
    passed = (diff_score < 1e-4) and (diff_rank == 0)
    records.append({
        'discipline': 'Bowling',
        'player_id': int(row['player_id']),
        'player_name': row['player_name_exp'],
        'role': row['role_exp'],
        'hp_balls_expected': float(row['hp_balls_exp']),
        'hp_balls_actual': float(row['hp_balls_act']),
        'hp_balls_diff': abs(row['hp_balls_act'] - row['hp_balls_exp']),
        'hp_matches_expected': int(row['hp_matches_exp']),
        'hp_matches_actual': int(row['hp_matches_act']),
        'hp_matches_diff': abs(row['hp_matches_act'] - row['hp_matches_exp']),
        'impact_rate_expected': float(row['impact_rate_exp']),
        'impact_rate_actual': float(row['impact_rate_act']),
        'impact_rate_diff': abs(row['impact_rate_act'] - row['impact_rate_exp']),
        'resilience_expected': float(row['resilience_exp']),
        'resilience_actual': float(row['resilience_act']),
        'resilience_diff': abs(row['resilience_act'] - row['resilience_exp']),
        'mad_expected': float(row['mad_exp']),
        'mad_actual': float(row['mad_act']),
        'mad_diff': abs(row['mad_act'] - row['mad_exp']),
        'z_impact_expected': float(row['z_impact_exp']),
        'z_impact_actual': float(row['z_impact_act']),
        'z_impact_diff': abs(row['z_impact_act'] - row['z_impact_exp']),
        'z_resilience_expected': float(row['z_resilience_exp']),
        'z_resilience_actual': float(row['z_resilience_act']),
        'z_resilience_diff': abs(row['z_resilience_act'] - row['z_resilience_exp']),
        'z_mad_expected': float(row['z_mad_exp']),
        'z_mad_actual': float(row['z_mad_act']),
        'z_mad_diff': abs(row['z_mad_act'] - row['z_mad_exp']),
        'crpi_raw_expected': float(row['crpi_raw_exp']),
        'crpi_raw_actual': float(row['crpi_raw_act']),
        'crpi_raw_diff': abs(row['crpi_raw_act'] - row['crpi_raw_exp']),
        'role_mu_raw_expected': float(row['role_mu_raw_exp']),
        'role_mu_raw_actual': float(row['role_mu_raw_act']),
        'role_mu_raw_diff': abs(row['role_mu_raw_act'] - row['role_mu_raw_exp']),
        'shrinkage_weight_expected': float(row['shrinkage_weight_exp']),
        'shrinkage_weight_actual': float(row['shrinkage_weight_act']),
        'shrinkage_weight_diff': abs(row['shrinkage_weight_act'] - row['shrinkage_weight_exp']),
        'crpi_shrunk_expected': float(row['crpi_shrunk_exp']),
        'crpi_shrunk_actual': float(row['crpi_shrunk_act']),
        'crpi_shrunk_diff': abs(row['crpi_shrunk_act'] - row['crpi_shrunk_exp']),
        'crpi_final_expected': float(row['crpi_final_exp']),
        'crpi_final_actual': float(row['crpi_final_act']),
        'crpi_final_diff': abs(row['crpi_final_act'] - row['crpi_final_exp']),
        'crpi_score_expected': float(row['crpi_score_exp']),
        'crpi_score_actual': float(row['crpi_score_act']),
        'crpi_score_diff': diff_score,
        'qualified_rank_expected': int(row['qualified_rank_exp']),
        'qualified_rank_actual': int(row['qualified_rank_act']),
        'rank_diff': int(diff_rank),
        'tolerance': 1e-4,
        'status': 'PASS' if passed else 'FAIL'
    })

out_df = pd.DataFrame(records)
out_path = 'crpi_v38/outputs/final_submission/phase_6_2_1/bootstrap_primary_scorer_identity_test.csv'
out_df.to_csv(out_path, index=False)
print(f"Exported {len(out_df)} rows to {out_path}")
print("Status counts:", out_df['status'].value_counts().to_dict())
print("Max score diff:", out_df['crpi_score_diff'].max())
print("Max rank diff:", out_df['rank_diff'].max())
