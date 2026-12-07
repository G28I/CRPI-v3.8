import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import time
import pandas as pd
from src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

t0 = time.time()
df = pd.read_parquet('crpi_v38/data/processed/primary_pressure_baseline.parquet')
print(f"Loaded parquet in {time.time() - t0:.2f}s, rows={len(df)}")

t1 = time.time()
bat = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
print(f"Batting CRPI in {time.time() - t1:.2f}s, qualified={bat['is_qualified'].sum()}")

t2 = time.time()
bowl = calculate_bowling_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
print(f"Bowling CRPI in {time.time() - t2:.2f}s, qualified={bowl['is_qualified'].sum()}")
