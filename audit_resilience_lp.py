import pandas as pd

batters = pd.read_csv('crpi_v38/outputs/batter_rankings.csv')
qual_bat = batters[batters['is_qualified']].head(20)

print("Top 20 Qualified Batters LP balls & resilience:")
print(qual_bat[['qualified_rank', 'player_name', 'hp_balls', 'lp_balls', 'hp_sr', 'lp_sr', 'delta_sr', 'role_mean_delta', 'resilience']].to_string(index=False))
