import pandas as pd

bbb = pd.read_csv('ball_by_ball.csv')

print("--- EXAMINE 'other' EXTRAS ---")
other_sample = bbb[bbb['extras_type'] == 'other']
print("Count of 'other':", len(other_sample))
print("Sample match and overs for 'other':")
for idx, row in other_sample.head(5).iterrows():
    m_id = row['match_id']
    inn = row['innings']
    over = row['overid']
    print(f"\nMatch {m_id}, Inn {inn}, Over {over}:")
    print(bbb[(bbb['match_id'] == m_id) & (bbb['innings'] == inn) & (bbb['overid'] == over)][['overid', 'over_ball_num', 'innings_ball_num', 'extras_type', 'runs', 'extras1_runs', 'extras_2_runs', 'is_wicket', 'bowler_name']])
