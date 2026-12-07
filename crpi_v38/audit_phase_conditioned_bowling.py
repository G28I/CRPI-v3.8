"""
audit_phase_conditioned_bowling.py
CRPI v3.8 Phase 6.1 — Phase-Conditioned Bowling Audit and Sensitivity Engine.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Audits all 141 qualified bowlers for phase mismatch between:
1. Career bowling-role classification (PP Specialist, Middle Specialist, Death Specialist, Multi-Phase).
2. High-pressure delivery phase distribution (Powerplay, Middle, Death).
3. Baseline / Low-pressure delivery phase distribution.
4. Evaluates a phase-matched resilience sensitivity model to quantify the impact on Model C rankings.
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
    WICKET_VALUATION_RUNS,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("phase_audit")

AUDIT_DIR = OUTPUTS_DIR / "final_submission" / "rankings"
AUDIT_DIR.mkdir(parents=True, exist_ok=True)


def run_phase_conditioned_audit():
    logger.info("Executing Phase-Conditioned Bowling Audit across all 141 qualified bowlers...")

    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    bowl_c_full = pd.read_csv(AUDIT_DIR / "final_model_c_bowlers_full.csv")
    pids = bowl_c_full["player_id"].tolist()

    df_bowl = df[df["bowler_id"].isin(pids) & df["is_legal"]].copy()

    # 1. Audit Phase Distributions
    audit_rows = []
    for pid in pids:
        pdf = df_bowl[df_bowl["bowler_id"] == pid]
        c_row = bowl_c_full[bowl_c_full["player_id"] == pid].iloc[0]
        role = c_row["role"]
        name = c_row["player_name"]
        
        tot_balls = len(pdf)
        pp_pct = (pdf["phase"] == "powerplay").mean() * 100
        mid_pct = (pdf["phase"] == "middle").mean() * 100
        dth_pct = (pdf["phase"] == "death").mean() * 100
        
        hp_pdf = pdf[pdf["is_high_pressure"]]
        hp_tot = len(hp_pdf)
        hp_pp = (hp_pdf["phase"] == "powerplay").mean() * 100 if hp_tot > 0 else 0
        hp_mid = (hp_pdf["phase"] == "middle").mean() * 100 if hp_tot > 0 else 0
        hp_dth = (hp_pdf["phase"] == "death").mean() * 100 if hp_tot > 0 else 0
        
        # Base condition according to DEC-06
        is_death = role == "Death Specialist"
        base_pdf = pdf[~pdf["is_high_pressure"]] if is_death else pdf[pdf["is_low_pressure"]]
        base_tot = len(base_pdf)
        base_pp = (base_pdf["phase"] == "powerplay").mean() * 100 if base_tot > 0 else 0
        base_mid = (base_pdf["phase"] == "middle").mean() * 100 if base_tot > 0 else 0
        base_dth = (base_pdf["phase"] == "death").mean() * 100 if base_tot > 0 else 0
        
        audit_rows.append({
            "player_id": pid,
            "player_name": name,
            "role": role,
            "model_c_rank": int(c_row["qualified_rank"]),
            "model_c_score": round(float(c_row["crpi_score"]), 2),
            "career_balls": tot_balls,
            "hp_balls": hp_tot,
            "base_balls": base_tot,
            "career_pp_pct": round(pp_pct, 1),
            "career_mid_pct": round(mid_pct, 1),
            "career_dth_pct": round(dth_pct, 1),
            "hp_pp_pct": round(hp_pp, 1),
            "hp_mid_pct": round(hp_mid, 1),
            "hp_dth_pct": round(hp_dth, 1),
            "base_pp_pct": round(base_pp, 1),
            "base_mid_pct": round(base_mid, 1),
            "base_dth_pct": round(base_dth, 1),
            "death_phase_shift": round(hp_dth - base_dth, 1),
            "is_severe_mismatch": bool((role == "Powerplay Specialist" and hp_dth >= 40.0) or (role == "Death Specialist" and hp_pp >= 40.0))
        })

    df_phase_audit = pd.DataFrame(audit_rows)
    df_phase_audit.to_csv(AUDIT_DIR / "phase6_1_bowling_phase_shift_audit.csv", index=False)
    logger.info(f"Saved phase distribution audit for {len(df_phase_audit)} bowlers.")

    # 2. Phase-Conditioned Sensitivity Model
    # Calculate phase-matched resilience for each bowler
    logger.info("Calculating phase-matched resilience sensitivity...")
    
    # Global phase baseline economies (for smoothing)
    global_phase_econ = df_bowl.groupby("phase")["bowler_runs_conceded"].sum() / np.maximum(1, df_bowl.groupby("phase")["is_legal_int"].sum()) * 6.0
    
    phase_res_list = []
    for pid in pids:
        pdf = df_bowl[df_bowl["bowler_id"] == pid]
        hp_pdf = pdf[pdf["is_high_pressure"]]
        base_pdf = pdf[~pdf["is_high_pressure"]]
        
        hp_tot = len(hp_pdf)
        if hp_tot == 0:
            phase_res_list.append(0.0)
            continue
            
        phase_deltas = []
        phase_weights = []
        
        for p in ["powerplay", "middle", "death"]:
            hp_p = hp_pdf[hp_pdf["phase"] == p]
            base_p = base_pdf[base_pdf["phase"] == p]
            
            n_hp_p = len(hp_p)
            if n_hp_p == 0:
                continue
                
            hp_econ_p = (hp_p["bowler_runs_conceded"].sum() / n_hp_p) * 6.0
            
            n_base_p = len(base_p)
            raw_base_econ_p = (base_p["bowler_runs_conceded"].sum() / max(1, n_base_p)) * 6.0
            # Parent-mean smoothing (k=15.0)
            smoothed_base_econ_p = (n_base_p * raw_base_econ_p + 15.0 * global_phase_econ[p]) / (n_base_p + 15.0)
            
            delta_p = smoothed_base_econ_p - hp_econ_p
            phase_deltas.append(delta_p)
            phase_weights.append(n_hp_p / hp_tot)
            
        phase_matched_res = float(np.sum(np.array(phase_deltas) * np.array(phase_weights)))
        phase_res_list.append(phase_matched_res)

    bowl_sens = bowl_c_full.copy()
    bowl_sens["phase_matched_resilience"] = phase_res_list
    
    # Standardize phase-matched resilience
    ref_b = bowl_sens[bowl_sens["hp_balls"] >= 50]
    pm_m, pm_s = ref_b["phase_matched_resilience"].mean(), ref_b["phase_matched_resilience"].std() or 1.0
    bowl_sens["z_res_phase_matched"] = (bowl_sens["phase_matched_resilience"] - pm_m) / pm_s
    
    # Score under phase-matched resilience
    bowl_sens["crpi_raw_pm"] = 0.60 * bowl_sens["z_impact"] + 0.20 * bowl_sens["z_res_phase_matched"] - 0.20 * bowl_sens["z_mad"]
    bowl_sens["crpi_shrunk_pm"] = bowl_sens["shrinkage_weight"] * bowl_sens["crpi_raw_pm"]
    bowl_sens["crpi_score_pm"] = np.clip(50.0 + 10.0 * bowl_sens["crpi_shrunk_pm"], 0.0, 100.0)
    
    bowl_sens["rank_pm"] = bowl_sens["crpi_score_pm"].rank(ascending=False, method="min").astype(int)
    bowl_sens["rank_displacement_pm"] = bowl_sens["qualified_rank"] - bowl_sens["rank_pm"]
    
    # Export comparison
    cols_comp = ["qualified_rank", "rank_pm", "rank_displacement_pm", "player_name", "role", 
                 "crpi_score", "crpi_score_pm", "resilience", "phase_matched_resilience", "hp_balls"]
    df_pm_comp = bowl_sens[cols_comp].sort_values("qualified_rank")
    df_pm_comp.to_csv(AUDIT_DIR / "phase6_1_phase_conditioned_bowling_comparison.csv", index=False)
    
    logger.info("Phase-conditioned bowling audit completed.")
    return df_phase_audit, df_pm_comp


if __name__ == "__main__":
    run_phase_conditioned_audit()
