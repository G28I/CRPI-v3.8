import pandas as pd
import numpy as np
from test_no_resample_identity import bowl_match_base, player_bowl_roles

rep_bwbase_copy = bowl_match_base.copy()
rep_bwbase_copy['role'] = rep_bwbase_copy['bowler_id'].map(player_bowl_roles).fillna('Middle Specialist')
role_base_agg = rep_bwbase_copy.groupby('role').agg(
    role_base_balls=('base_balls', 'sum'),
    role_base_runs=('base_runs_conceded', 'sum')
)
role_base_econ = (role_base_agg['role_base_runs'] / np.maximum(1, role_base_agg['role_base_balls']) * 6.0).to_dict()
print("Role base econ from rep_bwbase:", role_base_econ)

saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')
for r in ['Death Specialist', 'Powerplay Specialist', 'Middle Specialist']:
    sub = saved[saved['role'] == r]
    print(r, "saved:", sub['role_base_econ'].iloc[0], "vs our:", role_base_econ[r])
