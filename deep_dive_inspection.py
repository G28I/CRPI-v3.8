import pandas as pd
import numpy as np

# Load datasets
matches = pd.read_csv('matches.csv')
competitions = pd.read_csv('competitions.csv')
bbb = pd.read_csv('ball_by_ball.csv')

print("--- COMPETITIONS BREAKDOWN ---")
comp_merged = matches.merge(competitions, on='comp_id', how='left')
print("Unique seasons in matches:", sorted(comp_merged['season'].dropna().unique()))
print("Match format value counts:\n", comp_merged['match_format'].value_counts(dropna=False))

# Look for IPL, T20I, Emerging tournaments in comp_name
print("\nSample competitions:")
for name in comp_merged['comp_name'].drop_duplicates().tolist()[:25]:
    print("  ", name)

# Check emerging competitions
print("\nCompetitions matching 'Emerging' or 'Rising Stars' or 'IPL':")
patterns = ['Emerging', 'Rising Stars', 'Indian Premier League', 'IPL']
for p in patterns:
    matched = comp_merged[comp_merged['comp_name'].str.contains(p, case=False, na=False)]['comp_name'].unique()
    print(f"Matches for '{p}':", matched)

print("\n--- MATCHES & SHORTENED / DLS ---")
print("first_inn_revised_overs value counts:\n", matches['first_inn_revised_overs'].value_counts(dropna=False))
print("second_inn_revised_overs value counts:\n", matches['second_inn_revised_overs'].value_counts(dropna=False))
print("revised_target non-null count:", matches['revised_target'].notna().sum())
print("revised_target sample:\n", matches[matches['revised_target'].notna()][['match_id', 'match_date', 'first_inn_revised_overs', 'second_inn_revised_overs', 'revised_target', 'result']].head(10))

print("\n--- INNINGS IN BALL_BY_BALL ---")
print("Innings value counts in bbb:\n", bbb['innings'].value_counts())

print("\n--- EXTRAS ACCOUNTING ---")
print("extras_type unique values:\n", bbb['extras_type'].value_counts(dropna=False))
print("Cross-tab of extras_type with runs, extras1_runs, extras_2_runs:")
for et in bbb['extras_type'].dropna().unique():
    sample = bbb[bbb['extras_type'] == et][['runs', 'extras1_runs', 'extras_2_runs', 'is_four', 'is_six', 'is_wicket']].head(3)
    print(f"\nExtras Type: {et}")
    print(sample)

print("\nWhen extras_type is null:")
print(bbb[bbb['extras_type'].isna()][['runs', 'extras1_runs', 'extras_2_runs']].describe())

print("\n--- DISMISSALS ---")
print("dismissal_type value counts:\n", bbb['dismissal_type'].value_counts(dropna=False))
print("is_wicket value counts:\n", bbb['is_wicket'].value_counts(dropna=False))
print("Check is_wicket == True vs dismissal_type:")
print(bbb[bbb['is_wicket'] == True]['dismissal_type'].value_counts(dropna=False))

print("\n--- DATES & CHRONOLOGY ---")
print("matches match_date range:", matches['match_date'].min(), "to", matches['match_date'].max())
print("Any null match_date?", matches['match_date'].isna().sum())

