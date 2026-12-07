import os
from pathlib import Path
from typing import Optional, List

BASE_DIR = Path('crpi_v38').resolve()
PROJECT_ROOT = BASE_DIR.parent

def find_data_file(filename: str, alternative_names: Optional[List[str]] = None) -> Path:
    filenames_to_check = [filename]
    if alternative_names:
        for a in alternative_names:
            if a not in filenames_to_check:
                filenames_to_check.append(a)
                
    search_dirs = []
    env_dir = os.environ.get("CRPI_DATA_DIR")
    if env_dir:
        search_dirs.append(Path(env_dir))
        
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
                
    searched_paths_str = "\n  - " + "\n  - ".join(str(d) for d in search_dirs)
    raise FileNotFoundError(
        f"Required dataset '{filename}' (or alternatives {alternative_names}) not found.\n"
        f"Searched candidate directories:{searched_paths_str}\n"
        f"Please verify raw datasets exist in '{PROJECT_ROOT / 'Data'}' or set CRPI_DATA_DIR."
    )

files = [
    ("ball_by_ball", "ball_by_ball.csv", ["6af855c0e8386_ball_by_ball.csv"]),
    ("matches", "matches.csv", None),
    ("competitions", "competitions.csv", None),
    ("teams", "teams.csv", None),
    ("competition_team_player_mapping", "competition_team_player_mapping.csv", None),
    ("playing_eleven", "playing_eleven.csv", None),
]

print("Testing path resolution:")
for key, fn, alts in files:
    res = find_data_file(fn, alts)
    print(f"  {key} -> {res} (exists={res.exists()}, is_file={res.is_file()})")
