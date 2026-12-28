"""
crpi_v38/tests/test_phase7_10_11_residual_integrity.py
Genuine Multi-Tier Computational Regression Suite for Phase 7.10.11 (P7-R11..P7-R15).

Tiers:
  - Tier 1 (@pytest.mark.synthetic_ci, @pytest.mark.tier1_unit):
      Exact numerical checks on stat_utils (10 edge scenarios) & Top-K player identity utilities.
  - Tier 2 (@pytest.mark.synthetic_ci, @pytest.mark.tier2_synthetic_integration):
      Isolated executable tests for legacy temporal blocking/opt-in, causal state role-stripping,
      inner/outer chronological invariance + negative controls, identity-aware Top-K paired bootstrap,
      and fixed/dynamic bootstrap parity on clean-room synthetic corpora (0 proprietary data).
  - Tier 3 (@pytest.mark.requires_data, @pytest.mark.tier3_computational_research):
      Genuine live execution of baseline-aware fixed/dynamic bootstrap parity, chronological forecasting,
      negative controls, paired metrics, and sensitivity perturbations on real parquets using isolated
      temp/in-memory outputs without mutating historical or committed artifacts.
"""

import hashlib
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import OUTPUTS_DIR, PROCESSED_DATA_DIR, RANDOM_SEED
from crpi_v38.src.stat_utils import (
    safe_bootstrap_interval,
    safe_kendall,
    safe_spearman,
    top_k_player_ids,
    top_k_player_ranking_detail,
)


def _make_multi_year_synthetic_raw_state(seed: int = 7) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    rows = []
    for yr in [2022, 2023, 2024, 2025, 2026]:
        for m_off in range(10):
            m_id = yr * 100 + m_off
            for inn in [1, 2]:
                for ball_i in range(36):
                    p_id = 100 + (ball_i % 6)
                    b_id = 200 + (ball_i % 6)
                    r = int(rng.choice([0, 1, 2, 4, 6]))
                    wkt = 1 if (ball_i % 14 == 13) else 0
                    rows.append({
                        "match_id": m_id,
                        "year": yr,
                        "season": str(yr),
                        "comp_tier": "IPL",
                        "comp_name": f"Synth IPL {yr}",
                        "innings": inn,
                        "over": 8 + ball_i // 6,
                        "overid": 8 + ball_i // 6,
                        "over_ball_num": (ball_i % 6) + 1,
                        "legal_ball_seq": 48 + ball_i,
                        "scheduled_balls": 120.0,
                        "balls_remaining": float(72 - ball_i),
                        "phase": "powerplay" if ball_i < 12 else ("middle" if ball_i < 24 else "death"),
                        "batting_team_id": 1,
                        "bowling_team_id": 2,
                        "venue_id": 10 + (m_off % 3),
                        "pre_runs": 60 + ball_i * 2,
                        "pre_wickets": 2,
                        "inn1_total": 172 if inn == 2 else 170,
                        "resource_state": "normal",
                        "required_run_rate": 9.2 if inn == 2 else np.nan,
                        "striker_id": p_id,
                        "striker_name": f"Batter {p_id}",
                        "batting_order": (ball_i % 6) + 1,
                        "non_striker_id": 999,
                        "bowler_id": b_id,
                        "bowler_name": f"Bowler {b_id}",
                        "batter_role": "LEAKED_GLOBAL_ROLE",
                        "bowler_role": "LEAKED_GLOBAL_ROLE",
                        "runs": r,
                        "batter_runs": r,
                        "extras1_runs": 0,
                        "extras_2_runs": 0,
                        "extras_runs": 0,
                        "total_delivery_runs": r,
                        "team_runs": r,
                        "bowler_runs_conceded": r,
                        "bowler_chargeable_runs": r,
                        "is_legal": True,
                        "is_batter_ball_faced": True,
                        "extras_type": None,
                        "is_batter_out": bool(wkt),
                        "is_bowler_wicket": bool(wkt),
                        "is_batter_out_int": wkt,
                        "is_bowler_wkt_int": wkt,
                        "is_legal_int": 1,
                        "batter_balls_faced": 1,
                        "is_burnin": yr == 2022,
                        "is_primary": True,
                    })
    return pd.DataFrame(rows)


# ---------------------------------------------------------------------------
# TIER 1 — Pure Mathematical / Statistical Unit Tests (No Proprietary Data)
# ---------------------------------------------------------------------------


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_tier1_stat_utils_all_10_edge_cases():
    """Verify all 10 required statistical correlation & bootstrap CI edge cases without fabricating 1.0 or 0.0."""
    # 1. Empty inputs
    sp1 = safe_spearman([], [], min_samples=3)
    kd1 = safe_kendall([], [], min_samples=3)
    assert np.isnan(sp1["rho"]) and sp1["status"] == "EMPTY_INPUT"
    assert np.isnan(kd1["tau"]) and kd1["status"] == "EMPTY_INPUT"

    # 2. n = 1
    sp2 = safe_spearman([1.0], [2.0], min_samples=3)
    assert np.isnan(sp2["rho"]) and sp2["status"] == "INSUFFICIENT_SAMPLE"

    # 3. n = 2
    sp3 = safe_spearman([1.0, 2.0], [3.0, 4.0], min_samples=3)
    kd3 = safe_kendall([1.0, 2.0], [3.0, 4.0], min_samples=3)
    assert np.isnan(sp3["rho"]) and sp3["status"] == "INSUFFICIENT_SAMPLE"
    assert np.isnan(kd3["tau"]) and kd3["status"] == "INSUFFICIENT_SAMPLE"

    # 4. Constant reference vector
    sp4 = safe_spearman([5.0, 5.0, 5.0, 5.0], [1.0, 2.0, 3.0, 4.0], min_samples=3)
    assert np.isnan(sp4["rho"]) and sp4["status"] == "CONSTANT_REFERENCE"

    # 5. Constant comparison vector
    sp5 = safe_spearman([1.0, 2.0, 3.0, 4.0], [0.0, 0.0, 0.0, 0.0], min_samples=3)
    kd5 = safe_kendall([1.0, 2.0, 3.0, 4.0], [0.0, 0.0, 0.0, 0.0], min_samples=3)
    assert np.isnan(sp5["rho"]) and sp5["status"] == "CONSTANT_COMPARISON"
    assert np.isnan(kd5["tau"]) and kd5["status"] == "CONSTANT_COMPARISON"

    # 6. NaN/Inf leaving insufficient valid pairs
    sp6 = safe_spearman([1.0, np.nan, np.inf, 4.0], [2.0, 3.0, 4.0, 5.0], min_samples=3)
    assert np.isnan(sp6["rho"]) and sp6["n"] == 2 and sp6["status"] == "INSUFFICIENT_SAMPLE"

    # 7. NaN/Inf filtering leaving sufficient valid pairs
    sp7 = safe_spearman([1.0, 2.0, np.nan, 3.0, 4.0], [10.0, 20.0, 99.0, 30.0, 40.0], min_samples=3)
    assert sp7["status"] == "VALID" and sp7["n"] == 4 and abs(sp7["rho"] - 1.0) <= 1e-12

    # 8. Bootstrap interval suppressed below min_valid_reps
    bi8 = safe_bootstrap_interval([1.0, 2.0, 3.0, np.nan, np.inf] * 3, min_valid_reps=20)
    assert np.isnan(bi8["low"]) and bi8["status"] == "SUPPRESSED_INSUFFICIENT_VALID_REPS"

    # 9. Bootstrap interval all non-finite
    bi9 = safe_bootstrap_interval([np.nan, np.nan, np.inf], min_valid_reps=20)
    assert np.isnan(bi9["low"]) and bi9["valid_count"] == 0 and bi9["status"] == "SUPPRESSED_INSUFFICIENT_VALID_REPS"

    # 10. Bootstrap valid interval filtering non-finite draws
    bi10 = safe_bootstrap_interval(list(range(1, 26)) + [np.nan, np.inf], min_valid_reps=20, lower_q=5.0, upper_q=95.0)
    assert bi10["status"] == "VALID" and bi10["valid_count"] == 25 and bi10["invalid_count"] == 2


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_tier1_top_k_player_ids_all_edge_cases():
    """Verify deterministic Top-K ID selection, shuffle invariance, tie-breaking, and invalid input guards."""
    df1 = pd.DataFrame({"player_id": list(range(1, 21)), "score": list(range(101, 121))})
    det1 = top_k_player_ranking_detail(df1, "score", k=10)
    assert det1["top_ids_set"] == set(range(11, 21)) and not det1["has_boundary_tie"]

    df_shuf = df1.sample(frac=1.0, random_state=99).reset_index(drop=True)
    assert top_k_player_ids(df_shuf, "score", k=10) == det1["top_ids_set"]

    # Boundary tie at Top-10 cutoff broken deterministically by ascending player_id
    scores3 = [100.0] * 5 + [50.0] * 7 + [10.0] * 8
    pids3 = [20 - i for i in range(20)]
    df3 = pd.DataFrame({"player_id": pids3, "score": scores3})
    d3a = top_k_player_ranking_detail(df3, "score", k=10)
    d3b = top_k_player_ranking_detail(df3.iloc[::-1].reset_index(drop=True), "score", k=10)
    assert d3a["has_boundary_tie"] and d3a["top_ids_ordered"] == d3b["top_ids_ordered"]
    assert set(d3a["top_ids_ordered"][5:]) == {9, 10, 11, 12, 13}

    with pytest.raises(ValueError, match="duplicate identities"):
        top_k_player_ids(pd.concat([df1, df1.iloc[:1]], ignore_index=True), "score", k=10)

    df_null = df1.copy()
    df_null.loc[0, "player_id"] = np.nan
    with pytest.raises(ValueError, match="Null values"):
        top_k_player_ids(df_null, "score", k=10)

    with pytest.raises(ValueError, match="Insufficient unique players"):
        top_k_player_ids(df1.iloc[:8], "score", k=10)

    df_nan = df1.copy().astype(float)
    df_nan.loc[19, "score"] = np.nan
    df_nan.loc[18, "score"] = np.inf
    assert top_k_player_ids(df_nan, "score", k=10) == set(range(9, 19))


# ---------------------------------------------------------------------------
# TIER 2 — Clean-Room Synthetic Integration Tests (No Proprietary Data)
# ---------------------------------------------------------------------------


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_tier2_legacy_temporal_workflows_blocked_and_opt_in_labeled():
    """Verify P7-R11 blocks un-opted-in legacy temporal calls and labels explicit opt-in reproduction cleanly."""
    from crpi_v38.src.validation import run_causal_temporal_backtest, run_temporal_backtest
    from crpi_v38.src.phase5_validation_engine import run_causal_temporal_oot_validation, run_temporal_and_oot_validation

    df = _make_multi_year_synthetic_raw_state()
    df["expected_team_runs"] = 1.4
    df["expected_batter_runs"] = 1.4
    df["expected_bowler_runs"] = 1.4
    df["expected_batter_out"] = 0.05
    df["expected_bowler_wkt"] = 0.05
    df["pressure_percentile"] = 80.0
    df["pressure_index"] = 80.0
    df["is_high_pressure"] = True
    df["is_low_pressure"] = False

    with pytest.raises(RuntimeError, match="LEGACY CONTAMINATED TEMPORAL"):
        run_temporal_backtest(df)
    with pytest.raises(RuntimeError, match="LEGACY CONTAMINATED TEMPORAL"):
        run_temporal_and_oot_validation(df)

    opt4 = run_temporal_backtest(df, allow_legacy_contaminated_reproduction=True)
    opt5 = run_temporal_and_oot_validation(df, allow_legacy_contaminated_reproduction=True)
    assert "LEGACY HISTORICAL REPRODUCTION" in opt4["provenance_classification"]
    assert "LEGACY HISTORICAL REPRODUCTION" in opt5["classification"].iloc[0]

    causal4 = run_causal_temporal_backtest(df)
    causal5 = run_causal_temporal_oot_validation(df)
    assert causal4["provenance_classification"] == "CAUSAL_CHRONOLOGICAL_STATE_FIT"
    assert (causal5["evaluation_type"] == "CAUSAL_TEMPORAL_RANK_STABILITY").all()


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_tier2_synthetic_invariance_negative_controls_and_paired_topk():
    """Execute live chronological invariance, negative-control assertions, and identity-aware paired Top-K."""
    from crpi_v38.research.phase_7.forecasting.chronological_forecasting import (
        assert_complete_feature_invariance,
        assert_complete_historical_state_invariance,
        assert_complete_prediction_invariance,
        audit_raw_state_provenance,
        build_inner_fold,
        build_outer_fold,
        evaluate_with_paired_bootstrap,
        fit_and_freeze_predictions,
    )

    raw_df = _make_multi_year_synthetic_raw_state()
    prov = audit_raw_state_provenance(raw_df, cutoff_year=2024)
    assert set(prov[prov["stripped_before_chronological_split"]]["column_name"]) >= {"batter_role", "bowler_role"}
    assert float(prov["global_corruption_state_max_delta"].max()) == 0.0

    in0 = build_inner_fold(raw_df, 2024)
    out0 = build_outer_fold(raw_df, 2024, 2025)
    p0, m0 = fit_and_freeze_predictions(in0, out0, "Batting", "target_all_impact", min_hist_b=10, min_inner_fu_b=5)

    # Perturb 2025 outcomes & roles -> state, features, params & predictions strictly invariant (0.0)
    raw_pert = raw_df.copy()
    m25 = raw_pert["year"] == 2025
    raw_pert.loc[m25, ["runs", "batter_runs", "total_delivery_runs", "bowler_runs_conceded", "bowler_chargeable_runs"]] = 6
    raw_pert.loc[m25, ["batter_role", "bowler_role"]] = "POISONED_2025"
    in1 = build_inner_fold(raw_pert, 2024)
    out1 = build_outer_fold(raw_pert, 2024, 2025)
    p1, m1 = fit_and_freeze_predictions(in1, out1, "Batting", "target_all_impact", min_hist_b=10, min_inner_fu_b=5)

    assert assert_complete_feature_invariance(out0["bat_features"], out1["bat_features"], tol=0.0) == 0.0
    assert assert_complete_historical_state_invariance(out0["state"], out1["state"], m0, m1, tol=0.0) == 0.0
    assert assert_complete_prediction_invariance(p0, p1, tol=0.0) == 0.0

    # Negative Controls 1-3 must raise AssertionError
    with pytest.raises(AssertionError):
        assert_complete_prediction_invariance(p0, p0.iloc[:-1].copy(), tol=0.0)
    with pytest.raises(AssertionError):
        assert_complete_prediction_invariance(p0, pd.concat([p0, p0.iloc[:1]], ignore_index=True), tol=0.0)
    m_bad = {k: (list(v) if isinstance(v, list) else v) for k, v in m0.items()}
    m_bad["ridge_coef"] = [x + (0.05 if i == 0 else 0.0) for i, x in enumerate(m0["ridge_coef"])]
    with pytest.raises(AssertionError):
        assert_complete_historical_state_invariance(out0["state"], out0["state"], m0, m_bad, tol=0.0)

    # Identity-aware Top-K suppression on with-replacement bootstrap vs unique without-replacement subsample
    n = 30
    sp_preds = pd.DataFrame({
        "player_id": list(range(100, 100 + n)),
        "player_name": [f"P{i}" for i in range(n)],
        "hist_role": ["Finisher"] * n,
        "hist_all_balls": [200] * n,
        "pred_conv_stat": np.linspace(0, 10, n),
        "pred_recent_conv_stat": np.linspace(0, 9, n),
        "pred_recent_impact": np.linspace(0, 8, n),
        "pred_raw_all_avg": np.linspace(1, 10, n),
        "pred_role_mean": np.ones(n) * 5.0,
        "pred_model_c": np.linspace(10, 0, n),
        "pred_eb_k300": np.linspace(2, 12, n),
        "pred_ridge": np.linspace(0, 15, n),
        "pred_lasso": np.linspace(0, 12, n),
        "pred_gbr": np.linspace(0, 14, n),
    })
    sp_futs = pd.DataFrame({
        "player_id": list(range(100, 100 + n)),
        "fu_all_balls": [100] * n,
        "fu_hp_balls": [40] * n,
        "target_all_impact": np.linspace(0, 20, n),
        "target_hp_impact": np.linspace(0, 20, n),
        "fut_observed_role": ["Finisher"] * n,
    })
    perf_r, pair_r, _ = evaluate_with_paired_bootstrap(sp_preds, sp_futs, "Synth", "Batting", "target_all_impact", min_fu_b=20, n_boot=30, seed=42)
    assert all(r["top10_tie_break"] == "deterministic_player_id_asc" for r in perf_r)
    assert all(r["delta_top10_95ci"] == "SUPPRESSED_WITH_REPLACEMENT_DUPLICATE_ROWS" for r in pair_r)
    assert all("[" in r["delta_top10_subsample_80pct_95ci"] for r in pair_r)


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_tier2_synthetic_fixed_and_dynamic_bootstrap_parity():
    """Verify fixed-role & dynamic-role bootstrap parity vs independent scalar reference on synthetic duplicate draws."""
    from crpi_v38.research.phase_7.mathematical_audit.independent_reference import ref_score_crpi_from_deliveries
    from crpi_v38.research.phase_7.uncertainty.benchmark_phase7_3_bootstrap import run_single_baseline_aware_replicate
    from crpi_v38.src.etl_utils import determine_player_roles
    from crpi_v38.src.pressure_engine import (
        build_hierarchical_lookups,
        compute_dynamic_par_and_chase,
        normalize_pressure_expanding,
    )

    raw = _make_multi_year_synthetic_raw_state()
    mids = sorted(raw["match_id"].unique().tolist())
    match_dict = {mid: g for mid, g in raw.groupby("match_id")}
    dup_draw = [mids[0], mids[0]] + mids[1:-1]

    for reassign in (False, True):
        pb, pw = run_single_baseline_aware_replicate(match_dict, dup_draw, reassign_roles=reassign)
        frames = []
        for r_mid, o_mid in enumerate(dup_draw):
            sub = match_dict[o_mid].copy()
            sub["match_id"] = r_mid
            frames.append(sub)
        bdf = pd.concat(frames, ignore_index=True)
        if reassign:
            br, wr = determine_player_roles(bdf)
            bdf["batter_role"] = bdf["striker_id"].map(br).fillna("Middle Order")
            bdf["bowler_role"] = bdf["bowler_id"].map(wr).fillna("Provisional")
        bdf = build_hierarchical_lookups(normalize_pressure_expanding(compute_dynamic_par_and_chase(bdf), 70.0), 30.0)
        recs = bdf.to_dict("records")
        ref_b = ref_score_crpi_from_deliveries(recs, "batting", kp=5.0, use_tier_multiplier=False)
        ref_w = ref_score_crpi_from_deliveries(recs, "bowling", kp=5.0, use_tier_multiplier=False)

        assert set(pb["player_id"]) == set(ref_b.keys())
        assert set(pw["player_id"]) == set(ref_w.keys())
        for _, r in pb.iterrows():
            assert abs(float(r["crpi_score"]) - float(ref_b[r["player_id"]]["crpi_score"])) <= 1e-12
        for _, r in pw.iterrows():
            assert abs(float(r["crpi_score"]) - float(ref_w[r["player_id"]]["crpi_score"])) <= 1e-12


# ---------------------------------------------------------------------------
# TIER 3 — Genuine Live Computational Research Tests (Real Data, Isolated Out)
# ---------------------------------------------------------------------------

STATE_PARQUET = PROCESSED_DATA_DIR / "primary_state.parquet"
BASE_PARQUET = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"


@pytest.mark.requires_data
@pytest.mark.tier3_computational_research
@pytest.mark.skipif(not STATE_PARQUET.exists(), reason="primary_state.parquet not mounted")
def test_tier3_live_bootstrap_fixed_and_dynamic_role_parity_real_data():
    """Execute live vectorized vs naive baseline-aware bootstrap parity (fixed-role AND dynamic-role) on real data."""
    from crpi_v38.research.phase_7.uncertainty.benchmark_phase7_3_bootstrap import run_single_baseline_aware_replicate
    from crpi_v38.research.phase_7.uncertainty.run_phase7_3_bootstrap import (
        _build_context,
        _init_worker,
        run_vectorized_replicate,
    )

    ctx = _build_context()
    _init_worker(ctx)
    rng = np.random.default_rng(RANDOM_SEED)
    draws = []
    for _ in range(5):
        s = [rng.choice(arr, size=len(arr), replace=True) for arr in ctx["strata_arrs"]]
        draws.append(np.concatenate(s))

    df_full = pd.read_parquet(STATE_PARQUET)
    df_full["is_batter_out_int"] = df_full["is_batter_out"].astype(int)
    df_full["is_bowler_wkt_int"] = df_full["is_bowler_wicket"].astype(int)
    match_dict = {mid: g for mid, g in df_full.groupby("match_id")}
    umids = ctx["unique_mids"]

    for s_idx in [draws[0]]:
        assert int(np.bincount(s_idx, minlength=ctx["M"]).max()) >= 2, "Expected duplicate matches in stratified bootstrap draw"
        s_mids = [int(umids[i]) for i in s_idx]
        vec = run_vectorized_replicate(s_idx, compute_dynamic_roles=True)

        # Verify BOTH Dynamic-Role (dr_*) AND Fixed-Role (fr_*) parity against naive pandas replicate engine
        for reassign, prefix in [(True, "dr"), (False, "fr")]:
            ref_b, ref_w = run_single_baseline_aware_replicate(match_dict, s_mids, reassign_roles=reassign)
            rb = ref_b.set_index("player_id")
            rw = ref_w.set_index("player_id")

            for i, pid in enumerate(ctx["unique_bat"]):
                if int(pid) not in rb.index:
                    assert not bool(vec[f"{prefix}_bat_qual"][i])
                    continue
                r = rb.loc[int(pid)]
                assert abs(float(r["crpi_score"]) - float(vec[f"{prefix}_bat_score"][i])) <= 1e-12
                assert bool(r["is_qualified"]) == bool(vec[f"{prefix}_bat_qual"][i])
                if bool(r["is_qualified"]):
                    assert float(r["qualified_rank"]) == float(vec[f"{prefix}_bat_rank"][i])

            for i, pid in enumerate(ctx["unique_bowl"]):
                if int(pid) not in rw.index:
                    assert not bool(vec[f"{prefix}_bowl_qual"][i])
                    continue
                r = rw.loc[int(pid)]
                assert abs(float(r["crpi_score"]) - float(vec[f"{prefix}_bowl_score"][i])) <= 1e-12
                assert bool(r["is_qualified"]) == bool(vec[f"{prefix}_bowl_qual"][i])
                if bool(r["is_qualified"]):
                    assert float(r["qualified_rank"]) == float(vec[f"{prefix}_bowl_rank"][i])


@pytest.mark.requires_data
@pytest.mark.tier3_computational_research
@pytest.mark.skipif(not STATE_PARQUET.exists(), reason="primary_state.parquet not mounted")
def test_tier3_live_chronological_forecasting_and_paired_eval_real_data():
    """Execute live inner/outer chronological splits, invariance & negative controls, and paired eval on real data."""
    from crpi_v38.research.phase_7.forecasting.chronological_forecasting import (
        assert_complete_historical_state_invariance,
        assert_complete_prediction_invariance,
        assert_identical_player_population,
        audit_raw_state_provenance,
        build_inner_fold,
        build_outer_fold,
        evaluate_with_paired_bootstrap,
        fit_and_freeze_predictions,
    )
    from crpi_v38.research.phase_7.corrections.run_phase7_10_4_5_6_7_forecasting import reconcile_historical_oot_metrics

    with pytest.raises(RuntimeError, match="LEGACY CONTAMINATED REPRODUCTION BLOCKED"):
        reconcile_historical_oot_metrics(pd.DataFrame())

    raw_df = pd.read_parquet(STATE_PARQUET)
    prov = audit_raw_state_provenance(raw_df, cutoff_year=2024)
    assert float(prov["global_corruption_state_max_delta"].max()) == 0.0

    in0 = build_inner_fold(raw_df, 2024)
    out0 = build_outer_fold(raw_df, 2024, 2025)
    p0, m0 = fit_and_freeze_predictions(in0, out0, "Batting", "target_all_impact")

    # Live perturbation on 2025 outcomes -> 0.0 change in frozen predictions & complete fitted state
    raw_pert = raw_df.copy()
    m25 = raw_pert["year"] == 2025
    raw_pert.loc[m25, ["runs", "batter_runs", "total_delivery_runs", "bowler_runs_conceded"]] = 6
    in1 = build_inner_fold(raw_pert, 2024)
    out1 = build_outer_fold(raw_pert, 2024, 2025)
    p1, m1 = fit_and_freeze_predictions(in1, out1, "Batting", "target_all_impact")
    assert_identical_player_population(p0, p1)
    assert assert_complete_historical_state_invariance(out0["state"], out1["state"], m0, m1, tol=0.0) == 0.0
    assert assert_complete_prediction_invariance(p0, p1, tol=0.0) == 0.0

    # Negative control: missing row detected
    with pytest.raises(AssertionError):
        assert_complete_prediction_invariance(p0, p0.iloc[:-1].copy(), tol=0.0)

    # Live paired bootstrap & identity-aware Top-K verification
    perf_r, pair_r, cov_r = evaluate_with_paired_bootstrap(
        preds_df=p0,
        fut_targets=out0["bat_targets"],
        fold_label="Train<= 2024 -> Test 2025",
        discipline="Batting",
        target_col="target_all_impact",
        min_fu_b=60,
        n_boot=80,
        seed=42,
    )
    assert cov_r["eval_qualified_n"] == 137
    assert len(perf_r) == 10 and len(pair_r) == 9
    assert all(r["top10_with_replacement_ci_status"] == "SUPPRESSED_DUPLICATE_PLAYER_ROWS" for r in pair_r)
    assert all("[" in r["delta_top10_subsample_80pct_95ci"] for r in pair_r)


@pytest.mark.requires_data
@pytest.mark.tier3_computational_research
@pytest.mark.skipif(not BASE_PARQUET.exists(), reason="primary_pressure_baseline.parquet not mounted")
def test_tier3_live_sensitivity_and_competition_recomputation_isolated(tmp_path):
    """Execute live Phase 5 sensitivity/competition routines cleanly into tmp_path leaving final_submission intact."""
    from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
    from crpi_v38.src.phase5_validation_engine import (
        run_competition_calibration_and_burnin,
        run_pressure_and_baseline_sensitivities,
    )

    hist_dir = OUTPUTS_DIR / "final_submission"
    hist_hashes_before = {
        str(p.relative_to(hist_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(hist_dir.rglob("*"))
        if p.is_file()
    }

    df = pd.read_parquet(BASE_PARQUET)
    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False)
    pres_df, sm_df, res_df, qual_df = run_pressure_and_baseline_sensitivities(df, bat_c, bowl_c)
    comp_df, burnin_df = run_competition_calibration_and_burnin(df, bat_c, bowl_c)

    # Verify live outputs match recomputed scientific truths (not legacy hardcoded literals)
    assert (sm_df["batting_top10_overlap"] == 10).all()
    assert (sm_df["bowling_top10_overlap"] == 10).all()
    assert int(comp_df.set_index("competition_tier").loc["IPL", "bowlers_in_top20"]) == 8
    assert int(comp_df.set_index("competition_tier").loc["T20I", "bowlers_in_top20"]) == 12
    assert len(res_df) == 4 and len(pres_df) == 4 and len(qual_df) == 16 and len(burnin_df) == 1

    # Write temp outputs solely inside pytest tmp_path and confirm zero mutation to final_submission/
    sm_df.to_csv(tmp_path / "live_smoothing.csv", index=False)
    comp_df.to_csv(tmp_path / "live_comp.csv", index=False)
    assert (tmp_path / "live_smoothing.csv").exists()

    hist_hashes_after = {
        str(p.relative_to(hist_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(hist_dir.rglob("*"))
        if p.is_file()
    }
    assert hist_hashes_before == hist_hashes_after
