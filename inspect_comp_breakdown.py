import pandas as pd

comp = pd.read_csv('competitions.csv')
matches = pd.read_csv('matches.csv')

comp_matches = comp.merge(matches.groupby('comp_id').size().rename('match_count'), on='comp_id', how='left').fillna(0)
comp_matches['match_count'] = comp_matches['match_count'].astype(int)

print("Competitions breakdown by format:")
print(comp_matches.groupby('match_format')['match_count'].agg(['count', 'sum']))

print("\nCompetitions by name and season (sorted by match_count desc):")
print(comp_matches.sort_values(by='match_count', ascending=False)[['comp_id', 'comp_name', 'match_format', 'season', 'match_count']].head(30))

print("\nEmerging Competitions specifically:")
print(comp_matches[comp_matches['comp_name'].str.contains('Emerging|Rising Stars', case=False, na=False)][['comp_id', 'comp_name', 'match_format', 'season', 'match_count']])

print("\nIPL Competitions specifically:")
print(comp_matches[comp_matches['comp_name'].str.contains('IPL', case=False, na=False)][['comp_id', 'comp_name', 'match_format', 'season', 'match_count']])
