"""
03_crpi_calculator.py
Stage 03: CRPI Scoring Pipeline and Primary Rankings Generator (Phase 4 Implementation).
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.

Generates all 8 Phase 4 experimental deliverables in outputs/phase4_experimental/
without modifying or overwriting the original November 17 rankings.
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
    OUTPUTS_DIR,
    PHASE4_EXPERIMENTAL_DIR,
    DEFAULT_WEIGHTS,
    PLAYER_SHRINKAGE_KP,
    MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
)
from src.crpi_scoring import (
    calculate_batting_crpi,
    calculate_bowling_crpi,
    compute_allrounder_intelligence,
    analyze_emerging_crossover,
    generate_player_score_breakdowns,
    generate_role_population_diagnostics,
    generate_shrinkage_grid_comparison,
    generate_tier_multiplier_audit,
    generate_resilience_baseline_report,
    generate_qualification_audit,
    generate_mad_role_diagnostics,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("03_crpi_calculator")


def main():
    logger.info("Starting Stage 03: CRPI Scoring Engine (Phase 4 Implementation)...")
    logger.info(f"Target experimental directory: {PHASE4_EXPERIMENTAL_DIR}")

    # Load isolated primary population
    primary_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    fallback_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    input_path = primary_path if primary_path.exists() else fallback_path

    logger.info(f"Loading pressure baseline dataset from {input_path}...")
    df = pd.read_parquet(input_path)
    logger.info(f"Loaded {len(df)} deliveries across primary population.")

    # 1. Calculate Batting CRPI
    logger.info("Calculating Batting CRPI (Impact=60%, Resilience=20%, MAD=20%)...")
    batters_df = calculate_batting_crpi(
        df=df,
        weights=DEFAULT_WEIGHTS,
        kp=PLAYER_SHRINKAGE_KP,
        min_balls_qualify=MIN_PRESSURE_BALLS_QUALIFY_BATTER,
        min_matches_qualify=MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
        resilience_smoothing_k=15.0,
        resilience_min_balls=20
    )
    p4_batters_path = PHASE4_EXPERIMENTAL_DIR / "phase4_batter_rankings.csv"
    batters_df.to_csv(p4_batters_path, index=False)
    logger.info(f"[1/8] Saved Phase 4 Batter Rankings ({len(batters_df)} players) to {p4_batters_path}")

    # 2. Calculate Bowling CRPI
    logger.info("Calculating Bowling CRPI (Impact=60%, Resilience=20%, MAD=20%)...")
    bowlers_df = calculate_bowling_crpi(
        df=df,
        weights=DEFAULT_WEIGHTS,
        kp=PLAYER_SHRINKAGE_KP,
        min_balls_qualify=MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
        min_matches_qualify=MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
        resilience_smoothing_k=15.0,
        resilience_min_balls=20
    )
    p4_bowlers_path = PHASE4_EXPERIMENTAL_DIR / "phase4_bowler_rankings.csv"
    bowlers_df.to_csv(p4_bowlers_path, index=False)
    logger.info(f"[2/8] Saved Phase 4 Bowler Rankings ({len(bowlers_df)} players) to {p4_bowlers_path}")

    # 3. Player Score Breakdowns
    logger.info("Generating detailed score breakdowns for qualified players...")
    breakdowns_df = generate_player_score_breakdowns(batters_df, bowlers_df)
    breakdowns_path = PHASE4_EXPERIMENTAL_DIR / "phase4_player_score_breakdowns.csv"
    breakdowns_df.to_csv(breakdowns_path, index=False)
    logger.info(f"[3/8] Saved Player Score Breakdowns ({len(breakdowns_df)} records) to {breakdowns_path}")

    # 4. Role Population Diagnostics
    logger.info("Generating role population diagnostics...")
    role_diag_df = generate_role_population_diagnostics(batters_df, bowlers_df)
    role_diag_path = PHASE4_EXPERIMENTAL_DIR / "phase4_role_population_diagnostics.csv"
    role_diag_df.to_csv(role_diag_path, index=False)
    logger.info(f"[4/8] Saved Role Population Diagnostics ({len(role_diag_df)} roles) to {role_diag_path}")

    # 5. Shrinkage Grid Comparison
    logger.info("Generating empirical Bayes shrinkage sensitivity grid (kp in [3, 5, 8, 10])...")
    shrink_grid_df = generate_shrinkage_grid_comparison(batters_df, bowlers_df, [3.0, 5.0, 8.0, 10.0])
    shrink_grid_path = PHASE4_EXPERIMENTAL_DIR / "phase4_shrinkage_grid_comparison.csv"
    shrink_grid_df.to_csv(shrink_grid_path, index=False)
    logger.info(f"[5/8] Saved Shrinkage Grid Comparison ({len(shrink_grid_df)} players) to {shrink_grid_path}")

    # 6. Tier Multiplier Audit
    logger.info("Generating tier multiplier exposure audit...")
    tier_audit_df = generate_tier_multiplier_audit(batters_df, bowlers_df)
    tier_audit_path = PHASE4_EXPERIMENTAL_DIR / "phase4_tier_multiplier_audit.csv"
    tier_audit_df.to_csv(tier_audit_path, index=False)
    logger.info(f"[6/8] Saved Tier Multiplier Audit ({len(tier_audit_df)} records) to {tier_audit_path}")

    # 7. Resilience Baseline Report
    logger.info("Generating resilience baseline diagnostics report...")
    resilience_rep_df = generate_resilience_baseline_report(batters_df, bowlers_df)
    resilience_rep_path = PHASE4_EXPERIMENTAL_DIR / "phase4_resilience_baseline_report.csv"
    resilience_rep_df.to_csv(resilience_rep_path, index=False)
    logger.info(f"[7/8] Saved Resilience Baseline Report ({len(resilience_rep_df)} records) to {resilience_rep_path}")

    # 8. Emerging Crossover Analysis
    logger.info("Analyzing emerging crossover players across 2024 and 2025 tournaments...")
    crossover_df = analyze_emerging_crossover(df, batters_df, bowlers_df)
    crossover_path = PHASE4_EXPERIMENTAL_DIR / "phase4_emerging_crossover_analysis.csv"
    crossover_df.to_csv(crossover_path, index=False)
    logger.info(f"[8/8] Saved Emerging Crossover Analysis ({len(crossover_df)} players) to {crossover_path}")

    # 9. Phase 4.1 Qualification Reconciliation Audit
    logger.info("Generating Phase 4.1 Qualification Reconciliation Audit (881 batters, 640 bowlers)...")
    qual_audit_df = generate_qualification_audit(batters_df, bowlers_df)
    qual_audit_path = PHASE4_EXPERIMENTAL_DIR / "phase4_qualification_audit.csv"
    qual_audit_df.to_csv(qual_audit_path, index=False)
    logger.info(f"Saved Qualification Audit ({len(qual_audit_df)} records) to {qual_audit_path}")

    # 10. Phase 4.1 MAD & Role Reference Diagnostics
    logger.info("Generating Phase 4.1 MAD & Role Reference Diagnostics (270 qualified players)...")
    mad_diag_df = generate_mad_role_diagnostics(batters_df, bowlers_df)
    mad_diag_path = PHASE4_EXPERIMENTAL_DIR / "phase4_mad_role_diagnostics.csv"
    mad_diag_df.to_csv(mad_diag_path, index=False)
    logger.info(f"Saved MAD & Role Diagnostics ({len(mad_diag_df)} records) to {mad_diag_path}")

    # Supplementary All-Rounder Intelligence for Phase 4
    logger.info("Computing supplementary All-Rounder Intelligence (ARI)...")
    ar_df = compute_allrounder_intelligence(batters_df, bowlers_df)
    ar_path = PHASE4_EXPERIMENTAL_DIR / "phase4_allrounder_intelligence.csv"
    ar_df.to_csv(ar_path, index=False)
    logger.info(f"Saved Phase 4 All-Rounder Intelligence ({len(ar_df)} players) to {ar_path}")

    # Display Top 10 Qualified Batters
    top10_batters = batters_df[batters_df['is_qualified']].head(10)
    logger.info("\n" + "="*85)
    logger.info("PHASE 4 EXPERIMENTAL — TOP 10 QUALIFIED BATTERS UNDER PRESSURE (CRPI v3.8)")
    logger.info("="*85)
    cols_bat = ['qualified_rank', 'player_name', 'role', 'hp_balls', 'hp_matches', 'impact_rate', 'resilience', 'mad', 'crpi_score']
    logger.info("\n" + top10_batters[cols_bat].to_string(index=False))

    # Display Top 10 Qualified Bowlers
    top10_bowlers = bowlers_df[bowlers_df['is_qualified']].head(10)
    logger.info("\n" + "="*85)
    logger.info("PHASE 4 EXPERIMENTAL — TOP 10 QUALIFIED BOWLERS UNDER PRESSURE (CRPI v3.8)")
    logger.info("="*85)
    cols_bowl = ['qualified_rank', 'player_name', 'role', 'hp_balls', 'hp_matches', 'impact_rate', 'resilience', 'mad', 'crpi_score']
    logger.info("\n" + top10_bowlers[cols_bowl].to_string(index=False))

    logger.info("\nStage 03 Phase 4 execution completed successfully!\n")


if __name__ == "__main__":
    main()
