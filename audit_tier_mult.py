import pandas as pd

batters = pd.read_csv('crpi_v38/outputs/batter_rankings.csv')
bowlers = pd.read_csv('crpi_v38/outputs/bowler_rankings.csv')

print("Batters tier_multiplier describe:")
print(batters['tier_multiplier'].describe())
print(f"Batters with tier_multiplier > 1.0: {(batters['tier_multiplier'] > 1.0).sum()} / {len(batters)}")
print("Sample batters with tier_multiplier > 1.0:")
print(batters[batters['tier_multiplier'] > 1.0][['player_name', 'hp_balls', 'tier_mult_sum', 'tier_multiplier']].head(10))

print("\nBowlers tier_multiplier describe:")
print(bowlers['tier_multiplier'].describe())
print(f"Bowlers with tier_multiplier > 1.0: {(bowlers['tier_multiplier'] > 1.0).sum()} / {len(bowlers)}")
