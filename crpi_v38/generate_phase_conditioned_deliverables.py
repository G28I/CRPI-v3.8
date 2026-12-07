import pandas as pd
import numpy as np
from pathlib import Path

# Paths
root = Path('.')
output_dir = Path('crpi_v38/outputs/final_submission/phase_6_2')
output_dir.mkdir(parents=True, exist_ok=True)

df_primary = pd.read_parquet('crpi_v38/data/processed/primary_pressure_baseline.parquet')
bowl_c_full = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

# Load existing phase audit and comparison
df_shift = pd.read_csv('crpi_v38/outputs/final_submission/rankings/phase6_1_bowling_phase_shift_audit.csv')
df_comp = pd.read_csv('crpi_v38/outputs/final_submission/rankings/phase6_1_phase_conditioned_bowling_comparison.csv')

# Calculate exact phase-wise ball counts (LP and HP) for all 141 bowlers
df_bowl = df_primary[df_primary['bowler_id'].notna()].copy()

counts_records = []
pids = bowl_c_full['player_id'].tolist()

for pid in pids:
    pdf = df_bowl[df_bowl['bowler_id'] == pid]
    hp_pdf = pdf[pdf['is_high_pressure']]
    
    # Base condition per DEC-06: Death Specialist -> ~HP, Other -> LP (Q < 30)
    c_row = bowl_c_full[bowl_c_full['player_id'] == pid].iloc[0]
    role = c_row['role']
    is_death = (role == 'Death Specialist')
    base_pdf = pdf[~pdf['is_high_pressure']] if is_death else pdf[pdf['is_low_pressure']]
    
    hp_pp_balls = int((hp_pdf['phase'] == 'powerplay').sum())
    hp_mid_balls = int((hp_pdf['phase'] == 'middle').sum())
    hp_dth_balls = int((hp_pdf['phase'] == 'death').sum())
    hp_tot_balls = hp_pp_balls + hp_mid_balls + hp_dth_balls
    
    base_pp_balls = int((base_pdf['phase'] == 'powerplay').sum())
    base_mid_balls = int((base_pdf['phase'] == 'middle').sum())
    base_dth_balls = int((base_pdf['phase'] == 'death').sum())
    base_tot_balls = base_pp_balls + base_mid_balls + base_dth_balls
    
    counts_records.append({
        'player_id': pid,
        'hp_pp_balls': hp_pp_balls,
        'hp_mid_balls': hp_mid_balls,
        'hp_dth_balls': hp_dth_balls,
        'hp_total_balls': hp_tot_balls,
        'base_pp_balls': base_pp_balls,
        'base_mid_balls': base_mid_balls,
        'base_dth_balls': base_dth_balls,
        'base_total_balls': base_tot_balls
    })

df_counts = pd.DataFrame(counts_records)

# Merge datasets
m1 = bowl_c_full.merge(df_counts, on='player_id')
m2 = m1.merge(df_shift[['player_id', 'hp_pp_pct', 'hp_mid_pct', 'hp_dth_pct', 'base_pp_pct', 'base_mid_pct', 'base_dth_pct', 'death_phase_shift', 'is_severe_mismatch']], on='player_id')
m3 = m2.merge(df_comp[['player_id' if 'player_id' in df_comp.columns else 'player_name', 'rank_pm', 'rank_displacement_pm', 'crpi_score_pm', 'phase_matched_resilience']], on='player_name')

# Build Deliverable 6: phase_conditioned_bowling_sensitivity.csv
sens_cols = [
    'qualified_rank', 'player_id', 'player_name', 'role',
    'hp_balls', 'hp_pp_balls', 'hp_mid_balls', 'hp_dth_balls',
    'hp_pp_pct', 'hp_mid_pct', 'hp_dth_pct',
    'base_balls', 'base_pp_balls', 'base_mid_balls', 'base_dth_balls',
    'base_pp_pct', 'base_mid_pct', 'base_dth_pct',
    'death_phase_shift', 'is_severe_mismatch',
    'impact_rate', 'resilience', 'phase_matched_resilience',
    'mad', 'crpi_score', 'crpi_score_pm',
    'rank_pm', 'rank_displacement_pm'
]

df_sens = m3[sens_cols].rename(columns={
    'qualified_rank': 'primary_model_c_rank',
    'crpi_score': 'primary_model_c_score',
    'resilience': 'primary_resilience_rpo',
    'phase_matched_resilience': 'phase_matched_resilience_rpo',
    'impact_rate': 'primary_impact_rate_runs_per_100b',
    'crpi_score_pm': 'phase_matched_score',
    'rank_pm': 'phase_matched_rank',
    'rank_displacement_pm': 'rank_displacement'
}).sort_values('primary_model_c_rank')

df_sens.to_csv(output_dir / 'phase_conditioned_bowling_sensitivity.csv', index=False)
print(f"Saved phase_conditioned_bowling_sensitivity.csv with {len(df_sens)} rows.")

# Build Deliverable 7: phase_conditioned_bowling_rank_changes.csv
# Highlight rank changes, top 10 status changes, absolute displacements
rank_changes = df_sens[[
    'primary_model_c_rank', 'phase_matched_rank', 'rank_displacement',
    'player_id', 'player_name', 'role',
    'primary_model_c_score', 'phase_matched_score',
    'primary_resilience_rpo', 'phase_matched_resilience_rpo',
    'death_phase_shift', 'is_severe_mismatch'
]].copy()

rank_changes['in_primary_top10'] = rank_changes['primary_model_c_rank'] <= 10
rank_changes['in_phase_matched_top10'] = rank_changes['phase_matched_rank'] <= 10

def movement_status(row):
    if row['in_primary_top10'] and not row['in_phase_matched_top10']:
        return "Demoted from Top 10"
    elif not row['in_primary_top10'] and row['in_phase_matched_top10']:
        return "Promoted to Top 10"
    elif row['in_primary_top10'] and row['in_phase_matched_top10']:
        return "Retained in Top 10"
    elif row['rank_displacement'] > 5:
        return f"Climbed (+{row['rank_displacement']})"
    elif row['rank_displacement'] < -5:
        return f"Dropped ({row['rank_displacement']})"
    else:
        return "Stable"

rank_changes['movement_status'] = rank_changes.apply(movement_status, axis=1)
rank_changes['abs_rank_displacement'] = rank_changes['rank_displacement'].abs()

# Sort by absolute rank displacement and primary rank
df_rank_changes = rank_changes.sort_values(by=['in_primary_top10', 'abs_rank_displacement'], ascending=[False, False])
df_rank_changes.to_csv(output_dir / 'phase_conditioned_bowling_rank_changes.csv', index=False)
print(f"Saved phase_conditioned_bowling_rank_changes.csv with {len(df_rank_changes)} rows.")
