import pandas as pd

sens = pd.read_csv('crpi_v38/outputs/final_submission/phase_6_2/phase_conditioned_bowling_sensitivity.csv')
print(f"Total bowlers in sensitivity: {len(sens)}")

cols_disp = ['primary_model_c_rank', 'player_name', 'role', 'primary_model_c_score', 'phase_matched_rank', 'phase_matched_score', 'rank_displacement']

print("\n--- PRIMARY TOP 10 UNDER SENSITIVITY ---")
print(sens.sort_values('primary_model_c_rank').head(10)[cols_disp].to_string(index=False))

print("\n--- PHASE-MATCHED TOP 10 ---")
print(sens.sort_values('phase_matched_rank').head(10)[cols_disp].to_string(index=False))
