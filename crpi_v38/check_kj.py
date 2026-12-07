import pandas as pd

b_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')
kj_c = b_c[b_c['player_name'].str.contains('Jamieson', case=False, na=False)]
print("Kyle Jamieson Model C:")
print(kj_c.to_dict(orient='records'))

sens = pd.read_csv('crpi_v38/outputs/final_submission/phase_6_2/phase_conditioned_bowling_sensitivity.csv')
kj_s = sens[sens['player_name'].str.contains('Jamieson', case=False, na=False)]
print("\nKyle Jamieson Sensitivity:")
print(kj_s.to_dict(orient='records'))
