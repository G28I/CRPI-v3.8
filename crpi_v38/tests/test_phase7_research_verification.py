"""
crpi_v38/tests/test_phase7_research_verification.py
Phase 7 Comprehensive Local Dataset & Deliverable Verification Suite (@pytest.mark.requires_data).

Validates on full authoritative local fixtures:
  1. Exact numerical parity of Policy A Model C scores vs locked historical CSVs (<= 1e-13).
  2. SHA-256 immutability across all 122 non-dashboard historical submission files, raw Data,
     processed parquets, and pipeline entry scripts.
  3. Phase 7.2 chronological role leakage removal invariance (future perturbation delta == 0.0).
  4. Phase 7.3 1,000-replicate baseline-aware & dynamic-role bootstrap parity & convergence.
  5. Phase 7.4, 7.5, 7.6, and 7.7 research output integrity & schema completeness.
"""

import hashlib
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import OUTPUTS_DIR, PROCESSED_DATA_DIR
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi

pytestmark = pytest.mark.requires_data

PHASE7_OUT = OUTPUTS_DIR / "phase_7"
BASELINE_PARQUET = PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet"


@pytest.mark.skipif(not BASELINE_PARQUET.exists(), reason="Authoritative primary_pressure_baseline.parquet not mounted")
@pytest.mark.tier3_computational_research
def test_model_c_exact_parity_with_locked_historical_csvs():
    """Verify code edits (DEF-P7-03..07) preserve 0.0 / machine-precision identity on locked Model C rankings."""
    df = pd.read_parquet(BASELINE_PARQUET)
    prod_bat = calculate_batting_crpi(df, use_tier_multiplier=False)
    prod_bowl = calculate_bowling_crpi(df, use_tier_multiplier=False)

    locked_bat = pd.read_csv(OUTPUTS_DIR / "final_submission" / "rankings" / "final_model_c_batters_full.csv")
    locked_bowl = pd.read_csv(OUTPUTS_DIR / "final_submission" / "rankings" / "final_model_c_bowlers_full.csv")

    mb = prod_bat[prod_bat["is_qualified"]].merge(locked_bat[locked_bat["is_qualified"]], on="player_id", suffixes=("_p", "_l"))
    mw = prod_bowl[prod_bowl["is_qualified"]].merge(locked_bowl[locked_bowl["is_qualified"]], on="player_id", suffixes=("_p", "_l"))

    assert len(mb) == 129
    assert len(mw) == 141
    assert np.max(np.abs(mb["crpi_score_p"] - mb["crpi_score_l"])) <= 1e-13
    assert np.max(np.abs(mw["crpi_score_p"] - mw["crpi_score_l"])) <= 1e-13
    assert (mb["qualified_rank_p"] == mb["qualified_rank_l"]).all()
    assert (mw["qualified_rank_p"] == mw["qualified_rank_l"]).all()


@pytest.mark.tier4_artifact_integrity
def test_historical_submission_immutability_checksums():
    """Verify raw data, processed parquets, pipeline scripts, and ALL 133 final_submission files remain unaltered."""
    chk_path = PHASE7_OUT / "governance" / "HISTORICAL_SUBMISSION_CHECKSUMS.csv"
    assert chk_path.exists(), "HISTORICAL_SUBMISSION_CHECKSUMS.csv missing"
    chk = pd.read_csv(chk_path)

    # All historical categories (including final_submission/dashboard/*) are strictly immutable vs 585ea00,
    # except P7-R11 authorized closure of legacy contaminated CLI temporal entry points (04_validation_output.py, 05_phase5_validator.py).
    authorized_p7_r11_pipeline = {
        "crpi_v38/04_validation_output.py",
        "crpi_v38/05_phase5_validator.py",
    }
    immutable_cats = {"raw_data", "processed_data", "pipeline_script", "outputs_root", "final_submission"}
    checked = 0
    for _, r in chk.iterrows():
        rel = str(r["path"]).replace("\\", "/")
        cat = str(r["category"])
        if cat in immutable_cats:
            fp = ROOT / rel
            assert fp.exists(), f"Locked file missing: {rel}"
            h = hashlib.sha256(fp.read_bytes()).hexdigest()
            if rel in authorized_p7_r11_pipeline:
                assert h != r["sha256"], f"Expected P7-R11 temporal closure edit in {rel}"
                txt = fp.read_text(encoding="utf-8")
                assert "allow_legacy_contaminated_reproduction=True" in txt and "--legacy-repro" in txt
            else:
                assert h == r["sha256"], f"Immutable artifact modified unexpectedly: {rel}"
            checked += 1
    assert checked >= 211

    fin_files = sorted(p for p in (OUTPUTS_DIR / "final_submission").rglob("*") if p.is_file())
    assert len(fin_files) == 133, f"Expected exact 133 historical submission files, found {len(fin_files)}"
    assert not (OUTPUTS_DIR / "final_submission" / "dashboard" / "charts").exists()


@pytest.mark.tier4_artifact_integrity
def test_phase7_1_and_7_2_audit_deliverables():
    """Verify clean-room audit & temporal future-perturbation invariance logs."""
    p71 = json.loads((PHASE7_OUT / "mathematical_audit" / "phase7_1_audit_results.json").read_text(encoding="utf-8"))
    assert len(p71["synthetic_checks"]) == 11
    assert all(bool(item[1]) for item in p71["synthetic_checks"])
    rp = p71["real_data_parity"]
    assert rp["bat_max_score_diff"] <= 1e-12
    assert rp["bowl_max_score_diff"] <= 1e-12
    assert rp["bat_rank_diffs"] == 0
    assert rp["bowl_rank_diffs"] == 0

    pert = pd.read_csv(PHASE7_OUT / "temporal_validation" / "FUTURE_PERTURBATION_TEST_RESULTS.csv")
    safe_rows = pert[pert["pipeline"].str.contains("Leakage-Safe", case=False)]
    assert len(safe_rows) == 2
    assert (safe_rows["invariance_pass"] == True).all()
    assert (safe_rows["max_historical_score_delta"] == 0.0).all()


@pytest.mark.tier4_artifact_integrity
def test_phase7_3_bootstrap_parity_and_convergence():
    """Verify 1,000 baseline-aware + role-aware replicates, parity <= 1e-12, and convergence."""
    p73 = json.loads((PHASE7_OUT / "bootstrap" / "phase7_3_summary.json").read_text(encoding="utf-8"))
    assert p73["n_replicates"] == 1000
    for pr in p73["parity_verification"]:
        assert pr["bat_max_score_diff"] <= 1e-12
        assert pr["bowl_max_score_diff"] <= 1e-12
        assert pr["bat_rank_diffs"] == 0
        assert pr["bowl_rank_diffs"] == 0

    assert p73["split_half_convergence"]["Batting"]["split_half_retention_spearman"] >= 0.94
    assert p73["split_half_convergence"]["Bowling"]["split_half_retention_spearman"] >= 0.92

    comp = pd.read_csv(PHASE7_OUT / "bootstrap" / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv")
    assert len(comp) == 270
    mc = pd.read_csv(PHASE7_OUT / "bootstrap" / "MONTE_CARLO_DIAGNOSTICS.csv")
    assert set(mc["iterations_B"].unique()) == {50, 100, 250, 500, 1000}


@pytest.mark.tier4_artifact_integrity
def test_phase7_4_to_7_7_artifacts_integrity():
    """Verify sensitivity interaction grid, calibration, walk-forward forecasting, and tactical matrices."""
    inter = pd.read_csv(PHASE7_OUT / "sensitivity" / "PARAMETER_INTERACTION_RESULTS.csv")
    assert len(inter) == 36
    dyn = pd.read_csv(PHASE7_OUT / "sensitivity" / "DYNAMIC_PAR_COMPARISON.csv")
    assert len(dyn) == 6
    with open(PHASE7_OUT / "sensitivity" / "pressure_construct_validity.json", encoding="utf-8") as f:
        cv = json.load(f)["cricket_state_contrast"]
    assert cv["High Pressure (Q >= 70)"]["wicket_rate_pct"] > cv["Low Pressure (Q < 30)"]["wicket_rate_pct"]

    loco = pd.read_csv(PHASE7_OUT / "competition_calibration" / "LEAVE_ONE_COMPETITION_OUT_RESULTS.csv")
    assert len(loco) == 5
    wf_base = pd.read_csv(PHASE7_OUT / "predictive_research" / "BASELINE_MODEL_COMPARISON.csv")
    assert len(wf_base) == 56
    mat = pd.read_csv(PHASE7_OUT / "tactical_intelligence" / "PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv")
    assert len(mat) == 270


@pytest.mark.tier4_artifact_integrity
def test_phase7_9_upgraded_dashboard_integrity():
    """Verify separate professional release dashboard preserves locked Top-10 rankings without touching historical files."""
    fin_dir = ROOT / "crpi_v38" / "outputs" / "final_submission" / "dashboard"
    rel_dir = PHASE7_OUT / "professional_release" / "dashboard"

    fin_data = json.loads((fin_dir / "dashboard_data.json").read_text(encoding="utf-8"))
    rel_data = json.loads((rel_dir / "dashboard_data.json").read_text(encoding="utf-8"))
    assert "phase7" in rel_data and "phase7" not in fin_data
    assert "window.CRPI_P7 =" not in (fin_dir / "index.html").read_text(encoding="utf-8")

    for disc in ("batters", "bowlers"):
        assert len(fin_data[disc]) == len(rel_data[disc])
        for a, b in zip(fin_data[disc][:10], rel_data[disc][:10]):
            assert a["player_id"] == b["player_id"]
            assert a["player_name"] == b["player_name"]
            assert a["qualified_rank"] == b["qualified_rank"]
            assert a["crpi_score"] == b["crpi_score"]

    html_txt = (rel_dir / "index.html").read_text(encoding="utf-8")
    assert "made by Ch Ramakrishna with" in html_txt and "Love" in html_txt
    assert html_txt.count("window.CRPI_P7 =") == 1
    assert html_txt.count("function openPlayerProfile(") == 1
    assert html_txt.count("function renderResearchData(") == 1
    for chart_name in (
        "p7_bootstrap_conditional_vs_baseline_aware.png",
        "p7_parameter_sensitivity_and_eb.png",
        "p7_competition_bias_and_crossover.png",
        "p7_track_b_walkforward_forecasting.png",
        "p7_tactical_matchup_quadrant.png",
    ):
        assert (rel_dir / "charts" / chart_name).exists()


@pytest.mark.requires_data
@pytest.mark.tier4_artifact_integrity
def test_phase7_10_hardcoded_audit_and_live_sensitivity_recomputation():
    """Verify P7-R03 live Phase 5 sensitivity computations & Phase 7.10.3 errata records."""
    corr_dir = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"
    audit_path = corr_dir / "HARDCODED_RESULTS_AUDIT.csv"
    assert audit_path.exists(), "HARDCODED_RESULTS_AUDIT.csv missing"
    df = pd.read_csv(audit_path)
    assert len(df) == 28
    assert (df["correction_status"] == "REPLACED_WITH_LIVE_COMPUTATION").all()

    # Verify live smoothing k in {15,30,60} gives 10/10 overlap (disproving legacy hardcoded 9)
    sm = df[df["experiment"].str.startswith("Lookup smoothing", na=False)]
    assert len(sm) == 6
    assert (sm["recomputed_model_d_value"] == 10.0).all()
    assert (sm["recomputed_model_c_value"] == 10.0).all()

    # Verify Model C Top-20 Bowlers Tier primary share matches live 8 IPL / 12 T20I
    tc_ipl = df[df["experiment"] == "Primary-HP-Tier Top-20 Count [IPL] :: bowlers_in_top20"]
    tc_t20 = df[df["experiment"] == "Primary-HP-Tier Top-20 Count [T20I] :: bowlers_in_top20"]
    assert float(tc_ipl.iloc[0]["recomputed_model_c_value"]) == 8.0
    assert float(tc_t20.iloc[0]["recomputed_model_c_value"]) == 12.0
    assert (corr_dir / "HISTORICAL_RESEARCH_ERRATA.md").exists()


@pytest.mark.requires_data
@pytest.mark.tier4_artifact_integrity
def test_phase7_10_temporal_and_paired_forecasting_verification():
    """Verify P7-R04..R07 perturbation invariance (0.0), OOT exact reproduction, and paired diffs."""
    corr_dir = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"

    pert = pd.read_csv(corr_dir / "FUTURE_PERTURBATION_TEST_RESULTS.csv")
    assert len(pert) == 5
    assert bool(pert["invariance_pass"].all())
    assert float(pert["max_abs_diff"].max()) == 0.0

    prior = pd.read_csv(corr_dir / "HISTORICAL_PRIOR_INVARIANCE_RESULTS.csv")
    assert len(prior) == 5
    assert bool(prior["invariance_pass"].all())

    repro = pd.read_csv(corr_dir / "HISTORICAL_PREDICTIVE_METRIC_RECONCILIATION.csv")
    repro_d = repro[repro["model_tested"].str.contains("Model D", na=False)]
    assert len(repro_d) == 4
    assert (repro_d["abs_rho_diff"] == 0.0).all()

    paired = pd.read_csv(corr_dir / "PAIRED_BASELINE_COMPARISON_RESULTS.csv")
    all_tgt = paired[paired["target"] == "target_all_impact"]
    assert len(all_tgt) == 36
    assert int(all_tgt["statistically_superior_to_conv_at_95pct"].sum()) == 0
    # Two-sided distinction flags significant deteriorations (6 rows), zero improvements
    assert (all_tgt["delta_spearman_direction"] != "Significant improvement").all()
    assert (all_tgt["delta_mae_direction"] != "Significant improvement").all()


@pytest.mark.requires_data
@pytest.mark.tier4_artifact_integrity
def test_phase7_10_extended_bootstrap_10_replicate_parity():
    """Verify P7-R08 10-replicate extended naive-vs-vectorized parity across edge regimes."""
    corr_dir = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"
    b_df = pd.read_csv(corr_dir / "BOOTSTRAP_EXTENDED_PARITY_RESULTS.csv")
    assert len(b_df) >= 10
    assert bool(b_df["parity_pass"].all())
    assert int(b_df["bat_identity_mismatches"].sum()) == 0
    assert int(b_df["bowl_identity_mismatches"].sum()) == 0
    assert int(b_df["bat_qual_mismatches"].sum()) == 0
    assert int(b_df["bowl_qual_mismatches"].sum()) == 0
    assert int(b_df["bat_rank_diffs"].sum()) == 0
    assert int(b_df["bowl_rank_diffs"].sum()) == 0
    assert float(b_df["bat_max_score_diff"].max()) <= 1e-12
    assert float(b_df["bowl_max_score_diff"].max()) <= 1e-12


@pytest.mark.requires_data
@pytest.mark.tier4_artifact_integrity
def test_phase7_10_dashboard_builder_historical_read_only():
    """Verify P7-R01 executing build_phase7_dashboard.main() leaves final_submission untouched."""
    import hashlib
    from crpi_v38.research.phase_7.dashboard_builder import build_phase7_dashboard

    hist_dir = ROOT / "crpi_v38" / "outputs" / "final_submission"
    before = {
        str(p.relative_to(hist_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(hist_dir.rglob("*"))
        if p.is_file()
    }
    build_phase7_dashboard.main()
    after = {
        str(p.relative_to(hist_dir)): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(hist_dir.rglob("*"))
        if p.is_file()
    }
    assert before == after, "build_phase7_dashboard.main() mutated crpi_v38/outputs/final_submission/!"
