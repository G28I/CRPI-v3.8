import pandas as pd

sg = pd.read_csv('crpi_v38/outputs/validation_results/sensitivity_grid.csv')
print(sg.to_string(index=False))
