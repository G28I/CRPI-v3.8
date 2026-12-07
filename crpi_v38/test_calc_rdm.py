import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np

from test_no_resample_identity import bat_match_hp, bat_match_base, score_batting_replicate, player_bat_roles

# Let's run with role_base_sr computed from rep_bbase
# and print role_delta_means
p_bhp = bat_match_hp.groupby('striker_id').agg(
    hp_balls=('hp_balls', 'sum'),
    hp_runs=('hp_runs', 'sum'),
    hp_outs=('hp_outs', 'sum'),
    hp_added=('hp_added', 'sum'),
    hp_matches=('match_id', 'count')
)
p_bbase = bat_match_base.groupby('striker_id').agg(
    base_balls=('base_balls', 'sum'),
    base_runs=('base_runs', 'sum')
)
p_bat = p_bhp.join(p_bbase, how='left').fillna(0)
p_bat['role'] = p_bat.index.map(player_bat_roles).fillna('Middle Order')

rep_bbase_copy = bat_match_base.copy()
rep_bbase_copy['role'] = rep_bbase_copy['striker_id'].map(player_bat_roles).fillna('Middle Order')
role_base_agg = rep_bbase_copy.groupby('role').agg(
    role_base_balls=('base_balls', 'sum'),
    role_base_runs=('base_runs', 'sum')
)
role_base_sr = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 100.0).to_dict()
p_bat['role_base_sr'] = p_bat['role'].map(role_base_sr).fillna(125.0)

p_bat['hp_sr'] = np.where(p_bat['hp_balls'] > 0, (p_bat['hp_runs'] / p_bat['hp_balls']) * 100.0, 0.0)
p_bat['base_sr_raw'] = np.where(p_bat['base_balls'] > 0, (p_bat['base_runs'] / p_bat['base_balls']) * 100.0, 0.0)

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
print("Computed role_delta_means:", role_delta_means)
