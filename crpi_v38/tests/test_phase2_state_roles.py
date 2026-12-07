"""
crpi_v38/tests/test_phase2_state_roles.py
Comprehensive Phase 2 test suite verifying DEF-04 and DEF-14 fixes:
1. Dynamic innings length reconstruction & balls remaining bounds.
2. DLS / revised target handling and Super Over segregation.
3. Bowler role classification (Jasprit Bumrah multi-phase, specialists, provisional gating).
"""

import sys
from pathlib import Path
import pytest
import pandas as pd
import numpy as np

# Ensure project root is on sys.path
TEST_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TEST_DIR.parent
if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))

from src.etl_utils import (
    compute_scheduled_innings_balls,
    determine_player_roles,
    reconstruct_match_state,
    assign_resource_state,
    classify_competition_tier,
)
from src.config import find_data_file, MIN_BOWLER_LEGAL_BALLS_FOR_ROLE


# ============================================================================
# HELPER: Synthetic Match & Delivery Generator
# ============================================================================
def create_synthetic_delivery(
    match_id=1001,
    innings=1,
    overid=1,
    over_ball_num=1,
    innings_ball_num=1,
    striker_id=101,
    bowler_id=201,
    batting_order=1,
    runs=1,
    extras_type=None,
    extras1_runs=0,
    extras_2_runs=0,
    is_wicket=False,
    dismissal_type=None,
    dismissed_player_id=None
):
    return {
        'match_id': match_id,
        'innings': innings,
        'overid': overid,
        'over_ball_num': over_ball_num,
        'innings_ball_num': innings_ball_num,
        'batting_team_id': 1,
        'bowling_team_id': 2,
        'striker_id': striker_id,
        'striker_name': f'Batter_{striker_id}',
        'non_striker_id': striker_id + 1,
        'non_striker_name': f'Batter_{striker_id + 1}',
        'bowler_id': bowler_id,
        'bowler_name': f'Bowler_{bowler_id}',
        'batting_type': 'Right',
        'bowling_type': 'Right-arm fast',
        'batting_order': batting_order,
        'runs': runs,
        'is_four': runs == 4,
        'is_six': runs == 6,
        'is_wicket': is_wicket,
        'dismissal_type_id': 1 if is_wicket else np.nan,
        'dismissal_type': dismissal_type if is_wicket else np.nan,
        'dismissed_player_id': dismissed_player_id if is_wicket else np.nan,
        'extras_type': extras_type,
        'extras1_runs': extras1_runs,
        'extras_2_runs': extras_2_runs,
        'pace_or_spin': 'pace',
        'bowl_speed': 135.0,
        'stroke': 'drive',
        'delivery_style': 'over',
        'over_or_around': 'over',
        'on_or_off': 'off',
        'delivery_ist_time': '2024-05-01 19:30:00'
    }


def create_synthetic_match(
    match_id=1001,
    comp_id=1,
    first_inn_revised_overs=np.nan,
    second_inn_revised_overs=np.nan,
    revised_target=np.nan,
    result="Team 1 Won by 10 runs"
):
    return {
        'match_id': match_id,
        'comp_id': comp_id,
        'match_number': 1,
        'match_date': '2024-05-01',
        'stage': 'League',
        'venue_id': 10,
        'venue_country': 'India',
        'home_team_id': 1,
        'home_team': 'Team A',
        'away_team_id': 2,
        'away_team': 'Team B',
        'home_team_captain_id': 101,
        'away_team_captain_id': 201,
        'toss_win_team_id': 1,
        'toss_opted': 'bat',
        'man_of_the_match': 101,
        'first_inn_revised_overs': first_inn_revised_overs,
        'second_inn_revised_overs': second_inn_revised_overs,
        'revised_target': revised_target,
        'knock_out': False,
        'win_team_id': 1,
        'result': result
    }


def create_synthetic_competition(comp_id=1, comp_name="Indian Premier League 2024"):
    return {
        'comp_id': comp_id,
        'comp_name': comp_name,
        'season': '2024',
        'match_format': 'T20'
    }


# ============================================================================
# PART A: Dynamic Innings-Length & Balls-Remaining Tests
# ============================================================================

def test_dynamic_innings_length_standard_20_overs():
    """Test 1: Standard 20-over uninterrupted match (120 scheduled balls)."""
    deliveries = []
    ball_idx = 1
    for o in range(1, 21):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1001, innings=1, overid=o, over_ball_num=b, innings_ball_num=ball_idx
            ))
            ball_idx += 1
            
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(match_id=1001)])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    assert (primary_bbb['scheduled_balls'] == 120.0).all()
    assert primary_bbb.iloc[0]['balls_remaining'] == 120
    assert primary_bbb.iloc[59]['balls_remaining'] == 61
    assert primary_bbb.iloc[119]['balls_remaining'] == 1
    assert (primary_bbb['balls_remaining'] >= 0).all()


def test_dynamic_innings_length_shortened_18_overs():
    """Test 2: Rain-shortened 18-over innings (108 scheduled balls). DEF-04 core."""
    deliveries = []
    ball_idx = 1
    for o in range(1, 19):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1002, innings=1, overid=o, over_ball_num=b, innings_ball_num=ball_idx
            ))
            ball_idx += 1
            
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(
        match_id=1002, first_inn_revised_overs=108.0, second_inn_revised_overs=108.0
    )])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    assert (primary_bbb['scheduled_balls'] == 108.0).all()
    # Ball 1: 0 pre-legal balls -> 108 remaining
    assert primary_bbb.iloc[0]['balls_remaining'] == 108
    # Ball 54 (end of 9th over): 53 pre-legal balls -> 55 remaining
    assert primary_bbb.iloc[53]['balls_remaining'] == 55
    # Ball 108 (last ball): 107 pre-legal balls -> 1 remaining
    assert primary_bbb.iloc[107]['balls_remaining'] == 1
    assert (primary_bbb['balls_remaining'] >= 0).all()


def test_dynamic_innings_length_shortened_19_overs():
    """Test 3: Shortened 19-over innings (114 scheduled balls)."""
    deliveries = []
    ball_idx = 1
    for o in range(1, 20):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1003, innings=1, overid=o, over_ball_num=b, innings_ball_num=ball_idx
            ))
            ball_idx += 1
            
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(
        match_id=1003, first_inn_revised_overs=114.0, second_inn_revised_overs=114.0
    )])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    assert (primary_bbb['scheduled_balls'] == 114.0).all()
    assert primary_bbb.iloc[0]['balls_remaining'] == 114
    assert primary_bbb.iloc[113]['balls_remaining'] == 1


def test_dynamic_innings_length_shortened_10_overs():
    """Test 4: Severely shortened 10-over match (60 scheduled balls)."""
    deliveries = []
    ball_idx = 1
    for o in range(1, 11):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1004, innings=1, overid=o, over_ball_num=b, innings_ball_num=ball_idx
            ))
            ball_idx += 1
            
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(
        match_id=1004, first_inn_revised_overs=60.0, second_inn_revised_overs=60.0
    )])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    assert (primary_bbb['scheduled_balls'] == 60.0).all()
    assert primary_bbb.iloc[0]['balls_remaining'] == 60
    assert primary_bbb.iloc[59]['balls_remaining'] == 1


def test_dls_revised_target_innings_2():
    """Test 7: Innings 2 with DLS revised target and reduced overs."""
    # Inn 1: 20 overs (120 balls), 200 runs
    deliveries = []
    ball_idx = 1
    for o in range(1, 21):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1007, innings=1, overid=o, over_ball_num=b, innings_ball_num=ball_idx, runs=1
            ))
            ball_idx += 1
            
    # Inn 2: rain delay, revised to 15 overs (90 balls), target 171
    ball_idx = 1
    for o in range(1, 16):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1007, innings=2, overid=o, over_ball_num=b, innings_ball_num=ball_idx, runs=1
            ))
            ball_idx += 1
            
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(
        match_id=1007,
        first_inn_revised_overs=np.nan,
        second_inn_revised_overs=90.0,
        revised_target=171.0,
        result="Team 2 Won by 5 wickets (DLS method)"
    )])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    inn2_df = primary_bbb[primary_bbb['innings'] == 2]
    assert (inn2_df['scheduled_balls'] == 90.0).all()
    assert (inn2_df['target'] == 171.0).all()
    # Check ball 1 of chase
    first_ball = inn2_df.iloc[0]
    assert first_ball['balls_remaining'] == 90
    assert first_ball['runs_required'] == 171
    assert np.isclose(first_ball['required_run_rate'], (171.0 / 90.0) * 6.0)


def test_illegal_deliveries_do_not_decrement_balls_remaining():
    """Tests 13 & 14: Wides and no-balls must NOT decrement balls_remaining."""
    deliveries = [
        # Ball 1: Legal
        create_synthetic_delivery(match_id=1013, innings=1, overid=1, over_ball_num=1, innings_ball_num=1, runs=1),
        # Ball 2: Wide (illegal)
        create_synthetic_delivery(match_id=1013, innings=1, overid=1, over_ball_num=2, innings_ball_num=2, runs=0, extras_type='wide', extras1_runs=1),
        # Ball 3: Overstep No-ball (illegal)
        create_synthetic_delivery(match_id=1013, innings=1, overid=1, over_ball_num=2, innings_ball_num=3, runs=2, extras_type='Overstep', extras1_runs=1),
        # Ball 4: Legal
        create_synthetic_delivery(match_id=1013, innings=1, overid=1, over_ball_num=2, innings_ball_num=4, runs=0),
    ]
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(match_id=1013)])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    # Ball 1: pre_legal=0 -> balls_remaining=120
    assert primary_bbb.iloc[0]['balls_remaining'] == 120
    # Ball 2 (Wide): pre_legal=1 -> balls_remaining=119
    assert primary_bbb.iloc[1]['balls_remaining'] == 119
    # Ball 3 (No-ball): pre_legal=1 (wide did not increment legal) -> balls_remaining=119
    assert primary_bbb.iloc[2]['balls_remaining'] == 119
    # Ball 4 (Legal): pre_legal=1 (neither wide nor no-ball incremented) -> balls_remaining=119
    assert primary_bbb.iloc[3]['balls_remaining'] == 119


def test_chase_ending_early_and_all_out_innings():
    """Tests 8 & 9: Successful chase ending at 16 overs and all out at 15 overs."""
    # Innings 1: 15 overs, all out (10 wickets)
    deliveries = []
    ball_idx = 1
    for o in range(1, 16):
        for b in range(1, 7):
            is_w = (o > 5 and b == 6) # 10 wickets
            deliveries.append(create_synthetic_delivery(
                match_id=1008, innings=1, overid=o, over_ball_num=b, innings_ball_num=ball_idx,
                runs=1, is_wicket=is_w, dismissal_type='Bowled' if is_w else None, striker_id=100 + o
            ))
            ball_idx += 1
            
    # Innings 2: Target chased in 12 overs (72 balls)
    ball_idx = 1
    for o in range(1, 13):
        for b in range(1, 7):
            deliveries.append(create_synthetic_delivery(
                match_id=1008, innings=2, overid=o, over_ball_num=b, innings_ball_num=ball_idx, runs=2
            ))
            ball_idx += 1
            
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(match_id=1008)])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    # Both innings were scheduled for 120 balls
    assert (primary_bbb['scheduled_balls'] == 120.0).all()
    # No balls remaining are negative
    assert (primary_bbb['balls_remaining'] >= 0).all()
    # Last ball of Innings 1 (ball 90) had pre_legal=89 -> balls_remaining=31
    inn1_df = primary_bbb[primary_bbb['innings'] == 1]
    assert inn1_df.iloc[-1]['balls_remaining'] == 31
    # Last ball of Innings 2 (ball 72) had pre_legal=71 -> balls_remaining=49
    inn2_df = primary_bbb[primary_bbb['innings'] == 2]
    assert inn2_df.iloc[-1]['balls_remaining'] == 49


def test_super_over_strictly_6_legal_balls():
    """Test 11: Super Over (innings 3 & 4) must have scheduled_balls == 6 and segregate."""
    deliveries = [
        # Regular Innings 1
        create_synthetic_delivery(match_id=1011, innings=1, overid=1, over_ball_num=1, innings_ball_num=1),
        # Super Over Innings 3
        create_synthetic_delivery(match_id=1011, innings=3, overid=1, over_ball_num=1, innings_ball_num=1, runs=1),
        create_synthetic_delivery(match_id=1011, innings=3, overid=1, over_ball_num=2, innings_ball_num=2, runs=2),
        create_synthetic_delivery(match_id=1011, innings=3, overid=1, over_ball_num=3, innings_ball_num=3, runs=6),
        create_synthetic_delivery(match_id=1011, innings=3, overid=1, over_ball_num=4, innings_ball_num=4, runs=0),
        create_synthetic_delivery(match_id=1011, innings=3, overid=1, over_ball_num=5, innings_ball_num=5, runs=4),
        create_synthetic_delivery(match_id=1011, innings=3, overid=1, over_ball_num=6, innings_ball_num=6, runs=1),
    ]
    bbb_df = pd.DataFrame(deliveries)
    matches_df = pd.DataFrame([create_synthetic_match(match_id=1011)])
    comps_df = pd.DataFrame([create_synthetic_competition(comp_id=1)])
    
    primary_bbb, super_overs_df = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    assert len(super_overs_df) == 6
    assert (super_overs_df['scheduled_balls'] == 6.0).all()
    assert super_overs_df.iloc[0]['balls_remaining'] == 6
    assert super_overs_df.iloc[5]['balls_remaining'] == 1


# ============================================================================
# PART B: Bowler Role Classification (DEF-14 Resolution) Tests
# ============================================================================

def test_bowler_role_jasprit_bumrah_profile():
    """Test 20: Jasprit Bumrah profile must be classified as Multi-Phase. Core DEF-14."""
    # Bumrah profile in real data: 43.9% PP, 23.9% Mid, 32.2% Death across 1708 balls
    deliveries = []
    # 440 balls in PP (overs 1-6)
    for i in range(440):
        deliveries.append(create_synthetic_delivery(bowler_id=2933, overid=3, runs=1))
    # 240 balls in Middle (overs 7-15)
    for i in range(240):
        deliveries.append(create_synthetic_delivery(bowler_id=2933, overid=10, runs=1))
    # 320 balls in Death (overs 16-20)
    for i in range(320):
        deliveries.append(create_synthetic_delivery(bowler_id=2933, overid=19, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    def get_phase(o):
        return 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death')
    bbb_df['phase'] = bbb_df['overid'].apply(get_phase)
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[2933] == "Multi-Phase", (
        f"Jasprit Bumrah must be classified as 'Multi-Phase', got '{bowler_roles[2933]}'"
    )


def test_bowler_role_patrick_cummins_profile():
    """Test 21: Patrick Cummins profile must be classified as Multi-Phase."""
    # Cummins: 40.5% PP, 32.1% Mid, 27.4% Death
    deliveries = []
    for _ in range(405):
        deliveries.append(create_synthetic_delivery(bowler_id=1758, overid=2, runs=1))
    for _ in range(321):
        deliveries.append(create_synthetic_delivery(bowler_id=1758, overid=11, runs=1))
    for _ in range(274):
        deliveries.append(create_synthetic_delivery(bowler_id=1758, overid=18, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[1758] == "Multi-Phase"


def test_bowler_role_sam_curran_profile():
    """Test 22: Sam Curran profile (evenly balanced across 3 phases) must be Multi-Phase."""
    deliveries = []
    for _ in range(350):
        deliveries.append(create_synthetic_delivery(bowler_id=4409, overid=4, runs=1))
    for _ in range(330):
        deliveries.append(create_synthetic_delivery(bowler_id=4409, overid=12, runs=1))
    for _ in range(320):
        deliveries.append(create_synthetic_delivery(bowler_id=4409, overid=17, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[4409] == "Multi-Phase"


def test_bowler_role_maheesh_theekshana_profile():
    """Test 23: Maheesh Theekshana profile (40.8% PP, 40.8% Mid) must be Multi-Phase."""
    deliveries = []
    for _ in range(410):
        deliveries.append(create_synthetic_delivery(bowler_id=19316, overid=2, runs=1))
    for _ in range(410):
        deliveries.append(create_synthetic_delivery(bowler_id=19316, overid=9, runs=1))
    for _ in range(180):
        deliveries.append(create_synthetic_delivery(bowler_id=19316, overid=17, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[19316] == "Multi-Phase"


def test_bowler_role_pure_powerplay_specialist():
    """Test 17: Pure Powerplay Specialist (e.g. Shami/Boult >60% PP)."""
    deliveries = []
    for _ in range(650):
        deliveries.append(create_synthetic_delivery(bowler_id=1566, overid=2, runs=1))
    for _ in range(150):
        deliveries.append(create_synthetic_delivery(bowler_id=1566, overid=8, runs=1))
    for _ in range(200):
        deliveries.append(create_synthetic_delivery(bowler_id=1566, overid=19, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[1566] == "Powerplay Specialist"


def test_bowler_role_pure_middle_specialist():
    """Test 18: Pure Middle Specialist (e.g. Kuldeep/Chahal >70% Middle)."""
    deliveries = []
    for _ in range(50):
        deliveries.append(create_synthetic_delivery(bowler_id=3644, overid=6, runs=1))
    for _ in range(800):
        deliveries.append(create_synthetic_delivery(bowler_id=3644, overid=11, runs=1))
    for _ in range(150):
        deliveries.append(create_synthetic_delivery(bowler_id=3644, overid=17, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[3644] == "Middle Specialist"


def test_bowler_role_pure_death_specialist():
    """Test 19: Pure Death Specialist (e.g. Harshal/Pathirana >40% Death, low PP)."""
    deliveries = []
    for _ in range(80):
        deliveries.append(create_synthetic_delivery(bowler_id=2261, overid=5, runs=1))
    for _ in range(480):
        deliveries.append(create_synthetic_delivery(bowler_id=2261, overid=12, runs=1))
    for _ in range(440):
        deliveries.append(create_synthetic_delivery(bowler_id=2261, overid=18, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert bowler_roles[2261] == "Death Specialist"


def test_bowler_role_low_sample_provisional():
    """Test 24: Bowler with < 60 legal balls must be classified as Provisional."""
    deliveries = []
    # Only 24 balls bowled (4 overs in PP)
    for _ in range(24):
        deliveries.append(create_synthetic_delivery(bowler_id=9999, overid=2, runs=1))
        
    bbb_df = pd.DataFrame(deliveries)
    bbb_df['is_legal'] = True
    bbb_df['phase'] = bbb_df['overid'].apply(lambda o: 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death'))
    
    _, bowler_roles = determine_player_roles(bbb_df, min_bowler_legal_balls=60)
    assert bowler_roles[9999] == "Provisional"


# ============================================================================
# VERIFICATION ON REAL DATASET
# ============================================================================

def test_real_data_bumrah_classification():
    """Test 25: Verify Jasprit Bumrah (ID 2933) is Multi-Phase in real dataset."""
    bbb_path = find_data_file('ball_by_ball.csv')
    bbb_df = pd.read_csv(bbb_path)
    bbb_df['is_legal'] = ~bbb_df['extras_type'].isin(['wide', 'Overstep', 'other'])
    def get_phase(o):
        return 'powerplay' if o <= 6 else ('middle' if o <= 15 else 'death')
    bbb_df['phase'] = bbb_df['overid'].apply(get_phase)
    
    _, bowler_roles = determine_player_roles(bbb_df)
    assert 2933 in bowler_roles
    assert bowler_roles[2933] == "Multi-Phase", (
        f"Jasprit Bumrah must be Multi-Phase in real data, got '{bowler_roles[2933]}'"
    )


def test_real_data_shortened_ipl_final_2023():
    """Test 27: Verify Match 21586 (IPL 2023 Final) has scheduled_balls=90 and target=171."""
    bbb_path = find_data_file('ball_by_ball.csv')
    matches_path = find_data_file('matches.csv')
    comps_path = find_data_file('competitions.csv')
    
    bbb_df = pd.read_csv(bbb_path)
    matches_df = pd.read_csv(matches_path)
    comps_df = pd.read_csv(comps_path)
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    m_21586 = primary_bbb[primary_bbb['match_id'] == 21586]
    inn2 = m_21586[m_21586['innings'] == 2]
    
    assert (inn2['scheduled_balls'] == 90.0).all()
    assert (inn2['target'] == 171.0).all()
    assert (inn2['balls_remaining'] >= 0).all()
    assert inn2.iloc[0]['balls_remaining'] == 90


def test_priority_3_uncertainty_flagging():
    """Test 28: Priority 3 empirical trajectory matches must be marked is_uncertain == True."""
    bbb_path = find_data_file('ball_by_ball.csv')
    matches_path = find_data_file('matches.csv')
    
    bbb_df = pd.read_csv(bbb_path)
    matches_df = pd.read_csv(matches_path)
    
    sched_map = compute_scheduled_innings_balls(bbb_df, matches_df)
    
    # Priority 3 candidate matches without official metadata:
    # Match 31278 (KKR vs MI, 16 overs / 96 balls, missing metadata) -> uncertain == True
    s, unc = sched_map[(31278, 1)]
    assert s == 96.0
    assert unc is True, "Priority 3 trajectory matches must have is_uncertain == True"
    
    # Match 15795 (India vs Ireland, 12 overs / 72 balls, missing metadata) -> uncertain == True
    s, unc = sched_map[(15795, 1)]
    assert s == 72.0
    assert unc is True
    
    # Priority 1 matches with verified metadata:
    # Match 21586 (IPL 2023 Final: Inn2 revised 90.0 balls in matches.csv) -> uncertain == False
    s, unc = sched_map[(21586, 2)]
    assert s == 90.0
    assert unc is False, "Priority 1 metadata matches must have is_uncertain == False"
    
    # Standard 20-over match -> uncertain == False
    s, unc = sched_map[(1001, 1)] if (1001, 1) in sched_map else sched_map.get(list(sched_map.keys())[0])
    if s == 120.0:
        assert unc is False


def test_proportional_phase_boundaries_shortened_matches():
    """Test 29: Dynamic phase allocation in shortened matches following ICC T20 rules."""
    from src.etl_utils import assign_delivery_phase
    
    # 20-over match (120 balls)
    assert assign_delivery_phase(1, 120.0) == 'powerplay'
    assert assign_delivery_phase(6, 120.0) == 'powerplay'
    assert assign_delivery_phase(7, 120.0) == 'middle'
    assert assign_delivery_phase(15, 120.0) == 'middle'
    assert assign_delivery_phase(16, 120.0) == 'death'
    assert assign_delivery_phase(20, 120.0) == 'death'
    
    # 10-over match (60 balls): PP = 1-3, Mid = 4-8, Death = 9-10
    assert assign_delivery_phase(1, 60.0) == 'powerplay'
    assert assign_delivery_phase(3, 60.0) == 'powerplay'
    assert assign_delivery_phase(4, 60.0) == 'middle'
    assert assign_delivery_phase(8, 60.0) == 'middle'
    assert assign_delivery_phase(9, 60.0) == 'death'
    assert assign_delivery_phase(10, 60.0) == 'death'
    
    # 5-over match (30 balls): PP = 1, Mid = 2-4, Death = 5
    assert assign_delivery_phase(1, 30.0) == 'powerplay'
    assert assign_delivery_phase(2, 30.0) == 'middle'
    assert assign_delivery_phase(4, 30.0) == 'middle'
    assert assign_delivery_phase(5, 30.0) == 'death'


def test_exhaustive_bowler_population_reconciliation():
    """Test 30: Reconcile all 647 unique bowlers in ball_by_ball.csv with zero missing."""
    bbb_path = find_data_file('ball_by_ball.csv')
    matches_path = find_data_file('matches.csv')
    comps_path = find_data_file('competitions.csv')
    
    bbb_df = pd.read_csv(bbb_path)
    matches_df = pd.read_csv(matches_path)
    comps_df = pd.read_csv(comps_path)
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    
    all_bowler_ids = bbb_df['bowler_id'].dropna().unique()
    assert len(all_bowler_ids) == 647, f"Expected 647 unique bowlers, got {len(all_bowler_ids)}"
    
    # Check null roles in primary_bbb
    assert primary_bbb['bowler_role'].isna().sum() == 0, "No bowler delivery may have NaN role"
    
    # Check role distribution of all 647 bowlers
    _, bowler_roles = determine_player_roles(primary_bbb)
    assert len(bowler_roles) == 647, f"All 647 bowlers must be mapped, got {len(bowler_roles)}"
    
    valid_roles = {"Multi-Phase", "Middle Specialist", "Powerplay Specialist", "Death Specialist", "Provisional"}
    for pid, r in bowler_roles.items():
        assert r in valid_roles, f"Bowler {pid} has invalid role '{r}'"


def test_ipl_final_2023_ball_by_ball_forensic_fidelity():
    """Test 31: Forensic validation of IPL 2023 Final (Match 21586) chase dynamics."""
    bbb_path = find_data_file('ball_by_ball.csv')
    matches_path = find_data_file('matches.csv')
    comps_path = find_data_file('competitions.csv')
    
    bbb_df = pd.read_csv(bbb_path)
    matches_df = pd.read_csv(matches_path)
    comps_df = pd.read_csv(comps_path)
    
    primary_bbb, _ = reconstruct_match_state(bbb_df, matches_df, comps_df, [])
    m = primary_bbb[primary_bbb['match_id'] == 21586]
    inn2 = m[m['innings'] == 2]
    
    # Innings 2 was revised to 15 overs (90 balls) with target 171
    assert (inn2['scheduled_balls'] == 90.0).all()
    assert (inn2['target'] == 171.0).all()
    
    # Ball 1 of chase
    ball1 = inn2.iloc[0]
    assert ball1['balls_remaining'] == 90.0
    assert ball1['runs_required'] == 171.0
    assert np.isclose(ball1['required_run_rate'], (171.0 / 90.0) * 6.0)
    
    # Final delivery of the match (Jadeja hits 4 off last ball)
    last_ball = inn2.iloc[-1]
    assert last_ball['balls_remaining'] == 1.0
    assert last_ball['runs_required'] == 4.0
    assert np.isclose(last_ball['required_run_rate'], (4.0 / 1.0) * 6.0)

