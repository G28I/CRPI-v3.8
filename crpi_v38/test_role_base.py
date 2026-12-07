import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np

# Load test script and test the change
from test_no_resample_identity import bat_match_hp, bat_match_base, player_bat_roles, player_bat_names, DEFAULT_WEIGHTS, PLAYER_SHRINKAGE_KP, MIN_PRESSURE_BALLS_QUALIFY_BATTER, MIN_PRESSURE_MATCHES_QUALIFY_BATTER, MATCH_MIN_PRESSURE_BALLS_BATTER

rep_bhp = bat_match_hp
rep_bbase = bat_match_base

# Add role to rep_bbase directly
rep_bbase_copy = rep_bbase.copy()
rep_bbase_copy['role'] = rep_bbase_copy['striker_id'].map(player_bat_roles).fillna('Middle Order')
role_base_agg = rep_bbase_copy.groupby('role').agg(
    role_base_balls=('base_balls', 'sum'),
    role_base_runs=('base_runs', 'sum')
)
role_base_sr = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 100.0).to_dict()
print("Role base SR from rep_bbase:", role_base_sr)

saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
print("Saved role_base_sr for each role:")
for r in ['Finisher', 'Top Order', 'Middle Order', 'Lower/Tail']:
    sub = saved[saved['role'] == r]
    print(r, sub['role_base_sr'].iloc[0], "vs our:", role_base_sr[r])
