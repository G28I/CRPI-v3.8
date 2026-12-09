"""
benchmark_phase7_3_bootstrap.py
Phase 7.3 Feasibility Benchmark & Vectorized Baseline-Aware Engine Prototype.
Benchmarks runtime and memory per replicate across 10 replicates before running 1,000 iterations.
"""

import os
import sys
import time
import json
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR, RANDOM_SEED, WICKET_VALUATION_RUNS
from crpi_v38.src.etl_utils import determine_player_roles
from crpi_v38.src.pressure_engine import (
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
    build_hierarchical_lookups,
)
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "bootstrap"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def run_single_baseline_aware_replicate(
    match_arrays: dict,
    sampled_mids: list,
    reassign_roles: bool = True,
):
    """
    Reconstruct full resampled dataframe with unique replicate_match_id = 0..N-1
    so duplicate draws count as independent matches in groupby/MAD/shrinkage.
    Refits roles (optional), dynamic par exp_rem, expanding Q>=70, hierarchical lookups, and Model C scores.
    """
    frames = []
    for rep_mid, orig_mid in enumerate(sampled_mids):
        sub = match_arrays[orig_mid].copy()
        sub["orig_match_id"] = orig_mid
        sub["match_id"] = rep_mid
        frames.append(sub)
    boot_df = pd.concat(frames, ignore_index=True)

    if reassign_roles:
        br, wr = determine_player_roles(boot_df)
        boot_df["batter_role"] = boot_df["striker_id"].map(br).fillna("Middle Order")
        boot_df["bowler_role"] = boot_df["bowler_id"].map(wr).fillna("Provisional")

    boot_df = compute_dynamic_par_and_chase(boot_df)
    boot_df = normalize_pressure_expanding(boot_df, threshold=70.0)
    boot_df = build_hierarchical_lookups(boot_df, smoothing_k=30)

    bat = calculate_batting_crpi(boot_df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    bowl = calculate_bowling_crpi(boot_df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    return bat, bowl


def main():
    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    # Ensure auxiliary columns needed by calculate_*_crpi / pressure_engine exist cleanly
    if "is_batter_out_int" not in df.columns:
        df["is_batter_out_int"] = df["is_batter_out"].astype(int)
    if "is_bowler_wkt_int" not in df.columns:
        df["is_bowler_wkt_int"] = df["is_bowler_wicket"].astype(int)

    match_meta = df[["match_id", "season", "comp_tier"]].drop_duplicates().set_index("match_id")
    strata_matches = {}
    for mid, row in match_meta.iterrows():
        strata_matches.setdefault((row["season"], row["comp_tier"]), []).append(mid)

    match_dict = {mid: g for mid, g in df.groupby("match_id")}

    rng = np.random.default_rng(RANDOM_SEED)
    n_bench = 5
    t0 = time.time()
    for _ in range(n_bench):
        sampled = []
        for mids in strata_matches.values():
            sampled.extend(rng.choice(mids, size=len(mids), replace=True).tolist())
        run_single_baseline_aware_replicate(match_dict, sampled, reassign_roles=True)
    elapsed = time.time() - t0
    per_rep = elapsed / n_bench
    est_1000_serial = per_rep * 1000
    cpu_cnt = os.cpu_count() or 1
    est_1000_parallel = est_1000_serial / max(1, min(cpu_cnt - 1, 8))

    bench = {
        "cpu_count": cpu_cnt,
        "n_bench_replicates": n_bench,
        "elapsed_sec": round(elapsed, 2),
        "sec_per_replicate": round(per_rep, 3),
        "estimated_1000_serial_sec": round(est_1000_serial, 1),
        "estimated_1000_parallel_sec": round(est_1000_parallel, 1),
    }
    print("Benchmark result:", json.dumps(bench, indent=2))
    with open(OUT_DIR / "benchmark_timing.json", "w", encoding="utf-8") as f:
        json.dump(bench, f, indent=2)


if __name__ == "__main__":
    main()
