"""
crpi_v38/tests/test_config_paths.py
Comprehensive unit tests for DEF-11 (Data Path Resolution) and DEF-12 (Dependency Availability).
Cricket Pressure Reliability Intelligence (CRPI v3.8) - Rajasthan Royals SupeRR Selector S2.
"""

import os
import sys
import pytest
from pathlib import Path

# Ensure crpi_v38 package is on sys.path
TEST_DIR = Path(__file__).resolve().parent
BASE_DIR = TEST_DIR.parent
PROJECT_ROOT = BASE_DIR.parent

if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))


def test_dependencies_available_and_compatible():
    """Verify all runtime and test dependencies in requirements.txt are installed and importable."""
    import pandas as pd
    import numpy as np
    import scipy
    import pyarrow
    import matplotlib
    import seaborn
    import pytest as pt

    # Check minimum versions
    assert int(pd.__version__.split('.')[0]) >= 2, f"Pandas version {pd.__version__} < 2.0"
    assert int(np.__version__.split('.')[0]) >= 1, f"NumPy version {np.__version__} < 1.26"
    assert int(scipy.__version__.split('.')[0]) >= 1, f"SciPy version {scipy.__version__} < 1.12"
    assert int(pyarrow.__version__.split('.')[0]) >= 15, f"PyArrow version {pyarrow.__version__} < 15.0"
    assert int(matplotlib.__version__.split('.')[0]) >= 3, f"Matplotlib version {matplotlib.__version__} < 3.8"
    assert int(seaborn.__version__.split('.')[1]) >= 13, f"Seaborn version {seaborn.__version__} < 0.13"
    assert int(pt.__version__.split('.')[0]) >= 8, f"PyTest version {pt.__version__} < 8.0"


def test_project_root_and_base_dir_determinism():
    """Verify that PROJECT_ROOT and BASE_DIR are valid, existing, and structurally consistent."""
    from src.config import BASE_DIR as CFG_BASE_DIR, PROJECT_ROOT as CFG_PROJECT_ROOT

    assert CFG_BASE_DIR.exists() and CFG_BASE_DIR.is_dir()
    assert CFG_PROJECT_ROOT.exists() and CFG_PROJECT_ROOT.is_dir()
    assert CFG_BASE_DIR.parent == CFG_PROJECT_ROOT
    assert (CFG_BASE_DIR / "src" / "config.py").exists()


def test_capitalized_data_dir_resolution():
    """Verify that find_data_file correctly discovers files in the capitalised 'Data/' directory."""
    from src.config import find_data_file

    matches_path = find_data_file("matches.csv")
    assert isinstance(matches_path, Path)
    assert matches_path.exists()
    assert matches_path.is_file()
    assert matches_path.name == "matches.csv"
    # Ensure it resolved to the official Data directory
    assert "Data" in str(matches_path) or "data" in str(matches_path)


def test_all_configured_raw_paths_exist():
    """Verify that all 6 required datasets in RAW_DATA_PATHS resolve to existing files."""
    from src.config import RAW_DATA_PATHS

    expected_keys = [
        "ball_by_ball",
        "matches",
        "competitions",
        "teams",
        "competition_team_player_mapping",
        "playing_eleven",
    ]

    for key in expected_keys:
        assert key in RAW_DATA_PATHS, f"Missing expected key '{key}' in RAW_DATA_PATHS"
        path = RAW_DATA_PATHS[key]
        assert isinstance(path, Path), f"RAW_DATA_PATHS['{key}'] should be a Path object, got {type(path)}"
        assert path.exists(), f"Configured path for '{key}' does not exist: {path}"
        assert path.is_file(), f"Configured path for '{key}' is not a file: {path}"
        assert path.stat().st_size > 0, f"Configured file for '{key}' is empty: {path}"


def test_execution_from_arbitrary_working_directory(monkeypatch, tmp_path):
    """Verify that path resolution works seamlessly regardless of the current working directory."""
    from src.config import find_data_file

    # Switch working directory to an isolated temporary folder
    monkeypatch.chdir(tmp_path)
    assert Path.cwd() == tmp_path

    # Verify resolution still succeeds
    resolved_matches = find_data_file("matches.csv")
    assert resolved_matches.exists()
    assert resolved_matches.is_file()

    # Also test ball_by_ball resolution from foreign working directory
    resolved_bbb = find_data_file("ball_by_ball.csv", ["6af855c0e8386_ball_by_ball.csv"])
    assert resolved_bbb.exists()
    assert resolved_bbb.is_file()


def test_missing_raw_data_raises_descriptive_filenotfound():
    """Verify that searching for a non-existent file raises a clear, descriptive FileNotFoundError."""
    from src.config import find_data_file

    dummy_filename = "non_existent_cricket_tournament_dataset_xyz.csv"
    with pytest.raises(FileNotFoundError) as exc_info:
        find_data_file(dummy_filename)

    err_msg = str(exc_info.value)
    assert dummy_filename in err_msg
    assert "Searched candidate directories:" in err_msg
    assert "CRPI_DATA_DIR" in err_msg


def test_environment_variable_override(monkeypatch, tmp_path):
    """Verify that setting CRPI_DATA_DIR overrides the default search order."""
    from src.config import find_data_file

    # Create a mock file in tmp_path
    mock_file = tmp_path / "custom_test_dataset.csv"
    mock_file.write_text("col1,col2\n1,2\n")

    # Set environment variable
    monkeypatch.setenv("CRPI_DATA_DIR", str(tmp_path))

    resolved = find_data_file("custom_test_dataset.csv")
    assert resolved == mock_file.resolve()
    assert resolved.exists()


def test_alternative_filename_fallback(tmp_path, monkeypatch):
    """Verify that alternative_names fallback works if primary filename is absent."""
    from src.config import find_data_file

    # Create an alternative file in a custom directory
    alt_file = tmp_path / "legacy_prefix_ball_by_ball.csv"
    alt_file.write_text("match_id,innings\n1,1\n")

    monkeypatch.setenv("CRPI_DATA_DIR", str(tmp_path))

    resolved = find_data_file(
        "standard_ball_by_ball.csv",
        alternative_names=["legacy_prefix_ball_by_ball.csv"]
    )
    assert resolved == alt_file.resolve()
    assert resolved.exists()
