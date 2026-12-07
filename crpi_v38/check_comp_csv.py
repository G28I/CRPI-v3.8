import pandas as pd

df = pd.read_csv('crpi_v38/outputs/final_submission/phase_6_2/model_c_bootstrap_comparison.csv')
print("Columns:", df.columns.tolist())
wade = df[df['player_name'].str.contains('Wade', case=False, na=False)]
print("Wade:")
print(wade.to_dict(orient='records'))
kishore = df[df['player_name'].str.contains('Kishore', case=False, na=False)]
print("Sai Kishore:")
print(kishore.to_dict(orient='records'))
