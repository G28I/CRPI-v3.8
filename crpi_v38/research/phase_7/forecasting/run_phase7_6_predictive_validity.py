"""
run_phase7_6_predictive_validity.py
Phase 7.6 & 7.10.4–7.10.7 Canonical Forecasting Entry Point.

Computes:
  1. Track A retrospective rank divergence against conventional box-score metrics
     (`track_a_retrospective.json`), preserving locked Model C (`final_model_c_*_full.csv`).
  2. Delegates all Track B nested chronological forecasting, prior invariance checks,
     exact historical Phase 5.1 OOT reproduction, and paired 1,000-resample baseline
     comparisons strictly to the Phase 7.10 leakage-free chronological engine
     (`crpi_v38/research/phase_7/forecasting/chronological_forecasting.py` and
     `crpi_v38/research/phase_7/corrections/run_phase7_10_4_5_6_7_forecasting.py`).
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
from crpi_v38.src.stat_utils import safe_spearman
from crpi_v38.research.phase_7.forecasting.chronological_forecasting import _prepare_base_cols

OUTPUT_DIR = ROOT / "crpi_v38" / "outputs"
FINAL_RANKINGS_DIR = OUTPUT_DIR / "final_submission" / "rankings"
PRED_DIR = OUTPUT_DIR / "phase_7" / "predictive_research"
PRED_DIR.mkdir(parents=True, exist_ok=True)


def compute_track_a_retrospective() -> dict:
    """Compute rank correlations between locked Model C CRPI and conventional career stats."""
    primary_state = _prepare_base_cols(pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet"))
    bat_model_c = pd.read_csv(FINAL_RANKINGS_DIR / "final_model_c_batters_full.csv")
    bowl_model_c = pd.read_csv(FINAL_RANKINGS_DIR / "final_model_c_bowlers_full.csv")

    bf = primary_state[primary_state["is_batter_ball_faced"]].copy()
    bf["bf_cnt"] = 1
    conv_bat = bf.groupby("striker_id").agg(
        balls=("bf_cnt", "sum"),
        runs=("batter_runs", "sum"),
        outs=("is_batter_out_int", "sum"),
    )
    conv_bat["conv_sr"] = conv_bat["runs"] / np.maximum(1, conv_bat["balls"]) * 100.0
    conv_bat["conv_avg"] = conv_bat["runs"] / np.maximum(1, conv_bat["outs"])
    bat_m = bat_model_c[bat_model_c["is_qualified"]].merge(
        conv_bat, left_on="player_id", right_index=True, how="inner"
    )

    bw = primary_state[primary_state["is_legal"] & primary_state["bowler_id"].notna()].copy()
    bw["legal_b"] = 1
    bw["wkt_b"] = bw["is_bowler_wkt_int"]
    conv_bowl = bw.groupby("bowler_id").agg(
        balls=("legal_b", "sum"),
        runs=("bowler_runs_conceded", "sum"),
        wkts=("wkt_b", "sum"),
    )
    conv_bowl["conv_econ"] = conv_bowl["runs"] / np.maximum(1, conv_bowl["balls"]) * 6.0
    conv_bowl["conv_sr"] = conv_bowl["balls"] / np.maximum(1, conv_bowl["wkts"])
    bowl_m = bowl_model_c[bowl_model_c["is_qualified"]].merge(
        conv_bowl, left_on="player_id", right_index=True, how="inner"
    )

    sp_b_sr = safe_spearman(bat_m["crpi_score"], bat_m["conv_sr"], min_samples=3)
    sp_b_avg = safe_spearman(bat_m["crpi_score"], bat_m["conv_avg"], min_samples=3)
    sp_w_ec = safe_spearman(bowl_m["crpi_score"], -bowl_m["conv_econ"], min_samples=3)
    sp_w_sr = safe_spearman(bowl_m["crpi_score"], -bowl_m["conv_sr"], min_samples=3)

    summary = {
        "batting_n": int(len(bat_m)),
        "batting_crpi_vs_conv_sr_spearman": round(sp_b_sr["rho"], 4) if np.isfinite(sp_b_sr["rho"]) else None,
        "batting_crpi_vs_conv_sr_status": sp_b_sr["status"],
        "batting_crpi_vs_conv_avg_spearman": round(sp_b_avg["rho"], 4) if np.isfinite(sp_b_avg["rho"]) else None,
        "batting_crpi_vs_conv_avg_status": sp_b_avg["status"],
        "bowling_n": int(len(bowl_m)),
        "bowling_crpi_vs_neg_conv_econ_spearman": round(sp_w_ec["rho"], 4) if np.isfinite(sp_w_ec["rho"]) else None,
        "bowling_crpi_vs_neg_conv_econ_status": sp_w_ec["status"],
        "bowling_crpi_vs_neg_conv_sr_spearman": round(sp_w_sr["rho"], 4) if np.isfinite(sp_w_sr["rho"]) else None,
        "bowling_crpi_vs_neg_conv_sr_status": sp_w_sr["status"],
    }
    (PRED_DIR / "track_a_retrospective.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    return summary


def main():
    summary = compute_track_a_retrospective()
    print("Track A Retrospective Divergences:", json.dumps(summary))

    from crpi_v38.research.phase_7.corrections.run_phase7_10_4_5_6_7_forecasting import (
        main as run_leakage_free_forecasting_suite,
    )
    run_leakage_free_forecasting_suite()


if __name__ == "__main__":
    main()
