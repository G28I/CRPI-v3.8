import pandas as pd

b_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
bw_c = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

b_d = pd.read_csv('crpi_v38/outputs/phase4_experimental/phase4_batter_rankings.csv')
bw_d = pd.read_csv('crpi_v38/outputs/phase4_experimental/phase4_bowler_rankings.csv')

cols = ['player_name', 'role', 'hp_balls', 'hp_matches', 'z_impact', 'z_resilience', 'z_mad', 'crpi_raw', 'role_mu_raw', 'shrinkage_weight', 'crpi_shrunk', 'tier_multiplier', 'crpi_final', 'crpi_score']

print("--- MODEL C BATTERS (Wade, Dhir) ---")
print(b_c[b_c['player_name'].isin(['Matthew Wade', 'Naman Dhir'])][cols].to_string())

print("\n--- MODEL D BATTERS (Wade, Dhir) ---")
print(b_d[b_d['player_name'].isin(['Matthew Wade', 'Naman Dhir'])][cols].to_string())

print("\n--- MODEL C BOWLERS (Sai Kishore, Abrar Ahmed, Kagiso Rabada) ---")
print(bw_c[bw_c['player_name'].isin(['Sai Kishore', 'Abrar Ahmed', 'Kagiso Rabada'])][cols].to_string())

print("\n--- MODEL D BOWLERS (Sai Kishore, Abrar Ahmed, Kagiso Rabada) ---")
print(bw_d[bw_d['player_name'].isin(['Sai Kishore', 'Abrar Ahmed', 'Kagiso Rabada'])][cols].to_string())
