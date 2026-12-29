"""
Stage 3 Regression Tests: Packaging, Strict Dataset Isolation, and Cross-Platform Checksums (C3-01..C3-05).
"""

import hashlib
import importlib
import os
import tomllib
from pathlib import Path

import pandas as pd
import pytest

from crpi_v38.src import config as cfg
from crpi_v38.src import etl_utils
from crpi_v38.tests.test_phase7_research_verification import (
    APPROVED_P7_R11_LF_SHA256,
    verify_artifact_checksum_record,
)


# =============================================================================
# A. Strict Dataset Isolation (C3-02)
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier2_synthetic_integration
def test_c3_02_strict_dataset_isolation_and_load_raw_data(monkeypatch, tmp_path):
    try:
        # 1. Strict mode with missing CRPI_DATA_DIR fails safely
        monkeypatch.setenv("CRPI_STRICT_DATA_DIR", "1")
        monkeypatch.delenv("CRPI_DATA_DIR", raising=False)
        with pytest.raises(FileNotFoundError, match="CRPI_DATA_DIR is not set"):
            cfg.find_data_file("matches.csv")

        # 2. Import / reload safety without raw files and no fallback to bundled Data/
        empty_dir = tmp_path / "empty_ext"
        empty_dir.mkdir()
        monkeypatch.setenv("CRPI_DATA_DIR", str(empty_dir))
        importlib.reload(cfg)
        assert not str(cfg.RAW_DATA_PATHS["matches"]).startswith(str(cfg.PROJECT_ROOT / "Data"))
        default_p = cfg.find_data_file_or_default("matches.csv")
        assert default_p.is_relative_to(empty_dir.resolve()) and not default_p.exists()

        # 2b. Path traversal & external symlink escaping CRPI_DATA_DIR must be rejected under strict mode
        outside_file = tmp_path / "outside_secret.csv"
        outside_file.write_text("match_id,year\n999,2026\n", encoding="utf-8")
        with pytest.raises(FileNotFoundError, match="Strict data isolation violation"):
            cfg.find_data_file("../outside_secret.csv")

        symlink_path = empty_dir / "matches.csv"
        try:
            os.symlink(outside_file, symlink_path)
            symlink_created = True
        except OSError:
            symlink_created = False
        if symlink_created:
            with pytest.raises(FileNotFoundError, match="Strict data isolation violation"):
                cfg.find_data_file("matches.csv")
            fallback_p = cfg.find_data_file_or_default("matches.csv")
            assert not fallback_p.exists()
            symlink_path.unlink()

        # 3. Empty external directory must fail even if repository Data/ exists
        with pytest.raises(FileNotFoundError, match="strict isolation mode"):
            cfg.find_data_file("matches.csv")
        with pytest.raises(FileNotFoundError):
            etl_utils.load_raw_data()

        # 4. Partial external directory must NOT silently mix external & bundled Data/
        partial_dir = tmp_path / "partial_ext"
        partial_dir.mkdir()
        (partial_dir / "matches.csv").write_text("match_id,year\n1,2024\n", encoding="utf-8")
        monkeypatch.setenv("CRPI_DATA_DIR", str(partial_dir))
        assert cfg.find_data_file("matches.csv") == (partial_dir / "matches.csv").resolve()
        with pytest.raises(FileNotFoundError, match="strict isolation mode"):
            etl_utils.load_raw_data()

        # 5. Completely populated external dir (with alternative filename for ball_by_ball)
        full_dir = tmp_path / "full_ext"
        full_dir.mkdir()
        (full_dir / "6af855c0e8386_ball_by_ball.csv").write_text("match_id,innings\n99,1\n", encoding="utf-8")
        for fn in ["matches.csv", "competitions.csv", "teams.csv", "competition_team_player_mapping.csv", "playing_eleven.csv"]:
            (full_dir / fn).write_text("id,val\n1,ok\n", encoding="utf-8")
        monkeypatch.setenv("CRPI_DATA_DIR", str(full_dir))
        loaded = etl_utils.load_raw_data()
        assert set(loaded.keys()) == {
            "ball_by_ball", "matches", "competitions", "teams",
            "competition_team_player_mapping", "playing_eleven",
        }
        assert int(loaded["ball_by_ball"].iloc[0]["match_id"]) == 99

        # 6. Non-strict mode falls back to Data/ when present
        monkeypatch.setenv("CRPI_STRICT_DATA_DIR", "0")
        monkeypatch.setenv("CRPI_DATA_DIR", str(empty_dir))
        if (cfg.PROJECT_ROOT / "Data" / "matches.csv").exists():
            resolved = cfg.find_data_file("matches.csv")
            assert resolved == (cfg.PROJECT_ROOT / "Data" / "matches.csv").resolve()
    finally:
        monkeypatch.delenv("CRPI_STRICT_DATA_DIR", raising=False)
        monkeypatch.delenv("CRPI_DATA_DIR", raising=False)
        importlib.reload(cfg)


# =============================================================================
# B. Cross-Platform Historical Integrity & Negative Controls (C3-03)
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c3_03_cross_platform_checksums_and_negative_controls(tmp_path):
    lf_text = b"col1,col2\nalpha,1\nbeta,2\n"
    crlf_text = b"col1,col2\r\nalpha,1\r\nbeta,2\r\n"
    expected_lf_hash = hashlib.sha256(lf_text).hexdigest()

    # 1. Both LF and CRLF checkouts pass for text files
    p_lf = tmp_path / "sample_lf.csv"
    p_crlf = tmp_path / "sample_crlf.csv"
    p_lf.write_bytes(lf_text)
    p_crlf.write_bytes(crlf_text)
    verify_artifact_checksum_record(p_lf, expected_lf_hash, "sample.csv")
    verify_artifact_checksum_record(p_crlf, expected_lf_hash, "sample.csv")

    # 2. Single-character modification fails
    p_char = tmp_path / "bad_char.csv"
    p_char.write_bytes(b"col1,col2\nalpha,1\nbeta,3\n")
    with pytest.raises(AssertionError, match="modified unexpectedly"):
        verify_artifact_checksum_record(p_char, expected_lf_hash, "bad_char.csv")

    # 3. Trailing whitespace modification fails
    p_ws = tmp_path / "bad_ws.csv"
    p_ws.write_bytes(b"col1,col2\nalpha,1 \nbeta,2\n")
    with pytest.raises(AssertionError, match="modified unexpectedly"):
        verify_artifact_checksum_record(p_ws, expected_lf_hash, "bad_ws.csv")

    # 4. Changed final newline fails
    p_nl = tmp_path / "bad_nl.csv"
    p_nl.write_bytes(b"col1,col2\nalpha,1\nbeta,2")
    with pytest.raises(AssertionError, match="modified unexpectedly"):
        verify_artifact_checksum_record(p_nl, expected_lf_hash, "bad_nl.csv")

    # 5. Binary-byte modification (even on UTF-8-decodable bytes inside a .parquet) fails
    p_bin = tmp_path / "sample.parquet"
    p_bin.write_bytes(lf_text)
    bin_hash = hashlib.sha256(lf_text).hexdigest()
    verify_artifact_checksum_record(p_bin, bin_hash, "sample.parquet")
    p_bin.write_bytes(crlf_text)
    with pytest.raises(AssertionError, match="binary artifact modified"):
        verify_artifact_checksum_record(p_bin, bin_hash, "sample.parquet")

    # 6. Missing historical artifact fails
    with pytest.raises(AssertionError, match="Locked file missing"):
        verify_artifact_checksum_record(tmp_path / "missing.csv", expected_lf_hash, "missing.csv")

    # 7. Unauthorized modification to P7-R11 exception fails even with expected keywords
    p_exc = tmp_path / "04_validation_output.py"
    p_exc.write_bytes(b"# allow_legacy_contaminated_reproduction=True --legacy-repro tampered\n")
    with pytest.raises(AssertionError, match="Unauthorized modification to P7-R11 exception"):
        verify_artifact_checksum_record(p_exc, "0" * 64, "crpi_v38/04_validation_output.py")

    # 8. Approved P7-R11 hashes are registered and non-empty
    assert len(APPROVED_P7_R11_LF_SHA256) == 2


# =============================================================================
# C. Packaging & Dependency Metadata Consistency (C3-01, C3-04, C3-05)
# =============================================================================


@pytest.mark.synthetic_ci
@pytest.mark.tier1_unit
def test_c3_01_and_c3_04_packaging_and_dependency_metadata():
    root = cfg.PROJECT_ROOT
    pyproj = tomllib.loads((root / "pyproject.toml").read_text(encoding="utf-8"))
    assert pyproj["project"]["requires-python"] == ">=3.12"
    assert "playwright>=1.50.0" in pyproj["project"]["optional-dependencies"]["browser"]

    find_cfg = pyproj["tool"]["setuptools"]["packages"]["find"]
    assert "crpi_v38*" in find_cfg["include"]
    for excluded in ("Data*", "scratch*", "crpi_v38.data*", "crpi_v38.outputs*"):
        assert excluded in find_cfg["exclude"]
    assert pyproj["tool"]["setuptools"]["include-package-data"] is False

    req_txt = (root / "requirements.txt").read_text(encoding="utf-8")
    assert ">= 3.12" in req_txt and ">= 3.10" not in req_txt
    assert "scikit-learn" in req_txt and "python-pptx" in req_txt
