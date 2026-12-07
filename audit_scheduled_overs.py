import pandas as pd

matches = pd.read_csv('Data/matches.csv')
state = pd.read_parquet('crpi_v38/data/processed/master_state.parquet')

retained_mids = state['match_id'].unique()
retained_matches = matches[matches['match_id'].isin(retained_mids)]

print("Retained matches first_inn_revised_overs value counts:")
print(retained_matches['first_inn_revised_overs'].value_counts(dropna=False))

print("\nRetained matches second_inn_revised_overs value counts:")
print(retained_matches['second_inn_revised_overs'].value_counts(dropna=False))
