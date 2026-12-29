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

def classify_bowler_refined(row):
    tot = row['total_balls']
    if tot < 60:
        return "Provisional"
    
    pp = row['pp_pct']
    mid = row['mid_pct']
    death = row['death_pct']
    
    # 1. Pure Dominant Specialist (Extreme single-phase focus >= 60%)
    if pp >= 0.60:
        return "Powerplay Specialist"
    if mid >= 0.60:
        return "Middle Specialist"
    if death >= 0.50:
        return "Death Specialist"
        
    # 2. Multi-Phase Bowlers:
    # Substantial distribution across multiple phases without extreme single-phase dominance
    # (a) True multi-phase with Powerplay and Death (e.g. Bumrah, Curran, Holder, Cummins, Arshdeep)
    if pp >= 0.25 and death >= 0.25:
        return "Multi-Phase"
    # (b) True multi-phase with Powerplay and Middle (e.g. Theekshana, Hardik, Akeal Hosein)
    if pp >= 0.35 and mid >= 0.35:
        return "Multi-Phase"
    # (c) Well-spread across all three phases
    if pp >= 0.20 and mid >= 0.20 and death >= 0.20:
        return "Multi-Phase"
        
    # 3. Phase Specialists (Moderate single-phase concentration)
    if death >= 0.35 and pp < 0.25:
        return "Death Specialist"
    elif pp >= 0.45 and death < 0.25:
        return "Powerplay Specialist"
    elif mid >= 0.50 and pp < 0.30 and death < 0.25:
        return "Middle Specialist"
    elif death >= 0.35:
        return "Death Specialist"
    elif pp >= 0.40:
        return "Powerplay Specialist"
    elif mid >= 0.50:
        return "Middle Specialist"
    else:
        return "Multi-Phase"

phase_counts['role'] = phase_counts.apply(classify_bowler_refined, axis=1)

print("\n=== TOP 40 BOWLERS WITH REFINED ROLES ===")
top40 = phase_counts.sort_values(by='total_balls', ascending=False).head(40)
for (pid, name), r in top40.iterrows():
    print(f"{name:25s} (ID: {int(pid):6d}): Total={int(r.total_balls):4d} | PP={r.pp_pct*100:4.1f}% | Mid={r.mid_pct*100:4.1f}% | Death={r.death_pct*100:4.1f}% | Role: {r.role}")

print("\n=== BOWLERS IDENTIFIED AS DEATH SPECIALISTS (>= 100 balls) ===")
death_spec = phase_counts[(phase_counts['role'] == 'Death Specialist') & (phase_counts['total_balls'] >= 100)]
for (pid, name), r in death_spec.sort_values(by='total_balls', ascending=False).head(15).iterrows():
    print(f"{name:25s} (ID: {int(pid):6d}): Total={int(r.total_balls):4d} | PP={r.pp_pct*100:4.1f}% | Mid={r.mid_pct*100:4.1f}% | Death={r.death_pct*100:4.1f}%")

print("\n=== BOWLERS IDENTIFIED AS MULTI-PHASE (>= 500 balls) ===")
multi_spec = phase_counts[(phase_counts['role'] == 'Multi-Phase') & (phase_counts['total_balls'] >= 500)]
for (pid, name), r in multi_spec.sort_values(by='total_balls', ascending=False).head(15).iterrows():
    print(f"{name:25s} (ID: {int(pid):6d}): Total={int(r.total_balls):4d} | PP={r.pp_pct*100:4.1f}% | Mid={r.mid_pct*100:4.1f}% | Death={r.death_pct*100:4.1f}%")

print("\n=== ROLE DISTRIBUTION (BOWLERS >= 60 BALLS) ===")
qualified = phase_counts[phase_counts['total_balls'] >= 60]
print(qualified['role'].value_counts())
