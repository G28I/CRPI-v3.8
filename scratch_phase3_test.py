import pandas as pd
import numpy as np
from crpi_v38.src.config import PROCESSED_DATA_DIR, BURN_IN_YEAR, DEFAULT_SMOOTHING_K

df = pd.read_parquet(PROCESSED_DATA_DIR / "master_state.parquet")

df['team_runs'] = df['total_delivery_runs']
df['batter_runs'] = df['runs']
df['is_batter_ball_faced'] = ~df['extras_type'].isin(['wide'])
df['is_legal'] = ~df['extras_type'].isin(['wide', 'Overstep', 'other'])
df['is_dot'] = ((df['total_delivery_runs'] == 0) & df['is_legal']).astype(int)
df['is_batter_out_int'] = df['is_batter_out'].astype(int)
df['is_bowler_wkt_int'] = df['is_bowler_wicket'].astype(int)

# Target configurations: (name, source_col, ref_filter, target_filter, illegal_val)
config = [
    ('expected_team_runs', 'total_delivery_runs', None, None, None),
    ('expected_batter_runs', 'runs', 'is_batter_ball_faced', 'is_batter_ball_faced', np.nan),
    ('expected_bowler_runs', 'bowler_runs_conceded', 'is_legal', 'is_legal', 0.0),
    ('expected_batter_out', 'is_batter_out_int', 'is_batter_ball_faced', 'is_batter_ball_faced', np.nan),
    ('expected_bowler_wkt', 'is_bowler_wkt_int', 'is_legal', 'is_legal', 0.0),
    ('expected_dot', 'is_dot', 'is_legal', 'is_legal', 0.0),
]

smoothing_k = DEFAULT_SMOOTHING_K
years = sorted(df['year'].unique())

for col_name, _, _, _, _ in config:
    df[col_name] = np.nan

def compute_lookups(ref_df, src_col, k):
    l0 = ref_df.groupby('phase')[src_col].mean().to_dict()
    
    l1_grp = ref_df.groupby(['comp_tier', 'phase'])[src_col].agg(['sum', 'count'])
    l1_mean = (l1_grp['sum'] + k * l1_grp.index.get_level_values('phase').map(l0)) / (l1_grp['count'] + k)
    l1_dict = l1_mean.to_dict()
    
    l2_grp = ref_df.groupby(['comp_tier', 'innings', 'phase'])[src_col].agg(['sum', 'count'])
    l2_parent = [l1_dict.get((t, p), l0.get(p, 1.3)) for t, i, p in l2_grp.index]
    l2_mean = (l2_grp['sum'] + k * np.array(l2_parent)) / (l2_grp['count'] + k)
    l2_dict = l2_mean.to_dict()
    
    l3_grp = ref_df.groupby(['comp_tier', 'innings', 'phase', 'resource_state'])[src_col].agg(['sum', 'count'])
    l3_parent = [l2_dict.get((t, i, p), l1_dict.get((t, p), l0.get(p, 1.3))) for t, i, p, rs in l3_grp.index]
    l3_mean = (l3_grp['sum'] + k * np.array(l3_parent)) / (l3_grp['count'] + k)
    l3_dict = l3_mean.to_dict()
    
    return l0, l1_dict, l2_dict, l3_dict

for y in years:
    mask_y = df['year'] == y
    if not mask_y.any():
        continue
        
    if y <= BURN_IN_YEAR:
        base_ref = df[df['year'] <= BURN_IN_YEAR]
    else:
        base_ref = df[df['year'] < y]
        
    curr_slice = df.loc[mask_y]
    
    for col_name, src_col, ref_filter, target_filter, illegal_val in config:
        if ref_filter is not None:
            ref_slice = base_ref[base_ref[ref_filter]]
        else:
            ref_slice = base_ref
            
        l0, l1_dict, l2_dict, l3_dict = compute_lookups(ref_slice, src_col, smoothing_k)
        
        lookup_vals = [
            l3_dict.get(
                (t, i, p, rs),
                l2_dict.get((t, i, p), l1_dict.get((t, p), l0.get(p, 1.3)))
            )
            for t, i, p, rs in zip(curr_slice['comp_tier'], curr_slice['innings'], curr_slice['phase'], curr_slice['resource_state'])
        ]
        lookup_series = pd.Series(lookup_vals, index=curr_slice.index)
        
        if target_filter is not None:
            cond = curr_slice[target_filter]
            df.loc[mask_y, col_name] = np.where(cond, lookup_series, illegal_val)
        else:
            df.loc[mask_y, col_name] = lookup_series

print("=== LOOKUP CALCULATION COMPLETE ===")
print("Overall Means across all deliveries:")
print(f"  Team runs/delivery: Actual={df['team_runs'].mean():.4f} | Expected={df['expected_team_runs'].mean():.4f}")
faced = df[df['is_batter_ball_faced']]
print(f"  Batter runs/delivery (faced): Actual={faced['batter_runs'].mean():.4f} | Expected={faced['expected_batter_runs'].mean():.4f}")
legal = df[df['is_legal']]
print(f"  Bowler runs/delivery (legal): Actual={legal['bowler_runs_conceded'].mean():.4f} | Expected={legal['expected_bowler_runs'].mean():.4f}")

# Check illegal deliveries for bowler
illegal_b = df[~df['is_legal']]
print(f"\nIllegal deliveries bowler expected: mean={illegal_b['expected_bowler_runs'].mean()} (must be exactly 0.0!)")
print(f"Illegal deliveries bowler conceded: mean={illegal_b['bowler_runs_conceded'].mean():.4f}")

# Check prevented runs on wides
wides = df[df['extras_type'] == 'wide']
prevented_wides = wides['expected_bowler_runs'] - wides['bowler_runs_conceded']
print(f"\nPrevented runs on wides (expected - conceded):")
print(f"  Max prevented runs on wides: {prevented_wides.max()} (must be <= -1.0!)")
print(f"  Mean prevented runs on wides: {prevented_wides.mean():.4f}")
print(f"  Total positive prevented credit on wides: {(prevented_wides > 0).sum()} (must be 0!)")
