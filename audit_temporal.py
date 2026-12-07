import json

with open('crpi_v38/outputs/validation_results/temporal_backtest.json') as f:
    tb = json.load(f)
print(json.dumps(tb, indent=2))
