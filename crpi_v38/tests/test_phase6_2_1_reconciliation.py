import pytest
import pandas as pd
import numpy as np
import os
import re

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
PHASE_6_2_1_DIR = os.path.join(BASE_DIR, 'outputs', 'final_submission', 'phase_6_2_1')
FINAL_SUB_DIR = os.path.join(BASE_DIR, 'outputs', 'final_submission')


def test_scorer_identity_all_270_players():
    csv_path = os.path.join(PHASE_6_2_1_DIR, 'bootstrap_primary_scorer_identity_test.csv')
    assert os.path.exists(csv_path), "Identity CSV must exist"
    df = pd.read_csv(csv_path)
    assert len(df) == 270, f"Expected 270 qualified players, found {len(df)}"
    assert (df['status'] == 'PASS').all(), "All 270 players must pass identity check"
    assert df['crpi_score_diff'].max() < 1e-4, f"Max score diff too high: {df['crpi_score_diff'].max()}"
    assert (df['rank_diff'] == 0).all(), "All ranks must match identically"


def test_score_transformation_reconciliation_exact():
    csv_path = os.path.join(PHASE_6_2_1_DIR, 'model_c_score_transformation_reconciliation.csv')
    assert os.path.exists(csv_path), "Score transformation CSV must exist"
    df = pd.read_csv(csv_path)
    assert len(df) == 270, f"Expected 270 players, found {len(df)}"
    assert (df['reconciliation_status'] == 'EXACT MATCH').all(), "All players must be EXACT MATCH"
    assert df['score_reconciliation_diff'].max() < 1e-4, f"Max diff too high: {df['score_reconciliation_diff'].max()}"

    # Check key representative players
    wade = df[df['player_name'] == 'Matthew Wade'].iloc[0]
    assert np.isclose(wade['model_d_score'], 60.7305, atol=1e-3)
    assert np.isclose(wade['model_c_score'], 61.2953, atol=1e-3)
    assert np.isclose(wade['model_d_tier_multiplier'], 0.9500, atol=1e-3)

    kishore = df[df['player_name'] == 'Sai Kishore'].iloc[0]
    assert np.isclose(kishore['model_d_score'], 61.6734, atol=1e-3)
    assert np.isclose(kishore['model_c_score'], 61.9101, atol=1e-3)

    dhir = df[df['player_name'] == 'Naman Dhir'].iloc[0]
    assert np.isclose(dhir['model_d_score'], 59.1516, atol=1e-3)
    assert np.isclose(dhir['model_c_score'], 59.2705, atol=1e-3)


def test_multiplier_frequency_invariance():
    csv_path = os.path.join(PHASE_6_2_1_DIR, 'bootstrap_multiplier_frequency_audit.csv')
    assert os.path.exists(csv_path), "Multiplier frequency audit CSV must exist"
    df = pd.read_csv(csv_path)
    comb = df[df['discipline'] == 'Combined'].iloc[0]
    assert comb['min_clipped_multiplier'] == 0.8500
    assert comb['max_clipped_multiplier'] == 0.8500
    assert comb['pct_at_085'] == 100.0
    assert comb['replicates_all_085'] == 1000
    assert comb['player_evaluations_differing'] == 0


def test_wade_exposure_distribution():
    csv_path = os.path.join(PHASE_6_2_1_DIR, 'wade_tournament_season_exposure_reconciliation.csv')
    assert os.path.exists(csv_path), "Wade reconciliation CSV must exist"
    df = pd.read_csv(csv_path)
    assert df['hp_balls'].sum() == 208, f"Expected 208 total HP balls, found {df['hp_balls'].sum()}"

    balls_2022 = df[df['season'] == 2022]['hp_balls'].sum()
    assert balls_2022 == 108, f"Expected 108 HP balls in 2022, found {balls_2022}"
    assert np.isclose(balls_2022 / 208 * 100.0, 51.92, atol=0.01)

    ipl_balls = df[df['comp_tier'] == 'IPL']['hp_balls'].sum()
    assert ipl_balls == 0, f"Expected 0 HP balls in IPL, found {ipl_balls}"


def test_taxonomy_criteria_audit():
    csv_path = os.path.join(PHASE_6_2_1_DIR, 'reliability_taxonomy_criteria_audit.csv')
    assert os.path.exists(csv_path), "Taxonomy criteria audit CSV must exist"
    df = pd.read_csv(csv_path)
    dhir = df[df['player_name'] == 'Naman Dhir'].iloc[0]
    assert dhir['independent_pressure_matches'] == 22
    assert dhir['matches_ge_25_status'] == 'FAIL'
    assert dhir['implied_tier_existing_rules'] == 'Moderate Shortlist Evidence'
    assert dhir['conflict_flag'] == 'CONFLICT'


def test_phase_conditioned_bowling_sensitivity_materiality():
    csv_path = os.path.join(FINAL_SUB_DIR, 'phase_6_2', 'phase_conditioned_bowling_sensitivity.csv')
    assert os.path.exists(csv_path), "Phase conditioned sensitivity CSV must exist"
    df = pd.read_csv(csv_path)
    assert len(df) == 141, f"Expected 141 bowlers, found {len(df)}"

    overton = df[df['player_name'] == 'Jamie Overton'].iloc[0]
    assert overton['primary_model_c_rank'] == 9.0
    assert overton['phase_matched_rank'] == 4.0

    jamieson = df[df['player_name'] == 'Kyle Jamieson'].iloc[0]
    assert jamieson['primary_model_c_rank'] == 14.0
    assert jamieson['phase_matched_rank'] == 5.0

    narine = df[df['player_name'] == 'Sunil Narine'].iloc[0]
    assert narine['primary_model_c_rank'] == 4.0
    assert narine['phase_matched_rank'] == 8.0

    rabada = df[df['player_name'] == 'Kagiso Rabada'].iloc[0]
    assert rabada['primary_model_c_rank'] == 8.0
    assert rabada['phase_matched_rank'] == 10.0


def test_predictive_validity_disclosure_content():
    doc_path = os.path.join(PHASE_6_2_1_DIR, 'predictive_validity_disclosure.md')
    assert os.path.exists(doc_path), "Predictive validity disclosure must exist"
    with open(doc_path, 'r', encoding='utf-8') as f:
        text = f.read()
    assert '+0.1457' in text, "Must disclose 2025 batting correlation"
    assert '+0.0253' in text, "Must disclose 2025 bowling correlation"
    assert '-0.1639' in text, "Must disclose 2026 batting correlation"
    assert '+0.0087' in text, "Must disclose 2026 bowling correlation"
    assert 'Retrospective Descriptive Validity' in text
    assert 'Bootstrap Ranking Stability' in text
    assert 'Future Predictive Validity' in text


def test_final_release_consistency_audit():
    csv_path = os.path.join(PHASE_6_2_1_DIR, 'final_release_consistency_audit.csv')
    assert os.path.exists(csv_path), "Consistency audit CSV must exist"
    df = pd.read_csv(csv_path)
    assert len(df) == 12, f"Expected 12 checks, found {len(df)}"
    assert (df['status'] == 'PASS').all(), "All consistency checks must be PASS"


def test_prohibited_auction_terminology_scan():
    banned_patterns = [
        re.compile(r'\bauction\b', re.IGNORECASE),
        re.compile(r'\bauction room\b', re.IGNORECASE),
        re.compile(r'\brecruitment target\b', re.IGNORECASE),
        re.compile(r'\bacquisition target\b', re.IGNORECASE),
        re.compile(r'\bpurse\b', re.IGNORECASE),
        re.compile(r'\bbidding\b', re.IGNORECASE),
    ]

    files_to_scan = [
        os.path.join(FINAL_SUB_DIR, 'CRPI_V3_8_MASTER_FINAL_REPORT.md'),
        os.path.join(FINAL_SUB_DIR, 'EXECUTIVE_PRESENTATION.md'),
        os.path.join(PHASE_6_2_1_DIR, 'reliability_taxonomy_proposed_rules.md'),
        os.path.join(PHASE_6_2_1_DIR, 'phase_conditioned_bowling_materiality_note.md'),
        os.path.join(PHASE_6_2_1_DIR, 'predictive_validity_disclosure.md'),
        os.path.join(FINAL_SUB_DIR, 'player_dossiers', 'BAT_01_Matthew_Wade.md'),
        os.path.join(FINAL_SUB_DIR, 'player_dossiers', 'BAT_03_Naman_Dhir.md'),
        os.path.join(FINAL_SUB_DIR, 'player_dossiers', 'BOWL_03_Abrar_Ahmed.md'),
    ]

    for fpath in files_to_scan:
        if os.path.exists(fpath):
            with open(fpath, 'r', encoding='utf-8') as f:
                content = f.read()
            for pat in banned_patterns:
                matches = pat.findall(content)
                assert len(matches) == 0, f"Found banned term '{matches}' in {fpath}"
