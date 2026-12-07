import pandas as pd
from pathlib import Path

bat_full = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
bowl_full = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

bat_names = ['Klaasen', 'Rinku', 'Stoinis', 'Iyer', 'Kohli', 'Curran', 'Mitchell']
bowl_names = ['Bumrah', 'Starc', 'Archer', 'Arshdeep', 'Holder']

print('--- BATTERS IN MODEL C FULL ---')
for q in bat_names:
    matches = bat_full[bat_full['player_name'].str.contains(q, case=False, na=False)]
    if len(matches) == 0:
        print(f"NOT FOUND: {q}")
    for _, r in matches.iterrows():
        print(f"{r['player_id']} | {r['player_name']} | Qual: {r['is_qualified']} | Rank: {r.get('qualified_rank', 'N/A')} | Score: {r['crpi_score']:.2f} | HP Balls: {r['hp_balls']} | HP Matches: {r['hp_matches']}")

print('\n--- BOWLERS IN MODEL C FULL ---')
for q in bowl_names:
    matches = bowl_full[bowl_full['player_name'].str.contains(q, case=False, na=False)]
    if len(matches) == 0:
        print(f"NOT FOUND: {q}")
    for _, r in matches.iterrows():
        print(f"{r['player_id']} | {r['player_name']} | Qual: {r['is_qualified']} | Rank: {r.get('qualified_rank', 'N/A')} | Score: {r['crpi_score']:.2f} | HP Balls: {r['hp_balls']} | HP Matches: {r['hp_matches']}")
