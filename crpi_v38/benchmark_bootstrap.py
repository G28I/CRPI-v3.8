import time
import numpy as np
import pandas as pd
from test_no_resample_identity import (
    score_batting_replicate, score_bowling_replicate,
    bat_match_hp, bat_match_base, bowl_match_hp, bowl_match_base,
    df
)

# Benchmark 20 iterations
match_strata = df.groupby('match_id')['comp_tier'].first().to_dict()
strata_matches = {}
for mid, tier in match_strata.items():
    if tier not in strata_matches:
        strata_matches[tier] = []
    strata_matches[tier].append(mid)

bat_hp_by_match = {mid: g for mid, g in bat_match_hp.groupby('match_id')}
bat_base_by_match = {mid: g for mid, g in bat_match_base.groupby('match_id')}
bowl_hp_by_match = {mid: g for mid, g in bowl_match_hp.groupby('match_id')}
bowl_base_by_match = {mid: g for mid, g in bowl_match_base.groupby('match_id')}

t0 = time.time()
n_test = 20
np.random.seed(42)

for rep in range(n_test):
    sampled_mids = []
    for key, mids in strata_matches.items():
        draw = np.random.choice(mids, size=len(mids), replace=True)
        sampled_mids.extend(draw)

    rep_bat_hp = pd.concat([bat_hp_by_match[m] for m in sampled_mids if m in bat_hp_by_match], ignore_index=True)
    rep_bat_base = pd.concat([bat_base_by_match[m] for m in sampled_mids if m in bat_base_by_match], ignore_index=True)
    bat_res = score_batting_replicate(rep_bat_hp, rep_bat_base)

    rep_bowl_hp = pd.concat([bowl_hp_by_match[m] for m in sampled_mids if m in bowl_hp_by_match], ignore_index=True)
    rep_bowl_base = pd.concat([bowl_base_by_match[m] for m in sampled_mids if m in bowl_base_by_match], ignore_index=True)
    bowl_res = score_bowling_replicate(rep_bowl_hp, rep_bowl_base)

elapsed = time.time() - t0
print(f"{n_test} iterations in {elapsed:.2f}s ({elapsed/n_test:.3f}s per iteration)")
print(f"Projected 1,000 iterations: {elapsed/n_test * 1000:.1f}s (~{elapsed/n_test * 1000 / 60:.1f} min)")
