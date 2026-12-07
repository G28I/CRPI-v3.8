import pandas as pd

bbb = pd.read_csv('ball_by_ball.csv')
p_row = bbb[bbb['extras_type'] == 'Penalty']
print(p_row[['match_id', 'innings', 'overid', 'over_ball_num', 'innings_ball_num', 'runs', 'extras1_runs', 'extras_2_runs']])
m_id = p_row.iloc[0]['match_id']
inn = p_row.iloc[0]['innings']
over = p_row.iloc[0]['overid']
print(bbb[(bbb['match_id'] == m_id) & (bbb['innings'] == inn) & (bbb['overid'] == over)][['overid', 'over_ball_num', 'innings_ball_num', 'extras_type', 'runs', 'extras1_runs', 'extras_2_runs']])
