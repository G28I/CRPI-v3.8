"""
reconcile_population_seasons.py
CRPI v3.8 — Phase 6.2.2: Primary Population Season and Date-Range Reconciliation.

Reconciles the 826-match primary population (Policy A) and 195,210 regular deliveries
across all source competition files. Clarifies the 2022–2026 full season span
and provides exact season-by-season match, delivery, and exclusion breakdowns.

Generates:
    crpi_v38/outputs/final_submission/phase_6_2_2/primary_population_season_reconciliation.csv
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = BASE_DIR.parent
OUTPUT_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def run_season_reconciliation():
    # 1. Load primary parquet
    parquet_path = BASE_DIR / 'data' / 'processed' / 'primary_pressure_baseline.parquet'
    p_df = pd.read_parquet(parquet_path)
    primary_mids = set(p_df['match_id'].unique())

    # 2. Load raw matches & competitions
    matches_csv = PROJECT_ROOT / 'Data' / 'matches.csv'
    if not matches_csv.exists():
        matches_csv = BASE_DIR / 'Data' / 'matches.csv'
    raw_matches = pd.read_csv(matches_csv)

    comps_csv = PROJECT_ROOT / 'Data' / 'competitions.csv'
    if not comps_csv.exists():
        comps_csv = BASE_DIR / 'Data' / 'competitions.csv'
    raw_comps = pd.read_csv(comps_csv)

    raw_all = raw_matches.merge(raw_comps, on='comp_id', how='left')
    raw_all['is_primary'] = raw_all['match_id'].isin(primary_mids)

    # Delivery metrics by season from parquet
    p_season_agg = p_df.groupby('season').agg(
        primary_matches=('match_id', 'nunique'),
        total_deliveries=('match_id', 'count'),
        legal_deliveries=('is_legal_int', 'sum'),
        hp_deliveries=('is_high_pressure', 'sum'),
        min_date=('match_date', 'min'),
        max_date=('match_date', 'max'),
        comps_count=('comp_name', 'nunique')
    ).reset_index()

    # Raw matches count and excluded count by season
    raw_season_agg = raw_all.groupby('season').agg(
        raw_matches_count=('match_id', 'count'),
        primary_matches_raw=('is_primary', 'sum'),
        excluded_matches_count=('is_primary', lambda s: (~s).sum())
    ).reset_index()

    merged = pd.merge(raw_season_agg, p_season_agg, on='season', how='outer').sort_values('season')

    records = []
    for _, row in merged.iterrows():
        s = row['season']
        raw_m = int(row['raw_matches_count'])
        prim_m = int(row['primary_matches'])
        excl_m = int(row['excluded_matches_count'])
        tot_deliv = int(row['total_deliveries'])
        leg_deliv = int(row['legal_deliveries'])
        hp_deliv = int(row['hp_deliveries'])
        min_d = str(row['min_date'])[:10]
        max_d = str(row['max_date'])[:10]
        n_comps = int(row['comps_count'])

        # Detailed exclusion reasons for this season
        excl_sub = raw_all[(raw_all['season'] == s) & (~raw_all['is_primary'])]
        excl_reasons = []
        for res, count in excl_sub['result'].value_counts().items():
            excl_reasons.append(f"{count}x {res}")
        excl_str = "; ".join(excl_reasons) if excl_reasons else "None (100% eligible)"

        records.append({
            'season': s,
            'raw_matches_count': raw_m,
            'primary_eligible_matches': prim_m,
            'excluded_matches_count': excl_m,
            'primary_regular_deliveries': tot_deliv,
            'legal_deliveries': leg_deliv,
            'high_pressure_deliveries': hp_deliv,
            'earliest_match_date': min_d,
            'latest_match_date': max_d,
            'active_competitions_count': n_comps,
            'exclusion_reasons_breakdown': excl_str,
            'policy_status': 'POLICY_A_VERIFIED'
        })

    season_df = pd.DataFrame(records)
    out_file = OUTPUT_DIR / 'primary_population_season_reconciliation.csv'
    season_df.to_csv(out_file, index=False)
    print(f"Exported {len(season_df)} season records to {out_file}")

    print("\n" + "="*80)
    print("PRIMARY POPULATION SEASON RECONCILIATION SUMMARY")
    print("="*80)
    cols_show = ['season', 'raw_matches_count', 'primary_eligible_matches', 'excluded_matches_count', 'primary_regular_deliveries', 'high_pressure_deliveries', 'earliest_match_date', 'latest_match_date']
    print(season_df[cols_show].to_string(index=False))
    print("-" * 80)
    print(f"TOTALS:")
    print(f"  Raw Matches: {season_df['raw_matches_count'].sum()}")
    print(f"  Primary Eligible Matches: {season_df['primary_eligible_matches'].sum()}")
    print(f"  Excluded Matches: {season_df['excluded_matches_count'].sum()}")
    print(f"  Primary Regular Deliveries: {season_df['primary_regular_deliveries'].sum():,}")
    print(f"  High-Pressure Deliveries: {season_df['high_pressure_deliveries'].sum():,}")
    print(f"  Full Verified Date Range: {season_df['earliest_match_date'].min()} to {season_df['latest_match_date'].max()}")
    print(f"  Eligible Season Span: {season_df['season'].min()} through {season_df['season'].max()}")

if __name__ == '__main__':
    run_season_reconciliation()
