"""
run_phase7_3_bootstrap.py
Phase 7.3 — Fast Exact Baseline-Aware & Role-Aware Stratified Match Bootstrap (1,000 Replicates).

Architecture:
  - Preserves exact mathematical invariance across duplicate draws of match m by tracking
    integer match multiplicities mult[m] and weighting deliveries cleanly via np.bincount.
  - Refits dynamic player roles (both Dynamic-Role and Fixed-Role ablation tracked cleanly),
    causal Innings-1 remaining runs expectation, expanding pressure percentiles Q >= 70,
    4-level hierarchical parent-mean smoothed lookups (k=30), and Model C CRPI scores across
    all 1,000 replicates (seed=42).
  - Enforces strict machine-precision parity (<= 1e-12) against the naive pandas replicate
    engine (benchmark_phase7_3_bootstrap.run_single_baseline_aware_replicate) before running
    the 1,000-replicate production batch.
"""

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
import os
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    RANDOM_SEED,
    WICKET_VALUATION_RUNS,
)
from crpi_v38.src.etl_utils import determine_player_roles
from crpi_v38.src.stat_utils import safe_bootstrap_interval, safe_spearman
from crpi_v38.research.phase_7.uncertainty.benchmark_phase7_3_bootstrap import (
    run_single_baseline_aware_replicate,
)

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "bootstrap"
OUT_DIR.mkdir(parents=True, exist_ok=True)

TIER_MAP = {"Emerging": 0, "IPL": 1, "T20I": 2}
TIER_PAR = np.array([155.0, 172.0, 165.0], dtype=np.float64)
PHASE_MAP = {"powerplay": 0, "middle": 1, "death": 2}
RS_MAP = {"normal": 0, "warning": 1, "critical": 2}
RES_PEN = np.array([0.0, 0.5, 1.2], dtype=np.float64)

BAT_ROLES = ["Finisher", "Lower/Tail", "Middle Order", "Top Order"]
BAT_ROLE_TO_IDX = {r: i for i, r in enumerate(BAT_ROLES)}
BOWL_ROLES = ["Death Specialist", "Middle Specialist", "Multi-Phase", "Powerplay Specialist", "Provisional"]
BOWL_ROLE_TO_IDX = {r: i for i, r in enumerate(BOWL_ROLES)}

# Global shared read-only state per worker process
_CTX = {}


def _build_context():
    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    if "is_batter_out_int" not in df.columns:
        df["is_batter_out_int"] = df["is_batter_out"].astype(int)
    if "is_bowler_wkt_int" not in df.columns:
        df["is_bowler_wkt_int"] = df["is_bowler_wicket"].astype(int)
    if "is_batter_ball_faced" not in df.columns:
        df["is_batter_ball_faced"] = df["extras_type"] != "wide"
    if "bowler_chargeable_runs" not in df.columns:
        df["bowler_chargeable_runs"] = np.where(
            df["extras_type"] == "wide",
            df["extras1_runs"] + df["extras_2_runs"],
            np.where(
                df["extras_type"].isin(["Overstep", "other"]),
                df["runs"] + df["extras1_runs"],
                np.where(df["extras_type"].isin(["byes", "legbyes", "Penalty"]), 0, df["runs"]),
            ),
        )
    if "team_runs" not in df.columns:
        df["team_runs"] = df["total_delivery_runs"]

    # Deterministic match ordering
    unique_mids = df["match_id"].drop_duplicates().to_numpy()
    M = len(unique_mids)
    mid_to_idx = {int(m): i for i, m in enumerate(unique_mids)}
    d_midx = df["match_id"].map(mid_to_idx).to_numpy(dtype=np.int32)

    # Strata exactly matching benchmark_phase7_3_bootstrap.py
    match_meta = df[["match_id", "season", "comp_tier"]].drop_duplicates().set_index("match_id")
    strata_list = []
    strata_dict = {}
    for mid, row in match_meta.iterrows():
        key = (row["season"], row["comp_tier"])
        if key not in strata_dict:
            strata_dict[key] = []
            strata_list.append(strata_dict[key])
        strata_dict[key].append(mid_to_idx[int(mid)])
    strata_arrs = [np.array(x, dtype=np.int32) for x in strata_list]

    # Player mappings
    unique_bat = np.sort(df["striker_id"].dropna().unique().astype(np.int64))
    P_b = len(unique_bat)
    bat_to_idx = {int(p): i for i, p in enumerate(unique_bat)}
    d_bidx = df["striker_id"].map(bat_to_idx).fillna(-1).to_numpy(dtype=np.int32)

    unique_bowl = np.sort(df["bowler_id"].dropna().unique().astype(np.int64))
    P_w = len(unique_bowl)
    bowl_to_idx = {int(p): i for i, p in enumerate(unique_bowl)}
    d_widx = df["bowler_id"].map(bowl_to_idx).fillna(-1).to_numpy(dtype=np.int32)

    # Fixed baseline player roles from primary_state
    fixed_br_series = df.dropna(subset=["striker_id"]).groupby("striker_id")["batter_role"].last()
    fixed_bat_role = np.array([BAT_ROLE_TO_IDX.get(str(fixed_br_series.get(p, "Middle Order")), 2) for p in unique_bat], dtype=np.int32)
    fixed_wr_series = df.dropna(subset=["bowler_id"]).groupby("bowler_id")["bowler_role"].last()
    fixed_bowl_role = np.array([BOWL_ROLE_TO_IDX.get(str(fixed_wr_series.get(p, "Middle Specialist")), 1) for p in unique_bowl], dtype=np.int32)

    d_tier = df["comp_tier"].map(TIER_MAP).to_numpy(dtype=np.int32)
    d_inn = (df["innings"].to_numpy(dtype=np.int32) - 1)  # 0 or 1
    d_phase = df["phase"].map(PHASE_MAP).to_numpy(dtype=np.int32)
    d_rs = df["resource_state"].map(RS_MAP).to_numpy(dtype=np.int32)
    d_yr = df["year"].to_numpy(dtype=np.int32) - 2022  # 0..4
    d_br = df["balls_remaining"].to_numpy(dtype=np.float64)
    d_bb = (np.floor(d_br / 12.0) * 12.0).astype(np.int32)
    bb_vals = np.sort(np.unique(d_bb))
    bb_to_idx = {int(v): i for i, v in enumerate(bb_vals)}
    d_bb_idx = np.array([bb_to_idx[int(v)] for v in d_bb], dtype=np.int32)
    n_bb = len(bb_vals)

    # Dynamic par helper arrays on Innings 1 & Year 2022
    d_pre_runs = df["pre_runs"].to_numpy(dtype=np.float64)
    d_pre_wkts = df["pre_wickets"].to_numpy(dtype=np.float64)
    d_inn1_tot = df["inn1_total"].fillna(0.0).to_numpy(dtype=np.float64)
    d_rrr = df["required_run_rate"].fillna(0.0).to_numpy(dtype=np.float64)
    err_lookup = {
        ("powerplay", "normal"): 7.6, ("powerplay", "warning"): 6.8, ("powerplay", "critical"): 5.5,
        ("middle", "normal"): 8.2, ("middle", "warning"): 7.4, ("middle", "critical"): 6.2,
        ("death", "normal"): 10.4, ("death", "warning"): 9.2, ("death", "critical"): 7.8,
    }
    d_err = np.array([err_lookup.get((p, r), 8.0) for p, r in zip(df["phase"], df["resource_state"])], dtype=np.float64)
    d_inn1_2022_mask = (d_inn == 0) & (d_yr == 0)
    d_rs_bb = d_rs * n_bb + d_bb_idx

    # Precompute static Chase Raw P2
    prog_inn1 = np.maximum(0.0, 120.0 - d_br) / 120.0
    wkt_inn1_m = 1.0 + 0.125 * d_pre_wkts
    res_pen_inn1 = RES_PEN[d_rs] + 0.05 * d_pre_wkts
    static_rp2 = np.clip(d_rrr / np.maximum(d_err, 1e-6), 0.2, 5.0) * ((1.0 + d_pre_wkts / 10.0) ** 1.3) * ((120.0 / np.maximum(12.0, d_br)) ** 0.35)

    # Hierarchical l3 cell index: 3 tiers * 2 inn * 3 phase * 3 rs = 54
    d_l3 = d_tier * 18 + d_inn * 9 + d_phase * 3 + d_rs

    d_faced = df["is_batter_ball_faced"].to_numpy(dtype=bool)
    d_bat_balls = df["batter_balls_faced"].to_numpy(dtype=np.float64)
    d_bat_runs = df["batter_runs"].to_numpy(dtype=np.float64)
    d_bat_out = df["is_batter_out_int"].to_numpy(dtype=np.float64)

    d_legal = df["is_legal"].to_numpy(dtype=bool)
    d_neutral = df["extras_type"].isin(["byes", "legbyes", "Penalty"]).to_numpy(dtype=bool)
    d_direct = d_legal & (~d_neutral)
    d_bowl_chg = df["bowler_chargeable_runs"].to_numpy(dtype=np.float64)
    d_bowl_conc = df["bowler_runs_conceded"].to_numpy(dtype=np.float64)
    d_bowl_wkt = df["is_bowler_wkt_int"].to_numpy(dtype=np.float64)

    # Precompute (year, l3) unweighted sums & counts across individual matches so replicate weights mult[m]
    # immediately reduce lookup construction cleanly via (match -> sum per (m, cell))? Even faster: np.bincount(yr*54+l3, weights=val*w_d) on all 195k takes ~0.001s!
    # Wait: precomputing sparse (match_idx, l3_cell) arrays makes 1,000 iterations 20x faster (~15k rows instead of 195k!)
    yr_l3_idx = d_yr * 54 + d_l3

    # Pre-sort Innings 2 static raw pressure once per year cutoff (y <= 1 -> y==0; y>=2 -> < y)
    inn2_presorted = {}
    for ref_key, ref_mask_cond in [(0, (d_inn == 1) & (d_yr == 0)), (1, (d_inn == 1) & (d_yr <= 1)), (2, (d_inn == 1) & (d_yr <= 2)), (3, (d_inn == 1) & (d_yr <= 3))]:
        raw_idx = np.flatnonzero(ref_mask_cond)
        vals = static_rp2[raw_idx]
        ord_i = np.argsort(vals, kind="mergesort")
        inn2_presorted[ref_key] = (vals[ord_i], raw_idx[ord_i])

    # Lightweight array-only match row indices & role-table columns (avoids pickling 826 DataFrames)
    m_row_idx = [np.flatnonzero(d_midx == m).astype(np.int32) for m in range(M)]
    r_inn = df["innings"].to_numpy()
    r_overid = df["overid"].to_numpy()
    r_sid = df["striker_id"].to_numpy()
    r_wid = df["bowler_id"].to_numpy()
    r_bo = df["batting_order"].to_numpy()
    r_phase_str = df["phase"].to_numpy()
    r_legal_bool = df["is_legal"].to_numpy()
    r_legal_int = df["is_legal_int"].to_numpy()
    r_bat_faced_arr = df["batter_balls_faced"].to_numpy()

    # Unique (player, match) indexers for ultra-fast O(1) match-level MAD & player-match count aggregation!
    bat_mask_valid = d_faced & (d_bidx >= 0)
    pm_bat_keys = d_bidx[bat_mask_valid].astype(np.int64) * M + d_midx[bat_mask_valid].astype(np.int64)
    u_pm_bat, pm_bat_inv = np.unique(pm_bat_keys, return_inverse=True)
    pm_bat_p = (u_pm_bat // M).astype(np.int32)
    pm_bat_m = (u_pm_bat % M).astype(np.int32)
    d_bat_pm_idx = np.full(len(df), -1, dtype=np.int32)
    d_bat_pm_idx[bat_mask_valid] = pm_bat_inv.astype(np.int32)

    bowl_mask_valid = d_widx >= 0
    pm_bowl_keys = d_widx[bowl_mask_valid].astype(np.int64) * M + d_midx[bowl_mask_valid].astype(np.int64)
    u_pm_bowl, pm_bowl_inv = np.unique(pm_bowl_keys, return_inverse=True)
    pm_bowl_p = (u_pm_bowl // M).astype(np.int32)
    pm_bowl_m = (u_pm_bowl % M).astype(np.int32)
    d_bowl_pm_idx = np.full(len(df), -1, dtype=np.int32)
    d_bowl_pm_idx[bowl_mask_valid] = pm_bowl_inv.astype(np.int32)

    return {
        "M": M, "unique_mids": unique_mids, "d_midx": d_midx, "strata_arrs": strata_arrs,
        "P_b": P_b, "unique_bat": unique_bat, "bat_to_idx": bat_to_idx, "d_bidx": d_bidx,
        "P_w": P_w, "unique_bowl": unique_bowl, "bowl_to_idx": bowl_to_idx, "d_widx": d_widx,
        "fixed_bat_role": fixed_bat_role, "fixed_bowl_role": fixed_bowl_role,
        "d_tier": d_tier, "d_inn": d_inn, "d_phase": d_phase, "d_rs": d_rs,
        "d_yr": d_yr, "d_bb_idx": d_bb_idx, "n_bb": n_bb,
        "d_pre_runs": d_pre_runs, "d_pre_wkts": d_pre_wkts, "d_inn1_tot": d_inn1_tot,
        "d_inn1_2022_mask": d_inn1_2022_mask, "d_rs_bb": d_rs_bb,
        "d_tier_par": TIER_PAR[d_tier], "prog_inn1": prog_inn1, "wkt_inn1_m": wkt_inn1_m,
        "res_pen_inn1": res_pen_inn1, "static_rp2": static_rp2,
        "d_l3": d_l3, "yr_l3_idx": yr_l3_idx,
        "d_faced": d_faced, "d_bat_balls": d_bat_balls, "d_bat_runs": d_bat_runs, "d_bat_out": d_bat_out,
        "d_legal": d_legal, "d_neutral": d_neutral, "d_direct": d_direct,
        "d_bowl_chg": d_bowl_chg, "d_bowl_conc": d_bowl_conc, "d_bowl_wkt": d_bowl_wkt,
        "inn2_presorted": inn2_presorted,
        "m_row_idx": m_row_idx, "r_inn": r_inn, "r_overid": r_overid, "r_sid": r_sid,
        "r_wid": r_wid, "r_bo": r_bo, "r_phase_str": r_phase_str,
        "r_legal_bool": r_legal_bool, "r_legal_int": r_legal_int, "r_bat_faced_arr": r_bat_faced_arr,
        "n_pm_bat": len(u_pm_bat), "pm_bat_p": pm_bat_p, "pm_bat_m": pm_bat_m, "d_bat_pm_idx": d_bat_pm_idx,
        "n_pm_bowl": len(u_pm_bowl), "pm_bowl_p": pm_bowl_p, "pm_bowl_m": pm_bowl_m, "d_bowl_pm_idx": d_bowl_pm_idx,
    }


def _init_worker(ctx):
    global _CTX
    _CTX = ctx


def _fit_hier_lookup_vectorized(num_yr_l3, den_yr_l3, y_idx_arr, l3_arr, k=30.0, fallback=1.3):
    """
    Given (5, 54) year x cell sums and counts, return length-len(df) vector of expanding-window
    4-level hierarchical smoothed expected values:
      year<=1 references {0}; year=y>=2 references sum_{0..y-1}.
    Matches pressure_engine.build_hierarchical_lookups strictly (0.0 diff).
    """
    out = np.empty(len(l3_arr), dtype=np.float64)
    # Cumulative sums over years
    cum_n = np.cumsum(num_yr_l3, axis=0)  # (5, 54)
    cum_d = np.cumsum(den_yr_l3, axis=0)

    for y in range(5):
        ref_r = 0 if y <= 1 else (y - 1)
        n3 = cum_n[ref_r].reshape(3, 2, 3, 3)  # tier, inn, phase, rs
        d3 = cum_d[ref_r].reshape(3, 2, 3, 3)

        # Level 0: phase (3)
        n0 = n3.sum(axis=(0, 1, 3))
        d0 = d3.sum(axis=(0, 1, 3))
        l0 = np.where(d0 > 0, n0 / np.maximum(1.0, d0), fallback)  # (3,)

        # Level 1: (tier, phase) (3, 3)
        n1 = n3.sum(axis=(1, 3))
        d1 = d3.sum(axis=(1, 3))
        p1 = np.broadcast_to(l0[None, :], (3, 3))
        l1 = np.where(d1 > 0, (n1 + k * p1) / (d1 + k), p1)

        # Level 2: (tier, inn, phase) (3, 2, 3)
        n2 = n3.sum(axis=3)
        d2 = d3.sum(axis=3)
        p2 = np.broadcast_to(l1[:, None, :], (3, 2, 3))
        l2 = np.where(d2 > 0, (n2 + k * p2) / (d2 + k), p2)

        # Level 3: (tier, inn, phase, rs) (3, 2, 3, 3) -> flat 54
        p3 = np.broadcast_to(l2[:, :, :, None], (3, 2, 3, 3))
        l3 = np.where(d3 > 0, (n3 + k * p3) / (d3 + k), p3).ravel()

        msk = (y_idx_arr == y)
        out[msk] = l3[l3_arr[msk]]
    return out


def _score_crpi_vectorized(
    is_bat: bool,
    P: int,
    role_idx: np.ndarray,
    n_roles: int,
    d_pidx: np.ndarray,
    d_pm_idx: np.ndarray,
    pm_p: np.ndarray,
    pm_m: np.ndarray,
    n_pm: int,
    mult: np.ndarray,
    w_d: np.ndarray,
    is_hp: np.ndarray,
    p_pct: np.ndarray,
    d_ball_cnt: np.ndarray,
    d_imp_ball_cnt: np.ndarray,
    d_runs: np.ndarray,
    d_val: np.ndarray,
    d_base_eligible: np.ndarray,
    d_hp_eligible: np.ndarray,
):
    """Exact NumPy replica of calculate_batting_crpi / calculate_bowling_crpi with integer match multiplicities."""
    valid_p = d_pidx >= 0
    active_p = np.bincount(d_pidx[valid_p], weights=w_d[valid_p], minlength=P) > 0
    hp_m = is_hp & d_hp_eligible & valid_p

    # 1. Player totals (HP weighted by w_d)
    hp_balls = np.bincount(d_pidx[hp_m], weights=d_ball_cnt[hp_m] * w_d[hp_m], minlength=P)
    hp_imp_balls = np.bincount(d_pidx[hp_m], weights=d_imp_ball_cnt[hp_m] * w_d[hp_m], minlength=P)
    hp_runs = np.bincount(d_pidx[hp_m], weights=d_runs[hp_m] * w_d[hp_m], minlength=P)
    hp_added = np.bincount(d_pidx[hp_m], weights=d_val[hp_m] * w_d[hp_m], minlength=P)

    # Distinct resampled HP matches: each (player, orig_match) with unweighted HP sum > 0 counts as mult[orig_match] matches!
    hp_pm_balls = np.bincount(d_pm_idx[hp_m], weights=d_ball_cnt[hp_m], minlength=n_pm)
    hp_pm_active = (hp_pm_balls > 0)
    # Caution for bowlers: hp_matches counts even if all HP deliveries in match were illegal (0 balls, >0 HP rows)
    if not is_bat:
        hp_pm_rows = np.bincount(d_pm_idx[hp_m], weights=np.ones(hp_m.sum(), dtype=np.float64), minlength=n_pm)
        hp_pm_active = hp_pm_rows > 0

    pm_mult = mult[pm_m]
    hp_matches = np.bincount(pm_p[hp_pm_active], weights=pm_mult[hp_pm_active], minlength=P)

    # Impact Rate
    imp_rate = np.where(hp_imp_balls > 0, (hp_added / np.maximum(1.0, hp_imp_balls)) * 100.0, 0.0)
    scale_rate = 100.0 if is_bat else 6.0
    hp_rate = np.where(hp_balls > 0, (hp_runs / np.maximum(1.0, hp_balls)) * scale_rate, 0.0)

    # 2. Resilience
    if is_bat:
        cutoff_arr = np.where(np.isin(role_idx, [0, 1]), 70.0, 30.0)  # Finisher(0), Lower/Tail(1)
    else:
        cutoff_arr = np.where(role_idx == 0, 70.0, 30.0)  # Death Specialist(0)

    base_m = d_base_eligible & valid_p & (p_pct < cutoff_arr[np.maximum(0, d_pidx)])
    base_balls = np.bincount(d_pidx[base_m], weights=d_ball_cnt[base_m] * w_d[base_m], minlength=P)
    base_runs = np.bincount(d_pidx[base_m], weights=d_runs[base_m] * w_d[base_m], minlength=P)

    # Role base metric
    d_role_b = role_idx[np.maximum(0, d_pidx)]
    r_base_balls = np.bincount(d_role_b[base_m], weights=d_ball_cnt[base_m] * w_d[base_m], minlength=n_roles)
    r_base_runs = np.bincount(d_role_b[base_m], weights=d_runs[base_m] * w_d[base_m], minlength=n_roles)
    def_r_base = 125.0 if is_bat else 8.0
    role_base_rate = np.where(r_base_balls > 0, (r_base_runs / np.maximum(1.0, r_base_balls)) * scale_rate, def_r_base)

    base_raw = np.where(base_balls > 0, (base_runs / np.maximum(1.0, base_balls)) * scale_rate, 0.0)
    p_rbase = role_base_rate[role_idx]
    base_adj = np.where(
        base_balls >= 20.0,
        base_raw,
        np.where(base_balls > 0.0, (base_balls * base_raw + 15.0 * p_rbase) / (base_balls + 15.0), p_rbase),
    )
    delta_metric = (hp_rate - base_adj) if is_bat else (base_adj - hp_rate)

    resilience = np.zeros(P, dtype=np.float64)
    for r in range(n_roles):
        rmask = active_p & (role_idx == r)
        if not np.any(rmask):
            continue
        robust = rmask & (hp_balls >= 30.0)
        mu_d = float(delta_metric[robust].mean()) if np.any(robust) else float(delta_metric[rmask].mean())
        resilience[rmask] = delta_metric[rmask] - mu_d

    # 3. Match-level MAD (unweighted match rate >= min_mad_balls, expanded by integer mult[m])
    min_mad_b = 5.0 if is_bat else 6.0
    pm_imp_balls = np.bincount(d_pm_idx[hp_m], weights=d_imp_ball_cnt[hp_m], minlength=n_pm)
    pm_added = np.bincount(d_pm_idx[hp_m], weights=d_val[hp_m], minlength=n_pm)
    pm_qual_mad = (hp_pm_balls >= min_mad_b) & (pm_mult > 0)
    pm_rates = np.where(pm_qual_mad, (pm_added / np.maximum(1.0, pm_imp_balls)) * 100.0, 0.0)

    # Sort active qualified (player, match) rows by player for ultra-fast grouped weighted median + MAD
    q_idx = np.flatnonzero(pm_qual_mad)
    q_p = pm_p[q_idx]
    order = np.argsort(q_p, kind="mergesort")
    q_p_s = q_p[order]
    q_r_s = pm_rates[q_idx[order]]
    q_w_s = pm_mult[q_idx[order]].astype(np.int32)

    mad_exact = np.full(P, np.nan, dtype=np.float64)
    # Split points
    if len(q_p_s) > 0:
        changes = np.flatnonzero(np.diff(q_p_s)) + 1
        starts = np.r_[0, changes]
        ends = np.r_[changes, len(q_p_s)]
        for s_i, e_i in zip(starts, ends):
            w_slice = q_w_s[s_i:e_i]
            n_rep = int(w_slice.sum())
            if n_rep >= 3:
                vals = np.repeat(q_r_s[s_i:e_i], w_slice)
                med = float(np.median(vals))
                mad_exact[q_p_s[s_i]] = float(np.median(np.abs(vals - med)))

    valid_mads = mad_exact[~np.isnan(mad_exact)]
    global_med_mad = float(np.median(valid_mads)) if len(valid_mads) > 0 else 25.0
    role_med_mad = np.full(n_roles, global_med_mad, dtype=np.float64)
    for r in range(n_roles):
        rm = (role_idx == r) & (~np.isnan(mad_exact))
        if np.any(rm):
            role_med_mad[r] = float(np.median(mad_exact[rm]))

    mad = np.where(~np.isnan(mad_exact), mad_exact, role_med_mad[role_idx])

    # 4. Role Standardization (ref pool: hp_balls >= 50, fallback >= 10)
    ref_mask = active_p & (hp_balls >= 50.0)
    if int(ref_mask.sum()) < 5:
        ref_mask = active_p & (hp_balls >= 10.0)
    if not np.any(ref_mask):
        ref_mask = active_p.copy()

    g_imp_mu = float(imp_rate[ref_mask].mean())
    g_imp_sd = float(imp_rate[ref_mask].std(ddof=1)) if int(ref_mask.sum()) > 1 else 1.0
    g_res_mu = float(resilience[ref_mask].mean())
    g_res_sd = float(resilience[ref_mask].std(ddof=1)) if int(ref_mask.sum()) > 1 else 1.0
    g_mad_mu = float(mad[ref_mask].mean())
    g_mad_sd = float(mad[ref_mask].std(ddof=1)) if int(ref_mask.sum()) > 1 else 1.0
    g_imp_sd = g_imp_sd if g_imp_sd > 1e-4 else 1.0
    g_res_sd = g_res_sd if g_res_sd > 1e-4 else 1.0
    g_mad_sd = g_mad_sd if g_mad_sd > 1e-4 else 1.0

    r_imp_mu = np.full(n_roles, g_imp_mu)
    r_imp_sd = np.full(n_roles, g_imp_sd)
    r_res_mu = np.full(n_roles, g_res_mu)
    r_res_sd = np.full(n_roles, g_res_sd)
    r_mad_mu = np.full(n_roles, g_mad_mu)
    r_mad_sd = np.full(n_roles, g_mad_sd)

    for r in range(n_roles):
        rp = ref_mask & (role_idx == r)
        if int(rp.sum()) >= 3:
            isd = float(imp_rate[rp].std(ddof=1))
            rsd = float(resilience[rp].std(ddof=1))
            msd = float(mad[rp].std(ddof=1))
            r_imp_mu[r] = float(imp_rate[rp].mean())
            r_imp_sd[r] = isd if isd > 1e-4 else g_imp_sd
            r_res_mu[r] = float(resilience[rp].mean())
            r_res_sd[r] = rsd if rsd > 1e-4 else g_res_sd
            r_mad_mu[r] = float(mad[rp].mean())
            r_mad_sd[r] = msd if msd > 1e-4 else g_mad_sd

    zi = (imp_rate - r_imp_mu[role_idx]) / r_imp_sd[role_idx]
    zr = (resilience - r_res_mu[role_idx]) / r_res_sd[role_idx]
    zm = (mad - r_mad_mu[role_idx]) / r_mad_sd[role_idx]
    crpi_raw = 0.60 * zi + 0.20 * zr - 0.20 * zm

    raw_ref = active_p & (hp_balls >= 50.0)
    if int(raw_ref.sum()) < 5:
        raw_ref = active_p.copy()
    global_raw_mu = float(crpi_raw[raw_ref].mean())
    role_raw_mu = np.full(n_roles, global_raw_mu)
    for r in range(n_roles):
        rp = raw_ref & (role_idx == r)
        if int(rp.sum()) >= 5:
            role_raw_mu[r] = float(crpi_raw[rp].mean())

    w_s = hp_matches / (hp_matches + 5.0)
    crpi_final = w_s * crpi_raw + (1.0 - w_s) * role_raw_mu[role_idx]
    crpi_score = np.clip(50.0 + 10.0 * crpi_final, 0.0, 100.0)
    is_qual = (hp_balls >= 120.0) & (hp_matches >= 10.0)

    ranks = np.full(P, np.nan, dtype=np.float64)
    q_indices = np.flatnonzero(is_qual)
    if len(q_indices) > 0:
        # Sort strictly by -crpi_final; tie-breaker matches calculate_*_crpi sort
        q_order = np.argsort(-crpi_final[q_indices], kind="mergesort")
        ranks[q_indices[q_order]] = np.arange(1, len(q_indices) + 1, dtype=np.float64)

    return crpi_score, crpi_final, is_qual, ranks, active_p


def run_vectorized_replicate(sampled_midx: np.ndarray, compute_dynamic_roles: bool = True):
    """Run one complete baseline-aware replicate using global shared _CTX."""
    C = _CTX
    M = C["M"]
    mult = np.bincount(sampled_midx, minlength=M).astype(np.float64)
    w_d = mult[C["d_midx"]]

    # 1. Dynamic player roles (if enabled) using exact determine_player_roles on array-sliced boot_min
    if compute_dynamic_roles:
        nz_m = np.flatnonzero(mult > 0)
        idx_parts = []
        mid_parts = []
        rep_id = 0
        m_rows = C["m_row_idx"]
        for orig_i in nz_m:
            k_cnt = int(mult[orig_i])
            r_idx = m_rows[orig_i]
            n_r = len(r_idx)
            for _ in range(k_cnt):
                idx_parts.append(r_idx)
                mid_parts.append(np.full(n_r, rep_id, dtype=np.int32))
                rep_id += 1
        cat_idx = np.concatenate(idx_parts)
        boot_min = pd.DataFrame({
            "match_id": np.concatenate(mid_parts),
            "innings": C["r_inn"][cat_idx],
            "overid": C["r_overid"][cat_idx],
            "striker_id": C["r_sid"][cat_idx],
            "bowler_id": C["r_wid"][cat_idx],
            "batting_order": C["r_bo"][cat_idx],
            "phase": C["r_phase_str"][cat_idx],
            "is_legal": C["r_legal_bool"][cat_idx],
            "is_legal_int": C["r_legal_int"][cat_idx],
            "batter_balls_faced": C["r_bat_faced_arr"][cat_idx],
        })
        br_map, wr_map = determine_player_roles(boot_min)
        dyn_bat_role = np.array([BAT_ROLE_TO_IDX.get(br_map.get(int(p), "Middle Order"), 2) for p in C["unique_bat"]], dtype=np.int32)
        dyn_bowl_role = np.array([BOWL_ROLE_TO_IDX.get(wr_map.get(int(p), "Provisional"), 4) for p in C["unique_bowl"]], dtype=np.int32)
    else:
        dyn_bat_role = C["fixed_bat_role"]
        dyn_bowl_role = C["fixed_bowl_role"]

    # 2. Dynamic Par & Chase (expected_remaining_runs from resampled Inn1 2022)
    m22 = C["d_inn1_2022_mask"]
    n_cells_rb = 3 * C["n_bb"]
    rem_vals = C["d_inn1_tot"][m22] - C["d_pre_runs"][m22]
    w22 = w_d[m22]
    cell_rb = C["d_rs_bb"][m22]
    sum_rb = np.bincount(cell_rb, weights=rem_vals * w22, minlength=n_cells_rb)
    cnt_rb = np.bincount(cell_rb, weights=w22, minlength=n_cells_rb)

    # Hierarchical fallback: (rs, bb) -> (bb) -> global Inn1 2022 mean
    glob_m22 = float((rem_vals * w22).sum() / max(1.0, w22.sum()))
    sum_bb = sum_rb.reshape(3, C["n_bb"]).sum(axis=0)
    cnt_bb = cnt_rb.reshape(3, C["n_bb"]).sum(axis=0)
    bb_means = np.where(cnt_bb > 0, sum_bb / np.maximum(1.0, cnt_bb), glob_m22)
    p_bb = np.broadcast_to(bb_means[None, :], (3, C["n_bb"])).ravel()
    exp_rem_tbl = np.where(cnt_rb > 0, sum_rb / np.maximum(1.0, cnt_rb), p_bb)
    exp_rem = exp_rem_tbl[C["d_rs_bb"]]

    par_def = C["d_tier_par"] - (C["d_pre_runs"] + exp_rem)
    rp1 = np.maximum(0.0, par_def / 20.0) * C["wkt_inn1_m"] * C["prog_inn1"] + C["res_pen_inn1"]
    raw_p = np.where(C["d_inn"] == 0, rp1, C["static_rp2"])

    # 3. Expanding-Window Pressure Percentile Normalization (Q >= 70.0)
    p_pct = np.zeros(len(raw_p), dtype=np.float64)
    d_inn = C["d_inn"]
    d_yr = C["d_yr"]
    # Innings 1: dynamic raw_p depends on resampled exp_rem
    for y in range(5):
        ref_m = (d_inn == 0) & ((d_yr == 0) if y <= 1 else (d_yr < y))
        tgt_m = (d_inn == 0) & (d_yr == y)
        rw = w_d[ref_m]
        nz_ref = rw > 0
        if np.any(nz_ref):
            vals_r = raw_p[ref_m][nz_ref]
            w_r = rw[nz_ref]
            order = np.argsort(vals_r, kind="mergesort")
            vs = vals_r[order]
            cw = np.cumsum(w_r[order])
            tot_w = cw[-1]
            pos = np.searchsorted(vs, raw_p[tgt_m], side="right")
            cnt_le = np.where(pos > 0, cw[np.maximum(0, pos - 1)], 0.0)
            p_pct[tgt_m] = (cnt_le / tot_w) * 100.0
        else:
            p_pct[tgt_m] = 50.0
    # Innings 2: static_rp2 pre-sorted once in context!
    for y in range(5):
        ref_key = 0 if y <= 1 else (y - 1)
        vs, raw_idx_s = C["inn2_presorted"][ref_key]
        w_s_inn2 = w_d[raw_idx_s]
        cw = np.cumsum(w_s_inn2)
        tot_w = cw[-1]
        tgt_m = (d_inn == 1) & (d_yr == y)
        if tot_w > 0:
            pos = np.searchsorted(vs, raw_p[tgt_m], side="right")
            cnt_le = np.where(pos > 0, cw[np.maximum(0, pos - 1)], 0.0)
            p_pct[tgt_m] = (cnt_le / tot_w) * 100.0
        else:
            p_pct[tgt_m] = 50.0
    is_hp = p_pct >= 70.0

    # 4. Hierarchical Lookups (k=30)
    n_yl3 = 5 * 54
    yr_l3 = C["yr_l3_idx"]

    m_f = C["d_faced"]
    bat_r_num = np.bincount(yr_l3[m_f], weights=C["d_bat_runs"][m_f] * w_d[m_f], minlength=n_yl3).reshape(5, 54)
    bat_o_num = np.bincount(yr_l3[m_f], weights=C["d_bat_out"][m_f] * w_d[m_f], minlength=n_yl3).reshape(5, 54)
    bat_den = np.bincount(yr_l3[m_f], weights=w_d[m_f], minlength=n_yl3).reshape(5, 54)

    m_l = C["d_legal"]
    bowl_r_num = np.bincount(yr_l3[m_l], weights=C["d_bowl_chg"][m_l] * w_d[m_l], minlength=n_yl3).reshape(5, 54)
    bowl_o_num = np.bincount(yr_l3[m_l], weights=C["d_bowl_wkt"][m_l] * w_d[m_l], minlength=n_yl3).reshape(5, 54)
    bowl_den = np.bincount(yr_l3[m_l], weights=w_d[m_l], minlength=n_yl3).reshape(5, 54)

    exp_bat_r = _fit_hier_lookup_vectorized(bat_r_num, bat_den, d_yr, C["d_l3"], k=30.0, fallback=1.3)
    exp_bat_o = _fit_hier_lookup_vectorized(bat_o_num, bat_den, d_yr, C["d_l3"], k=30.0, fallback=1.3)
    exp_bowl_r = np.where(m_l, _fit_hier_lookup_vectorized(bowl_r_num, bowl_den, d_yr, C["d_l3"], k=30.0, fallback=1.3), 0.0)
    exp_bowl_o = np.where(m_l, _fit_hier_lookup_vectorized(bowl_o_num, bowl_den, d_yr, C["d_l3"], k=30.0, fallback=1.3), 0.0)

    d_bat_val = np.where(m_f, (C["d_bat_runs"] - exp_bat_r) - WICKET_VALUATION_RUNS * (C["d_bat_out"] - exp_bat_o), 0.0)
    d_bowl_val = np.where(C["d_neutral"], 0.0, (exp_bowl_r - C["d_bowl_conc"]) + WICKET_VALUATION_RUNS * (C["d_bowl_wkt"] - exp_bowl_o))

    # 5a. Dynamic-Role Model C Scoring
    dr_bat = _score_crpi_vectorized(
        True, C["P_b"], dyn_bat_role, 4, C["d_bidx"], C["d_bat_pm_idx"],
        C["pm_bat_p"], C["pm_bat_m"], C["n_pm_bat"], mult, w_d, is_hp, p_pct,
        C["d_bat_balls"], C["d_bat_balls"], C["d_bat_runs"], d_bat_val, m_f, m_f,
    )
    dr_bowl = _score_crpi_vectorized(
        False, C["P_w"], dyn_bowl_role, 5, C["d_widx"], C["d_bowl_pm_idx"],
        C["pm_bowl_p"], C["pm_bowl_m"], C["n_pm_bowl"], mult, w_d, is_hp, p_pct,
        C["d_legal"].astype(np.float64), C["d_direct"].astype(np.float64), C["d_bowl_conc"], d_bowl_val,
        m_l, np.ones(len(raw_p), dtype=bool),
    )

    # 5b. Fixed-Role Ablation Model C Scoring (isolates role-switching variance!)
    fr_bat = _score_crpi_vectorized(
        True, C["P_b"], C["fixed_bat_role"], 4, C["d_bidx"], C["d_bat_pm_idx"],
        C["pm_bat_p"], C["pm_bat_m"], C["n_pm_bat"], mult, w_d, is_hp, p_pct,
        C["d_bat_balls"], C["d_bat_balls"], C["d_bat_runs"], d_bat_val, m_f, m_f,
    )
    fr_bowl = _score_crpi_vectorized(
        False, C["P_w"], C["fixed_bowl_role"], 5, C["d_widx"], C["d_bowl_pm_idx"],
        C["pm_bowl_p"], C["pm_bowl_m"], C["n_pm_bowl"], mult, w_d, is_hp, p_pct,
        C["d_legal"].astype(np.float64), C["d_direct"].astype(np.float64), C["d_bowl_conc"], d_bowl_val,
        m_l, np.ones(len(raw_p), dtype=bool),
    )

    return {
        "dr_bat_score": dr_bat[0], "dr_bat_qual": dr_bat[2], "dr_bat_rank": dr_bat[3], "dr_bat_active": dr_bat[4], "dyn_bat_role": dyn_bat_role,
        "dr_bowl_score": dr_bowl[0], "dr_bowl_qual": dr_bowl[2], "dr_bowl_rank": dr_bowl[3], "dr_bowl_active": dr_bowl[4], "dyn_bowl_role": dyn_bowl_role,
        "fr_bat_score": fr_bat[0], "fr_bat_qual": fr_bat[2], "fr_bat_rank": fr_bat[3],
        "fr_bowl_score": fr_bowl[0], "fr_bowl_qual": fr_bowl[2], "fr_bowl_rank": fr_bowl[3],
    }


def _worker_task(args):
    rep_id, sampled_midx = args
    return rep_id, run_vectorized_replicate(sampled_midx, compute_dynamic_roles=True)


def verify_parity(ctx, all_samples):
    """Compare Replicates 0 and 1 strictly against naive benchmark_phase7_3_bootstrap engine."""
    df_full = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    if "is_batter_out_int" not in df_full.columns:
        df_full["is_batter_out_int"] = df_full["is_batter_out"].astype(int)
    if "is_bowler_wkt_int" not in df_full.columns:
        df_full["is_bowler_wkt_int"] = df_full["is_bowler_wicket"].astype(int)
    match_dict = {mid: g for mid, g in df_full.groupby("match_id")}
    umids = ctx["unique_mids"]

    _init_worker(ctx)
    parity_rows = []
    for rep_i in [0, 1]:
        s_idx = all_samples[rep_i]
        s_mids = [int(umids[i]) for i in s_idx]
        ref_bat, ref_bowl = run_single_baseline_aware_replicate(match_dict, s_mids, reassign_roles=True)
        vec = run_vectorized_replicate(s_idx, compute_dynamic_roles=True)

        # Align by active player_id present in bootstrap replicate
        rb = ref_bat.set_index("player_id")
        max_b_diff = 0.0
        b_rank_diffs = 0
        for i, pid in enumerate(ctx["unique_bat"]):
            if not bool(vec["dr_bat_active"][i]):
                assert int(pid) not in rb.index, f"Inactive bat pid {pid} unexpectedly in ref_bat"
                assert not bool(vec["dr_bat_qual"][i])
                continue
            r = rb.loc[int(pid)]
            diff = abs(float(r["crpi_score"]) - float(vec["dr_bat_score"][i]))
            max_b_diff = max(max_b_diff, diff)
            q_r = bool(r["is_qualified"])
            q_v = bool(vec["dr_bat_qual"][i])
            assert q_r == q_v, f"Bat qual mismatch rep {rep_i} pid {pid}: {q_r} vs {q_v}"
            if q_r and float(r["qualified_rank"]) != float(vec["dr_bat_rank"][i]):
                b_rank_diffs += 1

        rw = ref_bowl.set_index("player_id")
        max_w_diff = 0.0
        w_rank_diffs = 0
        for i, pid in enumerate(ctx["unique_bowl"]):
            if not bool(vec["dr_bowl_active"][i]):
                assert int(pid) not in rw.index, f"Inactive bowl pid {pid} unexpectedly in ref_bowl"
                assert not bool(vec["dr_bowl_qual"][i])
                continue
            r = rw.loc[int(pid)]
            diff = abs(float(r["crpi_score"]) - float(vec["dr_bowl_score"][i]))
            max_w_diff = max(max_w_diff, diff)
            q_r = bool(r["is_qualified"])
            q_v = bool(vec["dr_bowl_qual"][i])
            assert q_r == q_v, f"Bowl qual mismatch rep {rep_i} pid {pid}: {q_r} vs {q_v}"
            if q_r and float(r["qualified_rank"]) != float(vec["dr_bowl_rank"][i]):
                w_rank_diffs += 1

        parity_rows.append({
            "replicate": rep_i,
            "bat_max_score_diff": max_b_diff,
            "bat_rank_diffs": b_rank_diffs,
            "bowl_max_score_diff": max_w_diff,
            "bowl_rank_diffs": w_rank_diffs,
        })
        assert max_b_diff <= 1e-12 and b_rank_diffs == 0, f"Bat parity failed rep {rep_i}: diff={max_b_diff}, rank_diffs={b_rank_diffs}"
        assert max_w_diff <= 1e-12 and w_rank_diffs == 0, f"Bowl parity failed rep {rep_i}: diff={max_w_diff}, rank_diffs={w_rank_diffs}"
    return parity_rows


def summarize_and_export(ctx, results, parity_rows, elapsed_sec):
    B = len(results)
    p6_bat = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "corrected_model_c_bootstrap_batters.csv")
    p6_bowl = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "corrected_model_c_bootstrap_bowlers.csv")
    denom = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "bootstrap_retention_denominator_reconciliation.csv")
    denom_map = denom.set_index(["discipline", "player_id"]).to_dict("index")

    P_b, P_w = ctx["P_b"], ctx["P_w"]
    # Stack matrices (B, P)
    dr_bat_ranks = np.vstack([r["dr_bat_rank"] for r in results])
    dr_bat_scores = np.vstack([r["dr_bat_score"] for r in results])
    dr_bat_quals = np.vstack([r["dr_bat_qual"] for r in results])
    dr_bat_roles = np.vstack([r["dyn_bat_role"] for r in results])
    fr_bat_ranks = np.vstack([r["fr_bat_rank"] for r in results])
    fr_bat_quals = np.vstack([r["fr_bat_qual"] for r in results])

    dr_bowl_ranks = np.vstack([r["dr_bowl_rank"] for r in results])
    dr_bowl_scores = np.vstack([r["dr_bowl_score"] for r in results])
    dr_bowl_quals = np.vstack([r["dr_bowl_qual"] for r in results])
    dr_bowl_roles = np.vstack([r["dyn_bowl_role"] for r in results])
    fr_bowl_ranks = np.vstack([r["fr_bowl_rank"] for r in results])
    fr_bowl_quals = np.vstack([r["fr_bowl_qual"] for r in results])

    bat_pidx_map = ctx["bat_to_idx"]
    bowl_pidx_map = ctx["bowl_to_idx"]

    comp_rows = []
    for disc, p6_df, pidx_map, dr_r, dr_s, dr_q, dr_rl, fixed_rl, fr_r, fr_q in [
        ("Batting", p6_bat, bat_pidx_map, dr_bat_ranks, dr_bat_scores, dr_bat_quals, dr_bat_roles, ctx["fixed_bat_role"], fr_bat_ranks, fr_bat_quals),
        ("Bowling", p6_bowl, bowl_pidx_map, dr_bowl_ranks, dr_bowl_scores, dr_bowl_quals, dr_bowl_roles, ctx["fixed_bowl_role"], fr_bowl_ranks, fr_bowl_quals),
    ]:
        for _, pr in p6_df.iterrows():
            pid = int(pr["player_id"])
            idx = pidx_map[pid]
            dm = denom_map.get((disc, pid), {})

            min_ci_reps = 20 if B >= 20 else max(1, B)
            # Dynamic-Role Baseline-Aware distributions
            qual_mask = dr_q[:, idx]
            elig_n = int(qual_mask.sum())
            ranks_q = dr_r[qual_mask, idx]
            top10_n = int((ranks_q <= 10).sum()) if elig_n > 0 else 0
            u_prob = top10_n / B
            c_prob = top10_n / elig_n if elig_n > 0 else np.nan
            med_r = float(np.median(ranks_q)) if elig_n > 0 else np.nan
            dr_ci = safe_bootstrap_interval(ranks_q, min_valid_reps=min_ci_reps, lower_q=5.0, upper_q=95.0)
            ci_lo, ci_hi = dr_ci["low"], dr_ci["high"]
            sc_q = dr_s[qual_mask, idx]
            sc_sd = float(np.std(sc_q, ddof=1)) if elig_n > 1 else np.nan
            role_sw_pct = float((dr_rl[:, idx] != fixed_rl[idx]).mean() * 100.0)
            mcse = float(np.sqrt(u_prob * (1.0 - u_prob) / B))

            # Fixed-Role Baseline-Aware distributions
            fr_qual_mask = fr_q[:, idx]
            fr_elig_n = int(fr_qual_mask.sum())
            fr_ranks_q = fr_r[fr_qual_mask, idx]
            fr_t10 = int((fr_ranks_q <= 10).sum()) if fr_elig_n > 0 else 0
            fr_u_prob = fr_t10 / B
            fr_c_prob = fr_t10 / fr_elig_n if fr_elig_n > 0 else np.nan
            fr_med_r = float(np.median(fr_ranks_q)) if fr_elig_n > 0 else np.nan
            fr_ci = safe_bootstrap_interval(fr_ranks_q, min_valid_reps=min_ci_reps, lower_q=5.0, upper_q=95.0)
            fr_ci_lo, fr_ci_hi = fr_ci["low"], fr_ci["high"]

            p6_w = float(pr["rank_ci_90_high"] - pr["rank_ci_90_low"])
            dr_w = float(ci_hi - ci_lo) if np.isfinite(ci_hi) and np.isfinite(ci_lo) else np.nan
            fr_w = float(fr_ci_hi - fr_ci_lo) if np.isfinite(fr_ci_hi) and np.isfinite(fr_ci_lo) else np.nan

            comp_rows.append({
                "discipline": disc,
                "player_id": pid,
                "player_name": pr["player_name"],
                "role": pr["role"],
                "base_rank": int(pr["base_rank"]),
                "base_score": float(pr["base_score"]),
                "p6_eval_pct": float(pr["eval_pct"]),
                "p6_uncond_top10_pct": round(float(dm.get("unconditional_top10_probability", pr["top10_retention_prob"])) * 100.0, 2),
                "p6_cond_top10_pct": round(float(dm.get("conditional_top10_probability", pr["top10_retention_prob"])) * 100.0, 2),
                "p6_median_rank": float(pr["conditional_median_rank"]),
                "p6_ci90_low": float(pr["rank_ci_90_low"]),
                "p6_ci90_high": float(pr["rank_ci_90_high"]),
                "p6_ci90_width": round(p6_w, 1),
                "fr_ba_eval_pct": round(fr_elig_n / B * 100.0, 1),
                "fr_ba_uncond_top10_pct": round(fr_u_prob * 100.0, 2),
                "fr_ba_cond_top10_pct": round(fr_c_prob * 100.0, 2) if np.isfinite(fr_c_prob) else np.nan,
                "fr_ba_median_rank": round(fr_med_r, 1) if np.isfinite(fr_med_r) else np.nan,
                "fr_ba_ci90_low": round(fr_ci_lo, 1) if np.isfinite(fr_ci_lo) else np.nan,
                "fr_ba_ci90_high": round(fr_ci_hi, 1) if np.isfinite(fr_ci_hi) else np.nan,
                "fr_ba_ci90_width": round(fr_w, 1) if np.isfinite(fr_w) else np.nan,
                "fr_ba_ci90_status": fr_ci["status"],
                "dr_ba_eval_pct": round(elig_n / B * 100.0, 1),
                "dr_ba_uncond_top10_pct": round(u_prob * 100.0, 2),
                "dr_ba_cond_top10_pct": round(c_prob * 100.0, 2) if np.isfinite(c_prob) else np.nan,
                "dr_ba_median_rank": round(med_r, 1) if np.isfinite(med_r) else np.nan,
                "dr_ba_ci90_low": round(ci_lo, 1) if np.isfinite(ci_lo) else np.nan,
                "dr_ba_ci90_high": round(ci_hi, 1) if np.isfinite(ci_hi) else np.nan,
                "dr_ba_ci90_width": round(dr_w, 1) if np.isfinite(dr_w) else np.nan,
                "dr_ba_ci90_status": dr_ci["status"],
                "dr_ba_score_sd": round(sc_sd, 3),
                "dr_ba_role_switch_pct": round(role_sw_pct, 2),
                "dr_ba_mcse_pct": round(mcse * 100.0, 2),
                "width_ratio_dr_vs_p6": round(dr_w / max(1.0, p6_w), 3),
                "p6_reliability_tier": pr["reliability_tier"],
            })

    comp_df = pd.DataFrame(comp_rows)
    comp_df.to_csv(OUT_DIR / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv", index=False)

    # Stability Comparison Summary
    stab_rows = []
    for disc in ["Batting", "Bowling"]:
        sub = comp_df[comp_df["discipline"] == disc]
        t10 = sub[sub["base_rank"] <= 10]
        next15 = sub[(sub["base_rank"] >= 11) & (sub["base_rank"] <= 25)]
        for scope_lbl, s_df in [("Top 10 Point Estimate", t10), ("Ranks 11-25 Bubble", next15), (f"All Qualified (n={len(sub)})", sub)]:
            sp_med = safe_spearman(s_df["p6_median_rank"], s_df["dr_ba_median_rank"], min_samples=3)
            stab_rows.append({
                "discipline": disc,
                "cohort": scope_lbl,
                "n_players": len(s_df),
                "p6_mean_uncond_ret_pct": round(float(s_df["p6_uncond_top10_pct"].mean()), 2),
                "fr_ba_mean_uncond_ret_pct": round(float(s_df["fr_ba_uncond_top10_pct"].mean()), 2),
                "dr_ba_mean_uncond_ret_pct": round(float(s_df["dr_ba_uncond_top10_pct"].mean()), 2),
                "p6_mean_ci90_width": round(float(s_df["p6_ci90_width"].mean()), 2),
                "fr_ba_mean_ci90_width": round(float(s_df["fr_ba_ci90_width"].mean()), 2),
                "dr_ba_mean_ci90_width": round(float(s_df["dr_ba_ci90_width"].mean()), 2),
                "mean_role_switch_pct": round(float(s_df["dr_ba_role_switch_pct"].mean()), 2),
                "median_width_ratio_dr_vs_p6": round(float(s_df["width_ratio_dr_vs_p6"].median()), 3),
                "rho_p6_vs_dr_median_rank": round(float(sp_med["rho"]), 4) if np.isfinite(sp_med["rho"]) else np.nan,
                "rho_p6_vs_dr_status": sp_med["status"],
            })
    stab_df = pd.DataFrame(stab_rows)
    stab_df.to_csv(OUT_DIR / "RANKING_STABILITY_COMPARISON.csv", index=False)

    # Monte Carlo Convergence Diagnostics at B checkpoints
    checkpoints = [c for c in [50, 100, 250, 500, B] if c <= B]
    mc_rows = []
    for disc, p6_df, pidx_map, dr_r, dr_q in [
        ("Batting", p6_bat, bat_pidx_map, dr_bat_ranks, dr_bat_quals),
        ("Bowling", p6_bowl, bowl_pidx_map, dr_bowl_ranks, dr_bowl_quals),
    ]:
        top10_pids = [pidx_map[int(x)] for x in p6_df.head(10)["player_id"]]
        all_pids = [pidx_map[int(x)] for x in p6_df["player_id"]]
        full_u = np.array([(dr_r[:B, j][dr_q[:B, j]] <= 10).sum() / B for j in all_pids])
        prev_u = None
        for b_chk in checkpoints:
            u_chk = np.array([(dr_r[:b_chk, j][dr_q[:b_chk, j]] <= 10).sum() / b_chk for j in all_pids])
            t10_u = np.array([(dr_r[:b_chk, j][dr_q[:b_chk, j]] <= 10).sum() / b_chk for j in top10_pids])
            max_mcse = float(np.max(np.sqrt(u_chk * (1.0 - u_chk) / b_chk)) * 100.0)
            drift_prev = float(np.max(np.abs(u_chk - prev_u)) * 100.0) if prev_u is not None else np.nan
            drift_final = float(np.max(np.abs(u_chk - full_u)) * 100.0)
            t10_ci_widths = []
            for j in top10_pids:
                rq = dr_r[:b_chk, j][dr_q[:b_chk, j]]
                ci_chk = safe_bootstrap_interval(rq, min_valid_reps=min(20, b_chk), lower_q=5.0, upper_q=95.0)
                if np.isfinite(ci_chk["high"]) and np.isfinite(ci_chk["low"]):
                    t10_ci_widths.append(float(ci_chk["high"] - ci_chk["low"]))
            mc_rows.append({
                "discipline": disc,
                "iterations_B": b_chk,
                "top10_mean_uncond_ret_pct": round(float(np.mean(t10_u) * 100.0), 2),
                "top10_mean_ci90_width": round(float(np.mean(t10_ci_widths)), 2) if t10_ci_widths else np.nan,
                "max_ret_prob_drift_vs_prev_pct": round(drift_prev, 2) if not np.isnan(drift_prev) else np.nan,
                "max_ret_prob_drift_vs_final_pct": round(drift_final, 2),
                "max_mcse_pct": round(max_mcse, 2),
            })
            prev_u = u_chk

    # Split-half reproducibility (1..500 vs 501..1000)
    split_halves = {}
    if B >= 100:
        half = B // 2
        for disc, p6_df, pidx_map, dr_r, dr_q in [
            ("Batting", p6_bat, bat_pidx_map, dr_bat_ranks, dr_bat_quals),
            ("Bowling", p6_bowl, bowl_pidx_map, dr_bowl_ranks, dr_bowl_quals),
        ]:
            all_pids = [pidx_map[int(x)] for x in p6_df["player_id"]]
            h1 = np.array([(dr_r[:half, j][dr_q[:half, j]] <= 10).sum() / half for j in all_pids])
            h2 = np.array([(dr_r[half:, j][dr_q[half:, j]] <= 10).sum() / (B - half) for j in all_pids])
            sp_h = safe_spearman(h1, h2, min_samples=3)
            split_halves[disc] = {
                "split_half_retention_spearman": round(float(sp_h["rho"]), 5) if np.isfinite(sp_h["rho"]) else None,
                "split_half_status": sp_h["status"],
                "max_abs_retention_diff_pct": round(float(np.max(np.abs(h1 - h2)) * 100.0), 2),
            }

    mc_df = pd.DataFrame(mc_rows)
    mc_df.to_csv(OUT_DIR / "MONTE_CARLO_DIAGNOSTICS.csv", index=False)

    summary = {
        "n_replicates": B,
        "elapsed_sec": round(elapsed_sec, 2),
        "sec_per_replicate": round(elapsed_sec / max(1, B), 4),
        "parity_verification": parity_rows,
        "split_half_convergence": split_halves,
        "top10_summary": stab_df[stab_df["cohort"] == "Top 10 Point Estimate"].to_dict("records"),
    }
    with open(OUT_DIR / "phase7_3_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, indent=2)
    return summary, comp_df, stab_df, mc_df


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--replicates", type=int, default=1000)
    parser.add_argument("--workers", type=int, default=min(8, max(1, (os.cpu_count() or 2) - 2)))
    parser.add_argument("--parity-only", action="store_true")
    args = parser.parse_args()

    t0 = time.time()
    ctx = _build_context()
    rng = np.random.default_rng(RANDOM_SEED)
    all_samples = []
    for _ in range(args.replicates):
        s = []
        for arr in ctx["strata_arrs"]:
            s.append(rng.choice(arr, size=len(arr), replace=True))
        all_samples.append(np.concatenate(s))

    print(f"Prepared {args.replicates} stratified match resamples in {time.time() - t0:.2f}s. Verifying exact parity...")
    parity_rows = verify_parity(ctx, all_samples)
    print("PARITY VERIFIED (Replicates 0 & 1):", json.dumps(parity_rows))
    if args.parity_only:
        return

    t_run = time.time()
    tasks = list(enumerate(all_samples))
    results = [None] * args.replicates
    done_cnt = 0
    if args.workers > 1 and args.replicates >= 20:
        with ProcessPoolExecutor(max_workers=args.workers, initializer=_init_worker, initargs=(ctx,)) as ex:
            for rep_id, res in ex.map(_worker_task, tasks, chunksize=10):
                results[rep_id] = res
                done_cnt += 1
                if done_cnt % 100 == 0 or done_cnt == args.replicates:
                    print(f"Progress: {done_cnt}/{args.replicates} ({time.time() - t_run:.1f}s elapsed)", flush=True)
    else:
        _init_worker(ctx)
        for rep_id, s in tasks:
            results[rep_id] = run_vectorized_replicate(s, compute_dynamic_roles=True)
            done_cnt += 1
            if done_cnt % 100 == 0 or done_cnt == args.replicates:
                print(f"Progress: {done_cnt}/{args.replicates} ({time.time() - t_run:.1f}s elapsed)", flush=True)

    elapsed = time.time() - t_run
    summary, comp_df, stab_df, mc_df = summarize_and_export(ctx, results, parity_rows, elapsed)
    print(f"\nCompleted {args.replicates} full baseline-aware + role-aware bootstrap replicates in {elapsed:.2f}s ({elapsed/args.replicates:.4f}s/rep)")
    print("\n--- Stability Summary ---")
    print(stab_df.to_string(index=False))
    print("\n--- Monte Carlo Convergence ---")
    print(mc_df.to_string(index=False))
    print("\n--- Top 10 Batters (Conditional P6.2.3 vs Dynamic-Role Baseline-Aware P7.3) ---")
    print(comp_df[(comp_df["discipline"] == "Batting") & (comp_df["base_rank"] <= 10)][
        ["base_rank", "player_name", "p6_uncond_top10_pct", "fr_ba_uncond_top10_pct", "dr_ba_uncond_top10_pct", "p6_ci90_width", "dr_ba_ci90_width", "dr_ba_role_switch_pct"]
    ].to_string(index=False))
    print("\n--- Top 10 Bowlers (Conditional P6.2.3 vs Dynamic-Role Baseline-Aware P7.3) ---")
    print(comp_df[(comp_df["discipline"] == "Bowling") & (comp_df["base_rank"] <= 10)][
        ["base_rank", "player_name", "p6_uncond_top10_pct", "fr_ba_uncond_top10_pct", "dr_ba_uncond_top10_pct", "p6_ci90_width", "dr_ba_ci90_width", "dr_ba_role_switch_pct"]
    ].to_string(index=False))


if __name__ == "__main__":
    main()
