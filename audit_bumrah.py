import pandas as pd

state = pd.read_parquet('crpi_v38/data/processed/master_state.parquet')
bumrah = state[state['bowler_name'].str.contains('Bumrah', case=False, na=False)]
print("Bumrah phase delivery counts:")
print(bumrah[bumrah['is_legal']]['phase'].value_counts(normalize=True))
print("Bumrah total legal balls:", bumrah['is_legal'].sum())
