import pandas as pd
import numpy as np

df = pd.read_parquet('crpi_v38/data/processed/pressure_baseline.parquet')

# Check wide deliveries under high pressure
wides_hp = df[df['is_high_pressure'] & (df['extras_type'] == 'wide')].copy()
print(f"Total HP wides: {len(wides_hp)}")
print(f"Average expected_runs on HP wides: {wides_hp['expected_runs'].mean():.3f}")
print(f"Average bowler_runs_conceded on HP wides: {wides_hp['bowler_runs_conceded'].mean():.3f}")
prevented_on_wides = wides_hp['expected_runs'] - wides_hp['bowler_runs_conceded']
print(f"Average 'prevented' on HP wides: {prevented_on_wides.mean():.3f}")
print(f"Fraction of HP wides where bowler gets POSITIVE prevented runs: {(prevented_on_wides > 0).mean():.3%}")
print(f"Total positive prevented runs handed to bowlers on wides: {prevented_on_wides[prevented_on_wides > 0].sum():.1f}")
