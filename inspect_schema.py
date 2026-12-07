import pandas as pd
import os

files = [
    'competitions.csv',
    'teams.csv',
    'matches.csv',
    'playing_eleven.csv',
    'competition_team_player_mapping.csv',
    'ball_by_ball.csv'
]

print("=== SCHEMA INSPECTION ===")
for f in files:
    if os.path.exists(f):
        df_head = pd.read_csv(f, nrows=5)
        print(f"\n--- File: {f} ---")
        print(f"Shape preview columns ({len(df_head.columns)}): {list(df_head.columns)}")
        print("First 2 rows:")
        print(df_head.head(2).to_dict(orient='records'))
        
        # Check full row count
        # For big files, just quick count or read
        total_rows = sum(1 for _ in open(f, 'r', encoding='utf-8', errors='ignore')) - 1
        print(f"Total rows: {total_rows}")
    else:
        print(f"File {f} not found!")
