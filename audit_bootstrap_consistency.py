import pandas as pd
import json
import glob

# Load bootstrap outputs
bat_boot = pd.read_csv('crpi_v38/outputs/validation_results/bootstrap_batters.csv')
bowl_boot = pd.read_csv('crpi_v38/outputs/validation_results/bootstrap_bowlers.csv')

print("--- BOOTSTRAP BATTERS CSV ---")
print(bat_boot.to_string(index=False))

print("\n--- BOOTSTRAP BOWLERS CSV ---")
print(bowl_boot.to_string(index=False))

# Check player profile JSONs
print("\n--- CHECKING PLAYER PROFILE JSONS VS BOOTSTRAP CSV ---")
for f in sorted(glob.glob('crpi_v38/outputs/player_profiles/*.json')):
    with open(f, 'r') as fp:
        prof = json.load(fp)
    pid = prof['player_id']
    disc = prof['discipline']
    pname = prof['player_name']
    prof_mean = prof['bootstrap_mean_rank']
    prof_ci = prof['bootstrap_90_ci']
    prof_prob = prof['top10_stability_probability']
    
    if disc == 'Batting':
        b_row = bat_boot[bat_boot['player_id'] == pid]
    else:
        b_row = bowl_boot[bowl_boot['player_id'] == pid]
        
    if len(b_row) > 0:
        csv_mean = b_row['mean_rank'].iloc[0]
        csv_ci = [b_row['p05_rank'].iloc[0], b_row['p95_rank'].iloc[0]]
        csv_prob = b_row['top10_probability'].iloc[0]
        match = (abs(prof_mean - csv_mean) < 1e-3) and (abs(prof_prob - csv_prob) < 1e-3)
        if not match:
            print(f"MISMATCH in {pname} ({disc}): Profile mean={prof_mean}, CSV mean={csv_mean}")
    else:
        print(f"Missing in bootstrap CSV: {pname} ({pid})")

# Check Final Report text
print("\n--- CHECKING FINAL REPORT TEXT CLAIMS ---")
report_text = open('crpi_v38/outputs/CRPI_v3_8_Final_Report.md', encoding='utf-8').read()
# Check claims like "Top 10 Batters average retention probability: 90.3%"
print("Average top10_probability in bat_boot:", bat_boot['top10_probability'].mean())
print("Average top10_probability in bowl_boot:", bowl_boot['top10_probability'].mean())
