import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np

# Let's inspect where the 0.158 difference in resilience came from
from test_no_resample_identity import bat_no_resample, bat_saved

m = pd.merge(bat_no_resample[bat_no_resample['is_qualified']], bat_saved, on='player_id', suffixes=('_nr', '_sv'))
diff = (m['resilience_nr'] - m['resilience_sv']).abs()
print("Top 5 resilience diffs:")
print(m.loc[diff.nlargest(5).index, ['player_name_sv', 'role_sv', 'resilience_nr', 'resilience_sv', 'delta_sr_nr', 'delta_sr_sv']])

# Check role delta means
print("Delta_sr diff max:", (m['delta_sr_nr'] - m['delta_sr_sv']).abs().max())
print("Role mean delta diff:")
for r in m['role_sv'].unique():
    sub = m[m['role_sv'] == r]
    print(r, "diff:", (sub['resilience_nr'] - sub['resilience_sv']).iloc[0])
