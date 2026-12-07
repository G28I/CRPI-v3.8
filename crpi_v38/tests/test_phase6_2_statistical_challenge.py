"""
test_phase6_2_statistical_challenge.py
Phase 6.2 Targeted Regression & Statistical Challenge Verification Tests.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)
"""

import json
from pathlib import Path
import pandas as pd
import numpy as np
import pytest

from crpi_v38.src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    RANDOM_SEED,
    MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
)

PHASE62_DIR = OUTPUTS_DIR / "final_submission" / "phase_6_2"
SUBMISSION_DIR = OUTPUTS_DIR / "final_submission"


def test_bootstrap_provenance_manifest_integrity():
    """Verify provenance manifest exists, is valid JSON, and confirms Model C parameters."""
    manifest_path = PHASE62_DIR / "model_c_bootstrap_provenance_manifest.json"
    assert manifest_path.exists(), "Manifest file missing"
    
    with open(manifest_path, "r", encoding="utf-8") as f:
        data = json.load(f)
        
    assert data["bootstrap_execution"]["random_seed"] == 42
    assert data["bootstrap_execution"]["iterations"] == 1000
    assert data["model_configuration"]["kp_shrinkage_parameter"] == 5.0
    assert data["model_configuration"]["tier_multiplier"] == 1.00
    assert "replicate_components_refitted" in data["bootstrap_execution"]
    assert len(data["file_hashes"]) >= 10


def test_model_c_configuration_enforcement():
    """Verify that Model C rosters strictly enforce tier multiplier 1.00 and dynamic shrinkage."""
    bat_c = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_model_c_batters_full.csv")
    bowl_c = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_model_c_bowlers_full.csv")
    
    assert len(bat_c) == 129
    assert len(bowl_c) == 141
    
    # Check shrinkage weight formula: w = n / (n + 5.0)
    for df in [bat_c, bowl_c]:
        expected_w = df["hp_matches"] / (df["hp_matches"] + 5.0)
        np.testing.assert_allclose(df["shrinkage_weight"], expected_w, rtol=1e-3)
        assert (df["crpi_score"] >= 0.0).all() and (df["crpi_score"] <= 100.0).all()


def test_candidate_player_identity_reconciliation():
    """Verify questioned players have unique canonical IDs and no split records."""
    df_primary = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    
    test_players = {
        "Virat Kohli": 47,
        "Heinrich Klaasen": 4260,
        "Rinku Singh": 4708,
        "Marcus Stoinis": 2639,
        "Shreyas Iyer": 3647,
        "Sam Curran": 4409,
        "Daryl Mitchell": 4106,
        "Jasprit Bumrah": 2933,
        "Mitchell Starc": 829,
        "Jofra Archer": 3298,
        "Arshdeep Singh": 6464,
        "Jason Holder": 2633,
    }
    
    for name, expected_id in test_players.items():
        strikers = df_primary[df_primary["striker_name"] == name]["striker_id"].unique()
        if len(strikers) > 0:
            assert len(strikers) == 1, f"Multiple striker IDs found for {name}: {strikers}"
            assert strikers[0] == expected_id, f"ID mismatch for {name}: {strikers[0]} vs {expected_id}"
            
        bowlers = df_primary[df_primary["bowler_name"] == name]["bowler_id"].unique()
        if len(bowlers) > 0:
            assert len(bowlers) == 1, f"Multiple bowler IDs found for {name}: {bowlers}"
            assert bowlers[0] == expected_id, f"ID mismatch for {name}: {bowlers[0]} vs {expected_id}"


def test_eligibility_and_exclusion_reasons():
    """Verify qualification thresholds and specific exclusion of Virat Kohli."""
    bat_c = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_model_c_batters_full.csv")
    bowl_c = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_model_c_bowlers_full.csv")
    
    # All qualified batters meet >= 120 balls and >= 10 matches
    assert (bat_c["hp_balls"] >= MIN_PRESSURE_BALLS_QUALIFY_BATTER).all()
    assert (bat_c["hp_matches"] >= MIN_PRESSURE_MATCHES_QUALIFY_BATTER).all()
    
    # All qualified bowlers meet >= 120 balls and >= 10 matches
    assert (bowl_c["hp_balls"] >= MIN_PRESSURE_BALLS_QUALIFY_BOWLER).all()
    assert (bowl_c["hp_matches"] >= MIN_PRESSURE_MATCHES_QUALIFY_BOWLER).all()
    
    # Kohli is excluded due to hp_balls = 84 < 120
    df_primary = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    kohli_hp = df_primary[(df_primary["striker_id"] == 47) & (df_primary["is_high_pressure"])]
    assert kohli_hp["is_batter_ball_faced"].sum() == 84
    assert kohli_hp["match_id"].nunique() == 11
    assert 47 not in bat_c["player_id"].values


def test_wade_temporal_concentration_sensitivity_outputs():
    """Verify Wade stress test outputs exist and reflect expected scenarios."""
    wade_csv = PHASE62_DIR / "wade_temporal_concentration_sensitivity.csv"
    assert wade_csv.exists(), "wade_temporal_concentration_sensitivity.csv missing"
    
    df_wade = pd.read_csv(wade_csv)
    assert len(df_wade) >= 12
    
    baseline_row = df_wade.iloc[0]
    assert baseline_row["qualified_rank"] == '1' or baseline_row["qualified_rank"] == 1
    assert baseline_row["hp_balls"] == 208
    assert baseline_row["hp_matches"] == 16


def test_phase_matched_sensitivity_output_completeness():
    """Verify phase conditioned bowling sensitivity files contain all 141 bowlers and valid data."""
    sens_csv = PHASE62_DIR / "phase_conditioned_bowling_sensitivity.csv"
    rank_csv = PHASE62_DIR / "phase_conditioned_bowling_rank_changes.csv"
    
    assert sens_csv.exists(), "phase_conditioned_bowling_sensitivity.csv missing"
    assert rank_csv.exists(), "phase_conditioned_bowling_rank_changes.csv missing"
    
    df_sens = pd.read_csv(sens_csv)
    df_rank = pd.read_csv(rank_csv)
    
    assert len(df_sens) == 141
    assert len(df_rank) == 141
    assert not df_sens["phase_matched_score"].isna().any()
    assert not df_sens["rank_displacement"].isna().any()
    
    # Verify Rabada phase shift
    rabada = df_sens[df_sens["player_id"] == 3628].iloc[0]
    assert rabada["death_phase_shift"] > 50.0
    assert rabada["phase_matched_rank"] == 10
    assert rabada["primary_model_c_rank"] == 8


def test_ranking_and_dossier_consistency():
    """Verify point estimate outputs match Model C full outputs exactly."""
    opt_a_bat = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_output_a_point_estimate_batters.csv")
    opt_a_bowl = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_output_a_point_estimate_bowlers.csv")
    
    bat_c = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_model_c_batters_full.csv")
    bowl_c = pd.read_csv(SUBMISSION_DIR / "rankings" / "final_model_c_bowlers_full.csv")
    
    # Check top 10 names and scores
    for i in range(10):
        assert opt_a_bat.iloc[i]["player_id"] == bat_c.iloc[i]["player_id"]
        assert opt_a_bat.iloc[i]["crpi_score"] == pytest.approx(bat_c.iloc[i]["crpi_score"], abs=1e-2)
        
        assert opt_a_bowl.iloc[i]["player_id"] == bowl_c.iloc[i]["player_id"]
        assert opt_a_bowl.iloc[i]["crpi_score"] == pytest.approx(bowl_c.iloc[i]["crpi_score"], abs=1e-2)


def test_bootstrap_comparison_rank_invariance_proof():
    """Verify that delta_median_rank and delta_retention_pct are 0.0 for all 270 players."""
    comp_csv = PHASE62_DIR / "model_c_bootstrap_comparison.csv"
    assert comp_csv.exists(), "model_c_bootstrap_comparison.csv missing"
    
    df_comp = pd.read_csv(comp_csv)
    assert len(df_comp) == 270
    
    np.testing.assert_allclose(df_comp["delta_median_rank"], 0.0, atol=1e-5)
    np.testing.assert_allclose(df_comp["delta_retention_pct"], 0.0, atol=1e-5)
    # But scores did change
    assert (df_comp["delta_mean_score"].abs() > 0.0).any()
