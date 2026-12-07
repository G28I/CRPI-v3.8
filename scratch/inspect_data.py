import json

with open('crpi_v38/outputs/final_submission/dashboard/dashboard_data.json', 'r', encoding='utf-8') as f:
    data = json.load(f)

print("=== SUMMARY ===")
for k, v in data['summary'].items():
    print(f"  {k}: {v}")

print("\n=== TOP 10 BATTERS ===")
for p in data['top10_batters']:
    print(f"  {p['qualified_rank']:2d}. {p['player_name']:<20} | Score: {p['crpi_score']:5.2f} | Role: {p['role']:<15} | HP Balls: {p['hp_balls']:3d} | Uncond Ret: {p['unconditional_retention_prob']:5.1%} | Tier: {p['reliability_tier']}")

print("\n=== TOP 10 BOWLERS ===")
for p in data['top10_bowlers']:
    print(f"  {p['qualified_rank']:2d}. {p['player_name']:<20} | Score: {p['crpi_score']:5.2f} | Role: {p['role']:<15} | HP Balls: {p['hp_balls']:3d} | Uncond Ret: {p['unconditional_retention_prob']:5.1%} | Tier: {p['reliability_tier']}")

print("\n=== POPULATION RECONCILIATION ===")
for item in data.get('population_reconciliation', []):
    print(" ", item)

print("\n=== SENSITIVITY DATA KEYS ===")
print(" ", list(data.get('sensitivity_data', {}).keys()))

print("\n=== WORK METRICS ===")
for k, v in data.get('work_metrics', {}).items():
    print(f"  {k}: {v}")
