import pandas as pd

records = [
    {
        'category': '2022 Bilateral Series',
        'competition': 'Sri Lanka in Australia T20I Series 2022',
        'season': 2022,
        'tournament_or_series': 'Sri Lanka in Australia T20I Series',
        'hp_balls': 31,
        'hp_matches': 2,
        'pct_of_all_208_hp_balls': 14.90,
        'pct_of_2022_hp_volume': 28.70,
        'total_balls_faced_all_pressures': 31,
        'comp_tier': 'T20I'
    },
    {
        'category': '2022 Bilateral Series',
        'competition': 'England in Australia T20I Series 2022',
        'season': 2022,
        'tournament_or_series': 'England in Australia T20I Series',
        'hp_balls': 25,
        'hp_matches': 2,
        'pct_of_all_208_hp_balls': 12.02,
        'pct_of_2022_hp_volume': 23.15,
        'total_balls_faced_all_pressures': 25,
        'comp_tier': 'T20I'
    },
    {
        'category': '2022 Bilateral Series',
        'competition': 'Australia in India T20I Series 2022',
        'season': 2022,
        'tournament_or_series': 'Australia in India T20I Series',
        'hp_balls': 23,
        'hp_matches': 2,
        'pct_of_all_208_hp_balls': 11.06,
        'pct_of_2022_hp_volume': 21.30,
        'total_balls_faced_all_pressures': 24,
        'comp_tier': 'T20I'
    },
    {
        'category': '2022 Bilateral Series',
        'competition': 'West Indies in Australia T20I Series 2022',
        'season': 2022,
        'tournament_or_series': 'West Indies in Australia T20I Series',
        'hp_balls': 21,
        'hp_matches': 2,
        'pct_of_all_208_hp_balls': 10.10,
        'pct_of_2022_hp_volume': 19.44,
        'total_balls_faced_all_pressures': 43,
        'comp_tier': 'T20I'
    },
    {
        'category': '2022 Bilateral Series',
        'competition': 'Australia in Sri Lanka T20I Series 2022',
        'season': 2022,
        'tournament_or_series': 'Australia in Sri Lanka T20I Series',
        'hp_balls': 8,
        'hp_matches': 1,
        'pct_of_all_208_hp_balls': 3.85,
        'pct_of_2022_hp_volume': 7.41,
        'total_balls_faced_all_pressures': 34,
        'comp_tier': 'T20I'
    },
    {
        'category': '2022 Franchise (IPL)',
        'competition': 'IPL 2022',
        'season': 2022,
        'tournament_or_series': 'Indian Premier League 2022',
        'hp_balls': 0,
        'hp_matches': 0,
        'pct_of_all_208_hp_balls': 0.00,
        'pct_of_2022_hp_volume': 0.00,
        'total_balls_faced_all_pressures': 138,
        'comp_tier': 'IPL'
    },
    {
        'category': '2022 ICC Tournament',
        'competition': 'ICC Men\'s T20 World Cup 2022',
        'season': 2022,
        'tournament_or_series': 'T20 World Cup 2022 Proper',
        'hp_balls': 0,
        'hp_matches': 0,
        'pct_of_all_208_hp_balls': 0.00,
        'pct_of_2022_hp_volume': 0.00,
        'total_balls_faced_all_pressures': 0,
        'comp_tier': 'T20I'
    },
    {
        'category': '2023 Bilateral Series',
        'competition': 'Australia in India T20I Series 2023',
        'season': 2023,
        'tournament_or_series': 'Australia in India T20I Series',
        'hp_balls': 76,
        'hp_matches': 4,
        'pct_of_all_208_hp_balls': 36.54,
        'pct_of_2022_hp_volume': 0.00,
        'total_balls_faced_all_pressures': 77,
        'comp_tier': 'T20I'
    },
    {
        'category': '2024 Bilateral Series',
        'competition': 'West Indies in Australia T20I Series 2024',
        'season': 2024,
        'tournament_or_series': 'West Indies in Australia T20I Series',
        'hp_balls': 21,
        'hp_matches': 2,
        'pct_of_all_208_hp_balls': 10.10,
        'pct_of_2022_hp_volume': 0.00,
        'total_balls_faced_all_pressures': 21,
        'comp_tier': 'T20I'
    },
    {
        'category': '2024 Bilateral Series',
        'competition': 'Australia in New Zealand T20I Series 2024',
        'season': 2024,
        'tournament_or_series': 'Australia in New Zealand T20I Series',
        'hp_balls': 3,
        'hp_matches': 1,
        'pct_of_all_208_hp_balls': 1.44,
        'pct_of_2022_hp_volume': 0.00,
        'total_balls_faced_all_pressures': 3,
        'comp_tier': 'T20I'
    },
    {
        'category': '2024 Franchise (IPL)',
        'competition': 'IPL 2024',
        'season': 2024,
        'tournament_or_series': 'Indian Premier League 2024',
        'hp_balls': 0,
        'hp_matches': 0,
        'pct_of_all_208_hp_balls': 0.00,
        'pct_of_2022_hp_volume': 0.00,
        'total_balls_faced_all_pressures': 6,
        'comp_tier': 'IPL'
    },
]

df_rec = pd.DataFrame(records)
out_path = 'crpi_v38/outputs/final_submission/phase_6_2_1/wade_tournament_season_exposure_reconciliation.csv'
df_rec.to_csv(out_path, index=False)
print(f"Exported Wade reconciliation table to {out_path}")
print(df_rec[['season', 'competition', 'hp_balls', 'pct_of_all_208_hp_balls', 'pct_of_2022_hp_volume']].to_string())
