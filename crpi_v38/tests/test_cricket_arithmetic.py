"""
crpi_v38/tests/test_cricket_arithmetic.py
Automated tests for exact cricket overs arithmetic, legal-ball parsing,
and fractional over validation (Phase 2.2.1 Section 3).
"""

import pytest
from crpi_v38.src.etl_utils import parse_cricket_overs_to_balls


def test_fractional_cricket_overs():
    """Verify exact cricket notation base-6 arithmetic: O.B = (O * 6) + B."""
    # 5.2 overs means 5 completed overs (30 balls) + 2 balls = 32 balls
    assert parse_cricket_overs_to_balls(5.2) == 32
    assert parse_cricket_overs_to_balls("5.2") == 32
    
    # 15.3 overs means 15 completed overs (90 balls) + 3 balls = 93 balls
    assert parse_cricket_overs_to_balls(15.3) == 93
    assert parse_cricket_overs_to_balls("15.3") == 93
    
    # Boundary: 0.1 overs = 1 ball; 0.5 overs = 5 balls
    assert parse_cricket_overs_to_balls(0.1) == 1
    assert parse_cricket_overs_to_balls(0.5) == 5


def test_standard_completed_overs():
    """Verify standard completed overs (18 overs, 19 overs, 20 overs)."""
    assert parse_cricket_overs_to_balls(18) == 108
    assert parse_cricket_overs_to_balls(18.0) == 108
    assert parse_cricket_overs_to_balls("18") == 108
    
    assert parse_cricket_overs_to_balls(19) == 114
    assert parse_cricket_overs_to_balls(19.0) == 114
    assert parse_cricket_overs_to_balls("19") == 114
    
    assert parse_cricket_overs_to_balls(20) == 120
    assert parse_cricket_overs_to_balls(20.0) == 120


def test_revised_innings_allocations_in_balls():
    """Verify matches.csv revised overs stored directly in total legal balls (> 20)."""
    assert parse_cricket_overs_to_balls(90.0) == 90    # 15 overs * 6 = 90 balls
    assert parse_cricket_overs_to_balls(108.0) == 108  # 18 overs * 6 = 108 balls
    assert parse_cricket_overs_to_balls(114.0) == 114  # 19 overs * 6 = 114 balls
    assert parse_cricket_overs_to_balls(72.0) == 72    # 12 overs * 6 = 72 balls
    assert parse_cricket_overs_to_balls(54.0) == 54    # 9 overs * 6 = 54 balls


def test_invalid_cricket_notation():
    """Verify that remaining balls component B >= 6 raises ValueError."""
    with pytest.raises(ValueError):
        parse_cricket_overs_to_balls(5.6)
        
    with pytest.raises(ValueError):
        parse_cricket_overs_to_balls("12.8")
        
    with pytest.raises(ValueError):
        parse_cricket_overs_to_balls("3.7")
