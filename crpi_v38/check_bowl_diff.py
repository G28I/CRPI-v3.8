import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np

# Let's inspect bowling diffs
from test_no_resample_identity import bowl_no_resample, bowl_saved

m = pd.merge(bowl_no_resample[bowl_no_resample['is_qualified']], bowl_saved, on='player_id', suffixes=('_nr', '_sv'))
diff = (m['crpi_score_nr'] - m['crpi_score_sv']).abs()
print("Top 5 bowling score diffs:")
print(m.loc[diff.nlargest(5).index, ['player_name_sv', 'role_sv', 'crpi_score_nr', 'crpi_score_sv', 'resilience_nr', 'resilience_sv', 'base_econ_adj_nr', 'base_econ_adj_sv']])

print("Bowling role_base_econ in saved vs calculated:")
for r in ['Death Specialist', 'Powerplay Specialist', 'Middle Specialist']:
    sub = m[m['role_sv'] == r]
    print(r, "saved:", sub['role_base_econ_sv'].iloc[0], "calc:", sub['role_base_econ_nr'].iloc[0])
