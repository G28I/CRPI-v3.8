import pandas as pd

bowlers = pd.read_csv('crpi_v38/outputs/bowler_rankings.csv')
qual_bowl = bowlers[bowlers['is_qualified']].head(20)

print("Top 20 Qualified Bowlers LP balls & resilience:")
print(qual_bowl[['qualified_rank', 'player_name', 'role', 'hp_balls', 'lp_balls', 'hp_econ', 'lp_econ', 'delta_econ', 'resilience']].to_string(index=False))
