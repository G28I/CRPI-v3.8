"""
01_etl_state.py
Stage 01: ETL, Match State Reconstruction, and Data Integrity Pipeline.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.
"""

import sys
import os
import logging
from pathlib import Path

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
)
from src.etl_utils import (
    load_raw_data,
    build_exclusion_ledger,
    reconstruct_match_state,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("01_etl_state")


def main():
    logger.info("Starting Stage 01: ETL, Integrity Verification, and State Engine...")
    
    # 1. Load Raw Datasets
    logger.info("Loading raw data files...")
    datasets = load_raw_data()
    matches_df = datasets["matches"]
    competitions_df = datasets["competitions"]
    teams_df = datasets["teams"]
    mapping_df = datasets["competition_team_player_mapping"]
    p11_df = datasets["playing_eleven"]
    bbb_df = datasets["ball_by_ball"]
    
    # 2. Build Exclusion Ledger (Strict Policy A)
    logger.info("Auditing match integrity and building Exclusion Ledger (Policy A: strict 20-over primary)...")
    excluded_ids, exclusion_ledger_df = build_exclusion_ledger(
        matches_df=matches_df,
        competitions_df=competitions_df,
        bbb_df=bbb_df,
        strict_policy_a=True
    )
    logger.info(f"Identified {len(excluded_ids)} matches for exclusion from primary rankings.")
    
    # Save exclusion ledger
    ledger_path = OUTPUTS_DIR / "exclusion_ledger.csv"
    exclusion_ledger_df.to_csv(ledger_path, index=False)
    logger.info(f"Saved exclusion ledger to {ledger_path}")
    
    # Print sample exclusions
    logger.info("Exclusion reasons breakdown:\n" + exclusion_ledger_df['reason'].value_counts().to_string())
    
    # 3. Reconstruct Match State
    logger.info("Reconstructing continuous match state trajectories for Primary and Supplementary cohorts...")
    primary_state_df, supplementary_state_df, super_overs_df = reconstruct_match_state(
        bbb_df=bbb_df,
        matches_df=matches_df,
        competitions_df=competitions_df,
        excluded_match_ids=excluded_ids,
        return_supplementary=True,
        exclusion_ledger_df=exclusion_ledger_df
    )
    
    # Combine primary and supplementary for comprehensive master state ledger
    import pandas as pd
    master_state_df = pd.concat([primary_state_df, supplementary_state_df]).sort_values(
        by=['match_date', 'match_id', 'innings', 'overid', 'over_ball_num', 'innings_ball_num']
    ).reset_index(drop=True)
    
    logger.info(f"Primary state generated: {len(primary_state_df)} deliveries across {primary_state_df['match_id'].nunique()} matches.")
    logger.info(f"Supplementary state generated: {len(supplementary_state_df)} deliveries across {supplementary_state_df['match_id'].nunique()} matches.")
    logger.info(f"Master state generated: {len(master_state_df)} deliveries across {master_state_df['match_id'].nunique()} matches.")
    logger.info(f"Super overs preserved: {len(super_overs_df)} deliveries across {super_overs_df['match_id'].nunique()} matches.")
    
    # 4. Save Processed State
    primary_state_path = PROCESSED_DATA_DIR / "primary_state.parquet"
    primary_state_df.to_parquet(primary_state_path, index=False)
    logger.info(f"Saved primary state dataset to {primary_state_path}")
    
    supplementary_state_path = PROCESSED_DATA_DIR / "supplementary_state.parquet"
    supplementary_state_df.to_parquet(supplementary_state_path, index=False)
    logger.info(f"Saved supplementary state dataset to {supplementary_state_path}")
    
    master_state_path = PROCESSED_DATA_DIR / "master_state.parquet"
    master_state_df.to_parquet(master_state_path, index=False)
    logger.info(f"Saved master state dataset to {master_state_path}")
    
    super_overs_path = PROCESSED_DATA_DIR / "super_overs.parquet"
    super_overs_df.to_parquet(super_overs_path, index=False)
    logger.info(f"Saved super overs dataset to {super_overs_path}")
    
    # Summary Metrics
    logger.info("--- STAGE 01 SUMMARY ---")
    logger.info(f"Retained matches: {master_state_df['match_id'].nunique()}")
    logger.info(f"Total deliveries: {len(master_state_df)}")
    logger.info(f"Legal deliveries: {master_state_df['is_legal'].sum()}")
    logger.info(f"Wickets: {master_state_df['is_wicket'].sum()} (Bowler credited: {master_state_df['is_bowler_wicket'].sum()})")
    logger.info(f"Competitions: {master_state_df['comp_name'].nunique()}")
    logger.info(f"Seasons: {sorted(master_state_df['season'].unique())}")
    logger.info(f"Competition Tiers:\n{master_state_df['comp_tier'].value_counts().to_string()}")
    logger.info("Stage 01 completed successfully!\n")


if __name__ == "__main__":
    main()
