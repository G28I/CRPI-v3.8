"""
crpi_v38/src/etl_utils.py
ETL, Data Integrity, Match State Reconstruction, and Role Assignment for CRPI v3.8.
"""

import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any, List, Optional
import logging

from .config import (
    get_raw_data_paths,
    RAW_DATA_PATHS,
    SCHEDULED_PRIMARY_BALLS_PER_INNINGS,
    SCHEDULED_MIN_BALLS_PER_INNINGS,
    TIER_1_IPL,
    TIER_2_T20I,
    TIER_3_EMERGING,
    WICKET_RESOURCE_BANDS,
    BOWLER_ROLES,
    MIN_BOWLER_LEGAL_BALLS_FOR_ROLE,
)

logger = logging.getLogger(__name__)


def load_raw_data() -> Dict[str, pd.DataFrame]:
    """Load raw datasets dynamically, enforcing CRPI_DATA_DIR and CRPI_STRICT_DATA_DIR."""
    datasets = {}
    raw_paths = get_raw_data_paths()
    for name, path in raw_paths.items():
        try:
            df = pd.read_csv(path, low_memory=False)
            datasets[name] = df
            logger.info(f"Loaded {name}: {df.shape[0]} rows, {df.shape[1]} cols")
        except Exception as e:
            logger.error(f"Failed to load {name} from {path}: {e}")
            raise
    return datasets


def compute_scheduled_innings_balls(
    bbb_df: pd.DataFrame,
    matches_df: pd.DataFrame
) -> Dict[Tuple[int, int], Tuple[float, bool]]:
    """
    Establish the scheduled legal-ball limit for each (match_id, innings).
    
    Evidence hierarchy:
    1. Explicit per-innings revised overs (balls) metadata from matches_df:
       first_inn_revised_overs / second_inn_revised_overs.
    2. Verified DLS / revised innings allocation metadata and result strings.
    3. Reliable innings-level match-state information (e.g. both innings completed
       at the exact same M < 20 overs, or Inn1 completed at M * 6 balls with < 10 wickets
       in a reduced match).
    4. Standard competition format fallback: 120.0 balls.
    
    Returns:
        Dict mapping (match_id, innings) -> (scheduled_legal_balls: float, is_uncertain: bool)
    """
    m_dict = matches_df.set_index('match_id').to_dict(orient='index')
    
    # Calculate legal deliveries per match & innings from ball-by-ball
    is_legal = ~bbb_df['extras_type'].isin(['wide', 'Overstep', 'other'])
    legal_df = bbb_df[is_legal]
    
    inn_stats = legal_df.groupby(['match_id', 'innings']).agg(
        legal_balls=('over_ball_num', 'count'),
        max_over=('overid', 'max'),
        wickets=('is_wicket', 'sum')
    ).unstack(fill_value=0)
    
    scheduled_map: Dict[Tuple[int, int], Tuple[float, bool]] = {}
    all_mids = set(bbb_df['match_id'].unique()).union(set(matches_df['match_id'].unique()))
    
    for mid in all_mids:
        m_info = m_dict.get(mid, {})
        rev1 = m_info.get('first_inn_revised_overs', np.nan)
        rev2 = m_info.get('second_inn_revised_overs', np.nan)
        rev_target = m_info.get('revised_target', np.nan)
        res = str(m_info.get('result', '')).lower()
        
        # Observed stats from ball-by-ball (if available)
        l1 = inn_stats['legal_balls'].loc[mid, 1] if (mid in inn_stats.index and 1 in inn_stats['legal_balls'].columns) else 0
        w1 = inn_stats['wickets'].loc[mid, 1] if (mid in inn_stats.index and 1 in inn_stats['wickets'].columns) else 0
        mo1 = inn_stats['max_over'].loc[mid, 1] if (mid in inn_stats.index and 1 in inn_stats['max_over'].columns) else 0
        
        l2 = inn_stats['legal_balls'].loc[mid, 2] if (mid in inn_stats.index and 2 in inn_stats['legal_balls'].columns) else 0
        w2 = inn_stats['wickets'].loc[mid, 2] if (mid in inn_stats.index and 2 in inn_stats['wickets'].columns) else 0
        mo2 = inn_stats['max_over'].loc[mid, 2] if (mid in inn_stats.index and 2 in inn_stats['max_over'].columns) else 0
        
        # --- Innings 1 ---
        uncertain1 = False
        if pd.notna(rev1) and rev1 > 0:
            # Priority 1: Explicit metadata from matches.csv
            s1 = float(rev1)
        elif mo1 > 0 and mo1 < 20 and l1 == mo1 * 6 and w1 < 10 and (
            (mo2 == mo1 and l2 == mo2 * 6 and w2 < 10) or 
            'd/l' in res or 'dls' in res or 
            (mo2 > 0 and mo2 <= mo1)
        ):
            # Priority 3: Empirical trajectory candidate identification with strict corroboration.
            # Marked uncertain because based on trajectory inference rather than explicit metadata.
            s1 = float(mo1 * 6)
            uncertain1 = True
        else:
            s1 = 120.0
            
        if l1 > s1:
            s1 = float(l1)
            uncertain1 = True
            
        # --- Innings 2 ---
        uncertain2 = False
        if pd.notna(rev2) and rev2 > 0:
            # Priority 1: Explicit metadata from matches.csv
            s2 = float(rev2)
        elif pd.notna(rev1) and rev1 > 0 and pd.isna(rev_target):
            # Priority 2: Pre-match reduction inheritance from verified Innings 1 metadata
            s2 = float(rev1)
        elif s1 < 120.0 and pd.isna(rev2):
            # Priority 3: Inherit candidate shortened length
            s2 = s1
            uncertain2 = uncertain1
        else:
            s2 = 120.0
            
        if l2 > s2:
            s2 = float(l2)
            uncertain2 = True
            
        scheduled_map[(mid, 1)] = (s1, uncertain1)
        scheduled_map[(mid, 2)] = (s2, uncertain2)
        
    return scheduled_map


def build_exclusion_ledger(
    matches_df: pd.DataFrame,
    competitions_df: pd.DataFrame,
    bbb_df: pd.DataFrame,
    strict_policy_a: bool = True
) -> Tuple[List[int], pd.DataFrame]:
    """
    Build the exclusion ledger following Section 5.4 and DEC-01 (Policy A).
    
    When strict_policy_a=True (Approved Policy A):
        Excludes matches with scheduled overs < 20 (stored in balls < 120),
        DLS / revised targets, or abandoned / missing delivery records.
    When strict_policy_a=False (Policy B fallback):
        Excludes matches with scheduled overs < 18 (stored in balls < 108),
        DLS / revised targets, or abandoned / missing delivery records.
    """
    m_comp = matches_df.merge(competitions_df[['comp_id', 'comp_name', 'season']], on='comp_id', how='left')
    
    bbb_match_ids = set(bbb_df['match_id'].unique())
    scheduled_map = compute_scheduled_innings_balls(bbb_df, matches_df)
    exclusions = []
    
    min_balls = SCHEDULED_PRIMARY_BALLS_PER_INNINGS if strict_policy_a else SCHEDULED_MIN_BALLS_PER_INNINGS
    min_overs = 20 if strict_policy_a else 18
    
    for _, row in m_comp.iterrows():
        mid = row['match_id']
        mdate = row['match_date']
        cname = row['comp_name']
        season = row['season']
        result = str(row['result']) if pd.notna(row['result']) else ""
        
        # Check if match has no delivery data
        if mid not in bbb_match_ids:
            exclusions.append({
                'match_id': mid,
                'match_date': mdate,
                'comp_name': cname,
                'season': season,
                'category': 'pre_toss_abandoned',
                'is_supplementary': False,
                'reason': 'No delivery records in ball_by_ball (Abandoned / No Result)'
            })
            continue
            
        # Check revised target or DLS
        is_dls = (
            pd.notna(row.get('revised_target')) or
            'dls' in result.lower() or
            'd/l' in result.lower()
        )
        
        s1, _ = scheduled_map.get((mid, 1), (120.0, False))
        s2, _ = scheduled_map.get((mid, 2), (120.0, False))
        
        # Check shortened scheduled overs
        short_inn1 = s1 < min_balls
        short_inn2 = s2 < min_balls
        
        if is_dls and (short_inn1 or short_inn2):
            exclusions.append({
                'match_id': mid,
                'match_date': mdate,
                'comp_name': cname,
                'season': season,
                'category': 'supplementary_dls_shortened',
                'is_supplementary': True,
                'reason': f'Shortened match (< {min_overs} scheduled overs: inn1={s1:.0f}b, inn2={s2:.0f}b) with DLS revised target'
            })
        elif is_dls:
            exclusions.append({
                'match_id': mid,
                'match_date': mdate,
                'comp_name': cname,
                'season': season,
                'category': 'supplementary_dls',
                'is_supplementary': True,
                'reason': 'Revised target / DLS adjustment'
            })
        elif short_inn1 or short_inn2:
            exclusions.append({
                'match_id': mid,
                'match_date': mdate,
                'comp_name': cname,
                'season': season,
                'category': 'supplementary_shortened',
                'is_supplementary': True,
                'reason': f'Shortened match (< {min_overs} scheduled overs: inn1={s1:.0f}b, inn2={s2:.0f}b)'
            })
            
    ledger_df = pd.DataFrame(exclusions)
    excluded_ids = ledger_df['match_id'].unique().tolist()
    return excluded_ids, ledger_df


def classify_competition_tier(comp_name: str) -> str:
    """Classify competition into analytical tier."""
    if not isinstance(comp_name, str):
        return TIER_2_T20I
    c_lower = comp_name.lower()
    if 'ipl' in c_lower or 'indian premier league' in c_lower:
        return TIER_1_IPL
    elif 'emerging' in c_lower or 'rising stars' in c_lower:
        return TIER_3_EMERGING
    else:
        return TIER_2_T20I


def assign_resource_state(phase: str, pre_wickets: int) -> str:
    """Classify wicket resource state (normal, warning, critical) based on matrix."""
    if phase == 'powerplay':
        if pre_wickets <= 1:
            return 'normal'
        elif pre_wickets == 2:
            return 'warning'
        else:
            return 'critical'
    elif phase == 'middle':
        if pre_wickets <= 2:
            return 'normal'
        elif pre_wickets <= 4:
            return 'warning'
        else:
            return 'critical'
    else:  # death
        if pre_wickets <= 4:
            return 'normal'
        elif pre_wickets <= 6:
            return 'warning'
        else:
            return 'critical'


def parse_cricket_overs_to_balls(val: Any) -> int:
    """
    Parse cricket overs notation into exact integer legal balls.
    
    Notation rules:
      - String or float formatted as 'O.B' where O is completed overs and B in {0,1,2,3,4,5} balls.
        Total balls = (O * 6) + B.
      - If input is an integer or float > 20.0 (e.g. 90.0, 108.0, 114.0, 120.0), it represents
        total scheduled legal balls directly (as stored in matches.csv) and is returned as int(round(val)).
      - If input is an integer <= 20 representing full completed overs (e.g. 18, 19, 20):
        Total balls = val * 6.
      - If input is a float or string with fractional balls (e.g. 5.2, '15.3'):
        Overs = int(val), Balls = round((val - Overs) * 10).
        If Balls >= 6:
            raise ValueError(f"Invalid cricket overs notation: {val}. Balls component must be between 0 and 5.")
        Total balls = (Overs * 6) + Balls.
        
    Raises:
        ValueError: If remaining balls component B >= 6.
    """
    if pd.isna(val):
        return 120
        
    if isinstance(val, str):
        val = val.strip()
        if '.' in val:
            parts = val.split('.')
            overs = int(parts[0])
            balls = int(parts[1])
            if balls >= 6:
                raise ValueError(f"Invalid cricket overs notation: '{val}'. Remaining balls must be between 0 and 5.")
            return overs * 6 + balls
        else:
            int_val = int(val)
            if int_val > 20:
                return int_val
            return int_val * 6
            
    # Numeric (int or float)
    if val > 20.0:
        # Direct scheduled legal balls (e.g. 90.0, 108.0, 114.0, 120.0)
        return int(round(val))
        
    overs = int(val)
    frac = round((float(val) - overs) * 10)
    if frac >= 6:
        raise ValueError(f"Invalid cricket overs notation: {val}. Remaining balls must be between 0 and 5.")
    if frac == 0:
        return overs * 6
    return overs * 6 + frac


def get_icc_pp_overs(n_overs: int) -> int:
    """
    Official ICC T20 / IPL proportional Powerplay allocation table.
    ICC T20I Playing Condition 28.1.2 & IPL Clause 28.1.
    """
    if n_overs >= 19:
        return 5
    elif n_overs >= 17:
        return 5
    elif n_overs >= 14:
        return 4
    elif n_overs >= 12:
        return 3
    elif n_overs >= 10:
        return 3
    elif n_overs >= 7:
        return 2
    elif n_overs >= 5:
        return 1
    else:
        return 1


def assign_delivery_phase(overid: int, scheduled_balls: float = 120.0) -> str:
    """
    Assign delivery phase adapting dynamically to scheduled innings length.
    For standard 20 overs (120 balls):
        - Powerplay: overs 1-6
        - Middle: overs 7-15
        - Death: overs 16-20
    For shortened matches (scheduled_balls < 120):
        - Powerplay: overs 1 to get_icc_pp_overs(n_overs)
        - Death: final max(1, round(n_overs * 0.25)) overs
        - Middle: overs between Powerplay and Death
    """
    n_overs = int(round(scheduled_balls / 6.0))
    if n_overs >= 20:
        if overid <= 6:
            return 'powerplay'
        elif overid <= 15:
            return 'middle'
        else:
            return 'death'
            
    pp_end = get_icc_pp_overs(n_overs)
    death_len = max(1, int(round(n_overs * 0.25)))
    death_start = n_overs - death_len + 1
    
    if overid <= pp_end:
        return 'powerplay'
    elif overid >= death_start:
        return 'death'
    else:
        return 'middle'


def determine_player_roles(
    bbb_df: pd.DataFrame,
    min_bowler_legal_balls: int = MIN_BOWLER_LEGAL_BALLS_FOR_ROLE
) -> Tuple[Dict[int, str], Dict[int, str]]:
    """
    Determine batter and bowler roles empirically based on ball-by-ball actions.
    
    Batter roles:
        - Top Order (batting order mode <= 3)
        - Middle Order (batting order mode 4-5)
        - Finisher (batting order mode 6-8)
        - Lower/Tail (batting order mode 9+)
        
    Bowler roles (DEF-14 resolution):
        - Low sample (< min_bowler_legal_balls): 'Provisional'
        - High single-phase dominance (>= 60% in a phase):
            * Powerplay Specialist (>= 60% in PP, or >= 45% with < 25% in Death)
            * Middle Specialist (>= 60% in Mid, or >= 50% with < 30% in PP and < 25% in Death)
            * Death Specialist (>= 50% in Death, or >= 35% with < 25% in PP)
        - Multi-Phase:
            * Balanced across Powerplay and Death (PP >= 25% and Death >= 25%, e.g. Bumrah, Cummins, Curran)
            * Balanced across Powerplay and Middle (PP >= 35% and Mid >= 35%, e.g. Theekshana, Hardik Pandya)
            * Distributed across all three phases (each >= 20%)
    """
    # Batter roles
    batter_orders = bbb_df.groupby('striker_id')['batting_order'].agg(
        lambda x: x.mode().iloc[0] if len(x.mode()) > 0 else x.median()
    ).to_dict()
    
    batter_roles = {}
    for pid, order in batter_orders.items():
        if order <= 3:
            batter_roles[pid] = "Top Order"
        elif order <= 5:
            batter_roles[pid] = "Middle Order"
        elif order <= 8:
            batter_roles[pid] = "Finisher"
        else:
            batter_roles[pid] = "Lower/Tail"
            
    # Bowler roles
    legal_bowler_df = bbb_df[bbb_df['is_legal']]
    bowler_phase_counts = legal_bowler_df.groupby(['bowler_id', 'phase']).size().unstack(fill_value=0)
    total_balls = bowler_phase_counts.sum(axis=1)
    
    bowler_roles = {}
    for pid, row in bowler_phase_counts.iterrows():
        tot = total_balls.loc[pid]
        if tot < min_bowler_legal_balls:
            bowler_roles[pid] = "Provisional"
            continue
            
        pp_pct = row.get('powerplay', 0) / tot
        mid_pct = row.get('middle', 0) / tot
        death_pct = row.get('death', 0) / tot
        
        # 1. Pure Dominant Specialist (Extreme single-phase focus >= 60%)
        if pp_pct >= 0.60:
            bowler_roles[pid] = "Powerplay Specialist"
        elif mid_pct >= 0.60:
            bowler_roles[pid] = "Middle Specialist"
        elif death_pct >= 0.50:
            bowler_roles[pid] = "Death Specialist"
        # 2. Multi-Phase Bowlers (Substantial distribution across multiple phases)
        # (a) Both early (PP) and late (Death) presence (e.g. Bumrah, Curran, Holder, Cummins, Arshdeep)
        elif pp_pct >= 0.25 and death_pct >= 0.25:
            bowler_roles[pid] = "Multi-Phase"
        # (b) Both PP and Middle presence (e.g. Theekshana, Hardik, Akeal Hosein)
        elif pp_pct >= 0.35 and mid_pct >= 0.35:
            bowler_roles[pid] = "Multi-Phase"
        # (c) Well-spread across all three phases (e.g. >= 20% in each)
        elif pp_pct >= 0.20 and mid_pct >= 0.20 and death_pct >= 0.20:
            bowler_roles[pid] = "Multi-Phase"
        # 3. Phase Specialists (Moderate single-phase concentration)
        elif death_pct >= 0.35 and pp_pct < 0.25:
            bowler_roles[pid] = "Death Specialist"
        elif pp_pct >= 0.45 and death_pct < 0.25:
            bowler_roles[pid] = "Powerplay Specialist"
        elif mid_pct >= 0.50 and pp_pct < 0.30 and death_pct < 0.25:
            bowler_roles[pid] = "Middle Specialist"
        elif death_pct >= 0.35:
            bowler_roles[pid] = "Death Specialist"
        elif pp_pct >= 0.40:
            bowler_roles[pid] = "Powerplay Specialist"
        elif mid_pct >= 0.50:
            bowler_roles[pid] = "Middle Specialist"
        else:
            bowler_roles[pid] = "Multi-Phase"
            
    # Guarantee 100% coverage: any bowler with 0 legal balls is explicitly Provisional
    all_bowler_ids = bbb_df['bowler_id'].dropna().unique()
    for pid in all_bowler_ids:
        if pid not in bowler_roles:
            bowler_roles[pid] = "Provisional"
            
    return batter_roles, bowler_roles


def _reconstruct_delivery_features(
    df: pd.DataFrame,
    matches_meta: pd.DataFrame,
    scheduled_map: Dict[Tuple[int, int], Tuple[float, bool]]
) -> pd.DataFrame:
    """Helper to reconstruct delivery features and continuous match-state trajectories."""
    df = df.copy()
    if 'comp_id' not in df.columns or 'match_date' not in df.columns:
        df = df.merge(matches_meta, on='match_id', how='left')
    
    # Chronology & Sorting
    df['match_date'] = pd.to_datetime(df['match_date'])
    df = df.sort_values(
        by=['match_date', 'match_id', 'innings', 'overid', 'over_ball_num', 'innings_ball_num']
    ).reset_index(drop=True)
    
    # Delivery Legality
    df['is_illegal'] = df['extras_type'].isin(['wide', 'Overstep', 'other'])
    df['is_legal'] = ~df['is_illegal']
    
    # Extras & Runs Accounting
    df['runs'] = df['runs'].fillna(0).astype(int)
    df['extras1_runs'] = df['extras1_runs'].fillna(0).astype(int)
    df['extras_2_runs'] = df['extras_2_runs'].fillna(0).astype(int)
    
    # Total runs contributed to team score on delivery
    df['total_delivery_runs'] = (
        df['runs'] + df['extras1_runs'] + df['extras_2_runs']
    )
    
    # Batter metrics
    df['batter_runs'] = df['runs']
    df['batter_balls_faced'] = (df['extras_type'] != 'wide').astype(int)
    df['is_batter_out'] = (
        df['is_wicket'] & (df['dismissed_player_id'] == df['striker_id'])
    )
    
    # Bowler metrics
    bowler_wkt_types = ['Caught', 'Bowled', 'LBW', 'Stump', 'Hit Wicket']
    df['is_bowler_wicket'] = (
        df['is_wicket'] & df['dismissal_type'].isin(bowler_wkt_types)
    )
    
    def calc_bowler_runs(row):
        et = row['extras_type']
        if et == 'wide':
            return row['extras1_runs'] + row['extras_2_runs']
        elif et in ['Overstep', 'other']:
            return row['runs'] + row['extras1_runs']
        elif et in ['byes', 'legbyes', 'Penalty']:
            return 0
        else:
            return row['runs']
            
    df['bowler_runs_conceded'] = df.apply(calc_bowler_runs, axis=1)
    
    # Dynamic Scheduled Legal Balls Calculation (DEF-04 resolution)
    sched_tuples = [
        scheduled_map.get((m, inn), (120.0, False))
        for m, inn in zip(df['match_id'], df['innings'])
    ]
    df['scheduled_balls'] = [st[0] for st in sched_tuples]
    df['is_scheduled_balls_uncertain'] = [st[1] for st in sched_tuples]
    
    # Proportional Phase Definition (ICC T20 Playing Conditions for Standard & Shortened Innings)
    df['phase'] = [
        assign_delivery_phase(o, s)
        for o, s in zip(df['overid'], df['scheduled_balls'])
    ]
    
    # Cumulative Innings State (Pre-Delivery)
    df['is_wkt_int'] = df['is_wicket'].astype(int)
    df['is_legal_int'] = df['is_legal'].astype(int)
    
    # Group by match and innings to compute cumulative trajectories
    grouped = df.groupby(['match_id', 'innings'])
    df['cum_runs'] = grouped['total_delivery_runs'].cumsum()
    df['cum_wickets'] = grouped['is_wkt_int'].cumsum()
    df['cum_legal_balls'] = grouped['is_legal_int'].cumsum()
    
    # Pre-delivery state
    df['pre_runs'] = grouped['cum_runs'].shift(1).fillna(0).astype(int)
    df['pre_wickets'] = grouped['cum_wickets'].shift(1).fillna(0).astype(int)
    df['pre_legal_balls'] = grouped['cum_legal_balls'].shift(1).fillna(0).astype(int)
    
    # Dynamic balls remaining bounded by [0, scheduled_balls]
    df['balls_remaining'] = np.maximum(0, df['scheduled_balls'] - df['pre_legal_balls'])
    
    # Current Run Rate
    df['current_run_rate'] = np.where(
        df['pre_legal_balls'] > 0,
        (df['pre_runs'] / df['pre_legal_balls']) * 6.0,
        0.0
    )
    
    # 2nd Innings Target and Chase Dynamics (with DLS / revised target handling)
    inn1_totals = df[df['innings'] == 1].groupby('match_id')['total_delivery_runs'].sum().to_dict()
    df['inn1_total'] = df['match_id'].map(inn1_totals)
    
    rev_target_col = df['revised_target'] if 'revised_target' in df.columns else pd.Series(np.nan, index=df.index)
    df['target'] = np.where(
        df['innings'] == 2,
        np.where(
            rev_target_col.notna() & (rev_target_col > 0),
            rev_target_col,
            df['inn1_total'] + 1
        ),
        np.nan
    )
    df['runs_required'] = np.where(
        df['innings'] == 2,
        np.maximum(0, df['target'] - df['pre_runs']),
        np.nan
    )
    df['required_run_rate'] = np.where(
        (df['innings'] == 2) & (df['balls_remaining'] > 0),
        (df['runs_required'] / df['balls_remaining']) * 6.0,
        np.where(
            df['innings'] == 2,
            np.where(df['runs_required'] > 0, 36.0, 0.0),
            np.nan
        )
    )
    
    # Resource State
    df['resource_state'] = [
        assign_resource_state(p, w) for p, w in zip(df['phase'], df['pre_wickets'])
    ]
    
    # Competition Tier
    df['comp_tier'] = df['comp_name'].apply(classify_competition_tier)
    df['year'] = df['match_date'].dt.year
    df['is_burnin'] = df['year'] <= 2022
    
    return df


def reconstruct_match_state(
    bbb_df: pd.DataFrame,
    matches_df: pd.DataFrame,
    competitions_df: pd.DataFrame,
    excluded_match_ids: List[int],
    return_supplementary: bool = False,
    exclusion_ledger_df: Optional[pd.DataFrame] = None
) -> Tuple[Any, ...]:
    """
    Main state reconstruction engine:
    1. Filter out excluded matches for Primary Population (Policy A: 826 matches, 195,210 deliveries).
    2. Isolate super overs (innings > 2) for supplementary analysis.
    3. Calculate legal deliveries, extra runs, credited wickets.
    4. Compute dynamic scheduled innings length and continuous match state (pre_score, pre_wickets, pre_balls, RRR).
    5. Merge metadata (competition, venue, date, tier, revised target).
    6. Assign resource states and player roles (calibrated strictly on primary population).
    7. Reconstruct supplementary match trajectories (41 matches, 5,751 deliveries) without baseline contamination.
    """
    # Merge match metadata (including revised overs and targets)
    meta_cols = ['match_id', 'comp_id', 'match_date', 'venue_id', 'venue_country', 'knock_out', 'win_team_id', 'result']
    for opt_col in ['first_inn_revised_overs', 'second_inn_revised_overs', 'revised_target']:
        if opt_col in matches_df.columns:
            meta_cols.append(opt_col)
    matches_meta = matches_df[meta_cols].copy()
    matches_meta = matches_meta.merge(competitions_df[['comp_id', 'comp_name', 'season', 'match_format']], on='comp_id', how='left')
    
    # Compute scheduled balls mapping across all matches
    scheduled_map = compute_scheduled_innings_balls(bbb_df, matches_df)
    
    # 1. Primary Population (innings 1 & 2 in non-excluded matches)
    primary_raw = bbb_df[(~bbb_df['match_id'].isin(excluded_match_ids)) & (bbb_df['innings'].isin([1, 2]))].copy()
    if len(primary_raw) > 0:
        primary_bbb = _reconstruct_delivery_features(primary_raw, matches_meta, scheduled_map)
        batter_roles, bowler_roles = determine_player_roles(primary_bbb)
        primary_bbb['batter_role'] = primary_bbb['striker_id'].map(batter_roles).fillna('Middle Order')
        primary_bbb['bowler_role'] = primary_bbb['bowler_id'].map(bowler_roles).fillna('Provisional')
    else:
        primary_bbb = pd.DataFrame()
        batter_roles, bowler_roles = {}, {}
        
    primary_bbb['is_primary'] = True
    primary_bbb['is_supplementary'] = False
    primary_bbb['exclusion_reason'] = None
    
    # 2. Super Overs Processing (innings > 2)
    super_overs_raw = bbb_df[bbb_df['innings'] > 2].copy()
    if len(super_overs_raw) > 0:
        super_overs_df = super_overs_raw.copy()
        super_overs_df['scheduled_balls'] = 6.0
        super_overs_df['is_scheduled_balls_uncertain'] = False
        super_overs_df['is_illegal'] = super_overs_df['extras_type'].isin(['wide', 'Overstep', 'other'])
        super_overs_df['is_legal'] = ~super_overs_df['is_illegal']
        super_overs_df['is_legal_int'] = super_overs_df['is_legal'].astype(int)
        so_grp = super_overs_df.groupby(['match_id', 'innings'])
        super_overs_df['cum_legal_balls'] = so_grp['is_legal_int'].cumsum()
        super_overs_df['pre_legal_balls'] = so_grp['cum_legal_balls'].shift(1).fillna(0).astype(int)
        super_overs_df['balls_remaining'] = np.maximum(0, 6.0 - super_overs_df['pre_legal_balls'])
        super_overs_df['is_primary'] = False
        super_overs_df['is_supplementary'] = False
        super_overs_df['is_super_over'] = True
        super_overs_df['exclusion_reason'] = 'Super Over (excluded from primary CRPI)'
    else:
        super_overs_df = pd.DataFrame()
        
    # 3. Supplementary Matches Processing (innings 1 & 2 in excluded matches that have delivery records)
    supp_raw = bbb_df[(bbb_df['match_id'].isin(excluded_match_ids)) & (bbb_df['innings'].isin([1, 2]))].copy()
    if len(supp_raw) > 0:
        supplementary_bbb = _reconstruct_delivery_features(supp_raw, matches_meta, scheduled_map)
        supplementary_bbb['batter_role'] = supplementary_bbb['striker_id'].map(batter_roles).fillna('Middle Order')
        supplementary_bbb['bowler_role'] = supplementary_bbb['bowler_id'].map(bowler_roles).fillna('Provisional')
        supplementary_bbb['is_primary'] = False
        supplementary_bbb['is_supplementary'] = True
        
        # Map exclusion reason
        if exclusion_ledger_df is not None and 'reason' in exclusion_ledger_df.columns:
            reason_map = exclusion_ledger_df.set_index('match_id')['reason'].to_dict()
            supplementary_bbb['exclusion_reason'] = supplementary_bbb['match_id'].map(reason_map).fillna('Supplementary match')
        else:
            supplementary_bbb['exclusion_reason'] = 'Supplementary shortened or DLS match'
    else:
        supplementary_bbb = pd.DataFrame()
        
    if return_supplementary:
        return primary_bbb, supplementary_bbb, super_overs_df
    return primary_bbb, super_overs_df
