import pandas as pd

b_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
print("Model C columns:", b_c.columns.tolist())
b_d = pd.read_csv('crpi_v38/outputs/phase4_experimental/phase4_batter_rankings.csv')
print("Model D columns:", b_d.columns.tolist())
