"""
CRPI v3.8 — Generate Phase 3 Experimental Outputs
Generates dedicated diagnostic and validation artifacts for Phase 3
in crpi_v38/outputs/phase3_experimental/ without touching original outputs.
"""

from pathlib import Path
import pandas as pd
import numpy as np

OUTPUT_DIR = Path("crpi_v38/outputs/phase3_experimental")
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

PARQUET_PATH = Path("crpi_v38/data/processed/pressure_baseline.parquet")
if not PARQUET_PATH.exists():
    raise FileNotFoundError(f"Parquet baseline not found at {PARQUET_PATH}")

print(f"Loading {PARQUET_PATH}...")
df = pd.read_parquet(PARQUET_PATH)
print(f"Loaded {len(df):,} deliveries across {df['match_id'].nunique()} matches.")

# ---------------------------------------------------------
# Artifact 1: Phase 3 Expected Baselines Summary by Pressure & Phase
# ---------------------------------------------------------
def categorize_pressure(row):
    if row.get('is_high_pressure', False):
        return 'High Pressure (Q >= 70)'
    elif row.get('is_medium_pressure', False):
        return 'Medium Pressure (30 <= Q < 70)'
    elif row.get('is_low_pressure', False):
        return 'Low Pressure (Q < 30)'
    return 'Other'

df['pressure_cohort'] = df.apply(categorize_pressure, axis=1)

summary_rows = []
for (cohort, ph), group in df.groupby(['pressure_cohort', 'phase']):
    balls_faced_group = group[group['is_batter_ball_faced'] == True]
    legal_group = group[group['is_legal'] == True]
    
    summary_rows.append({
        'pressure_cohort': cohort,
        'phase': ph,
        'total_deliveries': len(group),
        'batter_balls_faced': len(balls_faced_group),
        'legal_deliveries': len(legal_group),
        'actual_team_runs_per_del': round(group['total_delivery_runs'].mean(), 4),
        'expected_team_runs_per_del': round(group['expected_team_runs'].mean(), 4),
        'team_run_residual': round(group['total_delivery_runs'].mean() - group['expected_team_runs'].mean(), 4),
        'actual_batter_runs_per_bf': round(balls_faced_group['batter_runs'].mean(), 4),
        'expected_batter_runs_per_bf': round(balls_faced_group['expected_batter_runs'].mean(), 4),
        'batter_run_residual': round(balls_faced_group['batter_runs'].mean() - balls_faced_group['expected_batter_runs'].mean(), 4),
        'actual_bowler_runs_per_legal': round(legal_group['bowler_runs_conceded'].mean(), 4),
        'expected_bowler_runs_per_legal': round(legal_group['expected_bowler_runs'].mean(), 4),
        'bowler_run_residual': round(legal_group['bowler_runs_conceded'].mean() - legal_group['expected_bowler_runs'].mean(), 4),
        'actual_bowler_wkt_rate': round(legal_group['is_bowler_wkt_int'].mean(), 4),
        'expected_bowler_wkt_rate': round(legal_group['expected_bowler_wkt'].mean(), 4),
    })

summary_df = pd.DataFrame(summary_rows).sort_values(by=['pressure_cohort', 'phase'])
summary_path = OUTPUT_DIR / "phase3_expected_baselines_summary.csv"
summary_df.to_csv(summary_path, index=False)
print(f"Saved: {summary_path}")

# ---------------------------------------------------------
# Artifact 2: Illegal Delivery and Extras Audit
# ---------------------------------------------------------
extras_df = df[df['extras_type'].notna() & (df['extras_type'] != '')]
extras_summary = []
for etype, group in extras_df.groupby('extras_type'):
    pos_credit_count = (group['bowling_prevented_runs'] > 0).sum()
    extras_summary.append({
        'extras_type': etype,
        'delivery_count': len(group),
        'total_extras_runs': group['extras1_runs'].sum(),
        'total_batter_runs': group['batter_runs'].sum(),
        'total_bowler_chargeable_runs': group['bowler_chargeable_runs'].sum(),
        'mean_expected_bowler_runs': round(group['expected_bowler_runs'].mean(), 6),
        'max_expected_bowler_runs': round(group['expected_bowler_runs'].max(), 6),
        'mean_bowling_prevented_runs': round(group['bowling_prevented_runs'].mean(), 4),
        'positive_bowling_credit_deliveries': int(pos_credit_count),
        'positive_credit_pct': round(pos_credit_count / len(group) * 100, 2),
    })

extras_summary_df = pd.DataFrame(extras_summary).sort_values(by='delivery_count', ascending=False)
extras_path = OUTPUT_DIR / "phase3_illegal_delivery_audit.csv"
extras_summary_df.to_csv(extras_path, index=False)
print(f"Saved: {extras_path}")

# ---------------------------------------------------------
# Artifact 3: Case Study of Fours & Sixes off No-Balls (Overstep)
# ---------------------------------------------------------
noball_mask = df['extras_type'].str.lower().str.contains('overstep|no ball', na=False)
noball_boundaries = df[noball_mask & (df['batter_runs'] >= 4)].copy()
cols_to_keep = [
    'match_id', 'innings', 'overid', 'over_ball_num', 'striker_name', 'bowler_name',
    'batter_runs', 'extras1_runs', 'total_delivery_runs', 'bowler_chargeable_runs',
    'is_batter_ball_faced', 'is_legal',
    'expected_batter_runs', 'expected_bowler_runs',
    'batting_added_runs', 'bowling_prevented_runs'
]
available_cols = [c for c in cols_to_keep if c in noball_boundaries.columns]
noball_boundaries_subset = noball_boundaries[available_cols].sort_values(by='match_id')
noball_path = OUTPUT_DIR / "phase3_four_off_noball_audit.csv"
noball_boundaries_subset.to_csv(noball_path, index=False)
print(f"Saved {len(noball_boundaries_subset)} no-ball boundary cases to: {noball_path}")

# ---------------------------------------------------------
# Artifact 4: Competition Tier Calibration Summary
# ---------------------------------------------------------
tier_summary = []
for tier, group in df.groupby('comp_tier'):
    bf = group[group['is_batter_ball_faced'] == True]
    leg = group[group['is_legal'] == True]
    tier_summary.append({
        'comp_tier': tier,
        'matches': group['match_id'].nunique(),
        'total_deliveries': len(group),
        'mean_team_runs_per_del': round(group['total_delivery_runs'].mean(), 4),
        'mean_expected_team_runs': round(group['expected_team_runs'].mean(), 4),
        'mean_batter_runs_per_bf': round(bf['batter_runs'].mean(), 4),
        'mean_expected_batter_runs': round(bf['expected_batter_runs'].mean(), 4),
        'mean_bowler_runs_per_legal': round(leg['bowler_runs_conceded'].mean(), 4),
        'mean_expected_bowler_runs': round(leg['expected_bowler_runs'].mean(), 4),
        'bowler_wkt_rate_per_legal': round(leg['is_bowler_wkt_int'].mean(), 4),
        'expected_bowler_wkt_rate': round(leg['expected_bowler_wkt'].mean(), 4),
    })

tier_summary_df = pd.DataFrame(tier_summary)
tier_path = OUTPUT_DIR / "phase3_competition_tier_summary.csv"
tier_summary_df.to_csv(tier_path, index=False)
print(f"Saved: {tier_path}")

print("\n--- PHASE 3 EXPERIMENTAL OUTPUTS GENERATION COMPLETE ---")
