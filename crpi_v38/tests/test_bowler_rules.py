import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import pandas as pd
from crpi_v38.src.config import find_data_file

bbb = pd.read_csv(find_data_file("ball_by_ball.csv"))

def get_phase(overid):
    if overid <= 6:
        return 'powerplay'
    elif overid <= 15:
        return 'middle'
    else:
        return 'death'

bbb['phase'] = bbb['overid'].apply(get_phase)
bbb['is_legal'] = ~bbb['extras_type'].isin(['wide', 'Overstep', 'other'])

legal_bbb = bbb[bbb['is_legal']].copy()
phase_counts = legal_bbb.groupby(['bowler_id', 'bowler_name', 'phase']).size().unstack(fill_value=0)
phase_counts['total_balls'] = phase_counts.sum(axis=1)
phase_counts['pp_pct'] = phase_counts.get('powerplay', 0) / phase_counts['total_balls']
phase_counts['mid_pct'] = phase_counts.get('middle', 0) / phase_counts['total_balls']
phase_counts['death_pct'] = phase_counts.get('death', 0) / phase_counts['total_balls']

def classify_bowler_proposed(row):
    tot = row['total_balls']
    if tot < 60:
        return "Provisional"
    
    pp = row['pp_pct']
    mid = row['mid_pct']
    death = row['death_pct']
    
    # 1. Multi-phase detection:
    # A bowler who has substantial presence across multiple phases and no single phase extreme dominance (< 60%)
    # Case A: Significant early and late presence (PP >= 25% or Mid >= 25%) and Death >= 20%
    # Case B: Significant PP and Mid presence (PP >= 35% and Mid >= 35%)
    # Case C: Well-spread across all three phases (each phase >= 20%)
    is_multi = False
    if pp < 0.60 and mid < 0.60 and death < 0.60:
        if (death >= 0.20 and (pp >= 0.25 or mid >= 0.25)) or \
           (pp >= 0.35 and mid >= 0.35) or \
           (pp >= 0.20 and mid >= 0.20 and death >= 0.20):
            is_multi = True
            
    if is_multi:
        return "Multi-Phase"
        
    # 2. Pure Specialists
    if death >= 0.35 and pp < 0.30:
        return "Death Specialist"
    elif pp >= 0.45 and death < 0.25:
        return "Powerplay Specialist"
    elif mid >= 0.55:
        return "Middle Specialist"
    elif pp >= 0.40 and death < 0.20:
        return "Powerplay Specialist"
    elif death >= 0.35:
        return "Death Specialist"
    elif mid >= 0.50:
        return "Middle Specialist"
    else:
        return "Multi-Phase"

phase_counts['new_role'] = phase_counts.apply(classify_bowler_proposed, axis=1)

print("\n=== TOP 40 BOWLERS WITH PROPOSED ROLES ===")
top40 = phase_counts.sort_values(by='total_balls', ascending=False).head(40)
for (pid, name), r in top40.iterrows():
    print(f"{name:25s} (ID: {int(pid):6d}): Total={int(r.total_balls):4d} | PP={r.pp_pct*100:4.1f}% | Mid={r.mid_pct*100:4.1f}% | Death={r.death_pct*100:4.1f}% | New Role: {r.new_role}")

print("\n=== ROLE DISTRIBUTION (BOWLERS >= 60 BALLS) ===")
qualified = phase_counts[phase_counts['total_balls'] >= 60]
print(qualified['new_role'].value_counts())

print("\n=== ROLE DISTRIBUTION (ALL BOWLERS) ===")
print(phase_counts['new_role'].value_counts())
