"""
02_baselines_pressure.py
Stage 02: Baselines and Pressure Detection Engine.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.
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
    PRESSURE_PERCENTILE_DEFAULT,
    DEFAULT_SMOOTHING_K,
)
from src.pressure_engine import (
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
    build_hierarchical_lookups,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("02_baselines_pressure")


def main():
    logger.info("Starting Stage 02: Baselines and Pressure Engine...")
    
    input_path = PROCESSED_DATA_DIR / "master_state.parquet"
    logger.info(f"Loading master state from {input_path}...")
    df = pd.read_parquet(input_path)
    logger.info(f"Loaded {len(df)} deliveries across {df['match_id'].nunique()} matches.")
    
    # 1. Compute Dynamic Par and Chase Difficulty
    logger.info("Computing dynamic par projections and chase difficulty...")
    df = compute_dynamic_par_and_chase(df)
    
    # 2. Normalize Pressure Independently (Expanding Chronological Windows)
    logger.info(f"Normalizing pressure percentiles using expanding windows (Threshold: {PRESSURE_PERCENTILE_DEFAULT}%)...")
    df = normalize_pressure_expanding(df, threshold=PRESSURE_PERCENTILE_DEFAULT)
    
    # 3. Construct Hierarchical Expected-Performance Lookups
    logger.info(f"Building hierarchical lookups with parent-mean smoothing (k={DEFAULT_SMOOTHING_K})...")
    df = build_hierarchical_lookups(df, smoothing_k=DEFAULT_SMOOTHING_K)
    
    # 4. Isolate Primary and Supplementary Baselines
    primary_df = df[df['is_primary']].copy().reset_index(drop=True)
    supp_df = df[df['is_supplementary']].copy().reset_index(drop=True)
    
    primary_output_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    logger.info(f"Saving primary pressure baseline dataset ({len(primary_df)} deliveries) to {primary_output_path}...")
    primary_df.to_parquet(primary_output_path, index=False)
    
    # Canonical pressure baseline for downstream consumption (Policy A primary)
    canonical_output_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    logger.info(f"Saving canonical pressure baseline dataset ({len(primary_df)} deliveries) to {canonical_output_path}...")
    primary_df.to_parquet(canonical_output_path, index=False)
    
    supp_output_path = PROCESSED_DATA_DIR / "supplementary_pressure_baseline.parquet"
    logger.info(f"Saving supplementary pressure baseline dataset ({len(supp_df)} deliveries) to {supp_output_path}...")
    supp_df.to_parquet(supp_output_path, index=False)
    
    master_output_path = PROCESSED_DATA_DIR / "master_pressure_baseline.parquet"
    logger.info(f"Saving full master pressure baseline dataset ({len(df)} deliveries) to {master_output_path}...")
    df.to_parquet(master_output_path, index=False)
    
    # Audit & Summary (Primary Population)
    logger.info("--- STAGE 02 AUDIT & SUMMARY (PRIMARY POPULATION) ---")
    logger.info(f"Primary Deliveries: {len(primary_df):,}")
    hp_count = primary_df['is_high_pressure'].sum()
    hp_pct = (hp_count / len(primary_df)) * 100.0
    logger.info(f"High Pressure Deliveries: {hp_count:,} ({hp_pct:.2f}%)")
    
    logger.info("High Pressure Deliveries by Competition Tier:")
    logger.info(primary_df[primary_df['is_high_pressure']]['comp_tier'].value_counts().to_string())
    
    logger.info("High Pressure Deliveries by Phase:")
    logger.info(primary_df[primary_df['is_high_pressure']]['phase'].value_counts().to_string())
    
    logger.info("High Pressure Deliveries by Innings:")
    logger.info(primary_df[primary_df['is_high_pressure']]['innings'].value_counts().to_string())
    
    logger.info("Expected vs Actual Outcomes in High Pressure (Primary):")
    act_team = primary_df[primary_df['is_high_pressure']]['team_runs'].mean()
    exp_team = primary_df[primary_df['is_high_pressure']]['expected_team_runs'].mean()
    logger.info(f"  Team runs/delivery: Actual={act_team:.4f} | Expected={exp_team:.4f}")
    
    hp_faced = primary_df[primary_df['is_high_pressure'] & primary_df['is_batter_ball_faced']]
    act_bat = hp_faced['batter_runs'].mean()
    exp_bat = hp_faced['expected_batter_runs'].mean()
    logger.info(f"  Batter runs/delivery (faced): Actual={act_bat:.4f} | Expected={exp_bat:.4f}")
    
    hp_legal = primary_df[primary_df['is_high_pressure'] & primary_df['is_legal']]
    act_bowl = hp_legal['bowler_chargeable_runs'].mean()
    exp_bowl = hp_legal['expected_bowler_runs'].mean()
    logger.info(f"  Bowler runs/delivery (legal): Actual={act_bowl:.4f} | Expected={exp_bowl:.4f}")
    
    act_wkt = hp_legal['is_bowler_wicket'].mean()
    exp_wkt = hp_legal['expected_bowler_wkt'].mean()
    logger.info(f"  Bowler wickets/delivery (legal): Actual={act_wkt:.4f} | Expected={exp_wkt:.4f}")
    
    # Audit wide deliveries
    wides = primary_df[primary_df['extras_type'] == 'wide']
    prev_wides = wides['bowling_prevented_runs']
    logger.info("Wide Delivery Attribution Check (Primary):")
    logger.info(f"  Total wides: {len(wides):,}")
    logger.info(f"  Max prevented runs on wide: {prev_wides.max():.2f} (must be <= -1.0)")
    logger.info(f"  Positive credit count on wide: {(prev_wides > 0).sum()} (must be 0)")
    
    # Audit Model B Byes & Leg-Byes Neutral Treatment
    byes_legbyes = primary_df[primary_df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])]
    prev_byes = byes_legbyes['bowling_prevented_runs']
    logger.info("Model B Non-Bowler Extras Check (Primary):")
    logger.info(f"  Total byes/leg-byes: {len(byes_legbyes):,}")
    logger.info(f"  Non-zero prevented credit count: {(prev_byes != 0.0).sum()} (must be 0 under Model B)")
    logger.info(f"  Mean prevented runs: {prev_byes.mean():.4f} (must be identically 0.0000)")
    
    logger.info("Stage 02 completed successfully!\n")


if __name__ == "__main__":
    main()
