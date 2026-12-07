import pandas as pd

df = pd.read_parquet('crpi_v38/data/processed/primary_pressure_baseline.parquet')
wade = df[df['striker_id'] == 796]

print("Columns in parquet:", list(df.columns)[:15])

# Total deliveries faced by Wade
faced = wade[wade['is_batter_ball_faced']]
print(f"Total regular balls faced by Wade: {len(faced)}")

hp_faced = faced[faced['is_high_pressure']]
print(f"Total HP balls faced by Wade: {len(hp_faced)}")
print(f"Total HP matches for Wade: {hp_faced['match_id'].nunique()}")

breakdown = hp_faced.groupby(['comp_name', 'season', 'comp_tier']).agg(
    hp_balls=('batter_runs', 'count'),
    hp_runs=('batter_runs', 'sum'),
    hp_matches=('match_id', 'nunique')
).reset_index()

breakdown['pct_of_all_208'] = (breakdown['hp_balls'] / 208.0 * 100.0).round(2)
hp_2022_total = breakdown[breakdown['season'] == '2022']['hp_balls'].sum()
breakdown['pct_of_2022_volume'] = breakdown.apply(
    lambda r: round(r['hp_balls'] / hp_2022_total * 100.0, 2) if r['season'] == '2022' else 0.0,
    axis=1
)

print("\n--- EXACT WADE HIGH-PRESSURE BREAKDOWN ---")
print(breakdown.to_string(index=False))

print(f"\nTotal 2022 HP balls: {hp_2022_total} / 208 ({hp_2022_total/208*100:.2f}%)")
hp_non2022 = breakdown[breakdown['season'] != '2022']['hp_balls'].sum()
print(f"Total Non-2022 HP balls: {hp_non2022} / 208 ({hp_non2022/208*100:.2f}%)")

# Also check all balls faced (including non-HP) by season
print("\n--- ALL BALLS FACED BY SEASON (HP and Non-HP) ---")
all_breakdown = faced.groupby(['comp_name', 'season', 'comp_tier']).agg(
    total_balls=('batter_runs', 'count'),
    hp_balls=('is_high_pressure', 'sum'),
    non_hp_balls=('is_high_pressure', lambda s: (~s).sum()),
    matches=('match_id', 'nunique')
).reset_index()
print(all_breakdown.to_string(index=False))
