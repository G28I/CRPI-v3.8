"""
Stage 4 Dashboard Consistency & Offline Integrity Regression Tests.
Verifies the regenerated Phase 7 professional release dashboard artifacts
without modifying the immutable historical submission.
"""

import json
import re
from pathlib import Path

import pytest


ROOT = Path(__file__).resolve().parents[2]
REL_DASH = ROOT / "crpi_v38" / "outputs" / "phase_7" / "professional_release" / "dashboard"


def _reject_non_finite(const: str) -> None:
    raise ValueError(f"Invalid non-finite JSON literal: {const}")


@pytest.mark.tier4_artifact_integrity
def test_stage4_dashboard_json_js_parity_and_completeness():
    json_path = REL_DASH / "dashboard_data.json"
    js_path = REL_DASH / "dashboard_data.js"
    assert json_path.exists(), "dashboard_data.json missing"
    assert js_path.exists(), "dashboard_data.js missing"

    data_json = json.loads(json_path.read_text(encoding="utf-8"), parse_constant=_reject_non_finite)
    raw_js = js_path.read_text(encoding="utf-8")
    assert raw_js.startswith("window.CRPI_DATA = ")
    data_js = json.loads(
        raw_js[len("window.CRPI_DATA = "):].rstrip(";\n "),
        parse_constant=_reject_non_finite,
    )
    assert data_json == data_js

    assert len(data_json["batters"]) == 129
    assert len(data_json["bowlers"]) == 141

    p7 = data_json["phase7"]
    shortlist = p7["tactical_shortlist"]
    assert len(shortlist) == 30
    assert sum(1 for r in shortlist if r["discipline"] == "Batting") == 15
    assert sum(1 for r in shortlist if r["discipline"] == "Bowling") == 15

    # Decision Register & Timeline schemas must be populated without blank titles
    assert len(data_json["decision_register"]) >= 12
    for row in data_json["decision_register"]:
        assert row.get("decision_id")
        assert row.get("area") or row.get("title")
        assert row.get("selected_approach") or row.get("adopted_choice")

    assert len(data_json["project_phases"]) >= 14
    for ph in data_json["project_phases"]:
        assert ph.get("phase_id") or ph.get("phase")
        assert ph.get("objective") or ph.get("core_mandate")

    # Test inventory counts must come from dynamic AST discovery + verified summary
    ts = p7.get("test_summary", {})
    assert ts.get("collected_total", 0) >= 167
    assert ts.get("modules", 0) >= 18
    assert ts.get("ci_status") == "VERIFIED"
    assert ts.get("ci_executed_passed", 0) >= 32

    # Paired forecast baselines must include direction-aware significance
    fc_pairs = p7.get("paired_all_impact", [])
    assert len(fc_pairs) > 0
    assert any("delta_spearman_direction" in row for row in fc_pairs)


@pytest.mark.tier4_artifact_integrity
def test_stage4_dashboard_html_offline_fonts_and_embedded_payload():
    html_path = REL_DASH / "index.html"
    assert html_path.exists(), "professional_release/dashboard/index.html missing"
    html = html_path.read_text(encoding="utf-8")

    assert "fonts.googleapis.com" not in html
    assert "fonts.gstatic.com" not in html
    plain_text = " ".join(re.sub(r"<[^>]+>", " ", html).split())
    assert "made by Ch Ramakrishna with Love" in plain_text
    assert "window.CRPI_P7 =" in html
    assert "Math.min(p.hp_balls / 900, 1)" not in html
    assert "_computeScatterDomains" in html
    assert "p7-table-wrap" in html
    assert "function fmtSigned(" in html
    assert "+${p.delta_sr" not in html and "+${p.delta_econ" not in html and "+${p.impact_rate" not in html
    assert "DR-BA Ret % (P7.3)" in html and "Hist. P6.2.3 Ret" in html
    assert "Historical Phase 7.8 snapshot" in html
    assert "filteredPlayers.slice(0, 50)" not in html
    assert "onLabSortSelectChange" in html
    assert "function fmtPctOrNA(" in html
    assert "${_fmt(ex.dr_ba_uncond_top10_pct)}%" not in html
    assert "${fmtPctOrNA(ex.dr_ba_uncond_top10_pct, 1)}" in html
    assert "Sorted by ${sortLabels[labSortCol]" in html
    assert "#timelineContainer" in html and "overflow-wrap: anywhere" in html
    assert re.search(r"window\.CRPI_P7\s*=", html) is not None


@pytest.mark.tier4_artifact_integrity
def test_stage4_uncertainty_reconciles_against_bootstrap_csv():
    import pandas as pd
    data_json = json.loads((REL_DASH / "dashboard_data.json").read_text(encoding="utf-8"), parse_constant=_reject_non_finite)
    boot_csv = ROOT / "crpi_v38" / "outputs" / "phase_7" / "bootstrap" / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv"
    df = pd.read_csv(boot_csv)
    rabada_row = df[(df["player_id"] == 3628) & (df["discipline"] == "Bowling")].iloc[0]
    rabada_extra = data_json["phase7"]["player_extra"]["Bowling|3628"]
    assert abs(float(rabada_extra["dr_ba_uncond_top10_pct"]) - float(rabada_row["dr_ba_uncond_top10_pct"])) < 1e-6
    rabada_hist = next(b for b in data_json["bowlers"] if b["player_id"] == 3628)
    assert round(rabada_hist["unconditional_retention_prob"] * 100, 1) == 23.2
    assert round(float(rabada_extra["dr_ba_uncond_top10_pct"]), 1) == 5.5
