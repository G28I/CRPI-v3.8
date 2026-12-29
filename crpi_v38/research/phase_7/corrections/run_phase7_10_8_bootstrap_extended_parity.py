"""
run_phase7_10_8_bootstrap_extended_parity.py
Phase 7.10.8 (P7-R08): Extend clean-room bootstrap reference vs vectorized parity verification
from 2 replicates to 10 deterministic replicates covering edge regimes (duplicate draws,
extreme sample multiplicity, qualification changes, candidate entry/exit, and role switches).
"""

from concurrent.futures import ProcessPoolExecutor
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR, RANDOM_SEED
from crpi_v38.research.phase_7.uncertainty.benchmark_phase7_3_bootstrap import (
    run_single_baseline_aware_replicate,
)
from crpi_v38.research.phase_7.uncertainty.run_phase7_3_bootstrap import (
    _build_context,
    _init_worker,
    run_vectorized_replicate,
)

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"
OUT_DIR.mkdir(parents=True, exist_ok=True)

_REF_MATCH_DICT = None
_CTX_PARITY = None


def _init_parity_worker(ctx, match_dict):
    global _REF_MATCH_DICT, _CTX_PARITY
    _REF_MATCH_DICT = match_dict
    _CTX_PARITY = ctx
    _init_worker(ctx)


def _eval_one_replicate_parity(args):
    rep_i, s_idx, stress_tag = args
    umids = _CTX_PARITY["unique_mids"]
    s_mids = [int(umids[i]) for i in s_idx]
    mult = np.bincount(s_idx, minlength=_CTX_PARITY["M"])

    ref_bat, ref_bowl = run_single_baseline_aware_replicate(_REF_MATCH_DICT, s_mids, reassign_roles=True)
    vec = run_vectorized_replicate(s_idx, compute_dynamic_roles=True)

    # Batting active/qual/rank/score parity
    rb = ref_bat.set_index("player_id")
    vec_active_bat = {int(pid) for i, pid in enumerate(_CTX_PARITY["unique_bat"]) if bool(vec["dr_bat_active"][i])}
    ref_active_bat = {int(p) for p in rb.index}
    bat_id_mismatch = len(vec_active_bat ^ ref_active_bat)

    max_b_diff = 0.0
    b_qual_mismatches = 0
    b_rank_diffs = 0
    for i, pid in enumerate(_CTX_PARITY["unique_bat"]):
        if int(pid) not in rb.index:
            if bool(vec["dr_bat_qual"][i]):
                b_qual_mismatches += 1
            continue
        r = rb.loc[int(pid)]
        max_b_diff = max(max_b_diff, abs(float(r["crpi_score"]) - float(vec["dr_bat_score"][i])))
        q_r = bool(r["is_qualified"])
        q_v = bool(vec["dr_bat_qual"][i])
        if q_r != q_v:
            b_qual_mismatches += 1
        elif q_r and float(r["qualified_rank"]) != float(vec["dr_bat_rank"][i]):
            b_rank_diffs += 1

    # Bowling active/qual/rank/score parity
    rw = ref_bowl.set_index("player_id")
    vec_active_bowl = {int(pid) for i, pid in enumerate(_CTX_PARITY["unique_bowl"]) if bool(vec["dr_bowl_active"][i])}
    ref_active_bowl = {int(p) for p in rw.index}
    bowl_id_mismatch = len(vec_active_bowl ^ ref_active_bowl)

    max_w_diff = 0.0
    w_qual_mismatches = 0
    w_rank_diffs = 0
    for i, pid in enumerate(_CTX_PARITY["unique_bowl"]):
        if int(pid) not in rw.index:
            if bool(vec["dr_bowl_qual"][i]):
                w_qual_mismatches += 1
            continue
        r = rw.loc[int(pid)]
        max_w_diff = max(max_w_diff, abs(float(r["crpi_score"]) - float(vec["dr_bowl_score"][i])))
        q_r = bool(r["is_qualified"])
        q_v = bool(vec["dr_bowl_qual"][i])
        if q_r != q_v:
            w_qual_mismatches += 1
        elif q_r and float(r["qualified_rank"]) != float(vec["dr_bowl_rank"][i]):
            w_rank_diffs += 1

    bat_role_switches = int(np.sum(vec["dyn_bat_role"] != _CTX_PARITY["fixed_bat_role"]))
    bowl_role_switches = int(np.sum(vec["dyn_bowl_role"] != _CTX_PARITY["fixed_bowl_role"]))

    return {
        "replicate_id": int(rep_i),
        "stress_regime": stress_tag,
        "unique_matches_drawn": int(np.sum(mult > 0)),
        "max_match_multiplicity": int(np.max(mult)),
        "active_bat_candidates": len(ref_active_bat),
        "active_bowl_candidates": len(ref_active_bowl),
        "qualified_bat_count": int(vec["dr_bat_qual"].sum()),
        "qualified_bowl_count": int(vec["dr_bowl_qual"].sum()),
        "bat_role_switches": bat_role_switches,
        "bowl_role_switches": bowl_role_switches,
        "bat_identity_mismatches": bat_id_mismatch,
        "bowl_identity_mismatches": bowl_id_mismatch,
        "bat_qual_mismatches": b_qual_mismatches,
        "bowl_qual_mismatches": w_qual_mismatches,
        "bat_rank_diffs": b_rank_diffs,
        "bowl_rank_diffs": w_rank_diffs,
        "bat_max_score_diff": max_b_diff,
        "bowl_max_score_diff": max_w_diff,
        "parity_pass": bool(
            bat_id_mismatch == 0
            and bowl_id_mismatch == 0
            and b_qual_mismatches == 0
            and w_qual_mismatches == 0
            and b_rank_diffs == 0
            and w_rank_diffs == 0
            and max_b_diff <= 1e-12
            and max_w_diff <= 1e-12
        ),
    }


def main():
    t0 = time.perf_counter()
    print("Building context and scanning 1,000 draws for diverse stress replicates...", flush=True)
    ctx = _build_context()
    rng = np.random.default_rng(RANDOM_SEED)
    all_samples = []
    stats = []
    for rep_id in range(1000):
        s = []
        for arr in ctx["strata_arrs"]:
            s.append(rng.choice(arr, size=len(arr), replace=True))
        cat = np.concatenate(s)
        all_samples.append(cat)
        mult = np.bincount(cat, minlength=ctx["M"])
        stats.append((rep_id, int(np.max(mult)), int(np.sum(mult > 0))))

    # Choose 10 deterministic replicates covering extreme draw multiplicity, min/max match variety & seeded spread
    chosen = [
        (0, "Deterministic seed start (Rep 0)"),
        (1, "Deterministic seed second (Rep 1)"),
        (max(stats, key=lambda x: x[1])[0], "Max match draw multiplicity stress"),
        (min(stats, key=lambda x: x[2])[0], "Min unique matches drawn (heavy duplicates)"),
        (max(stats, key=lambda x: x[2])[0], "Max unique matches drawn (broad exposure)"),
    ]
    used_ids = {r for r, _ in chosen}
    for cand_r in [42, 99, 137, 256, 512, 777, 888, 999]:
        if len(chosen) >= 10:
            break
        if cand_r not in used_ids:
            chosen.append((cand_r, f"Deterministic mid/late check (Rep {cand_r})"))
            used_ids.add(cand_r)

    print("Selected 10 replicates for naive-vs-vectorized parity verification:", chosen, flush=True)

    df_full = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    if "is_batter_out_int" not in df_full.columns:
        df_full["is_batter_out_int"] = df_full["is_batter_out"].astype(int)
    if "is_bowler_wkt_int" not in df_full.columns:
        df_full["is_bowler_wkt_int"] = df_full["is_bowler_wicket"].astype(int)
    match_dict = {mid: g for mid, g in df_full.groupby("match_id")}

    tasks = [(r_id, all_samples[r_id], tag) for r_id, tag in chosen]
    results = []
    with ProcessPoolExecutor(max_workers=4, initializer=_init_parity_worker, initargs=(ctx, match_dict)) as ex:
        for res in ex.map(_eval_one_replicate_parity, tasks):
            results.append(res)
            print(
                f"  Rep {res['replicate_id']} ({res['stress_regime']}): "
                f"bat_diff={res['bat_max_score_diff']:.2e}, bowl_diff={res['bowl_max_score_diff']:.2e}, "
                f"qual_mismatch={res['bat_qual_mismatches']+res['bowl_qual_mismatches']}, "
                f"rank_diffs={res['bat_rank_diffs']+res['bowl_rank_diffs']}, pass={res['parity_pass']}",
                flush=True,
            )

    res_df = pd.DataFrame(results).sort_values("replicate_id").reset_index(drop=True)
    res_df.to_csv(OUT_DIR / "BOOTSTRAP_EXTENDED_PARITY_RESULTS.csv", index=False)
    elapsed = time.perf_counter() - t0
    print(f"\nCompleted 10-replicate extended bootstrap parity check in {elapsed:.1f}s. All passed: {res_df['parity_pass'].all()}")
    assert res_df["parity_pass"].all(), "One or more bootstrap parity checks failed!"


if __name__ == "__main__":
    main()
