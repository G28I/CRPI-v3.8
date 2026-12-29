"""
04_validation_output.py
Stage 04: Validation Suite, Sensitivity Testing, Bootstrap, Profiles, and Master Report.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.
"""

import argparse
import sys
import json
import logging
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    VALIDATION_DIR,
)
from src.validation import (
    run_causal_temporal_backtest,
    run_temporal_backtest,
    run_sensitivity_grid,
    run_match_level_bootstrap,
)
from src.reporting import (
    generate_player_dossiers,
    generate_visual_charts,
    write_master_methodology_report,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("04_validation_output")


def main():
    parser = argparse.ArgumentParser(description="Stage 04 CRPI Validation Pipeline")
    parser.add_argument(
        "--legacy-repro",
        action="store_true",
        help="Explicitly opt into reproducing legacy precomputed-frame temporal backtest into legacy_reproduction/",
    )
    args = parser.parse_args()

    logger.info("Starting Stage 04: Validation and Comprehensive Output Generation...")
    
    # 1. Load Data
    input_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    raw_state_path = PROCESSED_DATA_DIR / "primary_state.parquet"
    logger.info(f"Loading pressure baseline dataset from {input_path}...")
    df = pd.read_parquet(input_path)
    
    batters_path = OUTPUTS_DIR / "batter_rankings.csv"
    bowlers_path = OUTPUTS_DIR / "bowler_rankings.csv"
    ar_path = OUTPUTS_DIR / "allrounder_intelligence.csv"
    crossover_path = OUTPUTS_DIR / "emerging_crossover_analysis.csv"
    ledger_path = OUTPUTS_DIR / "exclusion_ledger.csv"
    
    batters_df = pd.read_csv(batters_path)
    bowlers_df = pd.read_csv(bowlers_path)
    ar_df = pd.read_csv(ar_path)
    crossover_df = pd.read_csv(crossover_path)
    ledger_df = pd.read_csv(ledger_path)
    
    # 2. Causal Temporal Rank-Stability Evaluation (P7-R11 compliant)
    if args.legacy_repro:
        legacy_dir = OUTPUTS_DIR / "legacy_reproduction"
        legacy_dir.mkdir(parents=True, exist_ok=True)
        logger.warning("LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE (--legacy-repro opt-in)")
        backtest_results = run_temporal_backtest(df, allow_legacy_contaminated_reproduction=True)
        backtest_path = legacy_dir / "legacy_temporal_backtest.json"
    else:
        logger.info("Executing Causal Chronological Temporal Rank-Stability Evaluation from primary_state.parquet...")
        raw_state_df = pd.read_parquet(raw_state_path)
        backtest_results = run_causal_temporal_backtest(raw_state_df, early_cutoff=2024)
        backtest_path = VALIDATION_DIR / "causal_temporal_backtest.json"

    with open(backtest_path, 'w') as f:
        json.dump(backtest_results, f, indent=2)
    logger.info(f"Saved temporal backtest results to {backtest_path}")
    logger.info(f"  Batting Spearman rho: {backtest_results['batting']['spearman_rho']:.3f} (p={backtest_results['batting']['spearman_p']:.4e})")
    logger.info(f"  Bowling Spearman rho: {backtest_results['bowling']['spearman_rho']:.3f} (p={backtest_results['bowling']['spearman_p']:.4e})")
    
    # 3. Sensitivity Analysis Grid
    logger.info("Executing Sensitivity Analysis Grid across model parameters...")
    sens_df = run_sensitivity_grid(df, batters_df, bowlers_df)
    sens_path = VALIDATION_DIR / "sensitivity_grid.csv"
    sens_df.to_csv(sens_path, index=False)
    logger.info(f"Saved sensitivity grid ({len(sens_df)} experiments) to {sens_path}")
    logger.info("\nSensitivity Grid Results Preview:\n" + sens_df.to_string(index=False))
    
    # 4. Match-Level Bootstrap Stability
    logger.info("Executing Match-Level Block Bootstrap (100 iterations)...")
    bat_boot, bowl_boot = run_match_level_bootstrap(df, batters_df, bowlers_df, n_iterations=100)
    bat_boot_path = VALIDATION_DIR / "bootstrap_batters.csv"
    bowl_boot_path = VALIDATION_DIR / "bootstrap_bowlers.csv"
    bat_boot.to_csv(bat_boot_path, index=False)
    bowl_boot.to_csv(bowl_boot_path, index=False)
    logger.info(f"Saved bootstrap stability tables to {bat_boot_path} and {bowl_boot_path}")
    
    # 5. Generate Individual Player Profiles & Red-Team Dossiers
    logger.info("Generating individual player evidence cards and Red-Team dossiers...")
    generate_player_dossiers(df, batters_df, bowlers_df, bat_boot, bowl_boot)
    
    # 6. Generate Publication Charts
    logger.info("Generating publication-quality charts...")
    generate_visual_charts(batters_df, bowlers_df, bat_boot, bowl_boot, sens_df)
    
    # 7. Write Comprehensive Master Methodology Report
    logger.info("Generating CRPI v3.8 Master Final Report...")
    write_master_methodology_report(
        batters_df=batters_df,
        bowlers_df=bowlers_df,
        ar_df=ar_df,
        crossover_df=crossover_df,
        sens_df=sens_df,
        backtest_results=backtest_results,
        bat_boot=bat_boot,
        bowl_boot=bowl_boot,
        ledger_df=ledger_df
    )
    
    logger.info("\nStage 04 completed successfully! All deliverables generated.\n")


if __name__ == "__main__":
    main()
