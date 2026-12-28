"""
Stage 2 Forecasting & Temporal Verification Regression Tests (C2-01 through C2-05).
"""

import copy
import numpy as np
import pandas as pd
import pytest

from crpi_v38.research.phase_7.forecasting.chronological_forecasting import (
    MODEL_COL_MAP,
    assert_complete_feature_invariance,
    assert_complete_historical_state_invariance,
    assert_complete_prediction_invariance,
    assert_identical_player_population,
    build_inner_fold,
    build_outer_fold,
    evaluate_with_paired_bootstrap,
    fit_and_freeze_predictions,
)
from crpi_v38.tests.test_phase7_synthetic_ci import _make_synthetic_corpus


# =============================================================================
# C2-01 & C2-04: Empty-Season Forecasting & Zero-Coverage Evaluation
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c2_01_empty_future_season_forecasting_and_zero_coverage():
    full_df = _make_synthetic_corpus(n_matches_per_year=20)
    hist_only = full_df[full_df["year"] <= 2024].copy()

    inner_2024 = build_inner_fold(hist_only, tr_end=2024)
    outer_empty = build_outer_fold(hist_only, tr_end=2024, te_yr=2025)
    outer_with_fut = build_outer_fold(full_df, tr_end=2024, te_yr=2025)

    assert len(outer_empty["bat_targets"]) == 0
    assert len(outer_empty["bowl_targets"]) == 0
    for col in ("player_id", "fu_all_balls", "fu_hp_balls", "target_all_impact", "target_hp_impact", "fut_observed_role"):
        assert col in outer_empty["bat_targets"].columns
        assert col in outer_empty["bowl_targets"].columns

    for disc in ("Batting", "Bowling"):
        for tgt in ("target_hp_impact", "target_all_impact"):
            preds_empty, _ = fit_and_freeze_predictions(
                inner_fold=inner_2024,
                outer_fold=outer_empty,
                discipline=disc,
                target_col=tgt,
                min_hist_b=25,
                min_inner_fu_b=10,
            )
            preds_fut, _ = fit_and_freeze_predictions(
                inner_fold=inner_2024,
                outer_fold=outer_with_fut,
                discipline=disc,
                target_col=tgt,
                min_hist_b=25,
                min_inner_fu_b=10,
            )
            # C2-02 Scenario B vs Scenario A: predictions are bit-identical without future data
            assert len(preds_empty) > 0
            assert_complete_prediction_invariance(preds_fut, preds_empty, tol=0.0)
            assert np.isfinite(preds_empty["pred_model_c"]).all()

            # C2-04: zero-coverage accounting without fabricated metrics
            fut_tgt = outer_empty["bat_targets"] if disc == "Batting" else outer_empty["bowl_targets"]
            perf, paired, cov = evaluate_with_paired_bootstrap(
                preds_df=preds_empty,
                fut_targets=fut_tgt,
                fold_label="Train<= 2024 -> Test 2025 (Empty)",
                discipline=disc,
                target_col=tgt,
                min_fu_b=10,
                n_boot=20,
                seed=42,
            )
            assert perf == [] and paired == []
            assert cov["hist_eligible_prediction_n"] == len(preds_empty)
            assert cov["missing_from_future_n"] == len(preds_empty)
            assert cov["below_future_ball_gate_n"] == 0
            assert cov["eval_qualified_n"] == 0
            assert cov["eval_coverage_pct"] == 0.0


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c2_04_evaluation_coverage_edge_cases_and_malformed_inputs():
    full_df = _make_synthetic_corpus(n_matches_per_year=20)
    inner_2024 = build_inner_fold(full_df, tr_end=2024)
    outer_2025 = build_outer_fold(full_df, tr_end=2024, te_yr=2025)
    preds, _ = fit_and_freeze_predictions(inner_2024, outer_2025, "Batting", "target_all_impact", min_hist_b=25, min_inner_fu_b=10)
    real_tgt = outer_2025["bat_targets"]

    # 1. Future season containing only unseen players
    unseen_tgt = real_tgt.copy()
    unseen_tgt["player_id"] = unseen_tgt["player_id"] + 90000
    perf, paired, cov = evaluate_with_paired_bootstrap(preds, unseen_tgt, "unseen", "Batting", "target_all_impact", min_fu_b=10, n_boot=20)
    assert perf == [] and paired == []
    assert cov["missing_from_future_n"] == len(preds)
    assert cov["eval_qualified_n"] == 0

    # 2. Future players all below evaluation threshold
    low_tgt = real_tgt.copy()
    low_tgt["fu_all_balls"] = 5
    perf, paired, cov = evaluate_with_paired_bootstrap(preds, low_tgt, "below_gate", "Batting", "target_all_impact", min_fu_b=10, n_boot=20)
    assert perf == [] and paired == []
    assert cov["below_future_ball_gate_n"] > 0
    assert cov["eval_qualified_n"] == 0

    # 3. Malformed empty or non-empty target DataFrame missing required columns must raise ValueError
    malformed_empty = pd.DataFrame(columns=["player_id", "wrong_col"])
    with pytest.raises(ValueError, match="missing required columns"):
        evaluate_with_paired_bootstrap(preds, malformed_empty, "malformed", "Batting", "target_all_impact", min_fu_b=10)

    malformed_nonempty = real_tgt.drop(columns=["target_all_impact"])
    with pytest.raises(ValueError, match="missing required columns"):
        evaluate_with_paired_bootstrap(preds, malformed_nonempty, "malformed2", "Batting", "target_all_impact", min_fu_b=10)


# =============================================================================
# C2-03 & C2-05: Effective Tactical Perturbations & 9 Negative Controls
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c2_03_effective_inner_tactical_perturbations_and_negative_controls():
    df0 = _make_synthetic_corpus(n_matches_per_year=20)
    df_pert = df0.copy()

    # Modify 2024 tactical inputs (batting position & bowling phase/legal workload) while preserving <= 2023
    mask_2024 = df_pert["year"] == 2024
    df_pert.loc[mask_2024, "batting_order"] = 6  # push openers to finisher slot in 2024
    df_pert.loc[mask_2024, "phase"] = "death"        # shift bowling phase workload to death in 2024
    df_pert.loc[mask_2024 & (df_pert["overid"] < 5), "is_legal"] = False
    df_pert.loc[mask_2024 & (df_pert["overid"] < 5), "is_legal_int"] = 0

    in0 = build_inner_fold(df0, tr_end=2024)
    in1 = build_inner_fold(df_pert, tr_end=2024)

    # Confirm 2024 future-window roles actually changed for at least some players
    b_role_diff = (in0["bat_targets"].set_index("player_id")["fut_observed_role"] != in1["bat_targets"].set_index("player_id")["fut_observed_role"]).any()
    w_role_diff = (in0["bowl_targets"].set_index("player_id")["fut_observed_role"] != in1["bowl_targets"].set_index("player_id")["fut_observed_role"]).any()
    assert b_role_diff or w_role_diff, "Expected 2024 tactical perturbation to change 2024 observed roles"

    # Confirm <= 2023 historical state & features remain strictly invariant (0.0 delta)
    assert_complete_historical_state_invariance(in0["state"], in1["state"], tol=0.0)
    assert_complete_feature_invariance(in0["bat_features"], in1["bat_features"], tol=0.0)
    assert_complete_feature_invariance(in0["bowl_features"], in1["bowl_features"], tol=0.0)

    # C2-05: Verify all 9 required negative controls fail their respective invariance assertions
    outer0 = build_outer_fold(df0, tr_end=2024, te_yr=2025)
    preds0, meta0 = fit_and_freeze_predictions(in0, outer0, "Batting", "target_all_impact", min_hist_b=25, min_inner_fu_b=10)

    # 1. Remove one prediction player
    with pytest.raises(AssertionError):
        assert_identical_player_population(preds0, preds0.iloc[:-1].copy())
    # 2. Duplicate one prediction player
    with pytest.raises(AssertionError):
        assert_identical_player_population(preds0, pd.concat([preds0, preds0.iloc[[0]]], ignore_index=True))
    # 3. Unexpected prediction player
    p_unexp = preds0.copy()
    p_unexp.iloc[0, p_unexp.columns.get_loc("player_id")] = 999999
    with pytest.raises(AssertionError):
        assert_identical_player_population(preds0, p_unexp)
    # 4. Alter one historical feature
    f_bad = in0["bat_features"].copy()
    f_bad.iloc[0, f_bad.columns.get_loc("hist_all_balls")] += 1
    with pytest.raises(AssertionError):
        assert_complete_feature_invariance(in0["bat_features"], f_bad, tol=0.0)
    # 5. Alter one fitted role
    s_role = copy.deepcopy(in0["state"])
    first_k = next(iter(s_role["batter_roles"]))
    s_role["batter_roles"][first_k] = "Opener" if s_role["batter_roles"][first_k] != "Opener" else "Finisher"
    with pytest.raises(AssertionError):
        assert_complete_historical_state_invariance(in0["state"], s_role, tol=0.0)
    # 6. Alter one historical prior
    m_prior = copy.deepcopy(meta0)
    pk = next(iter(m_prior["outer_role_means"]))
    m_prior["outer_role_means"][pk] += 0.25
    with pytest.raises(AssertionError):
        assert_complete_historical_state_invariance(in0["state"], in0["state"], meta0, m_prior, tol=0.0)
    # 7. Alter one scaler parameter
    m_scale = copy.deepcopy(meta0)
    m_scale["scaler_mean"][0] += 0.5
    with pytest.raises(AssertionError):
        assert_complete_historical_state_invariance(in0["state"], in0["state"], meta0, m_scale, tol=0.0)
    # 8. Alter one fitted coefficient
    m_coef = copy.deepcopy(meta0)
    m_coef["ridge_coef"][0] += 0.1
    with pytest.raises(AssertionError):
        assert_complete_historical_state_invariance(in0["state"], in0["state"], meta0, m_coef, tol=0.0)
    # 9. Alter one frozen prediction
    p_bad = preds0.copy()
    p_bad.iloc[0, p_bad.columns.get_loc("pred_model_c")] += 0.01
    with pytest.raises(AssertionError):
        assert_complete_prediction_invariance(preds0, p_bad, tol=0.0)


# =============================================================================
# C2-R01 & C2-R02: Duplicate Evaluation Identities & Non-Finite Predictions
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c2_r01_duplicate_and_null_evaluation_identities():
    preds_1 = pd.DataFrame([{
        "player_id": 101, "player_name": "P101", "hist_role": "Opener", "hist_all_balls": 120,
        **{col: 10.0 for _, col in MODEL_COL_MAP},
    }])
    fut_valid = pd.DataFrame([{
        "player_id": 101, "fu_all_balls": 80, "target_all_impact": 12.0, "fut_observed_role": "Opener",
    }])

    # 1. Valid 1-row evaluation below 20-player threshold reconciles cleanly (100% coverage, no metrics)
    perf, paired, cov = evaluate_with_paired_bootstrap(preds_1, fut_valid, "valid_1", "Batting", "target_all_impact", min_fu_b=60)
    assert perf == [] and paired == []
    assert cov["hist_eligible_prediction_n"] == 1
    assert cov["missing_from_future_n"] + cov["below_future_ball_gate_n"] + cov["eval_qualified_n"] == 1
    assert cov["eval_coverage_pct"] == 100.0

    # 2. Duplicate future target IDs (below 20-player threshold, reproducing 200% coverage bug) -> must raise ValueError
    fut_dup = pd.concat([fut_valid, fut_valid], ignore_index=True)
    with pytest.raises(ValueError, match="Duplicate"):
        evaluate_with_paired_bootstrap(preds_1, fut_dup, "dup_fut", "Batting", "target_all_impact", min_fu_b=60)

    # 3. Duplicate prediction IDs -> must raise ValueError
    preds_dup = pd.concat([preds_1, preds_1], ignore_index=True)
    with pytest.raises(ValueError, match="Duplicate"):
        evaluate_with_paired_bootstrap(preds_dup, fut_valid, "dup_pred", "Batting", "target_all_impact", min_fu_b=60)

    # 4. Null player_id in predictions or future targets -> must raise ValueError
    preds_null = preds_1.copy()
    preds_null["player_id"] = np.nan
    with pytest.raises(ValueError, match="Null"):
        evaluate_with_paired_bootstrap(preds_null, fut_valid, "null_pred", "Batting", "target_all_impact", min_fu_b=60)

    fut_null = fut_valid.copy()
    fut_null["player_id"] = np.nan
    with pytest.raises(ValueError, match="Null"):
        evaluate_with_paired_bootstrap(preds_1, fut_null, "null_fut", "Batting", "target_all_impact", min_fu_b=60)

    # 5. Valid empty future targets -> 0% coverage, full reconciliation
    fut_empty = fut_valid.iloc[0:0].copy()
    _, _, cov_e = evaluate_with_paired_bootstrap(preds_1, fut_empty, "empty", "Batting", "target_all_impact", min_fu_b=60)
    assert cov_e["eval_coverage_pct"] == 0.0
    assert cov_e["missing_from_future_n"] == 1


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c2_r02_non_finite_prediction_rejection():
    base = pd.DataFrame([{
        "player_id": 101, "player_name": "P101", "hist_role": "Opener", "hist_all_balls": 120,
        **{col: 5.0 for _, col in MODEL_COL_MAP},
    }])

    # 1. Valid finite identical predictions pass with 0.0 diff
    assert assert_complete_prediction_invariance(base, base.copy(), tol=0.0) == 0.0

    # 2. Matching NaN, +inf, -inf across all 10 model columns must be rejected (never treated as invariant)
    for bad_val in (np.nan, np.inf, -np.inf):
        p_both = base.copy()
        p_both["pred_model_c"] = bad_val
        with pytest.raises(AssertionError, match="Non-finite"):
            assert_complete_prediction_invariance(p_both, p_both.copy(), tol=0.0)

        # 3. Non-finite on one side only must also be rejected
        with pytest.raises(AssertionError):
            assert_complete_prediction_invariance(base, p_both, tol=0.0)
        with pytest.raises(AssertionError):
            assert_complete_prediction_invariance(p_both, base, tol=0.0)
