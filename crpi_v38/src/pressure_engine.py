"""
crpi_v38/src/pressure_engine.py
Dynamic Par, Chase Difficulty, Percentile Normalization, and Hierarchical Lookups for CRPI v3.8.
"""

import pandas as pd
import numpy as np
from typing import Dict, Tuple, List, Optional
import logging

from .config import (
    DEFAULT_SMOOTHING_K,
    PRESSURE_PERCENTILE_DEFAULT,
    BURN_IN_YEAR,
)

logger = logging.getLogger(__name__)


def compute_dynamic_par_and_chase(df: pd.DataFrame) -> pd.DataFrame:
    """
    Compute raw task difficulty for 1st innings (dynamic par deficit)
    and 2nd innings (chase difficulty index).
    Strictly uses expanding historical windows to prevent lookahead bias.
    """
    df = df.copy()
    
    # 1. First Innings Baseline Par
    # Historical venue par score (or tier par if venue not sufficiently populated)
    # Calibrated on expanding history
    venue_tier_par = df[df['innings'] == 1].groupby(['comp_tier', 'venue_id'])['total_delivery_runs'].sum()
    match_totals = df[df['innings'] == 1].groupby(['match_id', 'comp_tier', 'venue_id', 'year'])['total_delivery_runs'].sum().reset_index()
    
    # Baseline expected remaining runs table by (resource_state, balls_remaining_bin)
    # pre-calculated on 2022 burn-in data (isolated to primary matches if flagged)
    if 'is_primary' in df.columns:
        burnin_inn1 = df[(df['innings'] == 1) & (df['is_burnin']) & (df['is_primary'])].copy()
    else:
        burnin_inn1 = df[(df['innings'] == 1) & (df['is_burnin'])].copy()
    burnin_inn1['remaining_runs'] = burnin_inn1['inn1_total'] - burnin_inn1['pre_runs']
    burnin_inn1['balls_bin'] = (burnin_inn1['balls_remaining'] // 12) * 12
    
    exp_rem_table = burnin_inn1.groupby(['resource_state', 'balls_bin'])['remaining_runs'].mean().to_dict()
    global_rem_table = burnin_inn1.groupby('balls_bin')['remaining_runs'].mean().to_dict()
    
    # Benchmark expected run rate for chase (ERR)
    err_benchmark = {
        ('powerplay', 'normal'): 7.6,
        ('powerplay', 'warning'): 6.8,
        ('powerplay', 'critical'): 5.5,
        ('middle', 'normal'): 8.2,
        ('middle', 'warning'): 7.4,
        ('middle', 'critical'): 6.2,
        ('death', 'normal'): 10.4,
        ('death', 'warning'): 9.2,
        ('death', 'critical'): 7.8,
    }
    
    # Calculate Innings 1 Raw Pressure
    # Projected final score = pre_runs + exp_remaining
    df['balls_bin'] = (df['balls_remaining'] // 12) * 12
    
    # Vectorized remaining runs lookup
    exp_rem = [
        exp_rem_table.get((rs, bb), global_rem_table.get(bb, bb * 1.3))
        for rs, bb in zip(df['resource_state'], df['balls_bin'])
    ]
    df['expected_remaining_runs'] = exp_rem
    df['projected_final_score'] = df['pre_runs'] + df['expected_remaining_runs']
    
    # Par target: default 165 for T20, 172 for IPL, 155 for Emerging
    tier_par_map = {'IPL': 172.0, 'T20I': 165.0, 'Emerging': 155.0}
    df['par_score'] = df['comp_tier'].map(tier_par_map).fillna(165.0)
    df['par_deficit'] = df['par_score'] - df['projected_final_score']
    
    # Innings 1 raw pressure:
    # Combines par deficit, wickets lost, and innings progress
    progress_factor = (120.0 - df['balls_remaining']) / 120.0
    wkt_factor = 1.0 + (df['pre_wickets'] / 8.0)
    resource_penalty = df['resource_state'].map({'normal': 0.0, 'warning': 0.5, 'critical': 1.2}).fillna(0.0)
    
    p1_raw = (
        np.maximum(0.0, df['par_deficit'] / 20.0) * wkt_factor * progress_factor +
        resource_penalty +
        0.5 * (df['pre_wickets'] / 10.0)
    )
    df['raw_pressure_inn1'] = np.where(df['innings'] == 1, p1_raw, np.nan)
    
    # Calculate Innings 2 Raw Pressure (Chase Difficulty)
    # RRR relative to ERR, scaled by wickets lost and urgency
    err_col = [
        err_benchmark.get((p, rs), 8.0)
        for p, rs in zip(df['phase'], df['resource_state'])
    ]
    df['err_benchmark'] = err_col
    
    # Pressure multiplier for chase
    rrr_ratio = np.clip(df['required_run_rate'] / df['err_benchmark'], 0.2, 5.0)
    wkt_multiplier = (1.0 + df['pre_wickets'] / 10.0) ** 1.3
    urgency_multiplier = (120.0 / np.maximum(12.0, df['balls_remaining'])) ** 0.35
    
    p2_raw = rrr_ratio * wkt_multiplier * urgency_multiplier
    df['raw_pressure_inn2'] = np.where(df['innings'] == 2, p2_raw, np.nan)
    
    return df


def normalize_pressure_expanding(
    df: pd.DataFrame,
    threshold: float = PRESSURE_PERCENTILE_DEFAULT
) -> pd.DataFrame:
    """
    Convert raw pressure into historical percentiles (0-100) independently
    for 1st and 2nd innings using expanding chronological windows.
    Matches in year 2022 use the 2022 burn-in distribution.
    Subsequent years strictly use earlier historical matches.
    """
    df = df.copy()
    df['pressure_percentile'] = np.nan
    
    # Years in dataset
    years = sorted(df['year'].unique())
    
    # Process Innings 1 and Innings 2 separately
    for inn in [1, 2]:
        raw_col = f'raw_pressure_inn{inn}'
        
        # 2022 Burn-in distribution (calibrated on primary population if column present)
        if 'is_primary' in df.columns:
            burnin_vals = df[(df['innings'] == inn) & (df['year'] <= BURN_IN_YEAR) & (df['is_primary'])][raw_col].dropna().values
        else:
            burnin_vals = df[(df['innings'] == inn) & (df['year'] <= BURN_IN_YEAR)][raw_col].dropna().values
        burnin_sorted = np.sort(burnin_vals)
        
        for y in years:
            mask = (df['innings'] == inn) & (df['year'] == y)
            if not mask.any():
                continue
                
            if y <= BURN_IN_YEAR:
                ref_sorted = burnin_sorted
            else:
                # Use all primary data strictly prior to year y
                if 'is_primary' in df.columns:
                    ref_vals = df[(df['innings'] == inn) & (df['year'] < y) & (df['is_primary'])][raw_col].dropna().values
                else:
                    ref_vals = df[(df['innings'] == inn) & (df['year'] < y)][raw_col].dropna().values
                ref_sorted = np.sort(ref_vals)
                
            # Compute empirical percentile (guard empty reference slice on sparse inputs)
            curr_vals = df.loc[mask, raw_col].values
            if len(ref_sorted) == 0:
                df.loc[mask, 'pressure_percentile'] = 50.0
            else:
                ranks = np.searchsorted(ref_sorted, curr_vals, side='right')
                pcts = (ranks / len(ref_sorted)) * 100.0
                df.loc[mask, 'pressure_percentile'] = np.clip(pcts, 0.0, 100.0)
            
    # Assign pressure classifications
    df['is_high_pressure'] = df['pressure_percentile'] >= threshold
    df['is_low_pressure'] = df['pressure_percentile'] < 30.0
    df['is_medium_pressure'] = (~df['is_high_pressure']) & (~df['is_low_pressure'])
    
    return df


def build_hierarchical_lookups(
    df: pd.DataFrame,
    smoothing_k: int = DEFAULT_SMOOTHING_K
) -> pd.DataFrame:
    """
    Construct hierarchical expected-performance tables with parent-mean smoothing.
    
    Levels:
      Level 0: Global phase baseline
      Level 1: Tier + Phase baseline
      Level 2: Tier + Innings + Phase baseline
      Level 3: Tier + Innings + Phase + Resource State baseline
      
    Decoupled Target Metrics (Phase 3 Specification):
      - expected_team_runs: Total delivery runs (runs + extras) across all deliveries
      - expected_batter_runs: Bat runs off the bat across balls faced (extras_type != 'wide')
      - expected_bowler_runs: Bowler chargeable runs across legal deliveries (is_legal == True)
      - expected_batter_out: Striker dismissal across balls faced
      - expected_bowler_wkt: Credited bowler wicket across legal deliveries
      - expected_dot: Dot ball across legal deliveries
      
    Illegal Deliveries (Wides & No-Balls):
      - expected_bowler_runs on illegal deliveries is identically 0.0 (zero positive credit).
      - bowling_prevented_runs = expected_bowler_runs - bowler_chargeable_runs.
        A 1-run wide yields 0.0 - 1.0 = -1.00 debit.
    """
    df = df.copy()
    
    # 1. Normalized Base Fields
    df['team_runs'] = df['total_delivery_runs']
    df['batter_runs'] = df['runs']
    df['is_batter_ball_faced'] = ~df['extras_type'].isin(['wide'])
    df['is_legal'] = ~df['extras_type'].isin(['wide', 'Overstep', 'other'])
    df['is_dot'] = ((df['total_delivery_runs'] == 0) & df['is_legal']).astype(int)
    df['is_batter_out_int'] = df['is_batter_out'].astype(int)
    df['is_bowler_wkt_int'] = df['is_bowler_wicket'].astype(int)
    df['bowler_chargeable_runs'] = df['bowler_runs_conceded']
    
    # 2. Metric Configurations: (output_col, source_col, ref_filter, target_filter, illegal_val, unseen_fallback)
    metric_configs = [
        ('expected_team_runs', 'team_runs', None, None, None, 1.3),
        ('expected_batter_runs', 'batter_runs', 'is_batter_ball_faced', 'is_batter_ball_faced', np.nan, 1.3),
        ('expected_bowler_runs', 'bowler_chargeable_runs', 'is_legal', 'is_legal', 0.0, 1.3),
        ('expected_batter_out', 'is_batter_out_int', 'is_batter_ball_faced', 'is_batter_ball_faced', np.nan, 0.05),
        ('expected_bowler_wkt', 'is_bowler_wkt_int', 'is_legal', 'is_legal', 0.0, 0.05),
        ('expected_dot', 'is_dot', 'is_legal', 'is_legal', 0.0, 0.30),
    ]
    
    for col_name, _, _, _, _, _ in metric_configs:
        df[col_name] = np.nan
        
    years = sorted(df['year'].unique())
    
    def _fit_lookups(ref_slice: pd.DataFrame, src_col: str, k: int, fallback: float = 1.3):
        if len(ref_slice) == 0:
            return {}, {}, {}, {}
        l0 = ref_slice.groupby('phase')[src_col].mean().to_dict()
        
        l1_grp = ref_slice.groupby(['comp_tier', 'phase'])[src_col].agg(['sum', 'count'])
        l1_parent = np.array([l0.get(p, fallback) for p in l1_grp.index.get_level_values('phase')], dtype=float)
        l1_mean = (l1_grp['sum'] + k * l1_parent) / (l1_grp['count'] + k)
        l1_dict = l1_mean.to_dict()
        
        l2_grp = ref_slice.groupby(['comp_tier', 'innings', 'phase'])[src_col].agg(['sum', 'count'])
        l2_parent = [l1_dict.get((t, p), l0.get(p, fallback)) for t, i, p in l2_grp.index]
        l2_mean = (l2_grp['sum'] + k * np.array(l2_parent)) / (l2_grp['count'] + k)
        l2_dict = l2_mean.to_dict()
        
        l3_grp = ref_slice.groupby(['comp_tier', 'innings', 'phase', 'resource_state'])[src_col].agg(['sum', 'count'])
        l3_parent = [l2_dict.get((t, i, p), l1_dict.get((t, p), l0.get(p, fallback))) for t, i, p, rs in l3_grp.index]
        l3_mean = (l3_grp['sum'] + k * np.array(l3_parent)) / (l3_grp['count'] + k)
        l3_dict = l3_mean.to_dict()
        
        return l0, l1_dict, l2_dict, l3_dict
        
    for y in years:
        mask_y = df['year'] == y
        if not mask_y.any():
            continue
            
        if y <= BURN_IN_YEAR:
            base_ref = df[df['year'] <= BURN_IN_YEAR]
        else:
            base_ref = df[df['year'] < y]
            
        # Isolate baseline lookup training strictly to Primary Population (Policy A)
        if 'is_primary' in df.columns:
            base_ref = base_ref[base_ref['is_primary']]
            
        curr_slice = df.loc[mask_y]
        
        for col_name, src_col, ref_filter, target_filter, illegal_val, fallback in metric_configs:
            if ref_filter is not None:
                ref_slice = base_ref[base_ref[ref_filter]]
            else:
                ref_slice = base_ref
                
            l0, l1_dict, l2_dict, l3_dict = _fit_lookups(ref_slice, src_col, smoothing_k, fallback=fallback)
            
            lookup_vals = [
                l3_dict.get(
                    (t, i, p, rs),
                    l2_dict.get((t, i, p), l1_dict.get((t, p), l0.get(p, fallback)))
                )
                for t, i, p, rs in zip(curr_slice['comp_tier'], curr_slice['innings'], curr_slice['phase'], curr_slice['resource_state'])
            ]
            lookup_series = pd.Series(lookup_vals, index=curr_slice.index)
            
            if target_filter is not None:
                cond = curr_slice[target_filter]
                df.loc[mask_y, col_name] = np.where(cond, lookup_series, illegal_val)
            else:
                df.loc[mask_y, col_name] = lookup_series

    # Backward compatibility alias
    df['expected_runs'] = df['expected_team_runs']
    
    # 3. Delivery Added and Prevented Values
    # Batting added runs: batter_runs - expected_batter_runs (NaN if not faced)
    df['batting_added_runs'] = np.where(
        df['is_batter_ball_faced'],
        df['batter_runs'] - df['expected_batter_runs'],
        np.nan
    )
    
    # Bowling prevented runs:
    # Model B (Approved Phase 3.3 Specification - Neutral Non-Bowler Extras):
    # - Byes, leg-byes, and penalties: 0.0 prevented runs (wicketkeeping error does not reward bowler)
    # - Other legal deliveries: expected_bowler_runs - bowler_chargeable_runs
    # - Illegal deliveries (wides, no-balls): 0.0 - bowler_chargeable_runs = -1.0 * runs
    is_non_bowler_extras = df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])
    standard_prevented = df['expected_bowler_runs'] - df['bowler_chargeable_runs']
    df['bowling_prevented_runs'] = np.where(
        is_non_bowler_extras,
        0.0,
        standard_prevented
    )
    
    return df
