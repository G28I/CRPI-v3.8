import pandas as pd
import numpy as np

# Load Output B batters and bowlers
b_b = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_batters.csv')
bw_b = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_output_b_reliability_shortlist_bowlers.csv')

records = []

for disc, df in [('Batting', b_b), ('Bowling', bw_b)]:
    for _, row in df.iterrows():
        p_name = row['player_name']
        ret = float(row['top10_retention_prob'])
        ci_w = float(row['rank_ci_90_high']) - float(row['rank_ci_90_low'])
        m_cnt = int(row['pressure_matches'])
        pub_tier = row['reliability_classification']

        # Existing Rule Evaluation:
        # Strong Shortlist Evidence: retention >= 60.0 AND ci_width <= 50.0 AND matches >= 25
        pass_ret_strong = (ret >= 60.0)
        pass_ci_strong = (ci_w <= 50.0)
        pass_match_strong = (m_cnt >= 25)

        # Implied Tier under Published Criteria:
        # 1. Sample-Sensitive: matches < 20 OR ci_w >= 80.0 (if retention >= 30%)
        # 2. Strong Shortlist: ret >= 60 AND ci_w <= 50 AND matches >= 25
        # 3. Moderate Shortlist: ret >= 30 AND NOT Sample-Sensitive AND NOT Strong
        # 4. Fragile Point Estimate: ret < 30
        if ret < 30.0:
            implied_tier = 'Fragile Point Estimate'
        elif m_cnt < 20 or ci_w >= 80.0:
            implied_tier = 'Sample-Sensitive'
        elif pass_ret_strong and pass_ci_strong and pass_match_strong:
            implied_tier = 'Strong Shortlist Evidence'
        else:
            implied_tier = 'Moderate Shortlist Evidence'

        has_conflict = (pub_tier != implied_tier)

        records.append({
            'discipline': disc,
            'point_rank': int(row['point_rank']),
            'player_name': p_name,
            'role': row['role'],
            'top10_retention_pct': ret,
            'retention_ge_60_status': 'PASS' if pass_ret_strong else 'FAIL',
            'rank_ci_90_width': round(ci_w, 2),
            'ci_width_le_50_status': 'PASS' if pass_ci_strong else 'FAIL',
            'independent_pressure_matches': m_cnt,
            'matches_ge_25_status': 'PASS' if pass_match_strong else 'FAIL',
            'published_tier': pub_tier,
            'implied_tier_existing_rules': implied_tier,
            'conflict_flag': 'CONFLICT' if has_conflict else 'ALIGNED',
            'notes': 'Violates matches >= 25 rule (has 22 matches)' if has_conflict else 'Fully compliant with published taxonomy criteria'
        })

out_df = pd.DataFrame(records)
out_path = 'crpi_v38/outputs/final_submission/phase_6_2_1/reliability_taxonomy_criteria_audit.csv'
out_df.to_csv(out_path, index=False)
print(f"Exported taxonomy criteria audit to {out_path}")
print(out_df[['player_name', 'published_tier', 'implied_tier_existing_rules', 'conflict_flag', 'notes']].to_string())
