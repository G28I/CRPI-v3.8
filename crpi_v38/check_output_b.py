import pandas as pd

b_b = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_batters.csv')
print("--- OUTPUT B BATTERS ---")
print(b_b.to_string())

bw_b = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_bowlers.csv')
print("\n--- OUTPUT B BOWLERS ---")
print(bw_b.to_string())
