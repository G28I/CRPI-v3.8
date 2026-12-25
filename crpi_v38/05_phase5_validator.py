"""
05_phase5_validator.py
Stage 05: Master Execution Script for CRPI v3.8 Phase 5 Validation.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.

Executes all validation procedures and outputs artifacts to outputs/phase5_experimental/
without modifying or overwriting original November 17 rankings or Phase 4 files.
"""

import sys
import argparse
import logging
import time
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    PHASE4_EXPERIMENTAL_DIR,
    PHASE5_EXPERIMENTAL_DIR,
    RANDOM_SEED,
)
from src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from src.phase5_validation_engine import (
    run_preflight_reconciliation,
    run_four_model_comparison,
    run_stratified_match_bootstrap_1000,
    run_causal_temporal_oot_validation,
    run_temporal_and_oot_validation,
    run_pressure_and_baseline_sensitivities,
    run_competition_calibration_and_burnin,
    generate_redteam_dossiers,
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s"
)
logger = logging.getLogger("05_phase5_validator")


def main():
    parser = argparse.ArgumentParser(description="Stage 05: CRPI Phase 5 Validation Runner")
    parser.add_argument(
        "--legacy-repro",
        action="store_true",
        help=(
            "Explicit opt-in to run LEGACY HISTORICAL REPRODUCTION (NOT LEAKAGE-FREE) "
            "temporal validation to a scratch reproduction subfolder."
        ),
    )
    args = parser.parse_args()
    start_time = time.time()
    logger.info("================================================================================")
    logger.info("CRPI v3.8 — IMPLEMENTATION PHASE 5: STATISTICAL VALIDATION & ROBUSTNESS TESTING")
    logger.info("================================================================================")
    logger.info(f"Output directory: {PHASE5_EXPERIMENTAL_DIR}")

    # 1. Load Data
    input_path = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"
    if not input_path.exists():
        input_path = PROCESSED_DATA_DIR / "pressure_baseline.parquet"
    logger.info(f"Loading primary population dataset from {input_path}...")
    df = pd.read_parquet(input_path)
    logger.info(f"Loaded {len(df)} deliveries across {df['match_id'].nunique()} matches.")

    # 2. Pre-flight Reconciliation
    recon = run_preflight_reconciliation(df)
    logger.info(f"Pre-flight Reconciliation complete:")
    logger.info(f"  HP Total Deliveries: {recon['hp_total_deliveries']}")
    logger.info(f"  HP Legal Deliveries: {recon['hp_legal_deliveries']}, Neutral Extras: {recon['hp_neutral_extras']}")
    logger.info(f"  Direct Bowling Impact Deliveries (N_impact): {recon['hp_direct_impact_deliveries']}")
    logger.info(f"  Batting Clipped at boundaries: {recon['batting_clipped_0']} at 0.0, {recon['batting_clipped_100']} at 100.0, Ties: {recon['batting_ties']}")
    logger.info(f"  Bowling Clipped at boundaries: {recon['bowling_clipped_0']} at 0.0, {recon['bowling_clipped_100']} at 100.0, Ties: {recon['bowling_ties']}")

    # 3. Base Candidate Model D Rankings (Reference)
    logger.info("Generating Reference Candidate Model D (kp=5.0, tier multipliers active)...")
    bat_candidate = calculate_batting_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)
    bowl_candidate = calculate_bowling_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)

    # Save reference copies
    bat_candidate.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_candidate_model_d_batters.csv", index=False)
    bowl_candidate.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_candidate_model_d_bowlers.csv", index=False)

    # 4. Four-Model Empirical Comparison
    bat_comp, bowl_comp, matrix_df, shrink_df = run_four_model_comparison(df)
    bat_comp.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_four_model_comparison_batters.csv", index=False)
    bowl_comp.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_four_model_comparison_bowlers.csv", index=False)
    matrix_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_model_comparison_matrix.csv", index=False)
    shrink_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_shrinkage_sensitivity.csv", index=False)
    logger.info("[1-4/16] Four-model comparison deliverables saved successfully.")

    # 5. Stratified Match-Level Bootstrap (1,000 Iterations)
    bat_boot, bowl_boot, profiles_df = run_stratified_match_bootstrap_1000(
        df=df,
        bat_candidate=bat_candidate,
        bowl_candidate=bowl_candidate,
        n_iterations=1000,
        seed=RANDOM_SEED
    )
    bat_boot.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_bootstrap_rankings_batters.csv", index=False)
    bowl_boot.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_bootstrap_rankings_bowlers.csv", index=False)
    profiles_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_player_uncertainty_profiles.csv", index=False)
    logger.info("[5-7/16] Bootstrap deliverables (1,000 iterations) saved successfully.")
    logger.info(f"  Mean Top-10 Batting Retention: {bat_boot.head(10)['top10_retention_prob'].mean()*100:.1f}%")
    logger.info(f"  Mean Top-10 Bowling Retention: {bowl_boot.head(10)['top10_retention_prob'].mean()*100:.1f}%")

    # 6. Causal Temporal Calibration & Out-of-Time Rank Stability (P7-R11)
    raw_state_path = PROCESSED_DATA_DIR / "primary_state.parquet"
    if not raw_state_path.exists():
        raise FileNotFoundError(
            f"Causal temporal validation requires raw state parquet at {raw_state_path}."
        )
    logger.info(f"Loading raw match-state parquet for causal temporal evaluation: {raw_state_path}...")
    raw_state_df = pd.read_parquet(raw_state_path)
    causal_temporal_df = run_causal_temporal_oot_validation(raw_state_df)
    causal_temporal_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "causal_temporal_validation.csv", index=False)
    logger.info("[8/16] Causal temporal calibration & rank-stability saved successfully.")

    if args.legacy_repro:
        repro_dir = OUTPUTS_DIR / "phase_7" / "scratch" / "legacy_reproduction"
        repro_dir.mkdir(parents=True, exist_ok=True)
        legacy_df = run_temporal_and_oot_validation(
            df, allow_legacy_contaminated_reproduction=True
        )
        legacy_df.to_csv(
            repro_dir / "phase5_temporal_validation_legacy_repro.csv", index=False
        )
        logger.warning(
            f"LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE saved to {repro_dir}."
        )

    # 7. Parameter Sensitivity Grids (Pressure, Smoothing, Resilience, Qualifications)
    pressure_df, smoothing_df, resilience_df, qual_df = run_pressure_and_baseline_sensitivities(df, bat_candidate, bowl_candidate)
    pressure_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_pressure_sensitivity.csv", index=False)
    smoothing_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_smoothing_sensitivity.csv", index=False)
    resilience_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_resilience_sensitivity.csv", index=False)
    qual_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_qualification_sensitivity.csv", index=False)
    logger.info("[9-12/16] Sensitivity grid deliverables saved successfully.")

    # 8. Cross-Competition Calibration & 2022 Burn-In
    comp_df, burnin_df = run_competition_calibration_and_burnin(df, bat_candidate, bowl_candidate)
    comp_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_competition_calibration.csv", index=False)
    burnin_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_burnin_sensitivity.csv", index=False)
    logger.info("[13-14/16] Competition calibration and 2022 burn-in deliverables saved successfully.")

    # 9. Red-Team Dossiers
    redteam_df = generate_redteam_dossiers(df, bat_candidate, bowl_candidate, bat_boot, bowl_boot)
    redteam_df.to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_redteam_dossiers.csv", index=False)
    logger.info("[15/16] Red-team dossiers saved successfully.")

    # 10. Validated Final Rankings
    bat_candidate[bat_candidate['is_qualified']].to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_validated_batters.csv", index=False)
    bowl_candidate[bowl_candidate['is_qualified']].to_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_validated_bowlers.csv", index=False)
    logger.info("[16/16] Validated final candidate rankings saved successfully.")

    elapsed = time.time() - start_time
    logger.info(f"Phase 5 complete in {elapsed:.1f} seconds. All 16 deliverables generated.")


if __name__ == "__main__":
    main()
