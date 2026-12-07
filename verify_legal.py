import pandas as pd

bbb = pd.read_csv('ball_by_ball.csv')

# Test is_legal definition:
bbb['is_illegal'] = bbb['extras_type'].isin(['wide', 'Overstep', 'other'])
bbb['is_legal'] = ~bbb['is_illegal']

over_legal_counts = bbb.groupby(['match_id', 'innings', 'overid'])['is_legal'].sum()
print("Distribution of legal deliveries per over across all matches/overs:")
print(over_legal_counts.value_counts())

# What overs have != 6 legal balls? Let's check when they have fewer than 6:
print("\nOvers with < 6 legal balls (usually final over of innings):")
less_than_6 = over_legal_counts[over_legal_counts < 6].reset_index()
print(less_than_6.head(10))

print("\nOvers with > 6 legal balls (should be 0 or very rare due to scoring anomalies):")
more_than_6 = over_legal_counts[over_legal_counts > 6].reset_index()
print(more_than_6)
