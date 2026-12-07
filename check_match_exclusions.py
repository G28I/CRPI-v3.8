import pandas as pd
import numpy as np

matches = pd.read_csv('matches.csv')
competitions = pd.read_csv('competitions.csv')
bbb = pd.read_csv('ball_by_ball.csv')

print(f"Total matches in matches.csv: {len(matches)}")
print(f"Total distinct match_ids in bbb: {bbb['match_id'].nunique()}")

# Merge matches with competitions
m_comp = matches.merge(competitions, on='comp_id', how='left')

# Check revised overs (stored in balls)
# 18 overs = 108 balls
short_inn1 = m_comp['first_inn_revised_overs'] < 108
short_inn2 = m_comp['second_inn_revised_overs'] < 108
rev_target = m_comp['revised_target'].notna()
dls_result = m_comp['result'].str.contains('DLS|D/L', case=False, na=False)

print(f"first_inn_revised_overs < 108 balls: {short_inn1.sum()}")
print(f"second_inn_revised_overs < 108 balls: {short_inn2.sum()}")
print(f"revised_target not null: {rev_target.sum()}")
print(f"result mentions DLS / D/L: {dls_result.sum()}")

excluded_mask = short_inn1 | short_inn2 | rev_target | dls_result
print(f"Total matches flagged by revised overs / DLS: {excluded_mask.sum()}")

# Are there any matches where match_id is NOT in bbb?
matches_not_in_bbb = set(matches['match_id']) - set(bbb['match_id'])
print(f"Matches in matches.csv not in ball_by_ball.csv: {len(matches_not_in_bbb)}")

# Check reasons for matches not in bbb
no_bbb_matches = m_comp[m_comp['match_id'].isin(matches_not_in_bbb)]
print("Matches without bbb data sample:")
print(no_bbb_matches[['match_id', 'comp_name', 'season', 'match_date', 'result']].head(10))

# Check super overs
super_over_matches = bbb[bbb['innings'] > 2]['match_id'].unique()
print(f"Matches with super overs (innings > 2): {len(super_over_matches)}")
for so_m in super_over_matches:
    print(f"  Super over match: {so_m}")
