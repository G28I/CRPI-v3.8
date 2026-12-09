"""
run_phase7_10_3_hardcoded_audit.py
Phase 7.10.3 (P7-R03): Execute corrected phase5_validation_engine sensitivities & competition
attribution dynamically against real Policy A Model C & Model D candidates, record exact differences
vs historical hardcoded values, and verify data/parameter sensitivity on synthetic inputs.
"""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from crpi_v38.src.phase5_validation_engine import (
    run_pressure_and_baseline_sensitivities,
    run_competition_calibration_and_burnin,
)

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_synthetic_perturbation_check():
    """Verify computed sensitivity outputs change legitimately when underlying data or modes change."""
    rows = []
    for m in range(1, 21):
        striker = (m % 4) + 1
        b_role = "Finisher" if striker in (1, 3, 4) else "Top Order"
        for b in range(18):
            is_hp = (b >= 12)
            q_val = 80.0 if is_hp else (50.0 if b >= 6 else 20.0)
            if striker == 1:
                runs = 4 if is_hp else (6 if q_val == 50.0 else 1)
            elif striker == 3:
                runs = 3 if is_hp else (1 if q_val == 50.0 else 4)
            else:
                runs = 2 if is_hp else 1
            rows.append({
                "match_id": m, "season": "2024", "year": 2024, "comp_tier": "IPL", "comp_name": "Synth IPL",
                "venue_id": 1, "innings": 1, "phase": "death" if b >= 14 else "middle",
                "resource_state": "normal", "balls_remaining": max(1, 20 - b),
                "striker_id": striker, "striker_name": f"S{striker}", "batter_role": b_role,
                "bowler_id": 101 if b < 9 else 102, "bowler_name": "B1" if b < 9 else "B2",
                "bowler_role": "Death Specialist" if b < 9 else "Middle Specialist",
                "batter_balls_faced": 1, "is_batter_ball_faced": True,
                "batter_runs": runs, "is_batter_out_int": 0, "is_bowler_wkt_int": 1 if (not is_hp and b == 0) else 0,
                "is_legal": True, "is_legal_int": 1, "bowler_runs_conceded": runs, "total_delivery_runs": runs,
                "extras_type": None, "team_runs": runs, "expected_team_runs": 1.2,
                "expected_batter_runs": 1.2, "expected_bowler_runs": 1.2, "expected_runs": 1.2,
                "expected_batter_out": 0.05, "expected_bowler_wkt": 0.05, "expected_dot": 0.35,
                "pressure_index": q_val, "pressure_percentile": q_val,
                "is_high_pressure": is_hp, "is_low_pressure": q_val < 30.0,
            })
    sdf = pd.DataFrame(rows)
    b1 = calculate_batting_crpi(sdf, min_balls_qualify=10, min_matches_qualify=2, resilience_cutoff_mode="role_stratified")
    b2 = calculate_batting_crpi(sdf, min_balls_qualify=10, min_matches_qualify=2, resilience_cutoff_mode="rigid_q30")
    score_diff = float(np.max(np.abs(b1.sort_values("player_id")["crpi_score"].values - b2.sort_values("player_id")["crpi_score"].values)))
    assert score_diff > 0.01, f"Expected resilience_cutoff_mode='rigid_q30' to alter Finisher score, got {score_diff}"

    sdf_alt = sdf.copy()
    sdf_alt.loc[sdf_alt["striker_id"] == 2, "batter_runs"] = 6
    b3 = calculate_batting_crpi(sdf_alt, min_balls_qualify=10, min_matches_qualify=2)
    data_diff = float(np.max(np.abs(b1.sort_values("player_id")["crpi_score"].values - b3.sort_values("player_id")["crpi_score"].values)))
    assert data_diff > 0.1, "Expected delivery run change to alter score"
    return score_diff, data_diff


def main():
    mode_diff, data_diff = run_synthetic_perturbation_check()

    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False)
    bat_d = calculate_batting_crpi(df, use_tier_multiplier=True)
    bowl_d = calculate_bowling_crpi(df, use_tier_multiplier=True)

    p_c, sm_c, res_c, _ = run_pressure_and_baseline_sensitivities(df, bat_c, bowl_c)
    comp_c, _ = run_competition_calibration_and_burnin(df, bat_c, bowl_c)

    p_d, sm_d, res_d, _ = run_pressure_and_baseline_sensitivities(df, bat_d, bowl_d)
    comp_d, _ = run_competition_calibration_and_burnin(df, bat_d, bowl_d)

    # Read historical static artifacts preserved in phase5_experimental/
    hist_sm = pd.read_csv(ROOT / "crpi_v38" / "outputs" / "phase5_experimental" / "phase5_smoothing_sensitivity.csv")
    hist_res = pd.read_csv(ROOT / "crpi_v38" / "outputs" / "phase5_experimental" / "phase5_resilience_sensitivity.csv")
    hist_comp = pd.read_csv(ROOT / "crpi_v38" / "outputs" / "phase5_experimental" / "phase5_competition_calibration.csv")

    audit_rows = []
    # 1. Smoothing comparison
    for (_, hr), (_, cr), (_, dr) in zip(hist_sm.iterrows(), sm_c.iterrows(), sm_d.iterrows()):
        for disc, col in [("Batting", "batting_top10_overlap"), ("Bowling", "bowling_top10_overlap")]:
            audit_rows.append({
                "module": "phase5_validation_engine.py:run_pressure_and_baseline_sensitivities",
                "experiment": f"Lookup smoothing k={int(hr['smoothing_k'])} ({disc} Top-10 overlap)",
                "historical_hardcoded_value": float(hr[col]),
                "recomputed_model_d_value": float(dr[col]),
                "recomputed_model_c_value": float(cr[col]),
                "difference_model_d": round(float(dr[col]) - float(hr[col]), 4),
                "difference_model_c": round(float(cr[col]) - float(hr[col]), 4),
                "correction_status": "REPLACED_WITH_LIVE_COMPUTATION",
            })

    # 2. Resilience specs comparison
    for (_, hr), (_, cr), (_, dr) in zip(hist_res.iterrows(), res_c.iterrows(), res_d.iterrows()):
        spec = str(hr["resilience_specification"])
        for col in ["batting_top10_overlap", "bowling_top10_overlap", "batting_spearman_rho", "bowling_spearman_rho"]:
            audit_rows.append({
                "module": "phase5_validation_engine.py:run_pressure_and_baseline_sensitivities",
                "experiment": f"Resilience [{spec}] :: {col}",
                "historical_hardcoded_value": round(float(hr[col]), 4),
                "recomputed_model_d_value": round(float(dr[col]), 4),
                "recomputed_model_c_value": round(float(cr[col]), 4),
                "difference_model_d": round(float(dr[col]) - float(hr[col]), 4),
                "difference_model_c": round(float(cr[col]) - float(hr[col]), 4),
                "correction_status": "REPLACED_WITH_LIVE_COMPUTATION",
            })

    # 3. Competition calibration Top-20 counts
    for (_, hr), (_, cr), (_, dr) in zip(hist_comp.iterrows(), comp_c.iterrows(), comp_d.iterrows()):
        tier = str(hr["competition_tier"])
        for col in ["batters_in_top20", "bowlers_in_top20"]:
            audit_rows.append({
                "module": "phase5_validation_engine.py:run_competition_calibration_and_burnin",
                "experiment": f"Primary-HP-Tier Top-20 Count [{tier}] :: {col}",
                "historical_hardcoded_value": float(hr[col]),
                "recomputed_model_d_value": float(dr[col]),
                "recomputed_model_c_value": float(cr[col]),
                "difference_model_d": round(float(dr[col]) - float(hr[col]), 4),
                "difference_model_c": round(float(cr[col]) - float(hr[col]), 4),
                "correction_status": "REPLACED_WITH_LIVE_COMPUTATION",
            })

    audit_df = pd.DataFrame(audit_rows)
    audit_df.to_csv(OUT_DIR / "HARDCODED_RESULTS_AUDIT.csv", index=False)

    print(f"Synthetic mode diff: {mode_diff:.3f}, data diff: {data_diff:.3f}")
    print("\n--- Recomputed Smoothing Sensitivity (Model C) ---")
    print(sm_c.to_string(index=False))
    print("\n--- Recomputed Resilience Sensitivity (Model C) ---")
    print(res_c.to_string(index=False))
    print("\n--- Recomputed Competition Tier Top-20 Representation (Model C) ---")
    print(comp_c.to_string(index=False))
    print(f"\nExported {len(audit_df)} rows to HARDCODED_RESULTS_AUDIT.csv")


if __name__ == "__main__":
    main()
