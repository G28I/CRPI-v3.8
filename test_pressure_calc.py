import pandas as pd
import numpy as np

# Load master state
df = pd.read_parquet('crpi_v38/data/processed/master_state.parquet')
print(f"Loaded master state: {df.shape}")

# Inspect Innings 1 and Innings 2 deliveries
inn1 = df[df['innings'] == 1]
inn2 = df[df['innings'] == 2]

print("Inn 1 pre_runs describe:\n", inn1['pre_runs'].describe())
print("Inn 1 pre_wickets describe:\n", inn1['pre_wickets'].describe())
print("Inn 2 RRR describe:\n", inn2['required_run_rate'].describe())
print("Inn 2 runs_required describe:\n", inn2['runs_required'].describe())
print("Inn 2 balls_remaining describe:\n", inn2['balls_remaining'].describe())

# Check phase distribution
print("\nPhase counts:\n", df['phase'].value_counts())
print("\nResource state counts:\n", df['resource_state'].value_counts())
