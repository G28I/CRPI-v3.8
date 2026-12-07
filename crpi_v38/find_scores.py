import os
import glob
import pandas as pd

for root, dirs, files in os.walk('crpi_v38/outputs'):
    for f in files:
        if f.endswith('.csv'):
            path = os.path.join(root, f)
            try:
                df = pd.read_csv(path)
                for col in df.columns:
                    if df[col].dtype in ['float64', 'int64']:
                        matches = df[df[col].between(58.33, 58.35)]
                        if len(matches) > 0:
                            print(f"Match 58.34 in {path}, col {col}: {matches[['player_name', col] if 'player_name' in matches else col]}")
                        matches2 = df[df[col].between(59.34, 59.36)]
                        if len(matches2) > 0:
                            print(f"Match 59.35 in {path}, col {col}: {matches2[['player_name', col] if 'player_name' in matches2 else col]}")
            except Exception as e:
                pass
