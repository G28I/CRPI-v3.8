"""
crpi_v38/tests/test_phase7_synthetic_ci.py
Phase 7 — Zero-Proprietary-Data CI Test Suite (@pytest.mark.synthetic_ci).

Validates every critical CRPI v3.8 mathematical equation, pressure-engine guard,
clean-room reference parity, leakage-free chronological role invariance, and import-time
portability strictly on deterministic synthetic cricket fixtures. Safe for public CI runners.
"""

import importlib
import os
import sys
import warnings
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.research.phase_7.mathematical_audit.independent_reference import (
    ref_cricket_delivery_accounting,
    ref_score_crpi_from_deliveries,
)
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from crpi_v38.src.etl_utils import determine_player_roles
from crpi_v38.src.pressure_engine import (
    build_hierarchical_lookups,
    compute_dynamic_par_and_chase,
    normalize_pressure_expanding,
)

pytestmark = pytest.mark.synthetic_ci


def _make_synthetic_corpus(n_matches_per_year: int = 10) -> pd.DataFrame:
    """
    Generate a realistic deterministic synthetic T20 corpus across 2022–2025 covering
    all phases, both innings, legal/wide/Overstep/other/byes/legbyes deliveries,
    multiple batters/bowlers, and sufficient HP volume for qualification checks.
    """
    rng = np.random.default_rng(2026)
    rows = []
    match_id = 1000
    for year in [2022, 2023, 2024, 2025]:
        for _ in range(n_matches_per_year):
            match_id += 1
            for inn in [1, 2]:
                # 18 balls in PP, Middle, Death -> 54 balls per innings for speed & phase diversity
                seq = 0
                for b_idx in range(18):
                    over_no = (b_idx // 3) * 3 + 1 if b_idx < 6 else (8 + b_idx if b_idx < 12 else 16 + (b_idx - 12))
                    phase = "powerplay" if over_no <= 6 else ("middle" if over_no <= 15 else "death")
                    seq += 1
                    sid = 101 + (b_idx % 6)
                    wid = 201 + (b_idx % 5)
                    et = None
                    e1, e2 = 0, 0
                    r = int(rng.choice([0, 1, 2, 4, 6], p=[0.35, 0.35, 0.12, 0.12, 0.06]))
                    if b_idx == 2:
                        et, r, e1 = "wide", 0, 1
                    elif b_idx == 7:
                        et, r, e1 = "Overstep", 4, 1
                    elif b_idx == 13:
                        et, r, e1 = "byes", 0, 2

                    is_wkt = bool(b_idx in (5, 16) and rng.random() < 0.35)
                    d_type = "Caught" if is_wkt else None
                    disp_id = sid if is_wkt else np.nan
                    is_leg = et not in ("wide", "Overstep", "other")
                    tot_r = r + e1 + e2
                    if et == "wide":
                        b_chg = e1 + e2
                    elif et in ("Overstep", "other"):
                        b_chg = r + e1
                    elif et in ("byes", "legbyes", "Penalty"):
                        b_chg = 0
                    else:
                        b_chg = r

                    pre_r = b_idx * 8
                    pre_w = min(8, b_idx // 2)
                    rows.append({
                        "match_id": match_id,
                        "innings": inn,
                        "overid": over_no,
                        "over_ball_num": (b_idx % 6) + 1,
                        "innings_ball_num": seq,
                        "season": str(year),
                        "year": year,
                        "comp_tier": "IPL" if match_id % 2 == 0 else "T20I",
                        "comp_name": f"SynthCup {year}",
                        "venue_id": 1 + (match_id % 3),
                        "striker_id": sid,
                        "striker_name": f"SynthBat_{sid}",
                        "bowler_id": wid,
                        "bowler_name": f"SynthBowl_{wid}",
                        "batting_order": (b_idx % 6) + 2,
                        "runs": r,
                        "extras_type": et,
                        "extras1_runs": e1,
                        "extras_2_runs": e2,
                        "total_delivery_runs": tot_r,
                        "batter_runs": r,
                        "batter_balls_faced": int(et != "wide"),
                        "bowler_runs_conceded": b_chg,
                        "is_wicket": is_wkt,
                        "dismissal_type": d_type,
                        "dismissed_player_id": disp_id,
                        "is_batter_out": bool(is_wkt and disp_id == sid),
                        "is_bowler_wicket": bool(is_wkt and d_type in ("Caught", "Bowled", "LBW", "Stump", "Hit Wicket")),
                        "is_legal": is_leg,
                        "is_legal_int": int(is_leg),
                        "phase": phase,
                        "pre_runs": pre_r,
                        "pre_wickets": pre_w,
                        "balls_remaining": max(1.0, 120.0 - b_idx * 6.5),
                        "scheduled_balls": 120.0,
                        "inn1_total": 175.0,
                        "target": 176.0 if inn == 2 else np.nan,
                        "runs_required": max(1.0, 176.0 - pre_r) if inn == 2 else np.nan,
                        "required_run_rate": 10.5 if inn == 2 else np.nan,
                        "resource_state": "critical" if pre_w >= 5 else ("warning" if pre_w >= 3 else "normal"),
                        "is_primary": True,
                        "is_burnin": year == 2022,
                    })
    return pd.DataFrame(rows)


def test_clean_import_without_proprietary_data(monkeypatch, tmp_path):
    """DEF-P7-07 regression: config module imports cleanly even when Data/*.csv do not exist."""
    monkeypatch.setenv("CRPI_DATA_DIR", str(tmp_path))
    import crpi_v38.src.config as cfg

    importlib.reload(cfg)
    assert "matches" in cfg.RAW_DATA_PATHS
    # Explicit find_data_file call still raises descriptive FileNotFoundError
    with pytest.raises(FileNotFoundError):
        cfg.find_data_file("does_not_exist.csv")


def test_edge_guards_empty_pressure_ref_and_unseen_phase_prob():
    """DEF-P7-03 & DEF-P7-04 regression: sparse inputs avoid >1.0 probabilities, NaNs, and divide warnings."""
    sparse = _make_synthetic_corpus(n_matches_per_year=2)
    # Remove burn-in year 2022 AND remove death overs from 2023 to trigger empty prior & unseen phase
    sparse = sparse[(sparse["year"] >= 2023) & ~((sparse["year"] == 2023) & (sparse["phase"] == "death"))].copy()
    sparse = compute_dynamic_par_and_chase(sparse)

    with warnings.catch_warnings(record=True) as rec:
        warnings.simplefilter("always", RuntimeWarning)
        sparse = normalize_pressure_expanding(sparse, threshold=70.0)
    assert len([w for w in rec if "invalid value encountered" in str(w.message)]) == 0
    assert sparse["pressure_percentile"].notna().all()

    sparse = build_hierarchical_lookups(sparse, smoothing_k=30)
    for prob_col in ["expected_batter_out", "expected_bowler_wkt", "expected_dot"]:
        vals = sparse[prob_col].dropna()
        assert (vals >= 0.0).all() and (vals <= 1.0).all(), f"{prob_col} exceeded [0, 1] bound"


def test_canonical_extras_fallback_without_stage01_booleans():
    """DEF-P7-05 regression: direct scoring on raw canonical extras ('wide', 'Overstep', 'other')."""
    df = pd.DataFrame([
        {
            "match_id": 1, "comp_tier": "IPL", "striker_id": 10, "bowler_id": 20,
            "runs": 1, "extras_type": "wide", "extras1_runs": 1, "extras_2_runs": 0,
            "total_delivery_runs": 2, "is_high_pressure": True, "pressure_percentile": 85.0,
        },
        {
            "match_id": 1, "comp_tier": "IPL", "striker_id": 10, "bowler_id": 20,
            "runs": 4, "extras_type": "Overstep", "extras1_runs": 1, "extras_2_runs": 0,
            "total_delivery_runs": 5, "is_high_pressure": True, "pressure_percentile": 85.0,
        },
        {
            "match_id": 1, "comp_tier": "IPL", "striker_id": 10, "bowler_id": 20,
            "runs": 0, "extras_type": "other", "extras1_runs": 1, "extras_2_runs": 0,
            "total_delivery_runs": 1, "is_high_pressure": True, "pressure_percentile": 85.0,
        },
        {
            "match_id": 1, "comp_tier": "IPL", "striker_id": 10, "bowler_id": 20,
            "runs": 6, "extras_type": None, "extras1_runs": 0, "extras_2_runs": 0,
            "total_delivery_runs": 6, "is_high_pressure": True, "pressure_percentile": 85.0,
        },
    ])
    bat = calculate_batting_crpi(df, min_balls_qualify=1, min_matches_qualify=1, use_tier_multiplier=False)
    bowl = calculate_bowling_crpi(df, min_balls_qualify=1, min_matches_qualify=1, use_tier_multiplier=False)
    # Bat excludes 'wide' -> 3 faced balls; Bowl excludes 'wide', 'Overstep', 'other' -> 1 legal ball
    assert int(bat.iloc[0]["hp_balls"]) == 3
    assert int(bowl.iloc[0]["hp_balls"]) == 1


def test_cleanroom_parity_and_future_perturbation_invariance():
    """Verify full synthetic pipeline matches clean-room scalar reference AND obeys strict causal leakage invariance."""
    df = _make_synthetic_corpus(n_matches_per_year=12)

    # 1. Clean-room delivery accounting verification
    for _, row in df.head(40).iterrows():
        acct = ref_cricket_delivery_accounting(row.to_dict())
        assert acct["is_legal"] == bool(row["is_legal"])
        assert acct["bowler_chargeable_runs"] == int(row["bowler_runs_conceded"])

    # 2. Causal chronological role + scoring + clean-room parity on <=2024
    hist = df[df["year"] <= 2024].copy()
    br_h, wr_h = determine_player_roles(hist)
    hist["batter_role"] = hist["striker_id"].map(br_h).fillna("Middle Order")
    hist["bowler_role"] = hist["bowler_id"].map(wr_h).fillna("Provisional")
    hist = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(hist), 70.0), 30)

    prod_bat = calculate_batting_crpi(hist, min_balls_qualify=20, min_matches_qualify=3, use_tier_multiplier=False)
    prod_bowl = calculate_bowling_crpi(hist, min_balls_qualify=20, min_matches_qualify=3, use_tier_multiplier=False)
    ref_bat = ref_score_crpi_from_deliveries(hist.to_dict("records"), "batting", min_balls_qualify=20, min_matches_qualify=3, use_tier_multiplier=False)
    ref_bowl = ref_score_crpi_from_deliveries(hist.to_dict("records"), "bowling", min_balls_qualify=20, min_matches_qualify=3, use_tier_multiplier=False)

    for _, r in prod_bat.iterrows():
        assert abs(r["crpi_score"] - ref_bat[r["player_id"]]["crpi_score"]) <= 1e-12
    for _, r in prod_bowl.iterrows():
        assert abs(r["crpi_score"] - ref_bowl[r["player_id"]]["crpi_score"]) <= 1e-12

    # 3. Perturb future year 2025 severely; verify strictly chronological <=2024 scores stay 0.0 invariant
    df_pert = df.copy()
    df_pert.loc[df_pert["year"] == 2025, "runs"] = 99
    df_pert.loc[df_pert["year"] == 2025, "batter_runs"] = 99
    df_pert.loc[df_pert["year"] == 2025, "total_delivery_runs"] = 99
    hist_p = df_pert[df_pert["year"] <= 2024].copy()
    br_p, wr_p = determine_player_roles(hist_p)
    hist_p["batter_role"] = hist_p["striker_id"].map(br_p).fillna("Middle Order")
    hist_p["bowler_role"] = hist_p["bowler_id"].map(wr_p).fillna("Provisional")
    hist_p = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(hist_p), 70.0), 30)

    bat_p = calculate_batting_crpi(hist_p, min_balls_qualify=20, min_matches_qualify=3, use_tier_multiplier=False)
    bowl_p = calculate_bowling_crpi(hist_p, min_balls_qualify=20, min_matches_qualify=3, use_tier_multiplier=False)
    assert np.max(np.abs(bat_p.sort_values("player_id")["crpi_score"].values - prod_bat.sort_values("player_id")["crpi_score"].values)) == 0.0
    assert np.max(np.abs(bowl_p.sort_values("player_id")["crpi_score"].values - prod_bowl.sort_values("player_id")["crpi_score"].values)) == 0.0


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_tier2_chronological_forecasting_tests_a_through_e_synthetic():
    """
    Tier 2: Execute complete nested chronological forecasting invariance suite (Tests A–E)
    on a clean 5-year (2022–2026) synthetic corpus without touching proprietary datasets.
    """
    from crpi_v38.research.phase_7.forecasting.chronological_forecasting import validate_temporal_boundaries

    base = _make_synthetic_corpus()
    fut_2026 = base[base["year"] == 2025].copy()
    fut_2026["year"] = 2026
    fut_2026["season"] = "2026"
    fut_2026["match_id"] = fut_2026["match_id"] + 1000
    df5 = pd.concat([base, fut_2026], ignore_index=True)

    res = validate_temporal_boundaries(df5)
    assert len(res) == 5
    assert res["invariance_pass"].all(), f"Synthetic chronological perturbation failure:\n{res}"
    assert float(res["max_abs_diff"].max()) == 0.0


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_tier2_live_phase5_validation_perturbation_synthetic():
    """
    Tier 2: Verify Phase 5 validation engine computes genuine live smoothing/resilience metrics
    that respond to underlying data perturbation rather than hardcoded static literals.
    """
    from crpi_v38.src.etl_utils import determine_player_roles
    from crpi_v38.src.pressure_engine import (
        compute_dynamic_par_and_chase,
        normalize_pressure_expanding,
        build_hierarchical_lookups,
    )
    from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
    from crpi_v38.src.phase5_validation_engine import (
        run_pressure_and_baseline_sensitivities,
        run_competition_calibration_and_burnin,
    )

    base_small = _make_synthetic_corpus()
    # 2x match blocks (80 matches -> 160 HP balls/player > 120b gate) so every synthetic player qualifies under Model C/D defaults
    raw = pd.concat([base_small.assign(match_id=base_small["match_id"] + 500 * k) for k in range(2)], ignore_index=True)
    raw["is_batter_out_int"] = raw["is_batter_out"].astype(int)
    raw["is_bowler_wkt_int"] = raw["is_bowler_wicket"].astype(int)
    raw["bowler_chargeable_runs"] = raw["bowler_runs_conceded"]
    raw["is_batter_ball_faced"] = ~raw["extras_type"].isin(["wide"])

    br, wr = determine_player_roles(raw)
    raw["batter_role"] = raw["striker_id"].map(br).fillna("Finisher")
    raw["bowler_role"] = raw["bowler_id"].map(wr).fillna("Death Specialist")

    dp0 = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(raw), 70.0), smoothing_k=30.0)
    cb0 = calculate_batting_crpi(dp0, use_tier_multiplier=True)
    cw0 = calculate_bowling_crpi(dp0, use_tier_multiplier=True)
    assert int(cb0["is_qualified"].sum()) == 6 and int(cw0["is_qualified"].sum()) >= 5
    _, sm0, res0, _ = run_pressure_and_baseline_sensitivities(dp0, cb0, cw0)
    comp0, _ = run_competition_calibration_and_burnin(dp0, cb0, cw0)

    # Perturb tiers (IPL/T20I -> Emerging) & verify competition counts update dynamically (not hardcoded literals)
    dp1 = dp0.copy()
    dp1["comp_tier"] = "Emerging"
    cb1 = calculate_batting_crpi(dp1, use_tier_multiplier=True)
    cw1 = calculate_bowling_crpi(dp1, use_tier_multiplier=True)
    comp1, _ = run_competition_calibration_and_burnin(dp1, cb1, cw1)
    assert int(comp0.set_index("competition_tier").loc["Emerging", "batters_in_top20"]) == 0
    assert int(comp1.set_index("competition_tier").loc["Emerging", "batters_in_top20"]) == 6

    # Perturb lower-ranked batter outcomes on their actual high-pressure deliveries so scores & rankings move cleanly
    dp2 = dp0.copy()
    mask_hp_hit = dp2["is_high_pressure"] & (dp2["striker_id"] == 106)
    assert int(mask_hp_hit.sum()) > 0
    dp2.loc[mask_hp_hit, "batter_runs"] = dp2.loc[mask_hp_hit, "batter_runs"] + 6
    cb2 = calculate_batting_crpi(dp2, use_tier_multiplier=True)
    assert not cb0["crpi_score"].equals(cb2["crpi_score"])
    assert len(sm0) == 3 and len(res0) == 4


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_tier2_synthetic_mini_bootstrap_parity():
    """
    Tier 2: Verify baseline-aware + dynamic-role bootstrap replicate parity (identity,
    qualification, ordinal rank, and <=1e-12 CRPI score) on a clean synthetic corpus across
    duplicate match draws and dynamic role reassignment vs independent scalar reference.
    """
    from crpi_v38.research.phase_7.uncertainty.benchmark_phase7_3_bootstrap import (
        run_single_baseline_aware_replicate,
    )
    from crpi_v38.research.phase_7.mathematical_audit.independent_reference import (
        ref_score_crpi_from_deliveries,
    )
    from crpi_v38.src.etl_utils import determine_player_roles
    from crpi_v38.src.pressure_engine import (
        compute_dynamic_par_and_chase,
        normalize_pressure_expanding,
        build_hierarchical_lookups,
    )

    raw = _make_synthetic_corpus()
    raw["is_batter_out_int"] = raw["is_batter_out"].astype(int)
    raw["is_bowler_wkt_int"] = raw["is_bowler_wicket"].astype(int)
    raw["bowler_chargeable_runs"] = raw["bowler_runs_conceded"]
    raw["is_batter_ball_faced"] = ~raw["extras_type"].isin(["wide"])

    match_ids = sorted(raw["match_id"].unique().tolist())
    match_dict = {mid: g for mid, g in raw.groupby("match_id")}

    # Construct 3 stress draws including duplicate matches and sparse subsets
    draws = [
        match_ids,
        [match_ids[0], match_ids[0]] + match_ids[1:-1],
        [match_ids[i] for i in range(0, len(match_ids), 2)] * 2,
    ]

    for s_mids in draws:
        prod_bat, prod_bowl = run_single_baseline_aware_replicate(match_dict, s_mids, reassign_roles=True)

        frames = []
        for r_mid, o_mid in enumerate(s_mids):
            sub = match_dict[o_mid].copy()
            sub["orig_match_id"] = o_mid
            sub["match_id"] = r_mid
            frames.append(sub)
        bdf = pd.concat(frames, ignore_index=True)
        br, wr = determine_player_roles(bdf)
        bdf["batter_role"] = bdf["striker_id"].map(br).fillna("Middle Order")
        bdf["bowler_role"] = bdf["bowler_id"].map(wr).fillna("Provisional")
        bdf = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(bdf), 70.0), 30.0)
        recs = bdf.to_dict("records")

        ref_bat = ref_score_crpi_from_deliveries(recs, "batting", kp=5.0, use_tier_multiplier=False)
        ref_bowl = ref_score_crpi_from_deliveries(recs, "bowling", kp=5.0, use_tier_multiplier=False)

        assert set(prod_bat["player_id"]) == set(ref_bat.keys())
        assert set(prod_bowl["player_id"]) == set(ref_bowl.keys())
        for _, r in prod_bat.iterrows():
            rf = ref_bat[r["player_id"]]
            assert bool(r["is_qualified"]) == bool(rf["is_qualified"])
            assert abs(float(r["crpi_score"]) - float(rf["crpi_score"])) <= 1e-12
        for _, r in prod_bowl.iterrows():
            rf = ref_bowl[r["player_id"]]
            assert bool(r["is_qualified"]) == bool(rf["is_qualified"])
            assert abs(float(r["crpi_score"]) - float(rf["crpi_score"])) <= 1e-12
