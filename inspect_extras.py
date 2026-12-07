import pandas as pd
import numpy as np

bbb = pd.read_csv('ball_by_ball.csv')

print("--- EXTRAS CHECK ---")
print(bbb.groupby('extras_type')[['runs', 'extras1_runs', 'extras_2_runs']].agg(['count', 'min', 'max', 'mean']))

# Check rows where extras_2_runs > 0
print("\nRows where extras_2_runs > 0:")
print(bbb[bbb['extras_2_runs'] > 0][['extras_type', 'runs', 'extras1_runs', 'extras_2_runs']].head(10))

# Check Overstep (no ball): does bowler get charged runs + extras1_runs?
print("\nOverstep rows:")
print(bbb[bbb['extras_type'] == 'Overstep'][['runs', 'extras1_runs', 'extras_2_runs']].value_counts())

# Check wide rows:
print("\nWide rows:")
print(bbb[bbb['extras_type'] == 'wide'][['runs', 'extras1_runs', 'extras_2_runs']].value_counts())

# Check 'other' rows:
print("\nOther rows:")
print(bbb[bbb['extras_type'] == 'other'][['runs', 'extras1_runs', 'extras_2_runs']].value_counts())

# Check legbyes and byes:
print("\nLegbyes / Byes rows:")
print(bbb[bbb['extras_type'].isin(['legbyes', 'byes'])][['extras_type', 'runs', 'extras1_runs', 'extras_2_runs']].drop_duplicates())

# Check legal deliveries:
# In cricket: Wides and No-balls (Overstep) are NOT legal deliveries.
# Are 'other' legal or illegal? Let's check over_ball_num progression!
sample_match = bbb[(bbb['match_id'] == 13511) & (bbb['innings'] == 1)]
print("\nSample match overid & over_ball_num check:")
print(sample_match[['overid', 'over_ball_num', 'innings_ball_num', 'extras_type', 'runs', 'extras1_runs']].head(15))

# Check how over_ball_num progresses on wide and overstep
print("\nCheck over_ball_num around wide:")
wides = bbb[bbb['extras_type'] == 'wide']
sample_wide_match = wides.iloc[0]['match_id']
sample_wide_inn = wides.iloc[0]['innings']
sample_wide_over = wides.iloc[0]['overid']
print(bbb[(bbb['match_id'] == sample_wide_match) & (bbb['innings'] == sample_wide_inn) & (bbb['overid'] == sample_wide_over)][['overid', 'over_ball_num', 'innings_ball_num', 'extras_type', 'runs', 'extras1_runs', 'bowler_name']])
