"""
crpi_v38/src/config.py
Configuration parameters, constants, and path definitions for CRPI v3.8.
Cricket Pressure Reliability Intelligence (CRPI) - Rajasthan Royals SupeRR Selector S2.
"""

import os
from pathlib import Path
from typing import Optional, List, Dict

# Deterministic Project Paths (derived relative to this file, independent of working directory)
CONFIG_FILE_PATH = Path(__file__).resolve()
SRC_DIR = CONFIG_FILE_PATH.parent
BASE_DIR = SRC_DIR.parent
PROJECT_ROOT = BASE_DIR.parent

# Robust Raw Data File Resolver
def find_data_file(filename: str, alternative_names: Optional[List[str]] = None) -> Path:
    """
    Robust project-relative data file resolver for CRPI v3.8.
    
    Searches candidate directories in strict priority order:
      1. CRPI_DATA_DIR environment variable (if explicitly configured)
      2. PROJECT_ROOT / "Data" / filename (canonical dataset directory)
      3. PROJECT_ROOT / "data" / "raw" / filename
      4. PROJECT_ROOT / "data" / filename
      5. PROJECT_ROOT / filename
      6. BASE_DIR / "Data" / filename
      7. BASE_DIR / "data" / "raw" / filename
      8. BASE_DIR / "data" / filename
      9. BASE_DIR / filename
      
    Also checks alternative filename variants (e.g. '6af855c0e8386_ball_by_ball.csv' for 'ball_by_ball.csv').
    
    Returns:
        Path: Resolved absolute Path object pointing to the existing file.
        
    Raises:
        FileNotFoundError: If the required dataset cannot be found in any candidate location.
    """
    filenames_to_check = [filename]
    if alternative_names:
        for a in alternative_names:
            if a not in filenames_to_check:
                filenames_to_check.append(a)
                
    search_dirs: List[Path] = []
    
    # 1. Environment variable override
    env_dir = os.environ.get("CRPI_DATA_DIR")
    if env_dir:
        search_dirs.append(Path(env_dir).resolve())

    strict_mode = os.environ.get("CRPI_STRICT_DATA_DIR", "").strip().lower() in ("1", "true", "yes")
    if not strict_mode:
        # 2. Canonical and standard project-relative locations (suppressed under strict CI isolation)
        search_dirs.extend([
            PROJECT_ROOT / "Data",
            PROJECT_ROOT / "data" / "raw",
            PROJECT_ROOT / "data",
            PROJECT_ROOT,
            BASE_DIR / "Data",
            BASE_DIR / "data" / "raw",
            BASE_DIR / "data",
            BASE_DIR,
        ])
    
    for d in search_dirs:
        if not d.exists():
            continue
        for fn in filenames_to_check:
            candidate = d / fn
            if candidate.is_file():
                return candidate.resolve()
                
    # If not found after exhaustive search, raise actionable diagnostic error
    searched_paths_str = "\n  - " + "\n  - ".join(str(d) for d in search_dirs)
    raise FileNotFoundError(
        f"Required dataset '{filename}' (or alternatives {alternative_names}) not found.\n"
        f"Searched candidate directories:{searched_paths_str}\n"
        f"Please verify raw datasets exist in '{PROJECT_ROOT / 'Data'}' or set the 'CRPI_DATA_DIR' environment variable."
    )

def find_data_file_or_default(filename: str, alternative_names: Optional[List[str]] = None) -> Path:
    """Lazy-safe variant for module-level RAW_DATA_PATHS so CI imports work without proprietary Data/*.csv."""
    try:
        return find_data_file(filename, alternative_names)
    except FileNotFoundError:
        return PROJECT_ROOT / "Data" / filename


RAW_DATA_PATHS: Dict[str, Path] = {
    "ball_by_ball": find_data_file_or_default("ball_by_ball.csv", ["6af855c0e8386_ball_by_ball.csv"]),
    "matches": find_data_file_or_default("matches.csv"),
    "competitions": find_data_file_or_default("competitions.csv"),
    "teams": find_data_file_or_default("teams.csv"),
    "competition_team_player_mapping": find_data_file_or_default("competition_team_player_mapping.csv"),
    "playing_eleven": find_data_file_or_default("playing_eleven.csv"),
}

PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"
OUTPUTS_DIR = BASE_DIR / "outputs"
PLAYER_PROFILES_DIR = OUTPUTS_DIR / "player_profiles"
VALIDATION_DIR = OUTPUTS_DIR / "validation_results"
CHARTS_DIR = OUTPUTS_DIR / "charts"
PHASE3_EXPERIMENTAL_DIR = OUTPUTS_DIR / "phase3_experimental"
PHASE4_EXPERIMENTAL_DIR = OUTPUTS_DIR / "phase4_experimental"
PHASE5_EXPERIMENTAL_DIR = OUTPUTS_DIR / "phase5_experimental"

# Ensure output directories exist
for d in [PROCESSED_DATA_DIR, OUTPUTS_DIR, PLAYER_PROFILES_DIR, VALIDATION_DIR, CHARTS_DIR, PHASE3_EXPERIMENTAL_DIR, PHASE4_EXPERIMENTAL_DIR, PHASE5_EXPERIMENTAL_DIR]:
    os.makedirs(d, exist_ok=True)

# Methodology Constants
RANDOM_SEED = 42
BURN_IN_YEAR = 2022
SCHEDULED_PRIMARY_BALLS_PER_INNINGS = 120  # Strict 20 overs * 6 balls (Policy A Primary Population)
SCHEDULED_MIN_BALLS_PER_INNINGS = 108      # 18 overs * 6 balls (Supplementary / backward compatibility threshold)

# Pressure Detection Constants
PRESSURE_PERCENTILE_DEFAULT = 70.0
PRESSURE_SENSITIVITY_THRESHOLDS = [65.0, 70.0, 75.0, 80.0]

# Expected Performance Lookup Constants
DEFAULT_SMOOTHING_K = 30  # deliveries
SMOOTHING_K_GRID = [15, 30, 60]

# Wicket Resource Matrix Boundaries
WICKET_RESOURCE_BANDS = {
    "powerplay": {"normal": (0, 1), "warning": (2, 2), "critical": (3, 10)},
    "middle": {"normal": (0, 2), "warning": (3, 4), "critical": (5, 10)},
    "death": {"normal": (0, 4), "warning": (5, 6), "critical": (7, 10)},
}

# CRPI Scoring Weights (Impact, Resilience, Repeatability)
DEFAULT_WEIGHTS = {
    "impact": 0.60,
    "resilience": 0.20,
    "repeatability_mad": 0.20,
}
SENSITIVITY_WEIGHTS_GRID = [
    {"impact": 0.60, "resilience": 0.20, "repeatability_mad": 0.20},
    {"impact": 0.50, "resilience": 0.25, "repeatability_mad": 0.25},
    {"impact": 0.70, "resilience": 0.15, "repeatability_mad": 0.15},
    {"impact": 0.55, "resilience": 0.30, "repeatability_mad": 0.15},
]

# Wicket impact valuation (in equivalent runs)
WICKET_VALUATION_RUNS = 10.0

# Repeatability & Dispersion Criteria
MATCH_MIN_PRESSURE_BALLS_BATTER = 5
MATCH_MIN_PRESSURE_BALLS_BOWLER = 6

# Sample Size & Shrinkage Thresholds
MIN_PRESSURE_BALLS_QUALIFY_BATTER = 120
MIN_PRESSURE_BALLS_QUALIFY_BOWLER = 120
MIN_PRESSURE_MATCHES_QUALIFY_BATTER = 10
MIN_PRESSURE_MATCHES_QUALIFY_BOWLER = 10

# Empirical Bayes Shrinkage Parameter (independent matches)
PLAYER_SHRINKAGE_KP = 5.0

# Competition Tier Definitions
TIER_1_IPL = "IPL"
TIER_2_T20I = "T20I"
TIER_3_EMERGING = "Emerging"

TIER_MULTIPLIERS = {
    TIER_1_IPL: 1.00,
    TIER_2_T20I: 0.95,
    TIER_3_EMERGING: 0.85,
}

# Role definitions
BATTER_ROLES = ["Top Order", "Middle Order", "Finisher", "Lower/Tail"]
BOWLER_ROLES = ["Powerplay Specialist", "Middle Specialist", "Death Specialist", "Multi-Phase", "Provisional"]
MIN_BOWLER_LEGAL_BALLS_FOR_ROLE = 60

