import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np
from src.config import (
    DEFAULT_WEIGHTS,
    PLAYER_SHRINKAGE_KP,
    MIN_PRESSURE_BALLS_QUALIFY_BATTER,
    MIN_PRESSURE_BALLS_QUALIFY_BOWLER,
    MIN_PRESSURE_MATCHES_QUALIFY_BATTER,
    MIN_PRESSURE_MATCHES_QUALIFY_BOWLER,
    MATCH_MIN_PRESSURE_BALLS_BATTER,
    MATCH_MIN_PRESSURE_BALLS_BOWLER,
    WICKET_VALUATION_RUNS,
)

# Load raw delivery parquet
df = pd.read_parquet('crpi_v38/data/processed/primary_pressure_baseline.parquet')

# Prepare delivery columns
w_out = WICKET_VALUATION_RUNS
exp_runs_bat = df['expected_batter_runs'].fillna(0.0) if 'expected_batter_runs' in df.columns else df['expected_runs'].fillna(0.0)
df['batting_added_delivery'] = np.where(
    df['is_batter_ball_faced'],
    (df['batter_runs'] - exp_runs_bat) - w_out * (df['is_batter_out_int'] - df['expected_batter_out'].fillna(0.0)),
    0.0
)

# Bowling neutral extras
is_neutral_extra = df['extras_type'].isin(['byes', 'legbyes', 'penalty']) if 'extras_type' in df.columns else pd.Series(False, index=df.index)
exp_runs_bowl = df['expected_bowler_runs'].fillna(0.0) if 'expected_bowler_runs' in df.columns else df['expected_runs'].fillna(0.0)
df['bowling_prevented_delivery'] = np.where(
    is_neutral_extra,
    0.0,
    (exp_runs_bowl - df['bowler_runs_conceded']) + w_out * (df['is_bowler_wkt_int'] - df['expected_bowler_wkt'].fillna(0.0))
)
df['is_direct_impact'] = df['is_legal'] & (~is_neutral_extra)
df['is_direct_impact_int'] = df['is_direct_impact'].astype(int)

player_bat_roles = df.groupby('striker_id')['batter_role'].last().to_dict()
player_bat_names = df.groupby('striker_id')['striker_name'].last().to_dict()

player_bowl_roles = df.groupby('bowler_id')['bowler_role'].last().to_dict()
player_bowl_names = df.groupby('bowler_id')['bowler_name'].last().to_dict()

# Batting HP & Base
b_df = df[df['striker_id'].notna()].copy()
b_faced = b_df[b_df['is_batter_ball_faced']].copy()
b_faced['role'] = b_faced['striker_id'].map(player_bat_roles).fillna('Middle Order')

is_finisher_or_lower = b_faced['role'].isin(['Finisher', 'Lower/Tail'])
cond_finisher = b_faced['pressure_percentile'] < 70.0 if 'pressure_percentile' in b_faced.columns else ~b_faced['is_high_pressure']
cond_top_mid = b_faced['pressure_percentile'] < 30.0 if 'pressure_percentile' in b_faced.columns else b_faced['is_low_pressure']
b_faced['is_resilience_base'] = np.where(is_finisher_or_lower, cond_finisher, cond_top_mid)

hp_b_faced = b_faced[b_faced['is_high_pressure']].copy()
base_b_faced = b_faced[b_faced['is_resilience_base']].copy()

bat_match_hp = hp_b_faced.groupby(['match_id', 'striker_id']).agg(
    hp_balls=('batter_balls_faced', 'sum'),
    hp_runs=('batter_runs', 'sum'),
    hp_outs=('is_batter_out_int', 'sum'),
    hp_added=('batting_added_delivery', 'sum'),
).reset_index()

bat_match_base = base_b_faced.groupby(['match_id', 'striker_id']).agg(
    base_balls=('batter_balls_faced', 'sum'),
    base_runs=('batter_runs', 'sum'),
).reset_index()

# Bowling HP & Base
bw_df = df[df['bowler_id'].notna()].copy()
bw_legal = bw_df[bw_df['is_legal']].copy()
bw_legal['role'] = bw_legal['bowler_id'].map(player_bowl_roles).fillna('Middle Specialist')

is_death_spec = bw_legal['role'] == 'Death Specialist'
cond_death = bw_legal['pressure_percentile'] < 70.0 if 'pressure_percentile' in bw_legal.columns else ~bw_legal['is_high_pressure']
cond_other = bw_legal['pressure_percentile'] < 30.0 if 'pressure_percentile' in bw_legal.columns else bw_legal['is_low_pressure']
bw_legal['is_resilience_base'] = np.where(is_death_spec, cond_death, cond_other)

hp_bw = bw_df[bw_df['is_high_pressure']].copy()

bowl_match_hp = hp_bw.groupby(['match_id', 'bowler_id']).agg(
    hp_balls=('is_legal_int', 'sum'),
    hp_impact_balls=('is_direct_impact_int', 'sum'),
    hp_runs_conceded=('bowler_runs_conceded', 'sum'),
    hp_wickets=('is_bowler_wkt_int', 'sum'),
    hp_prevented=('bowling_prevented_delivery', 'sum'),
).reset_index()

base_bw_legal = bw_legal[bw_legal['is_resilience_base']].copy()
bowl_match_base = base_bw_legal.groupby(['match_id', 'bowler_id']).agg(
    base_balls=('is_legal_int', 'sum'),
    base_runs_conceded=('bowler_runs_conceded', 'sum'),
).reset_index()

all_bat_ids = sorted(list(set(df['striker_id'].dropna().unique())))
all_bowl_ids = sorted(list(set(df['bowler_id'].dropna().unique())))

def score_batting_replicate(rep_bhp, rep_bbase):
    p_bhp = rep_bhp.groupby('striker_id').agg(
        hp_balls=('hp_balls', 'sum'),
        hp_runs=('hp_runs', 'sum'),
        hp_outs=('hp_outs', 'sum'),
        hp_added=('hp_added', 'sum'),
        hp_matches=('match_id', 'count')
    )
    p_bbase = rep_bbase.groupby('striker_id').agg(
        base_balls=('base_balls', 'sum'),
        base_runs=('base_runs', 'sum')
    ) if len(rep_bbase) > 0 else pd.DataFrame(columns=['base_balls', 'base_runs'])

    p_bat = pd.DataFrame(index=all_bat_ids)
    p_bat = p_bat.join(p_bhp, how='left').join(p_bbase, how='left').fillna(0)
    p_bat['role'] = p_bat.index.map(player_bat_roles).fillna('Middle Order')
    p_bat['player_name'] = p_bat.index.map(player_bat_names)

    p_bat['impact_rate'] = np.where(
        p_bat['hp_balls'] > 0,
        (p_bat['hp_added'] / p_bat['hp_balls']) * 100.0,
        0.0
    )

    p_bat['hp_sr'] = np.where(
        p_bat['hp_balls'] > 0,
        (p_bat['hp_runs'] / p_bat['hp_balls']) * 100.0,
        0.0
    )
    p_bat['base_sr_raw'] = np.where(
        p_bat['base_balls'] > 0,
        (p_bat['base_runs'] / p_bat['base_balls']) * 100.0,
        0.0
    )

    rep_bbase_copy = rep_bbase.copy()
    rep_bbase_copy['role'] = rep_bbase_copy['striker_id'].map(player_bat_roles).fillna('Middle Order')
    role_base_agg = rep_bbase_copy.groupby('role').agg(
        role_base_balls=('base_balls', 'sum'),
        role_base_runs=('base_runs', 'sum')
    )
    role_base_sr = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 100.0).to_dict()
    p_bat['role_base_sr'] = p_bat['role'].map(role_base_sr).fillna(125.0)

    k_res = 15.0
    p_bat['base_sr_adj'] = np.where(
        p_bat['base_balls'] >= 20,
        p_bat['base_sr_raw'],
        np.where(
            p_bat['base_balls'] > 0,
            (p_bat['base_balls'] * p_bat['base_sr_raw'] + k_res * p_bat['role_base_sr']) / (p_bat['base_balls'] + k_res),
            p_bat['role_base_sr']
        )
    )
    p_bat['delta_sr'] = p_bat['hp_sr'] - p_bat['base_sr_adj']

    robust_hp = p_bat[p_bat['hp_balls'] >= 30]
    role_delta_means = robust_hp.groupby('role')['delta_sr'].mean().to_dict()
    for r in p_bat['role'].unique():
        if r not in role_delta_means or pd.isna(role_delta_means[r]):
            r_all = p_bat[p_bat['role'] == r]
            role_delta_means[r] = r_all['delta_sr'].mean() if len(r_all) > 0 else 0.0

    p_bat['role_mean_delta'] = p_bat['role'].map(role_delta_means).fillna(0.0)
    p_bat['resilience'] = p_bat['delta_sr'] - p_bat['role_mean_delta']

    qual_m = rep_bhp[rep_bhp['hp_balls'] >= MATCH_MIN_PRESSURE_BALLS_BATTER].copy()
    qual_m['m_impact_rate'] = (qual_m['hp_added'] / qual_m['hp_balls']) * 100.0

    mad_dict = {}
    match_count_dict = {}
    for pid, group in qual_m.groupby('striker_id'):
        vals = group['m_impact_rate'].values
        match_count_dict[pid] = len(vals)
        if len(vals) >= 3:
            med = np.median(vals)
            mad_dict[pid] = np.median(np.abs(vals - med))

    role_mad_dict = {}
    for role_name in p_bat['role'].unique():
        pids_in_role = p_bat[p_bat['role'] == role_name].index
        role_mads = [mad_dict[pid] for pid in pids_in_role if pid in mad_dict]
        if len(role_mads) >= 1:
            role_mad_dict[role_name] = float(np.median(role_mads))
        else:
            role_mad_dict[role_name] = 25.0

    global_median_mad = float(np.median(list(mad_dict.values()))) if len(mad_dict) > 0 else 25.0
    p_bat['qualifying_mad_matches'] = [match_count_dict.get(pid, 0) for pid in p_bat.index]
    p_bat['mad'] = [
        mad_dict[pid] if pid in mad_dict
        else role_mad_dict.get(p_bat.loc[pid, 'role'], global_median_mad)
        for pid in p_bat.index
    ]

    p_bat['is_qualified'] = (
        (p_bat['hp_balls'] >= MIN_PRESSURE_BALLS_QUALIFY_BATTER) &
        (p_bat['hp_matches'] >= MIN_PRESSURE_MATCHES_QUALIFY_BATTER)
    )

    ref_pop = p_bat[p_bat['hp_balls'] >= 50]
    if len(ref_pop) < 5:
        ref_pop = p_bat[p_bat['hp_balls'] >= 10]
    if len(ref_pop) == 0:
        ref_pop = p_bat

    global_imp_mean = float(ref_pop['impact_rate'].mean())
    global_imp_std = float(ref_pop['impact_rate'].std()) if ref_pop['impact_rate'].std() > 0 else 1.0
    global_res_mean = float(ref_pop['resilience'].mean())
    global_res_std = float(ref_pop['resilience'].std()) if ref_pop['resilience'].std() > 0 else 1.0
    global_mad_mean = float(ref_pop['mad'].mean())
    global_mad_std = float(ref_pop['mad'].std()) if ref_pop['mad'].std() > 0 else 1.0

    role_std_params = {}
    for role_name in p_bat['role'].unique():
        r_pop = ref_pop[ref_pop['role'] == role_name]
        if len(r_pop) >= 3:
            imp_m = float(r_pop['impact_rate'].mean())
            imp_s = float(r_pop['impact_rate'].std())
            imp_s = imp_s if imp_s > 1e-4 else global_imp_std

            res_m = float(r_pop['resilience'].mean())
            res_s = float(r_pop['resilience'].std())
            res_s = res_s if res_s > 1e-4 else global_res_std

            mad_m = float(r_pop['mad'].mean())
            mad_s = float(r_pop['mad'].std())
            mad_s = mad_s if mad_s > 1e-4 else global_mad_std

            role_std_params[role_name] = (imp_m, imp_s, res_m, res_s, mad_m, mad_s)
        else:
            role_std_params[role_name] = (
                global_imp_mean, global_imp_std,
                global_res_mean, global_res_std,
                global_mad_mean, global_mad_std
            )

    z_imp_list, z_res_list, z_mad_list = [], [], []
    for pid, row in p_bat.iterrows():
        p_role = row['role']
        imp_m, imp_s, res_m, res_s, mad_m, mad_s = role_std_params.get(
            p_role, (global_imp_mean, global_imp_std, global_res_mean, global_res_std, global_mad_mean, global_mad_std)
        )
        z_imp_list.append((row['impact_rate'] - imp_m) / imp_s)
        z_res_list.append((row['resilience'] - res_m) / res_s)
        z_mad_list.append((row['mad'] - mad_m) / mad_s)

    p_bat['z_impact'] = z_imp_list
    p_bat['z_resilience'] = z_res_list
    p_bat['z_mad'] = z_mad_list
    p_bat['z_mad_inv'] = - p_bat['z_mad']

    w_imp = DEFAULT_WEIGHTS['impact']
    w_res = DEFAULT_WEIGHTS['resilience']
    w_mad = DEFAULT_WEIGHTS['repeatability_mad']
    p_bat['crpi_raw'] = (
        w_imp * p_bat['z_impact'] +
        w_res * p_bat['z_resilience'] +
        w_mad * p_bat['z_mad_inv']
    )

    ref_pop_raw = p_bat[p_bat['hp_balls'] >= 50]
    if len(ref_pop_raw) < 5:
        ref_pop_raw = p_bat
    global_raw_mean = float(ref_pop_raw['crpi_raw'].mean())
    role_raw_means = {}
    for role_name in p_bat['role'].unique():
        r_pop = ref_pop_raw[ref_pop_raw['role'] == role_name]
        if len(r_pop) >= 5:
            role_raw_means[role_name] = float(r_pop['crpi_raw'].mean())
        else:
            role_raw_means[role_name] = global_raw_mean

    p_bat['role_mu_raw'] = p_bat['role'].map(role_raw_means).fillna(global_raw_mean)
    p_bat['shrinkage_weight'] = p_bat['hp_matches'] / (p_bat['hp_matches'] + PLAYER_SHRINKAGE_KP)
    p_bat['crpi_shrunk'] = (
        p_bat['shrinkage_weight'] * p_bat['crpi_raw'] +
        (1.0 - p_bat['shrinkage_weight']) * p_bat['role_mu_raw']
    )

    p_bat['tier_multiplier'] = 1.00
    p_bat['crpi_final'] = p_bat['crpi_shrunk']
    p_bat['crpi_score'] = np.clip(50.0 + 10.0 * p_bat['crpi_final'], 0.0, 100.0)

    p_bat = p_bat.sort_values(by='crpi_final', ascending=False)
    p_bat['overall_rank'] = range(1, len(p_bat) + 1)
    qual = p_bat[p_bat['is_qualified']].copy()
    qual['qualified_rank'] = range(1, len(qual) + 1)
    p_bat['qualified_rank'] = qual['qualified_rank']

    return p_bat.reset_index().rename(columns={'striker_id': 'player_id', 'index': 'player_id'})


def score_bowling_replicate(rep_bwhp, rep_bwbase):
    p_bwhp = rep_bwhp.groupby('bowler_id').agg(
        hp_balls=('hp_balls', 'sum'),
        hp_impact_balls=('hp_impact_balls', 'sum'),
        hp_runs_conceded=('hp_runs_conceded', 'sum'),
        hp_wickets=('hp_wickets', 'sum'),
        hp_prevented=('hp_prevented', 'sum'),
        hp_matches=('match_id', 'count')
    )
    p_bwbase = rep_bwbase.groupby('bowler_id').agg(
        base_balls=('base_balls', 'sum'),
        base_runs_conceded=('base_runs_conceded', 'sum')
    ) if len(rep_bwbase) > 0 else pd.DataFrame(columns=['base_balls', 'base_runs_conceded'])

    p_bowl = pd.DataFrame(index=all_bowl_ids)
    p_bowl = p_bowl.join(p_bwhp, how='left').join(p_bwbase, how='left').fillna(0)
    p_bowl['role'] = p_bowl.index.map(player_bowl_roles).fillna('Middle Specialist')
    p_bowl['player_name'] = p_bowl.index.map(player_bowl_names)

    p_bowl['impact_rate'] = np.where(
        p_bowl['hp_impact_balls'] > 0,
        (p_bowl['hp_prevented'] / p_bowl['hp_impact_balls']) * 100.0,
        0.0
    )

    p_bowl['hp_econ'] = np.where(
        p_bowl['hp_balls'] > 0,
        (p_bowl['hp_runs_conceded'] / p_bowl['hp_balls']) * 6.0,
        0.0
    )
    p_bowl['base_econ_raw'] = np.where(
        p_bowl['base_balls'] > 0,
        (p_bowl['base_runs_conceded'] / p_bowl['base_balls']) * 6.0,
        0.0
    )

    rep_bwbase_copy = rep_bwbase.copy()
    rep_bwbase_copy['role'] = rep_bwbase_copy['bowler_id'].map(player_bowl_roles).fillna('Middle Specialist')
    role_base_agg = rep_bwbase_copy.groupby('role').agg(
        role_base_balls=('base_balls', 'sum'),
        role_base_runs=('base_runs_conceded', 'sum')
    )
    role_base_econ = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 6.0).to_dict()
    p_bowl['role_base_econ'] = p_bowl['role'].map(role_base_econ).fillna(8.0)

    k_res = 15.0
    p_bowl['base_econ_adj'] = np.where(
        p_bowl['base_balls'] >= 20,
        p_bowl['base_econ_raw'],
        np.where(
            p_bowl['base_balls'] > 0,
            (p_bowl['base_balls'] * p_bowl['base_econ_raw'] + k_res * p_bowl['role_base_econ']) / (p_bowl['base_balls'] + k_res),
            p_bowl['role_base_econ']
        )
    )
    p_bowl['delta_econ'] = p_bowl['base_econ_adj'] - p_bowl['hp_econ']

    robust_hp = p_bowl[p_bowl['hp_balls'] >= 30]
    role_delta_means = robust_hp.groupby('role')['delta_econ'].mean().to_dict()
    for r in p_bowl['role'].unique():
        if r not in role_delta_means or pd.isna(role_delta_means[r]):
            r_all = p_bowl[p_bowl['role'] == r]
            role_delta_means[r] = r_all['delta_econ'].mean() if len(r_all) > 0 else 0.0

    p_bowl['role_mean_delta'] = p_bowl['role'].map(role_delta_means).fillna(0.0)
    p_bowl['resilience'] = p_bowl['delta_econ'] - p_bowl['role_mean_delta']

    qual_m = rep_bwhp[rep_bwhp['hp_balls'] >= MATCH_MIN_PRESSURE_BALLS_BOWLER].copy()
    qual_m['m_impact_rate'] = (qual_m['hp_prevented'] / np.maximum(1, qual_m['hp_impact_balls'])) * 100.0

    mad_dict = {}
    match_count_dict = {}
    for pid, group in qual_m.groupby('bowler_id'):
        vals = group['m_impact_rate'].values
        match_count_dict[pid] = len(vals)
        if len(vals) >= 3:
            med = np.median(vals)
            mad_dict[pid] = np.median(np.abs(vals - med))

    role_mad_dict = {}
    for role_name in p_bowl['role'].unique():
        pids_in_role = p_bowl[p_bowl['role'] == role_name].index
        role_mads = [mad_dict[pid] for pid in pids_in_role if pid in mad_dict]
        if len(role_mads) >= 1:
            role_mad_dict[role_name] = float(np.median(role_mads))
        else:
            role_mad_dict[role_name] = 30.0

    global_median_mad = float(np.median(list(mad_dict.values()))) if len(mad_dict) > 0 else 30.0
    p_bowl['qualifying_mad_matches'] = [match_count_dict.get(pid, 0) for pid in p_bowl.index]
    p_bowl['mad'] = [
        mad_dict[pid] if pid in mad_dict
        else role_mad_dict.get(p_bowl.loc[pid, 'role'], global_median_mad)
        for pid in p_bowl.index
    ]

    p_bowl['is_qualified'] = (
        (p_bowl['hp_balls'] >= MIN_PRESSURE_BALLS_QUALIFY_BOWLER) &
        (p_bowl['hp_matches'] >= MIN_PRESSURE_MATCHES_QUALIFY_BOWLER)
    )

    ref_pop = p_bowl[p_bowl['hp_balls'] >= 50]
    if len(ref_pop) < 5:
        ref_pop = p_bowl[p_bowl['hp_balls'] >= 10]
    if len(ref_pop) == 0:
        ref_pop = p_bowl

    global_imp_mean = float(ref_pop['impact_rate'].mean())
    global_imp_std = float(ref_pop['impact_rate'].std()) if ref_pop['impact_rate'].std() > 0 else 1.0
    global_res_mean = float(ref_pop['resilience'].mean())
    global_res_std = float(ref_pop['resilience'].std()) if ref_pop['resilience'].std() > 0 else 1.0
    global_mad_mean = float(ref_pop['mad'].mean())
    global_mad_std = float(ref_pop['mad'].std()) if ref_pop['mad'].std() > 0 else 1.0

    role_std_params = {}
    for role_name in p_bowl['role'].unique():
        r_pop = ref_pop[ref_pop['role'] == role_name]
        if len(r_pop) >= 3:
            imp_m = float(r_pop['impact_rate'].mean())
            imp_s = float(r_pop['impact_rate'].std())
            imp_s = imp_s if imp_s > 1e-4 else global_imp_std

            res_m = float(r_pop['resilience'].mean())
            res_s = float(r_pop['resilience'].std())
            res_s = res_s if res_s > 1e-4 else global_res_std

            mad_m = float(r_pop['mad'].mean())
            mad_s = float(r_pop['mad'].std())
            mad_s = mad_s if mad_s > 1e-4 else global_mad_std

            role_std_params[role_name] = (imp_m, imp_s, res_m, res_s, mad_m, mad_s)
        else:
            role_std_params[role_name] = (
                global_imp_mean, global_imp_std,
                global_res_mean, global_res_std,
                global_mad_mean, global_mad_std
            )

    z_imp_list, z_res_list, z_mad_list = [], [], []
    for pid, row in p_bowl.iterrows():
        p_role = row['role']
        imp_m, imp_s, res_m, res_s, mad_m, mad_s = role_std_params.get(
            p_role, (global_imp_mean, global_imp_std, global_res_mean, global_res_std, global_mad_mean, global_mad_std)
        )
        z_imp_list.append((row['impact_rate'] - imp_m) / imp_s)
        z_res_list.append((row['resilience'] - res_m) / res_s)
        z_mad_list.append((row['mad'] - mad_m) / mad_s)

    p_bowl['z_impact'] = z_imp_list
    p_bowl['z_resilience'] = z_res_list
    p_bowl['z_mad'] = z_mad_list
    p_bowl['z_mad_inv'] = - p_bowl['z_mad']

    w_imp = DEFAULT_WEIGHTS['impact']
    w_res = DEFAULT_WEIGHTS['resilience']
    w_mad = DEFAULT_WEIGHTS['repeatability_mad']
    p_bowl['crpi_raw'] = (
        w_imp * p_bowl['z_impact'] +
        w_res * p_bowl['z_resilience'] +
        w_mad * p_bowl['z_mad_inv']
    )

    ref_pop_raw = p_bowl[p_bowl['hp_balls'] >= 50]
    if len(ref_pop_raw) < 5:
        ref_pop_raw = p_bowl
    global_raw_mean = float(ref_pop_raw['crpi_raw'].mean())
    role_raw_means = {}
    for role_name in p_bowl['role'].unique():
        r_pop = ref_pop_raw[ref_pop_raw['role'] == role_name]
        if len(r_pop) >= 5:
            role_raw_means[role_name] = float(r_pop['crpi_raw'].mean())
        else:
            role_raw_means[role_name] = global_raw_mean

    p_bowl['role_mu_raw'] = p_bowl['role'].map(role_raw_means).fillna(global_raw_mean)
    p_bowl['shrinkage_weight'] = p_bowl['hp_matches'] / (p_bowl['hp_matches'] + PLAYER_SHRINKAGE_KP)
    p_bowl['crpi_shrunk'] = (
        p_bowl['shrinkage_weight'] * p_bowl['crpi_raw'] +
        (1.0 - p_bowl['shrinkage_weight']) * p_bowl['role_mu_raw']
    )

    p_bowl['tier_multiplier'] = 1.00
    p_bowl['crpi_final'] = p_bowl['crpi_shrunk']
    p_bowl['crpi_score'] = np.clip(50.0 + 10.0 * p_bowl['crpi_final'], 0.0, 100.0)

    p_bowl = p_bowl.sort_values(by='crpi_final', ascending=False)
    p_bowl['overall_rank'] = range(1, len(p_bowl) + 1)
    qual = p_bowl[p_bowl['is_qualified']].copy()
    qual['qualified_rank'] = range(1, len(qual) + 1)
    p_bowl['qualified_rank'] = qual['qualified_rank']

    return p_bowl.reset_index().rename(columns={'bowler_id': 'player_id', 'index': 'player_id'})

# Test no-resampling Batting
bat_no_resample = score_batting_replicate(bat_match_hp, bat_match_base)
bat_saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')

print(f"Batters no-resample qualified: {bat_no_resample['is_qualified'].sum()}, saved: {len(bat_saved)}")
m_bat = pd.merge(bat_no_resample[bat_no_resample['is_qualified']], bat_saved, on='player_id', suffixes=('_no_res', '_saved'))
print("Batters score max abs diff:", np.max(np.abs(m_bat['crpi_score_no_res'] - m_bat['crpi_score_saved'])))
print("Batters crpi_final max abs diff:", np.max(np.abs(m_bat['crpi_final_no_res'] - m_bat['crpi_final_saved'])))
print("Batters qualified_rank max diff:", np.max(np.abs(m_bat['qualified_rank_no_res'] - m_bat['qualified_rank_saved'])))
print("Batters impact_rate max abs diff:", np.max(np.abs(m_bat['impact_rate_no_res'] - m_bat['impact_rate_saved'])))
print("Batters resilience max abs diff:", np.max(np.abs(m_bat['resilience_no_res'] - m_bat['resilience_saved'])))
print("Batters mad max abs diff:", np.max(np.abs(m_bat['mad_no_res'] - m_bat['mad_saved'])))

# Test no-resampling Bowling
bowl_no_resample = score_bowling_replicate(bowl_match_hp, bowl_match_base)
bowl_saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

print(f"\nBowlers no-resample qualified: {bowl_no_resample['is_qualified'].sum()}, saved: {len(bowl_saved)}")
m_bowl = pd.merge(bowl_no_resample[bowl_no_resample['is_qualified']], bowl_saved, on='player_id', suffixes=('_no_res', '_saved'))
print("Bowlers score max abs diff:", np.max(np.abs(m_bowl['crpi_score_no_res'] - m_bowl['crpi_score_saved'])))
print("Bowlers crpi_final max abs diff:", np.max(np.abs(m_bowl['crpi_final_no_res'] - m_bowl['crpi_final_saved'])))
print("Bowlers qualified_rank max diff:", np.max(np.abs(m_bowl['qualified_rank_no_res'] - m_bowl['qualified_rank_saved'])))
print("Bowlers impact_rate max abs diff:", np.max(np.abs(m_bowl['impact_rate_no_res'] - m_bowl['impact_rate_saved'])))
print("Bowlers resilience max abs diff:", np.max(np.abs(m_bowl['resilience_no_res'] - m_bowl['resilience_saved'])))
print("Bowlers mad max abs diff:", np.max(np.abs(m_bowl['mad_no_res'] - m_bowl['mad_saved'])))
