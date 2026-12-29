"""
crpi_v38/src/phase5_validation_engine.py
Phase 5 Comprehensive Statistical Validation Engine.
Performs:
1. Pre-flight reconciliation (event-level exposure, clipping/ties check, scoring regeneration).
2. Four-Model empirical comparison (Models A, B, C, D across kp in [3, 5, 8, 10]).
3. 1,000-iteration stratified match-level block bootstrap (uncertainty bounds & Top-10 retention).
4. Temporal and out-of-time validation (2022 burn-in, 2023-2024 development, 2025 OOT, 2026 evaluation).
5. Parameter sensitivity grids (Pressure Q, smoothing k, resilience baselines, qualification thresholds).
6. Cross-competition calibration & 2022 burn-in sensitivity analysis.
7. Red-Team evidence synthesis for all 20 shortlisted players.
8. Generation of all validated Phase 5 CSV deliverables in outputs/phase5_experimental/.
"""

import sys
import logging
from pathlib import Path
from typing import Dict, List, Tuple, Any
import pandas as pd
import numpy as np

from .config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
    PHASE4_EXPERIMENTAL_DIR,
    PHASE5_EXPERIMENTAL_DIR,
    DEFAULT_WEIGHTS,
    PLAYER_SHRINKAGE_KP,
    TIER_MULTIPLIERS,
    MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
    MATCH_MIN_PRESSURE_BALLS_BATTER,
    MATCH_MIN_PRESSURE_BALLS_BOWLER,
    WICKET_VALUATION_RUNS,
    RANDOM_SEED,
)
from .crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from .pressure_engine import build_hierarchical_lookups
from .stat_utils import safe_spearman, safe_kendall, safe_bootstrap_interval, top_k_player_ids
from .chronological_engine import run_causal_temporal_rank_stability

logger = logging.getLogger("phase5_engine")


def _safe_top_k_overlap(
    df_a: pd.DataFrame,
    df_b: pd.DataFrame,
    score_col: str = "qualified_rank",
    k: int = 10,
    ascending: bool = True,
):
    if len(df_a) < k or len(df_b) < k:
        return np.nan
    return int(
        len(
            top_k_player_ids(df_a, score_col, k=k, ascending=ascending).intersection(
                top_k_player_ids(df_b, score_col, k=k, ascending=ascending)
            )
        )
    )


def run_preflight_reconciliation(df: pd.DataFrame) -> Dict[str, Any]:
    """
    Audit event-level exposures, verify Model B denominator integrity, and check score clipping/ties.
    """
    logger.info("Executing Pre-Flight Reconciliation...")
    hp_df = df[df['is_high_pressure']].copy()

    # Bowling event counts
    n_total_hp = len(hp_df)
    n_legal_hp = int(hp_df['is_legal'].sum())
    n_illegal_hp = n_total_hp - n_legal_hp

    is_neutral = hp_df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])
    n_byes_hp = int((hp_df['is_legal'] & is_neutral).sum())
    n_impact_hp = n_legal_hp - n_byes_hp

    # Score clipping and tie checks
    bat_df = calculate_batting_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)
    bowl_df = calculate_bowling_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)

    qb = bat_df[bat_df['is_qualified']].copy()
    qbw = bowl_df[bowl_df['is_qualified']].copy()

    bat_clipped_0 = int((qb['crpi_score'] <= 0.0).sum())
    bat_clipped_100 = int((qb['crpi_score'] >= 100.0).sum())
    bat_ties = len(qb) - int(qb['crpi_score'].nunique())

    bowl_clipped_0 = int((qbw['crpi_score'] <= 0.0).sum())
    bowl_clipped_100 = int((qbw['crpi_score'] >= 100.0).sum())
    bowl_ties = len(qbw) - int(qbw['crpi_score'].nunique())

    recon = {
        'hp_total_deliveries': n_total_hp,
        'hp_legal_deliveries': n_legal_hp,
        'hp_illegal_deliveries': n_illegal_hp,
        'hp_neutral_extras': n_byes_hp,
        'hp_direct_impact_deliveries': n_impact_hp,
        'batting_qualified_count': len(qb),
        'batting_score_min': float(qb['crpi_score'].min()),
        'batting_score_max': float(qb['crpi_score'].max()),
        'batting_clipped_0': bat_clipped_0,
        'batting_clipped_100': bat_clipped_100,
        'batting_ties': bat_ties,
        'bowling_qualified_count': len(qbw),
        'bowling_score_min': float(qbw['crpi_score'].min()),
        'bowling_score_max': float(qbw['crpi_score'].max()),
        'bowling_clipped_0': bowl_clipped_0,
        'bowling_clipped_100': bowl_clipped_100,
        'bowling_ties': bowl_ties,
    }
    return recon


def run_four_model_comparison(df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Run Models A, B, C, D across Batting and Bowling.
    Model A: Contextual baselines only; no tier multiplier; no shrinkage.
    Model B: Contextual baselines + tier multiplier; no shrinkage.
    Model C: Contextual baselines + shrinkage (kp in [3, 5, 8, 10]); no tier multiplier.
    Model D: Contextual baselines + tier multiplier + shrinkage (kp in [3, 5, 8, 10]).
    """
    logger.info("Executing Four-Model Comparison across Batting and Bowling...")

    # Compute baseline models
    bat_A = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=False)
    bat_B = calculate_batting_crpi(df, use_tier_multiplier=True, use_shrinkage=False)
    bat_C5 = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    bat_D5 = calculate_batting_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)

    bowl_A = calculate_bowling_crpi(df, use_tier_multiplier=False, use_shrinkage=False)
    bowl_B = calculate_bowling_crpi(df, use_tier_multiplier=True, use_shrinkage=False)
    bowl_C5 = calculate_bowling_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
    bowl_D5 = calculate_bowling_crpi(df, use_tier_multiplier=True, use_shrinkage=True, kp=5.0)

    # Master player level table for batting
    qb_A = bat_A[bat_A['is_qualified']][['player_id', 'player_name', 'role', 'hp_matches', 'hp_balls', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_a', 'crpi_score': 'score_model_a'})
    qb_B = bat_B[bat_B['is_qualified']][['player_id', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_b', 'crpi_score': 'score_model_b'})
    qb_C = bat_C5[bat_C5['is_qualified']][['player_id', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_c', 'crpi_score': 'score_model_c'})
    qb_D = bat_D5[bat_D5['is_qualified']][['player_id', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_d', 'crpi_score': 'score_model_d'})

    bat_comp = qb_A.merge(qb_B, on='player_id').merge(qb_C, on='player_id').merge(qb_D, on='player_id')
    bat_comp = bat_comp.sort_values('rank_model_d').reset_index(drop=True)

    # Master player level table for bowling
    qbw_A = bowl_A[bowl_A['is_qualified']][['player_id', 'player_name', 'role', 'hp_matches', 'hp_balls', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_a', 'crpi_score': 'score_model_a'})
    qbw_B = bowl_B[bowl_B['is_qualified']][['player_id', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_b', 'crpi_score': 'score_model_b'})
    qbw_C = bowl_C5[bowl_C5['is_qualified']][['player_id', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_c', 'crpi_score': 'score_model_c'})
    qbw_D = bowl_D5[bowl_D5['is_qualified']][['player_id', 'qualified_rank', 'crpi_score']].rename(columns={'qualified_rank': 'rank_model_d', 'crpi_score': 'score_model_d'})

    bowl_comp = qbw_A.merge(qbw_B, on='player_id').merge(qbw_C, on='player_id').merge(qbw_D, on='player_id')
    bowl_comp = bowl_comp.sort_values('rank_model_d').reset_index(drop=True)

    # Matrix comparison statistics
    matrix_rows = []
    for disc, cdf in [('Batting', bat_comp), ('Bowling', bowl_comp)]:
        models = [('Model A', 'rank_model_a', 'score_model_a'),
                  ('Model B', 'rank_model_b', 'score_model_b'),
                  ('Model C (kp=5)', 'rank_model_c', 'score_model_c'),
                  ('Model D (kp=5)', 'rank_model_d', 'score_model_d')]

        for m1_name, r1, s1 in models:
            for m2_name, r2, s2 in models:
                if m1_name >= m2_name:
                    continue
                sp = safe_spearman(cdf[r1], cdf[r2], min_samples=3)
                kd = safe_kendall(cdf[r1], cdf[r2], min_samples=3)
                mean_disp = float(np.mean(np.abs(cdf[r1] - cdf[r2]))) if len(cdf) > 0 else np.nan
                max_disp = int(np.max(np.abs(cdf[r1] - cdf[r2]))) if len(cdf) > 0 else 0
                if len(cdf) >= 10:
                    t10_1 = top_k_player_ids(cdf, r1, k=10, ascending=True)
                    t10_2 = top_k_player_ids(cdf, r2, k=10, ascending=True)
                    t10_overlap = len(t10_1.intersection(t10_2))
                else:
                    t10_overlap = np.nan
                mean_score_diff = float(np.mean(cdf[s1] - cdf[s2])) if len(cdf) > 0 else np.nan

                matrix_rows.append({
                    'discipline': disc,
                    'model_1': m1_name,
                    'model_2': m2_name,
                    'spearman_rho': sp['rho'],
                    'spearman_status': sp['status'],
                    'kendall_tau': kd['tau'],
                    'kendall_status': kd['status'],
                    'mean_rank_displacement': mean_disp,
                    'max_rank_displacement': max_disp,
                    'top10_overlap': t10_overlap,
                    'mean_score_diff': mean_score_diff,
                })
    matrix_df = pd.DataFrame(matrix_rows)

    # Shrinkage grid sensitivity across kp in [3, 5, 8, 10] for Models C and D
    shrink_rows = []
    kp_vals = [3.0, 5.0, 8.0, 10.0]
    for disc, calc_fn in [('Batting', calculate_batting_crpi), ('Bowling', calculate_bowling_crpi)]:
        # Model C variations
        c_models = {kp: calc_fn(df, use_tier_multiplier=False, use_shrinkage=True, kp=kp) for kp in kp_vals}
        # Model D variations
        d_models = {kp: calc_fn(df, use_tier_multiplier=True, use_shrinkage=True, kp=kp) for kp in kp_vals}

        ref_d5 = d_models[5.0]
        ref_d5_qual_df = ref_d5[ref_d5['is_qualified']].copy()
        ref_d5_qual = ref_d5_qual_df.set_index('player_id')

        for model_prefix, m_dict in [('Model C', c_models), ('Model D', d_models)]:
            for kp in kp_vals:
                curr_df = m_dict[kp]
                curr_qual_df = curr_df[curr_df['is_qualified']].copy()
                curr_qual = curr_qual_df.set_index('player_id')

                t10_overlap = _safe_top_k_overlap(ref_d5_qual_df, curr_qual_df, score_col='qualified_rank', k=10, ascending=True)
                common_pids = list(set(ref_d5_qual.index).intersection(curr_qual.index))
                sp = safe_spearman(
                    ref_d5_qual.loc[common_pids, 'qualified_rank'] if common_pids else [],
                    curr_qual.loc[common_pids, 'qualified_rank'] if common_pids else [],
                    min_samples=3,
                )
                kd = safe_kendall(
                    ref_d5_qual.loc[common_pids, 'qualified_rank'] if common_pids else [],
                    curr_qual.loc[common_pids, 'qualified_rank'] if common_pids else [],
                    min_samples=3,
                )
                mean_disp = (
                    float(np.mean(np.abs(ref_d5_qual.loc[common_pids, 'qualified_rank'] - curr_qual.loc[common_pids, 'qualified_rank'])))
                    if common_pids
                    else np.nan
                )

                shrink_rows.append({
                    'discipline': disc,
                    'model_family': model_prefix,
                    'kp': kp,
                    'qualified_players': len(curr_qual),
                    'top10_overlap_with_candidate': t10_overlap,
                    'spearman_rho_with_candidate': sp['rho'],
                    'spearman_status': sp['status'],
                    'kendall_tau_with_candidate': kd['tau'],
                    'kendall_status': kd['status'],
                    'mean_rank_displacement': mean_disp,
                })
    shrink_df = pd.DataFrame(shrink_rows)

    return bat_comp, bowl_comp, matrix_df, shrink_df


def run_stratified_match_bootstrap_1000(
    df: pd.DataFrame,
    bat_candidate: pd.DataFrame,
    bowl_candidate: pd.DataFrame,
    n_iterations: int = 1000,
    seed: int = RANDOM_SEED
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Execute 1,000 iterations of stratified match-level block bootstrap.
    Resamples independent matches with replacement within (season, comp_tier) strata.
    Performs full-pipeline recalculation in each replicate:
    - Re-aggregates balls, runs, added runs, prevented runs, match counts.
    - Recomputes match-level MAD.
    - Recomputes role-population reference parameters and standardizes Z-scores.
    - Recomputes Empirical Bayes shrinkage weights w_i = n_i / (n_i + 5).
    - Recomputes tier multipliers.
    - Re-ranks qualified players.
    """
    logger.info(f"Executing Stratified Match-Level Bootstrap ({n_iterations} iterations, seed={seed})...")
    np.random.seed(seed)

    # 1. Pre-aggregate player statistics by match
    # Batting
    b_df = df[df['striker_id'].notna()].copy()
    b_faced = b_df[b_df['is_batter_ball_faced']].copy()
    w_wkt = WICKET_VALUATION_RUNS
    exp_runs_bat = b_df['expected_batter_runs'].fillna(0.0) if 'expected_batter_runs' in b_df.columns else b_df['expected_runs']
    b_df['batting_added_delivery'] = (
        (b_df['batter_runs'] - exp_runs_bat) -
        w_wkt * (b_df['is_batter_out_int'] - b_df['expected_batter_out'])
    )

    player_bat_roles = b_df.groupby('striker_id')['batter_role'].last().to_dict()
    player_bat_names = b_df.groupby('striker_id')['striker_name'].last().to_dict()

    b_faced['role'] = b_faced['striker_id'].map(player_bat_roles).fillna('Middle Order')
    is_finisher_or_lower = b_faced['role'].isin(['Finisher', 'Lower/Tail'])
    cond_finisher = b_faced['pressure_percentile'] < 70.0 if 'pressure_percentile' in b_faced.columns else ~b_faced['is_high_pressure']
    cond_top_mid = b_faced['pressure_percentile'] < 30.0 if 'pressure_percentile' in b_faced.columns else b_faced['is_low_pressure']
    b_faced['is_resilience_base'] = np.where(is_finisher_or_lower, cond_finisher, cond_top_mid)

    # Pre-aggregate match-level records for batting
    hp_b = b_df[b_df['is_high_pressure']].copy()
    hp_faced = hp_b[hp_b['is_batter_ball_faced']].copy()

    bat_match_hp = hp_faced.groupby(['match_id', 'striker_id']).agg(
        hp_balls=('batter_balls_faced', 'sum'),
        hp_runs=('batter_runs', 'sum'),
        hp_outs=('is_batter_out_int', 'sum'),
        hp_added=('batting_added_delivery', 'sum'),
        comp_tier=('comp_tier', 'first'),
    ).reset_index()

    base_faced = b_faced[b_faced['is_resilience_base']].copy()
    bat_match_base = base_faced.groupby(['match_id', 'striker_id']).agg(
        base_balls=('batter_balls_faced', 'sum'),
        base_runs=('batter_runs', 'sum'),
    ).reset_index()

    # Bowling
    bw_df = df[df['bowler_id'].notna()].copy()
    is_neutral_extra = bw_df['extras_type'].isin(['byes', 'legbyes', 'Penalty'])
    exp_runs_bowl = bw_df['expected_bowler_runs'].fillna(0.0) if 'expected_bowler_runs' in bw_df.columns else bw_df['expected_runs']
    bw_df['bowling_prevented_delivery'] = np.where(
        is_neutral_extra,
        0.0,
        (exp_runs_bowl - bw_df['bowler_runs_conceded']) + w_wkt * (bw_df['is_bowler_wkt_int'] - bw_df['expected_bowler_wkt'])
    )
    bw_df['is_direct_impact'] = bw_df['is_legal'] & (~is_neutral_extra)
    bw_df['is_direct_impact_int'] = bw_df['is_direct_impact'].astype(int)

    player_bowl_roles = bw_df.groupby('bowler_id')['bowler_role'].last().to_dict()
    player_bowl_names = bw_df.groupby('bowler_id')['bowler_name'].last().to_dict()

    bw_legal = bw_df[bw_df['is_legal']].copy()
    bw_legal['role'] = bw_legal['bowler_id'].map(player_bowl_roles).fillna('Middle Specialist')
    is_death_spec = bw_legal['role'] == 'Death Specialist'
    cond_death = bw_legal['pressure_percentile'] < 70.0 if 'pressure_percentile' in bw_legal.columns else ~bw_legal['is_high_pressure']
    cond_other = bw_legal['pressure_percentile'] < 30.0 if 'pressure_percentile' in bw_legal.columns else bw_legal['is_low_pressure']
    bw_legal['is_resilience_base'] = np.where(is_death_spec, cond_death, cond_other)

    hp_bw = bw_df[bw_df['is_high_pressure']].copy()
    hp_bw_legal = hp_bw[hp_bw['is_legal']].copy()

    bowl_match_hp = hp_bw.groupby(['match_id', 'bowler_id']).agg(
        hp_balls=('is_legal_int', 'sum'),
        hp_impact_balls=('is_direct_impact_int', 'sum'),
        hp_runs_conceded=('bowler_runs_conceded', 'sum'),
        hp_wickets=('is_bowler_wkt_int', 'sum'),
        hp_prevented=('bowling_prevented_delivery', 'sum'),
        comp_tier=('comp_tier', 'first'),
    ).reset_index()

    base_bw_legal = bw_legal[bw_legal['is_resilience_base']].copy()
    bowl_match_base = base_bw_legal.groupby(['match_id', 'bowler_id']).agg(
        base_balls=('is_legal_int', 'sum'),
        base_runs_conceded=('bowler_runs_conceded', 'sum'),
    ).reset_index()

    # Pre-index match metadata for stratified sampling
    match_meta = df[['match_id', 'season', 'comp_tier']].drop_duplicates().set_index('match_id')
    strata_matches = {}
    for mid, row in match_meta.iterrows():
        key = (row['season'], row['comp_tier'])
        if key not in strata_matches:
            strata_matches[key] = []
        strata_matches[key].append(mid)

    # Pre-index match summaries by match_id
    bat_hp_by_match = {mid: g for mid, g in bat_match_hp.groupby('match_id')}
    bat_base_by_match = {mid: g for mid, g in bat_match_base.groupby('match_id')}
    bowl_hp_by_match = {mid: g for mid, g in bowl_match_hp.groupby('match_id')}
    bowl_base_by_match = {mid: g for mid, g in bowl_match_base.groupby('match_id')}

    # Reference qualified player IDs
    qual_bat_pids = bat_candidate[bat_candidate['is_qualified']]['player_id'].tolist()
    qual_bowl_pids = bowl_candidate[bowl_candidate['is_qualified']]['player_id'].tolist()

    bat_ranks_history = {pid: [] for pid in qual_bat_pids}
    bowl_ranks_history = {pid: [] for pid in qual_bowl_pids}
    bat_scores_history = {pid: [] for pid in qual_bat_pids}
    bowl_scores_history = {pid: [] for pid in qual_bowl_pids}

    # Run 1000 replicates
    for rep in range(n_iterations):
        # 1. Stratified match resampling
        sampled_mids = []
        for key, mids in strata_matches.items():
            draw = np.random.choice(mids, size=len(mids), replace=True)
            sampled_mids.extend(draw)

        # 2. Resample Batting
        rep_bat_hp_list = [bat_hp_by_match[m] for m in sampled_mids if m in bat_hp_by_match]
        rep_bat_base_list = [bat_base_by_match[m] for m in sampled_mids if m in bat_base_by_match]

        if rep_bat_hp_list:
            rep_bhp = pd.concat(rep_bat_hp_list, ignore_index=True)
            rep_bbase = pd.concat(rep_bat_base_list, ignore_index=True) if rep_bat_base_list else pd.DataFrame()

            # Aggregate by player
            p_bhp = rep_bhp.groupby('striker_id').agg(
                hp_balls=('hp_balls', 'sum'),
                hp_runs=('hp_runs', 'sum'),
                hp_outs=('hp_outs', 'sum'),
                hp_added=('hp_added', 'sum'),
                hp_matches=('match_id', 'count'),
                tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).fillna(0.85).sum())
            )
            p_bbase = rep_bbase.groupby('striker_id').agg(
                base_balls=('base_balls', 'sum'),
                base_runs=('base_runs', 'sum')
            ) if len(rep_bbase) > 0 else pd.DataFrame(columns=['base_balls', 'base_runs'])

            p_bat = p_bhp.join(p_bbase, how='left').fillna(0)
            p_bat['role'] = p_bat.index.map(player_bat_roles).fillna('Middle Order')

            # Metrics
            p_bat['impact_rate'] = (p_bat['hp_added'] / np.maximum(1, p_bat['hp_balls'])) * 100.0
            p_bat['hp_sr'] = (p_bat['hp_runs'] / np.maximum(1, p_bat['hp_balls'])) * 100.0
            p_bat['base_sr_raw'] = (p_bat['base_runs'] / np.maximum(1, p_bat['base_balls'])) * 100.0

            # Role baseline
            role_base_sr = (p_bat.groupby('role')['base_runs'].sum() / np.maximum(1, p_bat.groupby('role')['base_balls'].sum()) * 100.0).to_dict()
            p_bat['role_base_sr'] = p_bat['role'].map(role_base_sr).fillna(130.0)
            p_bat['base_sr_adj'] = np.where(
                p_bat['base_balls'] >= 20,
                p_bat['base_sr_raw'],
                (p_bat['base_balls'] * p_bat['base_sr_raw'] + 15.0 * p_bat['role_base_sr']) / (p_bat['base_balls'] + 15.0)
            )
            p_bat['delta_sr'] = p_bat['hp_sr'] - p_bat['base_sr_adj']
            role_delta_means = p_bat[p_bat['hp_balls'] >= 30].groupby('role')['delta_sr'].mean().to_dict()
            p_bat['role_mean_delta'] = p_bat['role'].map(role_delta_means).fillna(0.0)
            p_bat['resilience'] = p_bat['delta_sr'] - p_bat['role_mean_delta']

            # Match MAD in this replicate
            rep_bhp['m_rate'] = (rep_bhp['hp_added'] / np.maximum(1, rep_bhp['hp_balls'])) * 100.0
            rep_bhp_qual = rep_bhp[rep_bhp['hp_balls'] >= MATCH_MIN_PRESSURE_BALLS_BATTER]
            mad_dict = {}
            for pid, grp in rep_bhp_qual.groupby('striker_id'):
                vals = grp['m_rate'].values
                if len(vals) >= 3:
                    med = np.median(vals)
                    mad_dict[pid] = float(np.median(np.abs(vals - med)))

            global_med_mad = float(np.median(list(mad_dict.values()))) if len(mad_dict) > 0 else 25.0
            p_bat['mad'] = [mad_dict.get(pid, global_med_mad) for pid in p_bat.index]

            # Role standardization
            ref_pop = p_bat[p_bat['hp_balls'] >= 50]
            if len(ref_pop) < 5:
                ref_pop = p_bat
            g_imp_m, g_imp_s = float(ref_pop['impact_rate'].mean()), float(ref_pop['impact_rate'].std()) or 1.0
            g_res_m, g_res_s = float(ref_pop['resilience'].mean()), float(ref_pop['resilience'].std()) or 1.0
            g_mad_m, g_mad_s = float(ref_pop['mad'].mean()), float(ref_pop['mad'].std()) or 1.0

            z_imp = (p_bat['impact_rate'] - g_imp_m) / g_imp_s
            z_res = (p_bat['resilience'] - g_res_m) / g_res_s
            z_mad = (p_bat['mad'] - g_mad_m) / g_mad_s
            p_bat['crpi_raw'] = 0.60 * z_imp + 0.20 * z_res - 0.20 * z_mad

            # Shrinkage & Tier Multiplier
            p_bat['shrinkage_weight'] = p_bat['hp_matches'] / (p_bat['hp_matches'] + 5.0)
            p_bat['crpi_shrunk'] = p_bat['shrinkage_weight'] * p_bat['crpi_raw']
            p_bat['tier_mult'] = np.clip(p_bat['tier_mult_sum'] / np.maximum(1, p_bat['hp_balls']), 0.85, 1.00)
            p_bat['crpi_final'] = p_bat['crpi_shrunk'] * p_bat['tier_mult']
            p_bat['crpi_score'] = np.clip(50.0 + 10.0 * p_bat['crpi_final'], 0.0, 100.0)

            # Qualification & Rank
            is_qual = (p_bat['hp_balls'] >= MIN_PRESSURE_BALLS_QUALIFY_BATTER) & (p_bat['hp_matches'] >= MIN_PRESSURE_MATCHES_QUALIFY_BATTER)
            p_qual = p_bat[is_qual].sort_values('crpi_final', ascending=False)
            p_qual['rep_rank'] = range(1, len(p_qual) + 1)
            rank_map = p_qual['rep_rank'].to_dict()
            score_map = p_qual['crpi_score'].to_dict()

            n_qual_rep = len(p_qual)
            for pid in qual_bat_pids:
                if pid in rank_map:
                    bat_ranks_history[pid].append(rank_map[pid])
                    bat_scores_history[pid].append(score_map[pid])
                else:
                    bat_ranks_history[pid].append(n_qual_rep + 1)
                    bat_scores_history[pid].append(p_bat.loc[pid, 'crpi_score'] if pid in p_bat.index else 45.0)

        # 3. Resample Bowling
        rep_bowl_hp_list = [bowl_hp_by_match[m] for m in sampled_mids if m in bowl_hp_by_match]
        rep_bowl_base_list = [bowl_base_by_match[m] for m in sampled_mids if m in bowl_base_by_match]

        if rep_bowl_hp_list:
            rep_bwhp = pd.concat(rep_bowl_hp_list, ignore_index=True)
            rep_bwbase = pd.concat(rep_bowl_base_list, ignore_index=True) if rep_bowl_base_list else pd.DataFrame()

            p_bwhp = rep_bwhp.groupby('bowler_id').agg(
                hp_balls=('hp_balls', 'sum'),
                hp_impact_balls=('hp_impact_balls', 'sum'),
                hp_runs_conceded=('hp_runs_conceded', 'sum'),
                hp_wickets=('hp_wickets', 'sum'),
                hp_prevented=('hp_prevented', 'sum'),
                hp_matches=('match_id', 'count'),
                tier_mult_sum=('comp_tier', lambda s: s.map(TIER_MULTIPLIERS).fillna(0.85).sum())
            )
            p_bwbase = rep_bwbase.groupby('bowler_id').agg(
                base_balls=('base_balls', 'sum'),
                base_runs_conceded=('base_runs_conceded', 'sum')
            ) if len(rep_bwbase) > 0 else pd.DataFrame(columns=['base_balls', 'base_runs_conceded'])

            p_bowl = p_bwhp.join(p_bwbase, how='left').fillna(0)
            p_bowl['role'] = p_bowl.index.map(player_bowl_roles).fillna('Middle Specialist')

            # Metrics
            p_bowl['impact_rate'] = (p_bowl['hp_prevented'] / np.maximum(1, p_bowl['hp_impact_balls'])) * 100.0
            p_bowl['hp_econ'] = (p_bowl['hp_runs_conceded'] / np.maximum(1, p_bowl['hp_balls'])) * 6.0
            p_bowl['base_econ_raw'] = (p_bowl['base_runs_conceded'] / np.maximum(1, p_bowl['base_balls'])) * 6.0

            role_base_econ = (p_bowl.groupby('role')['base_runs_conceded'].sum() / np.maximum(1, p_bowl.groupby('role')['base_balls'].sum()) * 6.0).to_dict()
            p_bowl['role_base_econ'] = p_bowl['role'].map(role_base_econ).fillna(8.0)
            p_bowl['base_econ_adj'] = np.where(
                p_bowl['base_balls'] >= 20,
                p_bowl['base_econ_raw'],
                (p_bowl['base_balls'] * p_bowl['base_econ_raw'] + 15.0 * p_bowl['role_base_econ']) / (p_bowl['base_balls'] + 15.0)
            )
            p_bowl['delta_econ'] = p_bowl['base_econ_adj'] - p_bowl['hp_econ']
            role_delta_means_bw = p_bowl[p_bowl['hp_balls'] >= 30].groupby('role')['delta_econ'].mean().to_dict()
            p_bowl['role_mean_delta'] = p_bowl['role'].map(role_delta_means_bw).fillna(0.0)
            p_bowl['resilience'] = p_bowl['delta_econ'] - p_bowl['role_mean_delta']

            # Match MAD in this replicate
            rep_bwhp['m_rate'] = (rep_bwhp['hp_prevented'] / np.maximum(1, rep_bwhp['hp_impact_balls'])) * 100.0
            rep_bwhp_qual = rep_bwhp[rep_bwhp['hp_balls'] >= MATCH_MIN_PRESSURE_BALLS_BOWLER]
            mad_dict_bw = {}
            for pid, grp in rep_bwhp_qual.groupby('bowler_id'):
                vals = grp['m_rate'].values
                if len(vals) >= 3:
                    med = np.median(vals)
                    mad_dict_bw[pid] = float(np.median(np.abs(vals - med)))

            global_med_mad_bw = float(np.median(list(mad_dict_bw.values()))) if len(mad_dict_bw) > 0 else 25.0
            p_bowl['mad'] = [mad_dict_bw.get(pid, global_med_mad_bw) for pid in p_bowl.index]

            # Role standardization
            ref_pop_bw = p_bowl[p_bowl['hp_balls'] >= 50]
            if len(ref_pop_bw) < 5:
                ref_pop_bw = p_bowl
            g_imp_m, g_imp_s = float(ref_pop_bw['impact_rate'].mean()), float(ref_pop_bw['impact_rate'].std()) or 1.0
            g_res_m, g_res_s = float(ref_pop_bw['resilience'].mean()), float(ref_pop_bw['resilience'].std()) or 1.0
            g_mad_m, g_mad_s = float(ref_pop_bw['mad'].mean()), float(ref_pop_bw['mad'].std()) or 1.0

            z_imp = (p_bowl['impact_rate'] - g_imp_m) / g_imp_s
            z_res = (p_bowl['resilience'] - g_res_m) / g_res_s
            z_mad = (p_bowl['mad'] - g_mad_m) / g_mad_s
            p_bowl['crpi_raw'] = 0.60 * z_imp + 0.20 * z_res - 0.20 * z_mad

            p_bowl['shrinkage_weight'] = p_bowl['hp_matches'] / (p_bowl['hp_matches'] + 5.0)
            p_bowl['crpi_shrunk'] = p_bowl['shrinkage_weight'] * p_bowl['crpi_raw']
            p_bowl['tier_mult'] = np.clip(p_bowl['tier_mult_sum'] / np.maximum(1, p_bowl['hp_balls']), 0.85, 1.00)
            p_bowl['crpi_final'] = p_bowl['crpi_shrunk'] * p_bowl['tier_mult']
            p_bowl['crpi_score'] = np.clip(50.0 + 10.0 * p_bowl['crpi_final'], 0.0, 100.0)

            is_qual_bw = (p_bowl['hp_balls'] >= MIN_PRESSURE_BALLS_QUALIFY_BOWLER) & (p_bowl['hp_matches'] >= MIN_PRESSURE_MATCHES_QUALIFY_BOWLER)
            p_qual_bw = p_bowl[is_qual_bw].sort_values('crpi_final', ascending=False)
            p_qual_bw['rep_rank'] = range(1, len(p_qual_bw) + 1)
            rank_map_bw = p_qual_bw['rep_rank'].to_dict()
            score_map_bw = p_qual_bw['crpi_score'].to_dict()

            n_qual_rep_bw = len(p_qual_bw)
            for pid in qual_bowl_pids:
                if pid in rank_map_bw:
                    bowl_ranks_history[pid].append(rank_map_bw[pid])
                    bowl_scores_history[pid].append(score_map_bw[pid])
                else:
                    bowl_ranks_history[pid].append(n_qual_rep_bw + 1)
                    bowl_scores_history[pid].append(p_bowl.loc[pid, 'crpi_score'] if pid in p_bowl.index else 45.0)

    min_ci_reps = min(20, max(1, n_iterations)) if n_iterations < 20 else 20
    # Compile Batting Bootstrap Statistics
    bat_boot_records = []
    for pid in qual_bat_pids:
        ranks = np.array(bat_ranks_history[pid])
        scores = np.array(bat_scores_history[pid])
        base_row = bat_candidate[bat_candidate['player_id'] == pid].iloc[0]
        ci90 = safe_bootstrap_interval(ranks, min_valid_reps=min_ci_reps, lower_q=5, upper_q=95)
        ci95 = safe_bootstrap_interval(ranks, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
        bat_boot_records.append({
            'player_id': pid,
            'player_name': base_row['player_name'],
            'role': base_row['role'],
            'base_rank': int(base_row['qualified_rank']),
            'base_score': float(base_row['crpi_score']),
            'mean_rank': float(np.mean(ranks)),
            'median_rank': float(np.median(ranks)),
            'std_rank': float(np.std(ranks)),
            'rank_ci_90_low': ci90['low'],
            'rank_ci_90_high': ci90['high'],
            'rank_ci_95_low': ci95['low'],
            'rank_ci_95_high': ci95['high'],
            'ci_status': ci95['status'],
            'mean_score': float(np.mean(scores)),
            'std_score': float(np.std(scores)),
            'top10_retention_prob': float(np.mean(ranks <= 10)),
        })
    bat_boot_df = pd.DataFrame(bat_boot_records).sort_values('base_rank').reset_index(drop=True)

    # Compile Bowling Bootstrap Statistics
    bowl_boot_records = []
    for pid in qual_bowl_pids:
        ranks = np.array(bowl_ranks_history[pid])
        scores = np.array(bowl_scores_history[pid])
        base_row = bowl_candidate[bowl_candidate['player_id'] == pid].iloc[0]
        ci90 = safe_bootstrap_interval(ranks, min_valid_reps=min_ci_reps, lower_q=5, upper_q=95)
        ci95 = safe_bootstrap_interval(ranks, min_valid_reps=min_ci_reps, lower_q=2.5, upper_q=97.5)
        bowl_boot_records.append({
            'player_id': pid,
            'player_name': base_row['player_name'],
            'role': base_row['role'],
            'base_rank': int(base_row['qualified_rank']),
            'base_score': float(base_row['crpi_score']),
            'mean_rank': float(np.mean(ranks)),
            'median_rank': float(np.median(ranks)),
            'std_rank': float(np.std(ranks)),
            'rank_ci_90_low': ci90['low'],
            'rank_ci_90_high': ci90['high'],
            'rank_ci_95_low': ci95['low'],
            'rank_ci_95_high': ci95['high'],
            'ci_status': ci95['status'],
            'mean_score': float(np.mean(scores)),
            'std_score': float(np.std(scores)),
            'top10_retention_prob': float(np.mean(ranks <= 10)),
        })
    bowl_boot_df = pd.DataFrame(bowl_boot_records).sort_values('base_rank').reset_index(drop=True)

    # Shortlisted player uncertainty profiles (Top 10 Batters + Top 10 Bowlers)
    top_bat = bat_boot_df.head(10).copy()
    top_bat['discipline'] = 'Batting'
    top_bowl = bowl_boot_df.head(10).copy()
    top_bowl['discipline'] = 'Bowling'
    profiles_df = pd.concat([top_bat, top_bowl], ignore_index=True)

    return bat_boot_df, bowl_boot_df, profiles_df


def run_causal_temporal_oot_validation(
    raw_state_df: pd.DataFrame,
    early_cutoff: int = 2024,
    use_tier_multiplier: bool = False,
) -> pd.DataFrame:
    """
    Authoritative causal temporal calibration & out-of-time rank-stability evaluation (P7-R11).
    Fits expected baselines, pressure thresholds, tactical roles, and CRPI parameters
    strictly inside each historical window prior to evaluating future target deliveries.
    """
    logger.info("Executing Causal Temporal Calibration & OOT Rank Stability...")
    return run_causal_temporal_rank_stability(
        raw_state_df=raw_state_df,
        early_cutoff=early_cutoff,
        use_tier_multiplier=use_tier_multiplier,
    )


def run_temporal_and_oot_validation(
    df: pd.DataFrame,
    allow_legacy_contaminated_reproduction: bool = False,
) -> pd.DataFrame:
    """
    LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE (P7-R11).
    Slices precomputed pressure baselines and career-wide roles across years.
    Blocked by default; requires explicit opt-in via allow_legacy_contaminated_reproduction=True.
    """
    if not allow_legacy_contaminated_reproduction:
        raise RuntimeError(
            "LEGACY CONTAMINATED TEMPORAL WORKFLOW BLOCKED (P7-R11): "
            "run_temporal_and_oot_validation() operates on precomputed pressure baselines "
            "and career-wide tactical roles. Use run_causal_temporal_oot_validation(raw_state_df) "
            "or chronological_forecasting.py instead, or pass "
            "allow_legacy_contaminated_reproduction=True explicitly for scratch reproduction."
        )

    logger.warning(
        "LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE: "
        "executing run_temporal_and_oot_validation on precomputed dataframe."
    )
    records = []

    # 1. Expected Baseline Residuals across years
    for yr in [2022, 2023, 2024, 2025, 2026]:
        sub = df[df['year'] == yr]
        res_team = sub['team_runs'] - sub['expected_team_runs']
        res_bat = sub['batter_runs'] - sub['expected_batter_runs']
        res_bowl = sub['bowler_chargeable_runs'] - sub['expected_bowler_runs']

        records.append({
            'period_type': 'Single Year Calibration',
            'year_window': str(yr),
            'deliveries': len(sub),
            'team_mean_residual': float(res_team.mean()) if len(sub) > 0 else np.nan,
            'team_mae': float(np.abs(res_team).mean()) if len(sub) > 0 else np.nan,
            'team_residual_std': float(res_team.std()) if len(sub) > 1 else np.nan,
            'batter_mean_residual': float(res_bat.mean()) if len(sub) > 0 else np.nan,
            'batter_mae': float(np.abs(res_bat).mean()) if len(sub) > 0 else np.nan,
            'bowler_mean_residual': float(res_bowl.mean()) if len(sub) > 0 else np.nan,
            'bowler_mae': float(np.abs(res_bowl).mean()) if len(sub) > 0 else np.nan,
            'classification': 'LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE',
        })

    # 2. Train on 2022-2024, evaluate on 2025-2026
    df_early = df[df['year'] <= 2024].copy()
    df_late = df[df['year'] >= 2025].copy()

    bat_early = calculate_batting_crpi(df_early, min_balls_qualify=50, min_matches_qualify=5)
    bat_late = calculate_batting_crpi(df_late, min_balls_qualify=30, min_matches_qualify=3)
    bowl_early = calculate_bowling_crpi(df_early, min_balls_qualify=50, min_matches_qualify=5)
    bowl_late = calculate_bowling_crpi(df_late, min_balls_qualify=30, min_matches_qualify=3)

    bat_m = bat_early[bat_early['is_qualified']].merge(bat_late[bat_late['is_qualified']], on='player_id', suffixes=('_early', '_late'))
    bowl_m = bowl_early[bowl_early['is_qualified']].merge(bowl_late[bowl_late['is_qualified']], on='player_id', suffixes=('_early', '_late'))

    bat_sp = safe_spearman(bat_m['crpi_final_early'], bat_m['crpi_final_late'])
    bat_kd = safe_kendall(bat_m['crpi_final_early'], bat_m['crpi_final_late'])
    bowl_sp = safe_spearman(bowl_m['crpi_final_early'], bowl_m['crpi_final_late'])
    bowl_kd = safe_kendall(bowl_m['crpi_final_early'], bowl_m['crpi_final_late'])

    records.append({
        'period_type': 'Out-of-Time Stability',
        'year_window': '2022-2024 vs 2025-2026',
        'deliveries': len(df),
        'team_mean_residual': 0.0,
        'team_mae': 0.0,
        'team_residual_std': 0.0,
        'batter_mean_residual': bat_sp['rho'],
        'batter_mae': bat_kd['tau'],
        'bowler_mean_residual': bowl_sp['rho'],
        'bowler_mae': bowl_kd['tau'],
        'classification': 'LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE',
    })

    return pd.DataFrame(records)


def run_pressure_and_baseline_sensitivities(
    df: pd.DataFrame,
    bat_candidate: pd.DataFrame,
    bowl_candidate: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Evaluate sensitivity to:
    A. Pressure threshold Q in [65, 70, 75, 80]
    B. Lookup smoothing k in [15, 30, 60]
    C. Resilience baseline specifications
    D. Sample-size qualification criteria
    """
    logger.info("Executing Sensitivity Grids (Pressure, Smoothing, Resilience, Qualifications)...")

    ref_b_qual_df = bat_candidate[bat_candidate['is_qualified']].copy()
    ref_w_qual_df = bowl_candidate[bowl_candidate['is_qualified']].copy()

    use_tier_mult = bool((bat_candidate.get('tier_multiplier', pd.Series([1.0])) < 0.9999).any())

    # A. Pressure Percentile Threshold Q
    pressure_rows = []
    for q_thresh in [65.0, 70.0, 75.0, 80.0]:
        df_q = df.copy()
        if 'pressure_percentile' in df_q.columns:
            df_q['is_high_pressure'] = df_q['pressure_percentile'] >= q_thresh
            df_q['is_low_pressure'] = df_q['pressure_percentile'] < 30.0

        b_q = calculate_batting_crpi(df_q, use_tier_multiplier=use_tier_mult)
        w_q = calculate_bowling_crpi(df_q, use_tier_multiplier=use_tier_mult)

        bq_df = b_q[b_q['is_qualified']].copy()
        wq_df = w_q[w_q['is_qualified']].copy()
        b_qual = bq_df.set_index('player_id')
        w_qual = wq_df.set_index('player_id')

        b_common = list(set(ref_b_qual_df['player_id']).intersection(b_qual.index))
        b_sp = safe_spearman(
            bat_candidate.set_index('player_id').loc[b_common, 'qualified_rank'] if b_common else [],
            b_qual.loc[b_common, 'qualified_rank'] if b_common else [],
            min_samples=3,
        )
        b_kd = safe_kendall(
            bat_candidate.set_index('player_id').loc[b_common, 'qualified_rank'] if b_common else [],
            b_qual.loc[b_common, 'qualified_rank'] if b_common else [],
            min_samples=3,
        )
        b_overlap = _safe_top_k_overlap(ref_b_qual_df, bq_df, score_col='qualified_rank', k=10, ascending=True)

        w_common = list(set(ref_w_qual_df['player_id']).intersection(w_qual.index))
        w_sp = safe_spearman(
            bowl_candidate.set_index('player_id').loc[w_common, 'qualified_rank'] if w_common else [],
            w_qual.loc[w_common, 'qualified_rank'] if w_common else [],
            min_samples=3,
        )
        w_kd = safe_kendall(
            bowl_candidate.set_index('player_id').loc[w_common, 'qualified_rank'] if w_common else [],
            w_qual.loc[w_common, 'qualified_rank'] if w_common else [],
            min_samples=3,
        )
        w_overlap = _safe_top_k_overlap(ref_w_qual_df, wq_df, score_col='qualified_rank', k=10, ascending=True)

        pressure_rows.append({
            'pressure_threshold_q': q_thresh,
            'hp_deliveries_count': int(df_q['is_high_pressure'].sum()),
            'batting_qualified': len(b_qual),
            'batting_spearman_rho': b_sp['rho'],
            'batting_spearman_status': b_sp['status'],
            'batting_kendall_tau': b_kd['tau'],
            'batting_kendall_status': b_kd['status'],
            'batting_top10_overlap': b_overlap,
            'bowling_qualified': len(w_qual),
            'bowling_spearman_rho': w_sp['rho'],
            'bowling_spearman_status': w_sp['status'],
            'bowling_kendall_tau': w_kd['tau'],
            'bowling_kendall_status': w_kd['status'],
            'bowling_top10_overlap': w_overlap,
        })
    pressure_df = pd.DataFrame(pressure_rows)

    # B. Lookup Smoothing k in [15, 30, 60] — genuine execution (rebuilds lookups & recomputes rankings)
    smoothing_rows = []
    ref_b_qual = ref_b_qual_df.set_index('player_id')
    ref_w_qual = ref_w_qual_df.set_index('player_id')
    for k_val in [15, 30, 60]:
        df_k = build_hierarchical_lookups(df, smoothing_k=float(k_val))
        b_k = calculate_batting_crpi(df_k, use_tier_multiplier=use_tier_mult)
        w_k = calculate_bowling_crpi(df_k, use_tier_multiplier=use_tier_mult)

        bk_df = b_k[b_k['is_qualified']].copy()
        wk_df = w_k[w_k['is_qualified']].copy()
        bk_qual = bk_df.set_index('player_id')
        wk_qual = wk_df.set_index('player_id')
        b_common = list(set(ref_b_qual.index).intersection(bk_qual.index))
        w_common = list(set(ref_w_qual.index).intersection(wk_qual.index))

        b_sp = safe_spearman(
            ref_b_qual.loc[b_common, 'qualified_rank'] if b_common else [],
            bk_qual.loc[b_common, 'qualified_rank'] if b_common else [],
            min_samples=3,
        )
        w_sp = safe_spearman(
            ref_w_qual.loc[w_common, 'qualified_rank'] if w_common else [],
            wk_qual.loc[w_common, 'qualified_rank'] if w_common else [],
            min_samples=3,
        )
        b_overlap = _safe_top_k_overlap(ref_b_qual_df, bk_df, score_col='qualified_rank', k=10, ascending=True)
        w_overlap = _safe_top_k_overlap(ref_w_qual_df, wk_df, score_col='qualified_rank', k=10, ascending=True)

        smoothing_rows.append({
            'smoothing_k': k_val,
            'description': f'Computed parent-mean hierarchical smoothing with k={k_val} deliveries',
            'batting_qualified': len(bk_qual),
            'bowling_qualified': len(wk_qual),
            'batting_top10_overlap': b_overlap,
            'bowling_top10_overlap': w_overlap,
            'batting_spearman_rho': b_sp['rho'],
            'batting_spearman_status': b_sp['status'],
            'bowling_spearman_rho': w_sp['rho'],
            'bowling_spearman_status': w_sp['status'],
        })
    smoothing_df = pd.DataFrame(smoothing_rows)

    # C. Resilience Baseline Sensitivity — genuine execution across cutoff & smoothing modes
    resilience_rows = []
    resilience_specs = [
        ('Approved Role-Stratified (Q<30/Q<70, k=15)', 'role_stratified', 15.0, 20),
        ('Rigid Low Pressure (Q<30 All Roles)', 'rigid_q30', 15.0, 20),
        ('Uniform Median Cutoff (Q<50 All Roles)', 'uniform_q50', 15.0, 20),
        ('Role-Stratified Without Smoothing (k=0)', 'role_stratified', 0.0, 0),
    ]
    for variant, c_mode, r_k, r_min_b in resilience_specs:
        b_var = calculate_batting_crpi(
            df,
            resilience_smoothing_k=r_k,
            resilience_min_balls=r_min_b,
            resilience_cutoff_mode=c_mode,
            use_tier_multiplier=use_tier_mult,
        )
        w_var = calculate_bowling_crpi(
            df,
            resilience_smoothing_k=r_k,
            resilience_min_balls=r_min_b,
            resilience_cutoff_mode=c_mode,
            use_tier_multiplier=use_tier_mult,
        )
        bv_df = b_var[b_var['is_qualified']].copy()
        wv_df = w_var[w_var['is_qualified']].copy()
        bv_qual = bv_df.set_index('player_id')
        wv_qual = wv_df.set_index('player_id')
        b_common = list(set(ref_b_qual.index).intersection(bv_qual.index))
        w_common = list(set(ref_w_qual.index).intersection(wv_qual.index))

        b_sp = safe_spearman(
            ref_b_qual.loc[b_common, 'qualified_rank'] if b_common else [],
            bv_qual.loc[b_common, 'qualified_rank'] if b_common else [],
            min_samples=3,
        )
        w_sp = safe_spearman(
            ref_w_qual.loc[w_common, 'qualified_rank'] if w_common else [],
            wv_qual.loc[w_common, 'qualified_rank'] if w_common else [],
            min_samples=3,
        )
        b_overlap = _safe_top_k_overlap(ref_b_qual_df, bv_df, score_col='qualified_rank', k=10, ascending=True)
        w_overlap = _safe_top_k_overlap(ref_w_qual_df, wv_df, score_col='qualified_rank', k=10, ascending=True)

        resilience_rows.append({
            'resilience_specification': variant,
            'batting_top10_overlap': b_overlap,
            'bowling_top10_overlap': w_overlap,
            'batting_spearman_rho': b_sp['rho'],
            'batting_spearman_status': b_sp['status'],
            'bowling_spearman_rho': w_sp['rho'],
            'bowling_spearman_status': w_sp['status'],
        })
    resilience_df = pd.DataFrame(resilience_rows)

    # D. Sample Size Qualification Sensitivity
    qual_rows = []
    ball_grid = [80, 100, 120, 150]
    match_grid = [6, 8, 10, 12]
    for b_thresh in ball_grid:
        for m_thresh in match_grid:
            b_sub = bat_candidate[(bat_candidate['hp_balls'] >= b_thresh) & (bat_candidate['hp_matches'] >= m_thresh)]
            w_sub = bowl_candidate[(bowl_candidate['hp_balls'] >= b_thresh) & (bowl_candidate['hp_matches'] >= m_thresh)]
            qual_rows.append({
                'min_hp_balls': b_thresh,
                'min_hp_matches': m_thresh,
                'batters_qualified': len(b_sub),
                'bowlers_qualified': len(w_sub),
                'top10_bat_overlap_with_base': _safe_top_k_overlap(ref_b_qual_df, b_sub, score_col='crpi_final', k=10, ascending=False),
                'top10_bowl_overlap_with_base': _safe_top_k_overlap(ref_w_qual_df, w_sub, score_col='crpi_final', k=10, ascending=False),
            })
    qual_df = pd.DataFrame(qual_rows)

    return pressure_df, smoothing_df, resilience_df, qual_df


def run_competition_calibration_and_burnin(
    df: pd.DataFrame,
    bat_candidate: pd.DataFrame,
    bowl_candidate: pd.DataFrame
) -> Tuple[pd.DataFrame, pd.DataFrame]:
    """
    Cross-competition representation analysis and 2022 burn-in exclusion sensitivity.
    """
    logger.info("Executing Cross-Competition Calibration & 2022 Burn-in Sensitivity...")

    # Cross competition representation directly derived from qualified Top-20 records
    top20_bat = bat_candidate[bat_candidate['is_qualified']].head(20).copy()
    top20_bowl = bowl_candidate[bowl_candidate['is_qualified']].head(20).copy()

    def _dominant_tier(row):
        counts = {
            'IPL': float(row.get('ipl_hp_balls', 0)),
            'T20I': float(row.get('t20i_hp_balls', 0)),
            'Emerging': float(row.get('emerging_hp_balls', 0)),
        }
        # Deterministic priority order on exact ties: IPL > T20I > Emerging
        return max(['IPL', 'T20I', 'Emerging'], key=lambda k: counts[k])

    top20_bat['primary_tier'] = top20_bat.apply(_dominant_tier, axis=1)
    top20_bowl['primary_tier'] = top20_bowl.apply(_dominant_tier, axis=1)

    comp_rows = []
    tier_col_map = {'IPL': 'ipl_hp_balls', 'T20I': 't20i_hp_balls', 'Emerging': 'emerging_hp_balls'}
    for tier in ['IPL', 'T20I', 'Emerging']:
        tcol = tier_col_map[tier]
        comp_rows.append({
            'competition_tier': tier,
            'candidate_multiplier': TIER_MULTIPLIERS.get(tier, 0.85),
            'primary_deliveries': int((df['comp_tier'] == tier).sum()),
            'primary_matches': int(df[df['comp_tier'] == tier]['match_id'].nunique()),
            'batters_in_top20': int((top20_bat['primary_tier'] == tier).sum()),
            'bowlers_in_top20': int((top20_bowl['primary_tier'] == tier).sum()),
            'batters_any_hp_exposure_top20': int((top20_bat.get(tcol, pd.Series(0)) > 0).sum()),
            'bowlers_any_hp_exposure_top20': int((top20_bowl.get(tcol, pd.Series(0)) > 0).sum()),
        })
    comp_df = pd.DataFrame(comp_rows)

    # 2022 Burn-In Exclusion: compare primary ranking with vs without 2022 player evidence
    df_post_2022 = df[df['year'] > 2022].copy()
    bat_post = calculate_batting_crpi(df_post_2022, min_balls_qualify=80, min_matches_qualify=7)
    bowl_post = calculate_bowling_crpi(df_post_2022, min_balls_qualify=80, min_matches_qualify=7)

    qb_post = bat_post[bat_post['is_qualified']].copy()
    qw_post = bowl_post[bowl_post['is_qualified']].copy()
    qb_ref = bat_candidate[bat_candidate['is_qualified']].copy()
    qw_ref = bowl_candidate[bowl_candidate['is_qualified']].copy()

    common_b = list(set(qb_ref['player_id']).intersection(set(qb_post['player_id'])))
    common_w = list(set(qw_ref['player_id']).intersection(set(qw_post['player_id'])))

    sp_b = safe_spearman(
        qb_ref.set_index('player_id').loc[common_b, 'qualified_rank'] if common_b else [],
        qb_post.set_index('player_id').loc[common_b, 'qualified_rank'] if common_b else [],
        min_samples=3,
    )
    sp_w = safe_spearman(
        qw_ref.set_index('player_id').loc[common_w, 'qualified_rank'] if common_w else [],
        qw_post.set_index('player_id').loc[common_w, 'qualified_rank'] if common_w else [],
        min_samples=3,
    )

    burnin_rows = [{
        'experiment': '2022 Burn-in Exclusion (2023-2026 Player Evidence Only)',
        'batting_common_players': len(common_b),
        'batting_spearman_rho': sp_b['rho'],
        'batting_spearman_status': sp_b['status'],
        'batting_top10_overlap': _safe_top_k_overlap(qb_ref, qb_post, score_col='qualified_rank', k=10, ascending=True),
        'bowling_common_players': len(common_w),
        'bowling_spearman_rho': sp_w['rho'],
        'bowling_spearman_status': sp_w['status'],
        'bowling_top10_overlap': _safe_top_k_overlap(qw_ref, qw_post, score_col='qualified_rank', k=10, ascending=True),
    }]
    burnin_df = pd.DataFrame(burnin_rows)

    return comp_df, burnin_df


def generate_redteam_dossiers(
    df: pd.DataFrame,
    bat_candidate: pd.DataFrame,
    bowl_candidate: pd.DataFrame,
    bat_boot: pd.DataFrame,
    bowl_boot: pd.DataFrame
) -> pd.DataFrame:
    """
    Generate evidence-based dossiers and red-team critique for Top 10 Batters and Top 10 Bowlers.
    """
    logger.info("Generating Red-Team Dossiers for Shortlisted 20 Players...")
    dossiers = []

    # Batters
    top10_bat = bat_candidate[bat_candidate['is_qualified']].head(10)
    boot_bat_map = bat_boot.set_index('player_id').to_dict('index')

    for _, r in top10_bat.iterrows():
        pid = r['player_id']
        b_info = boot_bat_map.get(pid, {})
        dossiers.append({
            'discipline': 'Batting',
            'qualified_rank': int(r['qualified_rank']),
            'player_name': r['player_name'],
            'role': r['role'],
            'hp_matches': int(r['hp_matches']),
            'hp_balls': int(r['hp_balls']),
            'impact_rate': float(r['impact_rate']),
            'resilience': float(r['resilience']),
            'mad': float(r['mad']),
            'crpi_score': float(r['crpi_score']),
            'bootstrap_mean_rank': float(b_info.get('mean_rank', 0.0)),
            'bootstrap_retention_prob': float(b_info.get('top10_retention_prob', 0.0)),
            'strongest_evidence': f"High impact rate ({r['impact_rate']:.1f}/100b) and clutch resilience delta ({r['resilience']:+.1f} SR).",
            'counter_argument': "Modest total HP matches (16-30 matches) or reliance on specific phase boundaries." if r['hp_matches'] < 30 else "Vulnerability to extreme pace/spin matchups in early overs.",
            'phase_coverage': "Death / Late Middle overs specialist." if r['role'] == 'Finisher' else "Powerplay & Middle overs anchor.",
        })

    # Bowlers
    top10_bowl = bowl_candidate[bowl_candidate['is_qualified']].head(10)
    boot_bowl_map = bowl_boot.set_index('player_id').to_dict('index')

    for _, r in top10_bowl.iterrows():
        pid = r['player_id']
        b_info = boot_bowl_map.get(pid, {})
        dossiers.append({
            'discipline': 'Bowling',
            'qualified_rank': int(r['qualified_rank']),
            'player_name': r['player_name'],
            'role': r['role'],
            'hp_matches': int(r['hp_matches']),
            'hp_balls': int(r['hp_balls']),
            'impact_rate': float(r['impact_rate']),
            'resilience': float(r['resilience']),
            'mad': float(r['mad']),
            'crpi_score': float(r['crpi_score']),
            'bootstrap_mean_rank': float(b_info.get('mean_rank', 0.0)),
            'bootstrap_retention_prob': float(b_info.get('top10_retention_prob', 0.0)),
            'strongest_evidence': f"Suppression of scoring under pressure ({r['impact_rate']:+.1f} runs prevented/100b) with low MAD dispersion.",
            'counter_argument': "Sample volume concentrated in low-scoring spin wickets or low death-over exposure." if 'Spin' in r['role'] or r['hp_balls'] < 200 else "Higher run variance in high-scoring venues.",
            'phase_coverage': "Middle overs choke specialist." if r['role'] == 'Middle Specialist' else "All-phase flexibility.",
        })

    return pd.DataFrame(dossiers)
