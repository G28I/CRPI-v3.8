import pandas as pd

bbb = pd.read_csv('ball_by_ball.csv')
matches = pd.read_csv('matches.csv')

# Let's inspect 5 matches and compare team totals
matches_sample = matches.dropna(subset=['result']).head(10)
for idx, m in matches_sample.iterrows():
    m_id = m['match_id']
    m_bbb = bbb[bbb['match_id'] == m_id]
    inn1 = m_bbb[m_bbb['innings'] == 1]
    inn2 = m_bbb[m_bbb['innings'] == 2]
    
    tot1 = (inn1['runs'] + inn1['extras1_runs'] + inn1['extras_2_runs']).sum()
    wkts1 = inn1['is_wicket'].sum()
    tot2 = (inn2['runs'] + inn2['extras1_runs'] + inn2['extras_2_runs']).sum()
    wkts2 = inn2['is_wicket'].sum()
    
    print(f"Match {m_id} ({m['match_date']}): {m['home_team']} vs {m['away_team']}")
    print(f"  Result in matches.csv: {m['result']}")
    print(f"  Inn 1: {tot1}/{wkts1} in {len(inn1)} balls (legal: {inn1['extras_type'].isna().sum() + inn1['extras_type'].isin(['byes', 'legbyes', 'Penalty']).sum()})")
    print(f"  Inn 2: {tot2}/{wkts2} in {len(inn2)} balls (legal: {inn2['extras_type'].isna().sum() + inn2['extras_type'].isin(['byes', 'legbyes', 'Penalty']).sum()})")
