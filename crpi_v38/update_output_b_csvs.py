import pandas as pd

b_b = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_batters.csv')
b_b.loc[b_b['player_name'] == 'Matthew Wade', 'sample_limitations_and_caveats'] = (
    'High retention (76.9%) but wide [1, 127] CI; 16 matches with 108 of 208 balls (51.92%) in 2022 across 8 bilateral T20I matches (0 HP balls in IPL).'
)
b_b.loc[b_b['player_name'] == 'Naman Dhir', 'reliability_classification'] = 'Moderate Shortlist Evidence (Strict) / Strong (Proposed)'
b_b.loc[b_b['player_name'] == 'Naman Dhir', 'sample_limitations_and_caveats'] = (
    '69.4% retention, median rank 6.0, compact [1, 37.1] CI; 22 matches (234 balls) of proven clutch hitting.'
)
b_b.to_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_batters.csv', index=False)
print("Updated final_output_b_reliability_shortlist_batters.csv")

bw_b = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_bowlers.csv')
bw_b.loc[bw_b['player_name'] == 'Abrar Ahmed', 'sample_limitations_and_caveats'] = (
    'Highest bootstrap retention in population: 85.0% retention, median rank 5.0, [1, 17] CI.'
)
bw_b.to_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_bowlers.csv', index=False)
print("Updated final_output_b_reliability_shortlist_bowlers.csv")
