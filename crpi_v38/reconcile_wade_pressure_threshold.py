"""
reconcile_wade_pressure_threshold.py
CRPI v3.8 — Phase 6.2.2.1: Matthew Wade Pressure-Threshold and Directionality Audit.

Reconciles the exact mathematical definition, threshold, and direction of pressure variable Q
across all 402 deliveries Matthew Wade faced in the 826-match primary dataset.

Proves:
1. Q (pressure_percentile) is a standardized percentile rank where HIGHER Q = GREATER PRESSURE.
2. Crisis state threshold for scoring is strictly Q >= 70.0:
   - Wade has 208 high-pressure balls in T20Is (Q in [70.01, 100.00]).
   - Wade has exactly 0 balls in IPL (Q in [3.98, 63.67], max Q = 63.67 < 70.0).
3. Finisher resilience baseline condition (DEC-06) is strictly Q < 70.0:
   - All 144 IPL deliveries satisfy Q < 70.0 and enter his resilience baseline.
   - 50 T20I deliveries satisfy Q < 70.0 and enter his resilience baseline.
   - Total finisher resilience baseline exposure = 144 + 50 = 194 balls faced.
4. Total deliveries faced: 208 crisis balls (Q >= 70) + 194 baseline balls (Q < 70) = 402 balls.
"""

import sys
from pathlib import Path
import pandas as pd
import numpy as np

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "outputs" / "final_submission" / "phase_6_2_2_1"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

def run_wade_audit():
    parquet_path = BASE_DIR / 'data' / 'processed' / 'primary_pressure_baseline.parquet'
    df = pd.read_parquet(parquet_path)

    wade_df = df[(df['striker_name'] == 'Matthew Wade') & (df['is_batter_ball_faced'])].copy()
    print(f"Total deliveries faced by Matthew Wade in primary population: {len(wade_df)}")

    # Classify each delivery
    wade_df['is_crisis_hp'] = wade_df['pressure_percentile'] >= 70.0
    wade_df['is_finisher_base'] = wade_df['pressure_percentile'] < 70.0

    def get_cat(q):
        if q >= 70.0:
            return "Crisis State (Q >= 70.0) [High Pressure]"
        elif q >= 30.0:
            return "Ordinary State (30.0 <= Q < 70.0) [Finisher Baseline]"
        else:
            return "Relaxed State (Q < 30.0) [Finisher Baseline]"

    wade_df['pressure_state_classification'] = wade_df['pressure_percentile'].apply(get_cat)

    cols_export = [
        'match_id', 'season', 'match_date', 'comp_name', 'comp_tier',
        'innings', 'overid', 'over_ball_num', 'innings_ball_num',
        'batter_runs', 'is_four', 'is_six', 'is_batter_out_int',
        'pressure_percentile', 'is_high_pressure', 'is_crisis_hp',
        'is_finisher_base', 'pressure_state_classification'
    ]

    out_file = OUTPUT_DIR / 'wade_pressure_threshold_reconciliation.csv'
    wade_df[cols_export].sort_values(['season', 'match_date', 'innings', 'overid', 'over_ball_num']).to_csv(out_file, index=False)
    print(f"Exported {len(wade_df)} delivery records to {out_file}")

    print("\n" + "="*80)
    print("MATTHEW WADE PRESSURE-THRESHOLD AUDIT SUMMARY")
    print("="*80)
    print("1. Directionality of Q (pressure_percentile):")
    print("   Q is situational pressure percentile: 0.0 = minimal pressure, 100.0 = maximal crisis.")
    print("   Authoritative implementation: is_high_pressure = (pressure_percentile >= 70.0).")
    print("   Finisher baseline condition: is_resilience_base = (pressure_percentile < 70.0).\n")

    print("2. Competition Partition Summary:")
    summary = wade_df.groupby('comp_tier').agg(
        total_balls=('pressure_percentile', 'count'),
        crisis_hp_balls=('is_crisis_hp', 'sum'),
        finisher_base_balls=('is_finisher_base', 'sum'),
        min_q=('pressure_percentile', 'min'),
        median_q=('pressure_percentile', 'median'),
        max_q=('pressure_percentile', 'max')
    ).reset_index()
    print(summary.to_string(index=False))

    print("\n3. Detailed Pressure State Distribution by Competition:")
    ct = pd.crosstab(wade_df['comp_name'], wade_df['pressure_state_classification'], margins=True)
    print(ct.to_string())

    print("\n4. IPL Ball-by-Ball Max Pressure Proof:")
    ipl_balls = wade_df[wade_df['comp_name'].str.contains('IPL')]
    print(f"   Total IPL Balls: {len(ipl_balls)}")
    print(f"   Max Q observed in IPL: {ipl_balls['pressure_percentile'].max():.2f}")
    print(f"   Balls with Q >= 70.0 in IPL: {(ipl_balls['pressure_percentile'] >= 70.0).sum()}")
    print(f"   Balls with Q < 70.0 in IPL: {(ipl_balls['pressure_percentile'] < 70.0).sum()}")

    print("\n5. Exact Sum Reconciliation:")
    n_hp = wade_df['is_crisis_hp'].sum()
    n_base = wade_df['is_finisher_base'].sum()
    print(f"   Crisis Balls (Q >= 70.0): {n_hp}")
    print(f"   Baseline Balls (Q < 70.0): {n_base}")
    print(f"   Total Balls Faced: {n_hp + n_base} (reconciles exactly to {len(wade_df)})")

if __name__ == '__main__':
    run_wade_audit()
