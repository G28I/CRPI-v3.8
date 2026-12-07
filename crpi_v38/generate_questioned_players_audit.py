import pandas as pd
import numpy as np
from pathlib import Path

# Paths
root = Path('.')
output_dir = Path('crpi_v38/outputs/final_submission/phase_6_2')
output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_parquet('crpi_v38/data/processed/primary_pressure_baseline.parquet')

bat_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
bowl_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

boot_bat = pd.read_csv('crpi_v38/outputs/final_submission/rankings/phase6_1_model_c_bootstrap_batters.csv')
boot_bowl = pd.read_csv('crpi_v38/outputs/final_submission/rankings/phase6_1_model_c_bootstrap_bowlers.csv')

# Candidate targets
questioned_batters = [
    ('Heinrich Klaasen', 4260),
    ('Rinku Singh', 4708),
    ('Marcus Stoinis', 2639),
    ('Shreyas Iyer', 3647),
    ('Virat Kohli', 47),
    ('Sam Curran', 4409),
    ('Daryl Mitchell', 4106),
]

questioned_bowlers = [
    ('Jasprit Bumrah', 2933),
    ('Mitchell Starc', 829),
    ('Jofra Archer', 3298),
    ('Arshdeep Singh', 6464),
    ('Jason Holder', 2633),
]

top10_batters = [(r['player_name'], int(r['player_id'])) for _, r in bat_c.head(10).iterrows()]
top10_bowlers = [(r['player_name'], int(r['player_id'])) for _, r in bowl_c.head(10).iterrows()]

cutoff_batters = [(r['player_name'], int(r['player_id'])) for _, r in bat_c.iloc[10:16].iterrows() if r['player_id'] != 4260]
cutoff_bowlers = [(r['player_name'], int(r['player_id'])) for _, r in bowl_c.iloc[10:16].iterrows() if r['player_id'] != 2933]

records = []

# Process Batters
all_bat_targets = [('Questioned', n, pid) for n, pid in questioned_batters] + \
                  [('Top 10', n, pid) for n, pid in top10_batters] + \
                  [('Cutoff Shoulder', n, pid) for n, pid in cutoff_batters]

# Deduplicate targets while preserving category priority
seen_bat = set()
dedup_bat = []
for cat, n, pid in all_bat_targets:
    if pid not in seen_bat:
        seen_bat.add(pid)
        dedup_bat.append((cat, n, pid))

for cat, name, pid in dedup_bat:
    # Check in Model C full
    m_row = bat_c[bat_c['player_id'] == pid]
    p_df = df[df['striker_id'] == pid]
    hp_df = p_df[p_df['is_high_pressure']]
    
    # Exposure breakdown
    comp_dist = hp_df.groupby('comp_tier')['is_batter_ball_faced'].sum().to_dict()
    comp_str = "; ".join([f"{k}: {v}b" for k, v in comp_dist.items()]) if comp_dist else "None"
    season_dist = hp_df.groupby('season')['is_batter_ball_faced'].sum().to_dict()
    season_str = "; ".join([f"{k}: {v}b" for k, v in season_dist.items()]) if season_dist else "None"
    exposure_str = f"Tiers: [{comp_str}] | Seasons: [{season_str}]"
    
    # Phase distribution
    phase_dist = hp_df.groupby('phase')['is_batter_ball_faced'].sum().to_dict()
    phase_str = "; ".join([f"{k}: {v}b" for k, v in phase_dist.items()]) if phase_dist else "None"

    if len(m_row) > 0 and m_row.iloc[0]['is_qualified']:
        row = m_row.iloc[0]
        rank_val = int(row['qualified_rank'])
        score_val = round(float(row['crpi_score']), 2)
        qual_status = "Qualified"
        excl_reason = "None (Qualified)"
        hp_balls = int(row['hp_balls'])
        hp_matches = int(row['hp_matches'])
        impact_val = f"{row['impact_rate']:+.2f} runs added per 100 balls"
        resilience_val = f"{row['resilience']:+.2f} SR pts"
        mad_val = f"{row['mad']:.2f} runs/100b"
        role_val = row['role']
        
        # Bootstrap stats
        b_row = boot_bat[boot_bat['player_id'] == pid]
        if len(b_row) > 0:
            b_s = b_row.iloc[0]
            boot_med = round(float(b_s['median_rank']), 1)
            boot_ci = f"[{b_s['rank_ci_90_low']:.1f}, {b_s['rank_ci_90_high']:.1f}]"
            boot_ret = f"{b_s['top10_retention_prob']*100.0:.1f}%"
        else:
            boot_med, boot_ci, boot_ret = "N/A", "N/A", "N/A"
    else:
        # Excluded player (e.g. Kohli)
        rank_val = "Excluded"
        score_val = "N/A"
        hp_balls = int(hp_df['is_batter_ball_faced'].sum())
        hp_matches = int(hp_df['match_id'].nunique())
        qual_status = "Excluded"
        excl_reason = f"Insufficient high-pressure exposure: {hp_balls} balls < 120 balls threshold ({hp_matches} matches)"
        impact_val = "N/A"
        resilience_val = "N/A"
        mad_val = "N/A"
        role_val = p_df['batter_role'].iloc[-1] if 'batter_role' in p_df.columns and len(p_df) > 0 else "Top Order"
        boot_med, boot_ci, boot_ret = "N/A", "N/A", "N/A"
        
    records.append({
        'candidate_category': cat,
        'discipline': 'Batting',
        'player_id': pid,
        'player_name': name,
        'model_c_rank': rank_val,
        'model_c_score': score_val,
        'qualification_status': qual_status,
        'exclusion_reason': excl_reason,
        'hp_exposure_balls': hp_balls,
        'hp_matches': hp_matches,
        'impact_rate': impact_val,
        'role_relative_resilience': resilience_val,
        'match_level_mad': mad_val,
        'role_classification': role_val,
        'hp_phase_breakdown': phase_str,
        'competition_season_exposure': exposure_str,
        'bootstrap_median_rank': boot_med,
        'bootstrap_90_ci': boot_ci,
        'top10_retention_pct': boot_ret
    })

# Process Bowlers
all_bowl_targets = [('Questioned', n, pid) for n, pid in questioned_bowlers] + \
                   [('Top 10', n, pid) for n, pid in top10_bowlers] + \
                   [('Cutoff Shoulder', n, pid) for n, pid in cutoff_bowlers]

seen_bowl = set()
dedup_bowl = []
for cat, n, pid in all_bowl_targets:
    if pid not in seen_bowl:
        seen_bowl.add(pid)
        dedup_bowl.append((cat, n, pid))

for cat, name, pid in dedup_bowl:
    m_row = bowl_c[bowl_c['player_id'] == pid]
    p_df = df[df['bowler_id'] == pid]
    hp_df = p_df[p_df['is_high_pressure']]
    
    comp_dist = hp_df.groupby('comp_tier')['is_legal_int'].sum().to_dict()
    comp_str = "; ".join([f"{k}: {v}b" for k, v in comp_dist.items()]) if comp_dist else "None"
    season_dist = hp_df.groupby('season')['is_legal_int'].sum().to_dict()
    season_str = "; ".join([f"{k}: {v}b" for k, v in season_dist.items()]) if season_dist else "None"
    exposure_str = f"Tiers: [{comp_str}] | Seasons: [{season_str}]"
    
    phase_dist = hp_df.groupby('phase')['is_legal_int'].sum().to_dict()
    phase_str = "; ".join([f"{k}: {v}b" for k, v in phase_dist.items()]) if phase_dist else "None"

    if len(m_row) > 0 and m_row.iloc[0]['is_qualified']:
        row = m_row.iloc[0]
        rank_val = int(row['qualified_rank'])
        score_val = round(float(row['crpi_score']), 2)
        qual_status = "Qualified"
        excl_reason = "None (Qualified)"
        hp_balls = int(row['hp_balls'])
        hp_matches = int(row['hp_matches'])
        impact_val = f"{row['impact_rate']:+.2f} runs prevented per 100 balls"
        resilience_val = f"{row['resilience']:+.2f} RPO"
        mad_val = f"{row['mad']:.2f} runs/100b"
        role_val = row['role']
        
        b_row = boot_bowl[boot_bowl['player_id'] == pid]
        if len(b_row) > 0:
            b_s = b_row.iloc[0]
            boot_med = round(float(b_s['median_rank']), 1)
            boot_ci = f"[{b_s['rank_ci_90_low']:.1f}, {b_s['rank_ci_90_high']:.1f}]"
            boot_ret = f"{b_s['top10_retention_prob']*100.0:.1f}%"
        else:
            boot_med, boot_ci, boot_ret = "N/A", "N/A", "N/A"
    else:
        rank_val = "Excluded"
        score_val = "N/A"
        hp_balls = int(hp_df['is_legal_int'].sum())
        hp_matches = int(hp_df['match_id'].nunique())
        qual_status = "Excluded"
        excl_reason = f"Insufficient high-pressure exposure: {hp_balls} balls < 120 balls threshold ({hp_matches} matches)"
        impact_val = "N/A"
        resilience_val = "N/A"
        mad_val = "N/A"
        role_val = p_df['bowler_role'].iloc[-1] if 'bowler_role' in p_df.columns and len(p_df) > 0 else "Unknown"
        boot_med, boot_ci, boot_ret = "N/A", "N/A", "N/A"
        
    records.append({
        'candidate_category': cat,
        'discipline': 'Bowling',
        'player_id': pid,
        'player_name': name,
        'model_c_rank': rank_val,
        'model_c_score': score_val,
        'qualification_status': qual_status,
        'exclusion_reason': excl_reason,
        'hp_exposure_balls': hp_balls,
        'hp_matches': hp_matches,
        'impact_rate': impact_val,
        'role_relative_resilience': resilience_val,
        'match_level_mad': mad_val,
        'role_classification': role_val,
        'hp_phase_breakdown': phase_str,
        'competition_season_exposure': exposure_str,
        'bootstrap_median_rank': boot_med,
        'bootstrap_90_ci': boot_ci,
        'top10_retention_pct': boot_ret
    })

res_df = pd.DataFrame(records)
res_df.to_csv(output_dir / 'questioned_players_final_model_c_audit.csv', index=False)
print(f"Generated questioned_players_final_model_c_audit.csv with {len(res_df)} rows.")
