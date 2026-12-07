import pandas as pd

bbb = pd.read_csv('ball_by_ball.csv')

# Look at rows where extras_type in ['Overstep', 'other'] and extras_2_runs > 0
nb_extra = bbb[bbb['extras_type'].isin(['Overstep', 'other']) & (bbb['extras_2_runs'] > 0)]
print(nb_extra[['match_id', 'innings', 'overid', 'over_ball_num', 'striker_name', 'bowler_name', 'runs', 'extras1_runs', 'extras_2_runs', 'stroke', 'delivery_style']].head(10))
