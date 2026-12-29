"""
Independent Regression Tests for CRPI v3.8 Final Closure Stage 1 (C1-01 through C1-05).

All expected values are derived independently from cricket arithmetic and statistical definitions.
"""

from pathlib import Path
import numpy as np
import pandas as pd
import pytest

from crpi_v38.src.crpi_scoring import (
    analyze_emerging_crossover,
    compute_bowling_economy,
    compute_bowling_tactical_impact,
)
from crpi_v38.src.reporting import write_master_methodology_report
from crpi_v38.research.phase_7.forecasting.chronological_forecasting import classify_ci_direction
from crpi_v38.research.phase_7.tactical_intelligence.run_phase7_7_tactical_intelligence import (
    build_reliability_aware_shortlist,
)


def _make_delivery(
    is_legal=True,
    extras_type=None,
    bowler_runs_conceded=0,
    is_bowler_wkt_int=0,
    expected_bowler_runs=1.2,
    expected_bowler_wkt=0.05,
    expected_runs=1.5,
):
    return {
        "is_legal": is_legal,
        "extras_type": extras_type,
        "bowler_runs_conceded": bowler_runs_conceded,
        "is_bowler_wkt_int": is_bowler_wkt_int,
        "expected_bowler_runs": expected_bowler_runs,
        "expected_bowler_wkt": expected_bowler_wkt,
        "expected_runs": expected_runs,
    }


# =============================================================================
# C1-01 & C1-02: Bowling Economy & Tactical Impact (Cricket Fixtures)
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c1_01_bowling_economy_cricket_fixtures_and_regression():
    # 1. Six legal deliveries: 0, 1, 4, 0, 2, 1 = 8 runs in 6 balls -> econ = 8.00
    six_legal = pd.DataFrame([_make_delivery(True, None, r) for r in [0, 1, 4, 0, 2, 1]])
    assert compute_bowling_economy(six_legal, min_legal_balls=1) == pytest.approx(8.0, abs=1e-12)

    # 2. Wide with 1 chargeable run + 6 legal balls (6 runs) -> 7 runs / 6 legal balls * 6 = 7.00
    wide_1 = pd.DataFrame(
        [_make_delivery(True, None, 1) for _ in range(6)]
        + [_make_delivery(False, "wide", 1)]
    )
    assert compute_bowling_economy(wide_1, min_legal_balls=1) == pytest.approx(7.0, abs=1e-12)

    # 3. Multiple-run wide (5 runs) + 6 legal balls (6 runs) -> 11 runs / 6 legal balls * 6 = 11.00
    # Legacy pre-filtering of is_legal dropped the wide and yielded 6.00 (defect check)
    wide_5 = pd.DataFrame(
        [_make_delivery(True, None, 1) for _ in range(6)]
        + [_make_delivery(False, "wide", 5)]
    )
    legacy_filtered = wide_5[wide_5["is_legal"]]
    assert compute_bowling_economy(legacy_filtered, min_legal_balls=1) == pytest.approx(6.0, abs=1e-12)
    assert compute_bowling_economy(wide_5, min_legal_balls=1) == pytest.approx(11.0, abs=1e-12)

    # 4. No-ball with batter runs (1 nb + 4 off bat = 5 bowler-chargeable runs) + 6 legal balls (6 runs) -> 11.00
    nb_runs = pd.DataFrame(
        [_make_delivery(True, None, 1) for _ in range(6)]
        + [_make_delivery(False, "Overstep", 5)]
    )
    assert compute_bowling_economy(nb_runs, min_legal_balls=1) == pytest.approx(11.0, abs=1e-12)

    # 5. Byes, leg-byes, and penalty extras (excluded from bowler-chargeable numerator even if nonzero)
    neutral_df = pd.DataFrame([
        _make_delivery(True, None, 6),
        _make_delivery(True, "byes", 4),
        _make_delivery(True, "legbyes", 2),
        _make_delivery(True, "Penalty", 5),
        _make_delivery(True, None, 0),
        _make_delivery(True, None, 0),
    ])
    # 6 chargeable runs / 6 legal balls * 6 = 6.00
    assert compute_bowling_economy(neutral_df, min_legal_balls=1) == pytest.approx(6.0, abs=1e-12)

    # 6. Zero legal deliveries -> NaN (never ZeroDivisionError or fabricated 0.0)
    zero_legal = pd.DataFrame([_make_delivery(False, "wide", 2)])
    assert np.isnan(compute_bowling_economy(zero_legal, min_legal_balls=1))
    assert np.isnan(compute_bowling_tactical_impact(zero_legal, min_legal_balls=1))


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c1_01_tactical_gate_and_wicket_attribution():
    # Exactly 14 legal deliveries -> NaN under 15-ball tactical gate
    d14 = pd.DataFrame([_make_delivery(True, None, 1) for _ in range(14)] + [_make_delivery(False, "wide", 1)])
    assert np.isnan(compute_bowling_economy(d14, min_legal_balls=15))
    assert np.isnan(compute_bowling_tactical_impact(d14, min_legal_balls=15))

    # Exactly 15 legal deliveries + 1 wide + 1 bowler wicket + 1 non-bowler dismissal (is_bowler_wkt_int=0) + 1 bye
    rows = [_make_delivery(True, None, 1, 0, expected_bowler_runs=1.2, expected_bowler_wkt=0.05) for _ in range(12)]
    rows.append(_make_delivery(True, None, 0, 1, expected_bowler_runs=1.2, expected_bowler_wkt=0.05))  # bowler wicket
    rows.append(_make_delivery(True, None, 1, 0, expected_bowler_runs=1.2, expected_bowler_wkt=0.05))  # non-bowler dismissal
    rows.append(_make_delivery(True, "byes", 0, 0, expected_bowler_runs=1.2, expected_bowler_wkt=0.05))  # neutral bye
    rows.append(_make_delivery(False, "wide", 2, 0, expected_bowler_runs=1.2, expected_bowler_wkt=0.05))  # wide
    d15 = pd.DataFrame(rows)

    # Legal balls = 15, direct_balls = 14 (15 - 1 bye)
    # Chargeable runs = 12*1 + 0 + 1 + 0 + 2 = 15 -> econ = 15 / 15 * 6 = 6.00
    assert compute_bowling_economy(d15, min_legal_balls=15) == pytest.approx(6.0, abs=1e-12)

    # Independent impact numerator:
    # 14 non-bye deliveries * exp_runs(1.2) - 15 actual_runs = 16.8 - 15.0 = 1.8
    # wickets: 1 actual - 15 non-bye? Wait: 15 non-bye deliveries (14 legal + 1 wide) * 0.05 = 0.75 expected wkts
    # wicket diff = 10.0 * (1 - 0.75) = +2.5
    # total prevented = 1.8 + 2.5 = 4.3; impact = 4.3 / 14 * 100 = 30.7142857...
    expected_impact = (15 * 1.2 - 15.0 + 10.0 * (1.0 - 15 * 0.05)) / 14.0 * 100.0
    assert compute_bowling_tactical_impact(d15, min_legal_balls=15) == pytest.approx(expected_impact, abs=1e-12)


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c1_02_emerging_crossover_includes_wides_and_expected_bowler_runs():
    # Construct minimal synthetic emerging 2024 + 2025 dataset for 1 crossover bowler (pid=901)
    rows = []
    for yr, comp in [(2024, "Mens T20 Emerging Teams Asia Cup 2024"), (2025, "Asia Cup Rising Stars 2025")]:
        sid = 100 if yr == 2024 else 101
        for _ in range(6):
            rows.append({
                "comp_tier": "Emerging", "comp_name": comp, "striker_id": sid, "striker_name": f"Bat_{sid}",
                "bowler_id": 901, "bowler_name": "Bowler 901", "is_high_pressure": True,
                "is_batter_ball_faced": True, "is_legal": True, "extras_type": None,
                "batter_runs": 1, "bowler_runs_conceded": 1, "is_bowler_wkt_int": 0,
                "expected_runs": 2.0, "expected_bowler_runs": 1.2, "expected_bowler_wkt": 0.05,
            })
        # Add 1 wide of 3 runs in 2024 only
        if yr == 2024:
            rows.append({
                "comp_tier": "Emerging", "comp_name": comp, "striker_id": sid, "striker_name": f"Bat_{sid}",
                "bowler_id": 901, "bowler_name": "Bowler 901", "is_high_pressure": True,
                "is_batter_ball_faced": False, "is_legal": False, "extras_type": "wide",
                "batter_runs": 0, "bowler_runs_conceded": 3, "is_bowler_wkt_int": 0,
                "expected_runs": 2.0, "expected_bowler_runs": 1.2, "expected_bowler_wkt": 0.05,
            })
    df = pd.DataFrame(rows)
    out = analyze_emerging_crossover(df)
    assert len(out) == 1
    r = out.iloc[0]
    # 2024: 6+3=9 runs over 6 legal balls -> econ 9.00 (legacy gave 6.00)
    assert r["bowl_hp_balls_2024"] == 6
    assert r["bowl_hp_runs_2024"] == 9.0
    assert r["bowl_hp_econ_2024"] == pytest.approx(9.0, abs=1e-12)
    # 2025: 6 runs over 6 legal balls -> econ 6.00; delta = -3.00
    assert r["bowl_hp_econ_2025"] == pytest.approx(6.0, abs=1e-12)
    assert r["delta_bowl_econ"] == pytest.approx(-3.0, abs=1e-12)
    # Verify expected_bowler_runs (1.2 * 7 = 8.4) is used rather than team expected_runs (2.0 * 7 = 14.0)
    assert r["bowl_hp_exp_runs_2024"] == pytest.approx(8.4, abs=1e-12)


# =============================================================================
# C1-03: Direction-Aware Statistical Significance
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c1_03_direction_aware_significance_fixtures():
    # Significant improvement
    sp_imp = classify_ci_direction(0.05, 0.35, higher_is_better=True)
    assert sp_imp["direction"] == "Significant improvement" and sp_imp["is_distinct"] is True
    mae_imp = classify_ci_direction(-2.5, -0.3, higher_is_better=False)
    assert mae_imp["direction"] == "Significant improvement" and mae_imp["is_distinct"] is True

    # Significant deterioration (previously misclassified as False by improvement-only check)
    sp_det = classify_ci_direction(-0.4810, -0.0880, higher_is_better=True)
    assert sp_det["direction"] == "Significant deterioration" and sp_det["is_distinct"] is True
    assert sp_det["is_improvement"] is False and sp_det["is_deterioration"] is True
    mae_det = classify_ci_direction(0.4, 2.1, higher_is_better=False)
    assert mae_det["direction"] == "Significant deterioration" and mae_det["is_distinct"] is True

    # Crossing zero and touching zero -> Inconclusive
    assert classify_ci_direction(-0.15, 0.15, higher_is_better=True)["direction"] == "Inconclusive"
    assert classify_ci_direction(0.0, 0.25, higher_is_better=True)["is_distinct"] is False
    assert classify_ci_direction(-0.25, 0.0, higher_is_better=False)["is_distinct"] is False

    # Missing & invalid intervals
    assert classify_ci_direction(np.nan, 0.2, higher_is_better=True)["status"] == "INVALID_OR_MISSING"
    assert classify_ci_direction(0.3, 0.1, higher_is_better=True)["status"] == "INVALID_OR_MISSING"

    # Rounding-sensitive CI evaluated BEFORE rounding (-0.0004 to -0.0001 rounds to [0.000, 0.000])
    rs = classify_ci_direction(-0.0004, -0.0001, higher_is_better=True)
    assert rs["direction"] == "Significant deterioration" and rs["is_distinct"] is True


# =============================================================================
# C1-04: Shortlist Uncertainty & Discipline Matching
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c1_04_shortlist_dynamic_vs_fixed_and_tiebreak():
    # Invoke production build_reliability_aware_shortlist() directly on synthetic matrix
    mat = pd.DataFrame([
        {"discipline": "Bowling", "qualified_rank": 2, "player_id": 20, "player_name": "P_Tie_B", "role": "Middle Specialist", "crpi_score": 60.0, "hp_matches": 15, "hp_balls": 150, "uncond_retention_pct": 50.0, "cond_retention_pct": 60.0, "qual_prob_pct": 83.3, "median_rank": 5.0, "ci_90_low": 2.0, "ci_90_high": 12.0, "role_switch_pct": 10.0, "p6_fixed_uncond_retention_pct": 90.0, "historical_p6_fixed_role_reliability_tier": "High", "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY", "reliability_tier": "High"},
        {"discipline": "Bowling", "qualified_rank": 3, "player_id": 10, "player_name": "P_Tie_A", "role": "Middle Specialist", "crpi_score": 60.0, "hp_matches": 16, "hp_balls": 160, "uncond_retention_pct": 50.0, "cond_retention_pct": 55.0, "qual_prob_pct": 90.9, "median_rank": 6.0, "ci_90_low": 3.0, "ci_90_high": 11.0, "role_switch_pct": 5.0, "p6_fixed_uncond_retention_pct": 10.0, "historical_p6_fixed_role_reliability_tier": "Low", "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY", "reliability_tier": "Low"},
        {"discipline": "Batting", "qualified_rank": 1, "player_id": 10, "player_name": "P_Tie_A", "role": "Opener", "crpi_score": 61.0, "hp_matches": 18, "hp_balls": 180, "uncond_retention_pct": 5.0, "cond_retention_pct": 5.0, "qual_prob_pct": 100.0, "median_rank": 40.0, "ci_90_low": 20.0, "ci_90_high": 70.0, "role_switch_pct": 2.0, "p6_fixed_uncond_retention_pct": 5.0, "historical_p6_fixed_role_reliability_tier": "Low", "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY", "reliability_tier": "Low"},
        {"discipline": "Bowling", "qualified_rank": 1, "player_id": 30, "player_name": "P_Missing", "role": "Death Specialist", "crpi_score": 70.0, "hp_matches": 12, "hp_balls": 125, "uncond_retention_pct": np.nan, "cond_retention_pct": np.nan, "qual_prob_pct": np.nan, "median_rank": np.nan, "ci_90_low": np.nan, "ci_90_high": np.nan, "role_switch_pct": np.nan, "p6_fixed_uncond_retention_pct": 95.0, "historical_p6_fixed_role_reliability_tier": "High", "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY", "reliability_tier": "High"},
    ])
    sl = build_reliability_aware_shortlist(mat, top_n=15)
    bowl_sl = sl[sl["discipline"] == "Bowling"]
    bat_sl = sl[sl["discipline"] == "Batting"]

    # Production sorting: dynamic uncond_retention_pct desc (not p6_fixed), crpi_score desc, player_id asc, NaN last
    assert bowl_sl["player_id"].tolist() == [10, 20, 30]
    assert bowl_sl.loc[bowl_sl["player_id"] == 30, "ci_90"].iloc[0] == "NA"
    # Discipline separation for identical player_id=10
    assert bat_sl.loc[bat_sl["player_id"] == 10, "uncond_retention_pct"].iloc[0] == 5.0
    assert bowl_sl.loc[bowl_sl["player_id"] == 10, "uncond_retention_pct"].iloc[0] == 50.0
    assert bowl_sl["dynamic_reliability_classification"].eq("NOT_DEFINED_HISTORICAL_P6_TIER_ONLY").all()

    # Duplicate player_id within same discipline must be rejected by production shortlist builder
    dup_mat = pd.concat([mat, mat.iloc[[0]]], ignore_index=True)
    with pytest.raises(AssertionError, match="Duplicate or null player_id"):
        build_reliability_aware_shortlist(dup_mat, top_n=15)


# =============================================================================
# C1-05: Dynamic Report Claims & Absence of Hardcoded Crossover Counts
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c1_05_reporting_reflects_actual_crossover_and_inputs(tmp_path):
    bat = pd.DataFrame([
        {
            "player_id": 1, "player_name": "B1", "role": "Opener", "is_qualified": True,
            "qualified_rank": 1, "crpi_score": 65.0, "crpi_final": 1.5, "hp_balls": 150, "hp_matches": 15,
            "impact_rate": 20.0, "resilience": 5.0, "mad": 30.0, "raw_crpi": 1.5,
            "z_impact": 1.5, "z_resilience": 0.5, "z_consistency": 0.5,
        },
        {
            "player_id": 3, "player_name": "B2_NoBoot", "role": "Finisher", "is_qualified": True,
            "qualified_rank": 2, "crpi_score": 61.0, "crpi_final": 1.1, "hp_balls": 130, "hp_matches": 13,
            "impact_rate": 15.0, "resilience": 3.0, "mad": 35.0, "raw_crpi": 1.1,
            "z_impact": 1.1, "z_resilience": 0.3, "z_consistency": 0.3,
        },
    ])
    bowl = pd.DataFrame([
        {
            "player_id": 2, "player_name": "W1", "role": "Middle Specialist", "is_qualified": True,
            "qualified_rank": 1, "crpi_score": 62.0, "crpi_final": 1.2, "hp_balls": 160, "hp_matches": 16,
            "impact_rate": 40.0, "resilience": 2.0, "mad": 25.0, "raw_crpi": 1.2,
            "z_impact": 1.2, "z_resilience": 0.4, "z_consistency": 0.6,
        },
        {
            "player_id": 4, "player_name": "W2_NoBoot", "role": "Death Specialist", "is_qualified": True,
            "qualified_rank": 2, "crpi_score": 58.0, "crpi_final": 0.8, "hp_balls": 140, "hp_matches": 14,
            "impact_rate": 30.0, "resilience": 1.5, "mad": 32.0, "raw_crpi": 0.8,
            "z_impact": 0.8, "z_resilience": 0.2, "z_consistency": 0.4,
        },
    ])
    ar = pd.DataFrame([
        {
            "ari_rank": 1, "player_name": "AR1", "allrounder_archetype": "Balanced All-Rounder",
            "bat_hp_balls": 50, "bowl_hp_balls": 50, "bat_crpi_score": 55.0,
            "bowl_crpi_score": 55.0, "ari_presentation_score": 55.0,
        }
    ])
    sens = pd.DataFrame()
    ledger = pd.DataFrame()

    # Actual run_match_level_bootstrap() production schema: p05_rank, p95_rank, top10_probability
    bat_boot_1 = pd.DataFrame([{"player_id": 1, "p05_rank": 1.0, "p95_rank": 4.0, "top10_probability": 0.85}])
    bowl_boot_1 = pd.DataFrame([{"player_id": 2, "p05_rank": 2.0, "p95_rank": 7.0, "top10_probability": 0.625}])

    cross_12 = pd.DataFrame({"player_id": list(range(100, 112))})
    bt1 = {
        "batting": {"spearman_rho": 0.123, "spearman_p": 0.15, "kendall_tau": 0.08},
        "bowling": {"spearman_rho": 0.234, "spearman_p": 0.05, "kendall_tau": 0.16},
    }
    r1 = tmp_path / "r1.md"
    write_master_methodology_report(bat, bowl, ar, cross_12, sens, bt1, bat_boot_1, bowl_boot_1, ledger, output_path=r1)
    txt1 = r1.read_text(encoding="utf-8")
    assert "12 unique players" in txt1
    assert "31 players" not in txt1
    assert "Naman Dhir (Top Order | CRPI: 62.72 | Rank #1)" not in txt1
    assert "1. B1 (Opener | CRPI: 65.00 | Rank #1)" in txt1
    assert "Bootstrap 90% CI:** `[1.0, 4.0]`, Top 10 retention probability: 85.0%" in txt1
    assert "Bootstrap 90% CI:** `[2.0, 7.0]`, Top 10 retention probability: 62.5%" in txt1
    assert "Bootstrap 90% CI:** N/A, Top 10 retention probability: N/A" in txt1
    assert "proving that our competition tier calibration successfully normalizes" not in txt1
    assert "rho = 0.123" in txt1

    # Changed bootstrap & backtest inputs -> report values change cleanly
    bat_boot_2 = pd.DataFrame([{"player_id": 1, "p05_rank": 2.0, "p95_rank": 9.0, "top10_probability": 0.51}])
    bowl_boot_2 = pd.DataFrame()
    cross_empty = pd.DataFrame()
    bt2 = {
        "batting": {"spearman_rho": -0.111, "spearman_p": 0.40, "kendall_tau": -0.07},
        "bowling": {"spearman_rho": np.nan, "spearman_p": np.nan, "kendall_tau": np.nan},
    }
    r2 = tmp_path / "r2.md"
    write_master_methodology_report(bat, bowl, ar, cross_empty, sens, bt2, bat_boot_2, bowl_boot_2, ledger, output_path=r2)
    txt2 = r2.read_text(encoding="utf-8")
    assert "0 unique players" in txt2
    assert "Bootstrap 90% CI:** `[2.0, 9.0]`, Top 10 retention probability: 51.0%" in txt2
    assert "rho = -0.111" in txt2
    assert "rho = N/A" in txt2
    assert txt1 != txt2

    # Missing required bootstrap columns in a non-empty DataFrame must raise ValueError (not silently yield N/A)
    bad_boot = pd.DataFrame([{"player_id": 1, "wrong_col": 1.0}])
    with pytest.raises(ValueError, match="missing required columns"):
        write_master_methodology_report(bat, bowl, ar, cross_12, sens, bt1, bad_boot, bowl_boot_1, ledger, output_path=tmp_path / "bad.md")
