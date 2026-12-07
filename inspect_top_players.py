import pandas as pd

batters = pd.read_csv('crpi_v38/outputs/batter_rankings.csv')
bowlers = pd.read_csv('crpi_v38/outputs/bowler_rankings.csv')

print("--- TOP 20 QUALIFIED BATTERS ---")
cols_bat = ['qualified_rank', 'player_name', 'role', 'hp_balls', 'hp_matches', 'impact_rate', 'resilience', 'mad', 'crpi_score']
print(batters[batters['is_qualified']].head(20)[cols_bat].to_string(index=False))

print("\n--- TOP 20 QUALIFIED BOWLERS ---")
cols_bowl = ['qualified_rank', 'player_name', 'role', 'hp_balls', 'hp_matches', 'impact_rate', 'resilience', 'mad', 'crpi_score']
print(bowlers[bowlers['is_qualified']].head(20)[cols_bowl].to_string(index=False))

print("\n--- TOP ALL-ROUNDERS ---")
ar = pd.read_csv('crpi_v38/outputs/allrounder_intelligence.csv')
print(ar.head(10)[['ari_rank', 'player_name', 'allrounder_archetype', 'bat_hp_balls', 'bowl_hp_balls', 'bat_crpi_score', 'bowl_crpi_score', 'ari_presentation_score']].to_string(index=False))

print("\n--- EMERGING CROSSOVER PLAYERS ---")
ec = pd.read_csv('crpi_v38/outputs/emerging_crossover_analysis.csv')
print(ec.to_string(index=False))
