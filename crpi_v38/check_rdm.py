import pandas as pd
import numpy as np

saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
for r in ['Finisher', 'Top Order', 'Middle Order', 'Lower/Tail']:
    sub = saved[saved['role'] == r]
    print(r, "saved role_mean_delta:", sub['role_mean_delta'].iloc[0])
