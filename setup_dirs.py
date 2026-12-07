import os

dirs = [
    'crpi_v38',
    'crpi_v38/src',
    'crpi_v38/tests',
    'crpi_v38/data',
    'crpi_v38/data/processed',
    'crpi_v38/outputs',
    'crpi_v38/outputs/player_profiles',
    'crpi_v38/outputs/validation_results',
    'crpi_v38/outputs/charts'
]

for d in dirs:
    os.makedirs(d, exist_ok=True)
    print(f"Created/verified: {d}")

# Also create empty __init__.py in src
init_path = 'crpi_v38/src/__init__.py'
if not os.path.exists(init_path):
    with open(init_path, 'w') as f:
        f.write("# CRPI v3.8 Source Package\n")
    print(f"Created: {init_path}")
