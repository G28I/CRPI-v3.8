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

RAW_DATA_SPECS = (
    ("ball_by_ball", "ball_by_ball.csv", ["6af855c0e8386_ball_by_ball.csv"]),
    ("matches", "matches.csv", None),
    ("competitions", "competitions.csv", None),
    ("teams", "teams.csv", None),
    ("competition_team_player_mapping", "competition_team_player_mapping.csv", None),
    ("playing_eleven", "playing_eleven.csv", None),
)


def is_strict_data_dir() -> bool:
    """Return True when CRPI_STRICT_DATA_DIR is explicitly enabled."""
    return os.environ.get("CRPI_STRICT_DATA_DIR", "").strip().lower() in ("1", "true", "yes")


# Robust Raw Data File Resolver
def find_data_file(filename: str, alternative_names: Optional[List[str]] = None) -> Path:
    """
    Robust project-relative data file resolver for CRPI v3.8.
    
    Searches candidate directories in strict priority order:
      1. CRPI_DATA_DIR environment variable (if explicitly configured)
      2. When CRPI_STRICT_DATA_DIR is NOT enabled, falls back to canonical
         project-relative locations (Data/, data/raw/, etc.).

    Under CRPI_STRICT_DATA_DIR=1:
      - CRPI_DATA_DIR must be explicitly set and non-empty.
      - Only CRPI_DATA_DIR is searched; repository Data/ and all project-relative
        fallbacks are strictly forbidden.
    """
    filenames_to_check = [filename]
    if alternative_names:
        for a in alternative_names:
            if a not in filenames_to_check:
                filenames_to_check.append(a)

    strict_mode = is_strict_data_dir()
    env_dir = os.environ.get("CRPI_DATA_DIR", "").strip()
    search_dirs: List[Path] = []

    if strict_mode:
        if not env_dir:
            raise FileNotFoundError(
                f"CRPI_STRICT_DATA_DIR is enabled, but CRPI_DATA_DIR is not set for '{filename}'. "
                "Set CRPI_DATA_DIR to an authorized dataset directory."
            )
        auth_root = Path(env_dir).resolve()
        search_dirs.append(auth_root)
    else:
        auth_root = None
        if env_dir:
            search_dirs.append(Path(env_dir).resolve())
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
            if candidate.is_file() or candidate.is_symlink():
                resolved_candidate = candidate.resolve()
                if strict_mode and auth_root is not None:
                    if not resolved_candidate.is_relative_to(auth_root):
                        raise FileNotFoundError(
                            f"Strict data isolation violation: '{candidate}' resolves to "
                            f"'{resolved_candidate}' outside authorized CRPI_DATA_DIR '{auth_root}'."
                        )
                if resolved_candidate.is_file():
                    return resolved_candidate

    searched_paths_str = "\n  - " + "\n  - ".join(str(d) for d in search_dirs)
    raise FileNotFoundError(
        f"Required dataset '{filename}' (or alternatives {alternative_names}) not found"
        f"{' (strict isolation mode)' if strict_mode else ''}.\n"
        f"Searched candidate directories:{searched_paths_str}\n"
        f"Please verify raw datasets exist or set the 'CRPI_DATA_DIR' environment variable."
    )


def find_data_file_or_default(filename: str, alternative_names: Optional[List[str]] = None) -> Path:
    """
    Lazy-safe variant for module-level RAW_DATA_PATHS so imports work without proprietary Data/*.csv.
    Under CRPI_STRICT_DATA_DIR=1, NEVER falls back to PROJECT_ROOT / 'Data' / filename
    and NEVER returns a symlink path escaping CRPI_DATA_DIR.
    """
    try:
        return find_data_file(filename, alternative_names)
    except FileNotFoundError:
        if is_strict_data_dir():
            env_dir = os.environ.get("CRPI_DATA_DIR", "").strip()
            if env_dir:
                return Path(env_dir).resolve() / "_strict_isolation_blocked_" / Path(filename).name
            return BASE_DIR / "_strict_data_dir_unset_" / Path(filename).name
        return PROJECT_ROOT / "Data" / filename


def get_raw_data_paths() -> Dict[str, Path]:
    """Dynamically resolve all 6 raw dataset paths respecting current CRPI_DATA_DIR and CRPI_STRICT_DATA_DIR."""
    return {
        key: find_data_file(fn, alts)
        for key, fn, alts in RAW_DATA_SPECS
    }


RAW_DATA_PATHS: Dict[str, Path] = {
    key: find_data_file_or_default(fn, alts)
    for key, fn, alts in RAW_DATA_SPECS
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

