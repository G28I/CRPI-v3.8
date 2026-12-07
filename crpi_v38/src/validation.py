"""
crpi_v38/src/validation.py
Validation Suite for CRPI v3.8: Temporal Backtesting, Parameter Sensitivity, and Match-Level Bootstrap.
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.
"""

import pandas as pd
import numpy as np
from scipy.stats import spearmanr, kendalltau
from typing import Dict, List, Tuple, Any
import logging

from .config import (
    DEFAULT_WEIGHTS,
    SENSITIVITY_WEIGHTS_GRID,
    PRESSURE_SENSITIVITY_THRESHOLDS,
    SMOOTHING_K_GRID,
    RANDOM_SEED,
)
from .crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from .pressure_engine import normalize_pressure_expanding, build_hierarchical_lookups

logger = logging.getLogger(__name__)


def run_temporal_backtest(
    df: pd.DataFrame
) -> Dict[str, Any]:
    """
    Temporal Backtesting:
    Train/Burn-in on 2022-2024, evaluate out-of-time stability in 2025-2026.
    Evaluates rank correlation (Spearman rho, Kendall tau) between the two periods.
    """
    logger.info("Running Temporal Backtest (2022-2024 vs 2025-2026)...")
    
    df_early = df[df['year'] <= 2024].copy()
    df_late = df[df['year'] >= 2025].copy()
    
    # Calculate for early period
    bat_early = calculate_batting_crpi(df_early, min_balls_qualify=50, min_matches_qualify=5)
    bowl_early = calculate_bowling_crpi(df_early, min_balls_qualify=50, min_matches_qualify=5)
    
    # Calculate for late period
    bat_late = calculate_batting_crpi(df_late, min_balls_qualify=30, min_matches_qualify=3)
    bowl_late = calculate_bowling_crpi(df_late, min_balls_qualify=30, min_matches_qualify=3)
    
    # Correlate overlapping players
    bat_merged = bat_early[['player_id', 'crpi_final']].merge(
        bat_late[['player_id', 'crpi_final']], on='player_id', suffixes=('_early', '_late')
    )
    bowl_merged = bowl_early[['player_id', 'crpi_final']].merge(
        bowl_late[['player_id', 'crpi_final']], on='player_id', suffixes=('_early', '_late')
    )
    
    bat_rho, bat_p = spearmanr(bat_merged['crpi_final_early'], bat_merged['crpi_final_late'])
    bat_tau, _ = kendalltau(bat_merged['crpi_final_early'], bat_merged['crpi_final_late'])
    
    bowl_rho, bowl_p = spearmanr(bowl_merged['crpi_final_early'], bowl_merged['crpi_final_late'])
    bowl_tau, _ = kendalltau(bowl_merged['crpi_final_early'], bowl_merged['crpi_final_late'])
    
    results = {
        'batting': {
            'n_overlapping': len(bat_merged),
            'spearman_rho': float(bat_rho),
            'spearman_p': float(bat_p),
            'kendall_tau': float(bat_tau)
        },
        'bowling': {
            'n_overlapping': len(bowl_merged),
            'spearman_rho': float(bowl_rho),
            'spearman_p': float(bowl_p),
            'kendall_tau': float(bowl_tau)
        }
    }
    return results


def run_sensitivity_grid(
    base_df: pd.DataFrame,
    base_batters: pd.DataFrame,
    base_bowlers: pd.DataFrame
) -> pd.DataFrame:
    """
    Run comprehensive sensitivity grid:
    1. Pressure threshold variations: [65%, 70%, 75%, 80%]
    2. Lookup smoothing variations: k in [15, 30, 60]
    3. Weight variations: [60/20/20, 50/25/25, 70/15/15, 55/30/15]
    4. Emerging exclusion: with vs without emerging competitions
    5. 2022 Burn-in exclusion: evaluated on 2023-2026 only
    """
    logger.info("Running Parameter Sensitivity Grid...")
    records = []
    
    base_bat_top10 = set(base_batters[base_batters['is_qualified']].head(10)['player_id'])
    base_bowl_top10 = set(base_bowlers[base_bowlers['is_qualified']].head(10)['player_id'])
    
    # 1. Weight variations
    for idx, w in enumerate(SENSITIVITY_WEIGHTS_GRID):
        w_label = f"Weights: {int(w['impact']*100)}/{int(w['resilience']*100)}/{int(w['repeatability_mad']*100)}"
        bat_var = calculate_batting_crpi(base_df, weights=w)
        bowl_var = calculate_bowling_crpi(base_df, weights=w)
        
        # Rank correlation against baseline qualified
        bat_m = base_batters[base_batters['is_qualified']].merge(bat_var[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        bowl_m = base_bowlers[base_bowlers['is_qualified']].merge(bowl_var[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        
        bat_rho, _ = spearmanr(bat_m['crpi_final_base'], bat_m['crpi_final_var'])
        bowl_rho, _ = spearmanr(bowl_m['crpi_final_base'], bowl_m['crpi_final_var'])
        
        var_bat_top10 = set(bat_var[bat_var['is_qualified']].head(10)['player_id'])
        var_bowl_top10 = set(bowl_var[bowl_var['is_qualified']].head(10)['player_id'])
        
        records.append({
            'experiment_type': 'Weight Variation',
            'parameter_name': 'Component Weights',
            'parameter_value': w_label,
            'batting_spearman_rho': float(bat_rho),
            'bowling_spearman_rho': float(bowl_rho),
            'batting_top10_overlap': len(base_bat_top10.intersection(var_bat_top10)),
            'bowling_top10_overlap': len(base_bowl_top10.intersection(var_bowl_top10)),
        })
        
    # 2. Pressure Threshold Variations
    for thresh in PRESSURE_SENSITIVITY_THRESHOLDS:
        if thresh == 70.0:
            continue
        p_label = f"Pressure Threshold: {thresh}%"
        df_thresh = normalize_pressure_expanding(base_df, threshold=thresh)
        bat_var = calculate_batting_crpi(df_thresh)
        bowl_var = calculate_bowling_crpi(df_thresh)
        
        bat_m = base_batters[base_batters['is_qualified']].merge(bat_var[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        bowl_m = base_bowlers[base_bowlers['is_qualified']].merge(bowl_var[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        
        bat_rho, _ = spearmanr(bat_m['crpi_final_base'], bat_m['crpi_final_var'])
        bowl_rho, _ = spearmanr(bowl_m['crpi_final_base'], bowl_m['crpi_final_var'])
        
        var_bat_top10 = set(bat_var[bat_var['is_qualified']].head(10)['player_id'])
        var_bowl_top10 = set(bowl_var[bowl_var['is_qualified']].head(10)['player_id'])
        
        records.append({
            'experiment_type': 'Pressure Threshold',
            'parameter_name': 'Percentile Cutoff',
            'parameter_value': p_label,
            'batting_spearman_rho': float(bat_rho),
            'bowling_spearman_rho': float(bowl_rho),
            'batting_top10_overlap': len(base_bat_top10.intersection(var_bat_top10)),
            'bowling_top10_overlap': len(base_bowl_top10.intersection(var_bowl_top10)),
        })
        
    # 3. Lookup Smoothing Parameter k
    for k in SMOOTHING_K_GRID:
        if k == 30:
            continue
        k_label = f"Lookup Smoothing k={k}"
        df_k = build_hierarchical_lookups(base_df, smoothing_k=k)
        bat_var = calculate_batting_crpi(df_k)
        bowl_var = calculate_bowling_crpi(df_k)
        
        bat_m = base_batters[base_batters['is_qualified']].merge(bat_var[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        bowl_m = base_bowlers[base_bowlers['is_qualified']].merge(bowl_var[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
        
        bat_rho, _ = spearmanr(bat_m['crpi_final_base'], bat_m['crpi_final_var'])
        bowl_rho, _ = spearmanr(bowl_m['crpi_final_base'], bowl_m['crpi_final_var'])
        
        var_bat_top10 = set(bat_var[bat_var['is_qualified']].head(10)['player_id'])
        var_bowl_top10 = set(bowl_var[bowl_var['is_qualified']].head(10)['player_id'])
        
        records.append({
            'experiment_type': 'Lookup Smoothing',
            'parameter_name': 'k Deliveries',
            'parameter_value': k_label,
            'batting_spearman_rho': float(bat_rho),
            'bowling_spearman_rho': float(bowl_rho),
            'batting_top10_overlap': len(base_bat_top10.intersection(var_bat_top10)),
            'bowling_top10_overlap': len(base_bowl_top10.intersection(var_bowl_top10)),
        })
        
    # 4. Emerging Competition Exclusion
    df_no_emerging = base_df[base_df['comp_tier'] != 'Emerging'].copy()
    bat_no_em = calculate_batting_crpi(df_no_emerging)
    bowl_no_em = calculate_bowling_crpi(df_no_emerging)
    
    bat_m = base_batters[base_batters['is_qualified']].merge(bat_no_em[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
    bowl_m = base_bowlers[base_bowlers['is_qualified']].merge(bowl_no_em[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
    
    bat_rho, _ = spearmanr(bat_m['crpi_final_base'], bat_m['crpi_final_var'])
    bowl_rho, _ = spearmanr(bowl_m['crpi_final_base'], bowl_m['crpi_final_var'])
    
    records.append({
        'experiment_type': 'Tournament Scope',
        'parameter_name': 'Emerging Included',
        'parameter_value': 'Excluded (IPL + T20I Only)',
        'batting_spearman_rho': float(bat_rho),
        'bowling_spearman_rho': float(bowl_rho),
        'batting_top10_overlap': len(base_bat_top10.intersection(set(bat_no_em[bat_no_em['is_qualified']].head(10)['player_id']))),
        'bowling_top10_overlap': len(base_bowl_top10.intersection(set(bowl_no_em[bowl_no_em['is_qualified']].head(10)['player_id']))),
    })
    
    # 5. 2022 Burn-in Exclusion from Evaluation
    df_post_burnin = base_df[base_df['year'] > 2022].copy()
    bat_post = calculate_batting_crpi(df_post_burnin, min_balls_qualify=80, min_matches_qualify=7)
    bowl_post = calculate_bowling_crpi(df_post_burnin, min_balls_qualify=80, min_matches_qualify=7)
    
    bat_m = base_batters[base_batters['is_qualified']].merge(bat_post[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
    bowl_m = base_bowlers[base_bowlers['is_qualified']].merge(bowl_post[['player_id', 'crpi_final']], on='player_id', suffixes=('_base', '_var'))
    
    bat_rho, _ = spearmanr(bat_m['crpi_final_base'], bat_m['crpi_final_var'])
    bowl_rho, _ = spearmanr(bowl_m['crpi_final_base'], bowl_m['crpi_final_var'])
    
    records.append({
        'experiment_type': 'Chronology',
        'parameter_name': 'Burn-in 2022 Scope',
        'parameter_value': 'Excluded (2023-2026 Performance Only)',
        'batting_spearman_rho': float(bat_rho),
        'bowling_spearman_rho': float(bowl_rho),
        'batting_top10_overlap': len(base_bat_top10.intersection(set(bat_post[bat_post['is_qualified']].head(10)['player_id']))),
        'bowling_top10_overlap': len(base_bowl_top10.intersection(set(bowl_post[bowl_post['is_qualified']].head(10)['player_id']))),
    })
    
    return pd.DataFrame(records)


def run_match_level_bootstrap(
    df: pd.DataFrame,
    base_batters: pd.DataFrame,
    base_bowlers: pd.DataFrame,
    n_iterations: int = 100
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Perform match-level block bootstrap (sampling matches with replacement)
    to estimate rank stability, standard error, and 90% confidence intervals.
    """
    logger.info(f"Running Match-Level Bootstrap ({n_iterations} iterations)...")
    np.random.seed(RANDOM_SEED)
    
    unique_matches = df['match_id'].unique()
    n_matches = len(unique_matches)
    
    top10_bat_ids = base_batters[base_batters['is_qualified']].head(10)['player_id'].tolist()
    top10_bowl_ids = base_bowlers[base_bowlers['is_qualified']].head(10)['player_id'].tolist()
    
    bat_rank_samples = {pid: [] for pid in top10_bat_ids}
    bowl_rank_samples = {pid: [] for pid in top10_bowl_ids}
    
    # Pre-index deliveries by match_id for fast bootstrapping
    match_dict = {mid: g for mid, g in df.groupby('match_id')}
    
    for i in range(n_iterations):
        sampled_mids = np.random.choice(unique_matches, size=n_matches, replace=True)
        # Assemble bootstrap dataframe
        boot_df = pd.concat([match_dict[mid] for mid in sampled_mids], ignore_index=True)
        
        # Calculate rankings
        b_res = calculate_batting_crpi(boot_df, min_balls_qualify=80, min_matches_qualify=7)
        w_res = calculate_bowling_crpi(boot_df, min_balls_qualify=80, min_matches_qualify=7)
        
        # Extract ranks for top 10
        b_qual = b_res[b_res['is_qualified']].reset_index(drop=True)
        b_qual['rank'] = range(1, len(b_qual) + 1)
        b_rank_map = dict(zip(b_qual['player_id'], b_qual['rank']))
        
        w_qual = w_res[w_res['is_qualified']].reset_index(drop=True)
        w_qual['rank'] = range(1, len(w_qual) + 1)
        w_rank_map = dict(zip(w_qual['player_id'], w_qual['rank']))
        
        for pid in top10_bat_ids:
            bat_rank_samples[pid].append(b_rank_map.get(pid, len(b_qual) + 1))
            
        for pid in top10_bowl_ids:
            bowl_rank_samples[pid].append(w_rank_map.get(pid, len(w_qual) + 1))
            
    # Compile bootstrap statistics
    bat_boot_records = []
    for pid in top10_bat_ids:
        ranks = np.array(bat_rank_samples[pid])
        pname = base_batters[base_batters['player_id'] == pid]['player_name'].iloc[0]
        base_rk = base_batters[base_batters['player_id'] == pid]['qualified_rank'].iloc[0]
        bat_boot_records.append({
            'player_id': pid,
            'player_name': pname,
            'base_rank': base_rk,
            'mean_rank': float(np.mean(ranks)),
            'std_rank': float(np.std(ranks)),
            'p05_rank': float(np.percentile(ranks, 5)),
            'p95_rank': float(np.percentile(ranks, 95)),
            'top10_probability': float(np.mean(ranks <= 10))
        })
        
    bowl_boot_records = []
    for pid in top10_bowl_ids:
        ranks = np.array(bowl_rank_samples[pid])
        pname = base_bowlers[base_bowlers['player_id'] == pid]['player_name'].iloc[0]
        base_rk = base_bowlers[base_bowlers['player_id'] == pid]['qualified_rank'].iloc[0]
        bowl_boot_records.append({
            'player_id': pid,
            'player_name': pname,
            'base_rank': base_rk,
            'mean_rank': float(np.mean(ranks)),
            'std_rank': float(np.std(ranks)),
            'p05_rank': float(np.percentile(ranks, 5)),
            'p95_rank': float(np.percentile(ranks, 95)),
            'top10_probability': float(np.mean(ranks <= 10))
        })
        
    return pd.DataFrame(bat_boot_records), pd.DataFrame(bowl_boot_records)
