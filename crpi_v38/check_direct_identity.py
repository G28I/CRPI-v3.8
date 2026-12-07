import sys
import os
sys.path.insert(0, os.path.abspath('crpi_v38'))

import pandas as pd
import numpy as np
from src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

df = pd.read_parquet('crpi_v38/data/processed/primary_pressure_baseline.parquet')

# Calculate directly
bat_calc = calculate_batting_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)
bowl_calc = calculate_bowling_crpi(df, use_tier_multiplier=False, use_shrinkage=True, kp=5.0)

# Load saved
bat_saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_batters_full.csv')
bowl_saved = pd.read_csv('crpi_v38/outputs/final_submission/rankings/final_model_c_bowlers_full.csv')

print(f"Batters calc: {len(bat_calc)}, saved: {len(bat_saved)}")
print(f"Bowlers calc: {len(bowl_calc)}, saved: {len(bowl_saved)}")

# Merge on player_id
m_bat = pd.merge(bat_calc, bat_saved, on='player_id', suffixes=('_calc', '_saved'))
print("Batters score max abs diff:", np.max(np.abs(m_bat['crpi_score_calc'] - m_bat['crpi_score_saved'])))
print("Batters crpi_final max abs diff:", np.max(np.abs(m_bat['crpi_final_calc'] - m_bat['crpi_final_saved'])))
print("Batters overall_rank max diff:", np.max(np.abs(m_bat['overall_rank_calc'] - m_bat['overall_rank_saved'])))

m_bowl = pd.merge(bowl_calc, bowl_saved, on='player_id', suffixes=('_calc', '_saved'))
print("Bowlers score max abs diff:", np.max(np.abs(m_bowl['crpi_score_calc'] - m_bowl['crpi_score_saved'])))
print("Bowlers crpi_final max abs diff:", np.max(np.abs(m_bowl['crpi_final_calc'] - m_bowl['crpi_final_saved'])))
print("Bowlers overall_rank max diff:", np.max(np.abs(m_bowl['overall_rank_calc'] - m_bowl['overall_rank_saved'])))
