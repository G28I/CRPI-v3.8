import pandas as pd
import numpy as np

# Load Model C full files
bat_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
bowl_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

# Load Model D files
bat_d = pd.read_csv('crpi_v38/outputs/phase4_experimental/phase4_batter_rankings.csv')
bowl_d = pd.read_csv('crpi_v38/outputs/phase4_experimental/phase4_bowler_rankings.csv')

bat_d_qual = bat_d[bat_d['is_qualified']].set_index('player_id')
bowl_d_qual = bowl_d[bowl_d['is_qualified']].set_index('player_id')

records = []

# Batting (129 players)
for _, r_c in bat_c.iterrows():
    pid = int(r_c['player_id'])
    r_d = bat_d_qual.loc[pid] if pid in bat_d_qual.index else None

    tier_m_d = float(r_d['tier_multiplier']) if r_d is not None else np.nan
    score_d = float(r_d['crpi_score']) if r_d is not None else np.nan
    rank_d = int(r_d['qualified_rank']) if r_d is not None else np.nan
    crpi_final_d = float(r_d['crpi_final']) if r_d is not None else np.nan

    score_c = float(r_c['crpi_score'])
    crpi_final_c = float(r_c['crpi_final'])
    rank_c = int(r_c['qualified_rank'])

    recon_score_c = 50.0 + (score_d - 50.0) / tier_m_d if not np.isnan(tier_m_d) and tier_m_d > 0 else np.nan
    diff = abs(score_c - recon_score_c) if not np.isnan(recon_score_c) else 0.0

    records.append({
        'discipline': 'Batting',
        'player_id': pid,
        'player_name': r_c['player_name'],
        'role': r_c['role'],
        'hp_balls': float(r_c['hp_balls']),
        'hp_matches': int(r_c['hp_matches']),
        'impact_rate': round(float(r_c['impact_rate']), 2),
        'z_impact': round(float(r_c['z_impact']), 4),
        'resilience': round(float(r_c['resilience']), 2),
        'z_resilience': round(float(r_c['z_resilience']), 4),
        'mad': round(float(r_c['mad']), 2),
        'z_mad': round(float(r_c['z_mad']), 4),
        'z_mad_inv': round(float(r_c['z_mad_inv']), 4),
        'crpi_raw': round(float(r_c['crpi_raw']), 4),
        'role_mu_raw': round(float(r_c['role_mu_raw']), 4),
        'shrinkage_weight': round(float(r_c['shrinkage_weight']), 4),
        'crpi_shrunk': round(float(r_c['crpi_shrunk']), 4),
        'model_d_tier_multiplier': round(tier_m_d, 4),
        'model_d_crpi_final': round(crpi_final_d, 4),
        'model_d_score': round(score_d, 4),
        'model_d_rank': rank_d,
        'model_c_tier_multiplier': 1.0000,
        'model_c_crpi_final': round(crpi_final_c, 4),
        'model_c_score': round(score_c, 4),
        'model_c_rank': rank_c,
        'delta_score_c_minus_d': round(score_c - score_d, 4),
        'reconciled_score_c_from_formula': round(recon_score_c, 4),
        'score_reconciliation_diff': diff,
        'reconciliation_status': 'EXACT MATCH' if diff < 1e-4 else 'DISCREPANCY'
    })

# Bowling (141 players)
for _, r_c in bowl_c.iterrows():
    pid = int(r_c['player_id'])
    r_d = bowl_d_qual.loc[pid] if pid in bowl_d_qual.index else None

    tier_m_d = float(r_d['tier_multiplier']) if r_d is not None else np.nan
    score_d = float(r_d['crpi_score']) if r_d is not None else np.nan
    rank_d = int(r_d['qualified_rank']) if r_d is not None else np.nan
    crpi_final_d = float(r_d['crpi_final']) if r_d is not None else np.nan

    score_c = float(r_c['crpi_score'])
    crpi_final_c = float(r_c['crpi_final'])
    rank_c = int(r_c['qualified_rank'])

    recon_score_c = 50.0 + (score_d - 50.0) / tier_m_d if not np.isnan(tier_m_d) and tier_m_d > 0 else np.nan
    diff = abs(score_c - recon_score_c) if not np.isnan(recon_score_c) else 0.0

    records.append({
        'discipline': 'Bowling',
        'player_id': pid,
        'player_name': r_c['player_name'],
        'role': r_c['role'],
        'hp_balls': float(r_c['hp_balls']),
        'hp_matches': int(r_c['hp_matches']),
        'impact_rate': round(float(r_c['impact_rate']), 2),
        'z_impact': round(float(r_c['z_impact']), 4),
        'resilience': round(float(r_c['resilience']), 2),
        'z_resilience': round(float(r_c['z_resilience']), 4),
        'mad': round(float(r_c['mad']), 2),
        'z_mad': round(float(r_c['z_mad']), 4),
        'z_mad_inv': round(float(r_c['z_mad_inv']), 4),
        'crpi_raw': round(float(r_c['crpi_raw']), 4),
        'role_mu_raw': round(float(r_c['role_mu_raw']), 4),
        'shrinkage_weight': round(float(r_c['shrinkage_weight']), 4),
        'crpi_shrunk': round(float(r_c['crpi_shrunk']), 4),
        'model_d_tier_multiplier': round(tier_m_d, 4),
        'model_d_crpi_final': round(crpi_final_d, 4),
        'model_d_score': round(score_d, 4),
        'model_d_rank': rank_d,
        'model_c_tier_multiplier': 1.0000,
        'model_c_crpi_final': round(crpi_final_c, 4),
        'model_c_score': round(score_c, 4),
        'model_c_rank': rank_c,
        'delta_score_c_minus_d': round(score_c - score_d, 4),
        'reconciled_score_c_from_formula': round(recon_score_c, 4),
        'score_reconciliation_diff': diff,
        'reconciliation_status': 'EXACT MATCH' if diff < 1e-4 else 'DISCREPANCY'
    })

recon_df = pd.DataFrame(records)
out_path = 'crpi_v38/outputs/final_submission/phase_6_2_1/model_c_score_transformation_reconciliation.csv'
recon_df.to_csv(out_path, index=False)
print(f"Exported {len(recon_df)} records to {out_path}")
print("Status counts:", recon_df['reconciliation_status'].value_counts().to_dict())
print("Max diff:", recon_df['score_reconciliation_diff'].max())

# Display representative players
reps = recon_df[recon_df['player_name'].isin(['Matthew Wade', 'Naman Dhir', 'Sai Kishore', 'Abrar Ahmed', 'Kagiso Rabada'])]
print("\n--- REPRESENTATIVE PLAYERS RECONCILIATION ---")
cols_rep = ['discipline', 'player_name', 'model_d_score', 'model_d_tier_multiplier', 'model_c_score', 'reconciled_score_c_from_formula', 'reconciliation_status']
print(reps[cols_rep].to_string(index=False))
