"""
build_phase7_dashboard.py
Upgrades the CRPI v3.8 Interactive Intelligence Dashboard using verified Phase 7 outputs:
  - Preserves ALL locked historical Model C point estimates, ranks, and Phase 6.2.3 statistics.
  - Enriches every qualified player (270 records) with Phase 7.3 Dynamic-Role Baseline-Aware
    retention/CI metrics + Phase 7.7 Observable Tactical Matchup Splits (Pace/Spin, RHB/LHB, Inn1/Inn2).
  - Replaces the decorative hero canvas with a true data-driven 270-player scatter plot.
  - Implements real Canvas hover preview + click-to-profile interaction in Player Lab.
  - Populates ALL 11 Research & Evidence tabs with full process transparency, formulas,
    live tables, defect resolutions (DEF-P7-01..10), OOT track separation, and Phase 7 charts.
  - Outputs exclusively to:
      crpi_v38/outputs/phase_7/professional_release/dashboard/ (+ data & charts/)
    while reading crpi_v38/outputs/final_submission/dashboard/ strictly as read-only input.
"""

import json
import re
import shutil
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from crpi_v38.research.phase_7.testing.verify_phase7_8_reproducibility import build_ast_test_inventory

OUT_P7 = ROOT / "crpi_v38" / "outputs" / "phase_7"
SRC_DASH = ROOT / "crpi_v38" / "outputs" / "final_submission" / "dashboard"
REL_DASH = OUT_P7 / "professional_release" / "dashboard"
REL_CHARTS = REL_DASH / "charts"
REL_DASH.mkdir(parents=True, exist_ok=True)
REL_CHARTS.mkdir(parents=True, exist_ok=True)


def _clean_json(obj):
    if isinstance(obj, float) and (np.isnan(obj) or np.isinf(obj)):
        return None
    if isinstance(obj, dict):
        return {k: _clean_json(v) for k, v in obj.items()}
    if isinstance(obj, list):
        return [_clean_json(v) for v in obj]
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.floating,)):
        return None if np.isnan(obj) else float(obj)
    return obj


def build_p7_payload(base_data: dict) -> dict:
    boot = pd.read_csv(OUT_P7 / "bootstrap" / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv")
    stab = pd.read_csv(OUT_P7 / "bootstrap" / "RANKING_STABILITY_COMPARISON.csv")
    mc = pd.read_csv(OUT_P7 / "bootstrap" / "MONTE_CARLO_DIAGNOSTICS.csv")
    with open(OUT_P7 / "bootstrap" / "phase7_3_summary.json", encoding="utf-8") as f:
        p73_sum = json.load(f)

    dyn_par = pd.read_csv(OUT_P7 / "sensitivity" / "DYNAMIC_PAR_COMPARISON.csv")
    inter = pd.read_csv(OUT_P7 / "sensitivity" / "PARAMETER_INTERACTION_RESULTS.csv")
    eb_rev = pd.read_csv(OUT_P7 / "sensitivity" / "empirical_bayes_variance_ratio_review.csv")
    with open(OUT_P7 / "sensitivity" / "pressure_construct_validity.json", encoding="utf-8") as f:
        p_const = json.load(f)
    with open(OUT_P7 / "sensitivity" / "phase7_4_summary.json", encoding="utf-8") as f:
        p74_sum = json.load(f)

    comp_res = pd.read_csv(OUT_P7 / "competition_calibration" / "COMPETITION_RESIDUAL_DIAGNOSTICS.csv")
    loco = pd.read_csv(OUT_P7 / "competition_calibration" / "LEAVE_ONE_COMPETITION_OUT_RESULTS.csv")
    with open(OUT_P7 / "competition_calibration" / "crossover_summary.json", encoding="utf-8") as f:
        cross_sum = json.load(f)

    with open(OUT_P7 / "predictive_research" / "track_a_retrospective.json", encoding="utf-8") as f:
        track_a = json.load(f)
    repro_oot = pd.read_csv(OUT_P7 / "predictive_research" / "reported_oot_reproduction.csv")
    wf_base = pd.read_csv(OUT_P7 / "predictive_research" / "BASELINE_MODEL_COMPARISON.csv")
    wf_exp = pd.read_csv(OUT_P7 / "predictive_research" / "EXPERIMENTAL_MODEL_RESULTS.csv")
    paired_csv = OUT_P7 / "corrections" / "phase_7_10_11" / "CORRECTED_PAIRED_BASELINE_COMPARISONS.csv"
    if not paired_csv.exists():
        paired_csv = OUT_P7 / "corrections" / "phase_7_10" / "PAIRED_BASELINE_COMPARISON_RESULTS.csv"
    paired_cmp = pd.read_csv(paired_csv) if paired_csv.exists() else pd.DataFrame()
    ext_par_csv = OUT_P7 / "corrections" / "phase_7_10" / "BOOTSTRAP_EXTENDED_PARITY_RESULTS.csv"
    ext_par_n = int(len(pd.read_csv(ext_par_csv))) if ext_par_csv.exists() else 0

    tact = pd.read_csv(OUT_P7 / "tactical_intelligence" / "PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv")
    shortlist = pd.read_csv(OUT_P7 / "tactical_intelligence" / "RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv")

    with open(OUT_P7 / "mathematical_audit" / "phase7_1_audit_results.json", encoding="utf-8") as f:
        p71 = json.load(f)
    defects = pd.read_csv(OUT_P7 / "governance" / "PHASE_7_CONFIRMED_DEFECTS.csv")
    pert = pd.read_csv(OUT_P7 / "temporal_validation" / "FUTURE_PERTURBATION_TEST_RESULTS.csv")
    orig_vs_safe = pd.read_csv(OUT_P7 / "temporal_validation" / "ORIGINAL_VS_LEAKAGE_SAFE_COMPARISON.csv")

    # Refresh authoritative AST test inventory directly from current crpi_v38/tests/*.py
    inv = build_ast_test_inventory()
    collected_total = int(len(inv))
    collected_synth = int((inv["ci_tier"].str.contains("synthetic_ci")).sum())
    collected_req = int((inv["ci_tier"].str.contains("requires_data")).sum())
    collected_mods = int(inv["module"].nunique())

    # Separate collected tests from verified execution evidence (never assume collected == passed)
    exec_summary_path = OUT_P7 / "testing" / "LATEST_PYTEST_SUMMARY.json"
    exec_ev = {}
    if exec_summary_path.exists():
        exec_ev = json.loads(exec_summary_path.read_text(encoding="utf-8"))
    full_matches_collection = bool(exec_ev.get("collected") == collected_total and exec_ev.get("passed") is not None)
    ci_md_path = OUT_P7 / "corrections" / "phase_7_10" / "DATA_FREE_CI_VERIFICATION.md"
    ci_passed = ci_deselected = None
    if ci_md_path.exists():
        m_ci = re.search(r"(\d+)\s+passed,\s+(\d+)\s+deselected", ci_md_path.read_text(encoding="utf-8"))
        if m_ci:
            ci_passed, ci_deselected = int(m_ci.group(1)), int(m_ci.group(2))
    ci_matches_collection = bool(ci_passed is not None and ci_passed == collected_synth)

    # Build lookup maps keyed by (discipline, player_id)
    boot_map = boot.set_index(["discipline", "player_id"]).to_dict("index")
    tact_map = tact.set_index(["discipline", "player_id"]).to_dict("index")

    player_extra = {}
    for disc_lbl, pool in [("Batting", base_data["batters"]), ("Bowling", base_data["bowlers"])]:
        for p in pool:
            pid = int(p["player_id"])
            bm = boot_map.get((disc_lbl, pid), {})
            tm = tact_map.get((disc_lbl, pid), {})
            player_extra[f"{disc_lbl}|{pid}"] = _clean_json({
                "fr_ba_uncond_top10_pct": bm.get("fr_ba_uncond_top10_pct"),
                "dr_ba_eval_pct": bm.get("dr_ba_eval_pct"),
                "dr_ba_uncond_top10_pct": bm.get("dr_ba_uncond_top10_pct"),
                "dr_ba_cond_top10_pct": bm.get("dr_ba_cond_top10_pct"),
                "dr_ba_median_rank": bm.get("dr_ba_median_rank"),
                "dr_ba_ci90_low": bm.get("dr_ba_ci90_low"),
                "dr_ba_ci90_high": bm.get("dr_ba_ci90_high"),
                "dr_ba_role_switch_pct": bm.get("dr_ba_role_switch_pct"),
                "handed_or_style": tm.get("handed_or_style"),
                "pp_share_pct": tm.get("pp_share_pct"),
                "mid_share_pct": tm.get("mid_share_pct"),
                "death_share_pct": tm.get("death_share_pct"),
                "vs_pace_or_rhb_balls": tm.get("vs_pace_or_rhb_balls"),
                "vs_pace_or_rhb_rate": tm.get("vs_pace_or_rhb_rate"),
                "vs_pace_or_rhb_impact": tm.get("vs_pace_or_rhb_impact"),
                "vs_spin_or_lhb_balls": tm.get("vs_spin_or_lhb_balls"),
                "vs_spin_or_lhb_rate": tm.get("vs_spin_or_lhb_rate"),
                "vs_spin_or_lhb_impact": tm.get("vs_spin_or_lhb_impact"),
                "inn1_balls": tm.get("inn1_balls"),
                "inn1_impact": tm.get("inn1_impact"),
                "inn2_balls": tm.get("inn2_balls"),
                "inn2_impact": tm.get("inn2_impact"),
            })

    # Add Phase 7 timeline milestones seamlessly onto Phase 1-6.2.3
    p7_milestones = [
        {"phase_id": "Phase 7.0", "phase_name": "Dataset Governance & IP Protection", "core_mandate": "Repository exposure & Cricsheet/RR licensing audit", "key_deliverables": "Confirmed CRPI-01 blocker on public remote; 0 secrets leaked; DATA_GOVERNANCE_REGISTER.csv."},
        {"phase_id": "Phase 7.1", "phase_name": "Clean-Room Mathematical Verification", "core_mandate": "Zero-shared-import scalar implementation parity audit", "key_deliverables": "11/11 synthetic checks, 195,210 deliveries exact, 3.55e-14 Bat / 2.13e-14 Bowl parity, 8 defects logged."},
        {"phase_id": "Phase 7.2", "phase_name": "Temporal Leakage & Feature Provenance", "core_mandate": "Eliminate lookahead bias in OOT player roles", "key_deliverables": "Quantified 2022–26 role leakage (max delta 10.9/34.9) vs 0.0 strict chronological invariance."},
        {"phase_id": "Phase 7.3", "phase_name": "Baseline-Aware & Role-Aware Bootstrap", "core_mandate": "1,000 exact refitted replicates (<=2.84e-14 parity)", "key_deliverables": "Exposed Rabada 23.2%->20.7% (baseline refit) -> 5.5% (55.9% role switch), Stubbs 38.6%, Sai Kishore 62.8%; MCSE<=1.58%."},
        {"phase_id": "Phase 7.4", "phase_name": "Dynamic Par, Construct & 36-Cell Sensitivity", "core_mandate": "Test par alternatives, WP leverage & EB variance ratio", "key_deliverables": "Trailing par -1.23 MAE, WP inverse construct rho=-0.27/-0.38, EB implied kp 15.8 Bat / 53.3 Bowl."},
        {"phase_id": "Phase 7.5", "phase_name": "Cross-Competition Calibration & LOCO", "core_mandate": "IPL vs T20I vs Emerging bias & crossover testing", "key_deliverables": "+6.08 IPL vs -10.37 Emg HP bias; weak paired crossover rho=0.13–0.16; 0 ICC World Cups verified."},
        {"phase_id": "Phase 7.6", "phase_name": "Track A / Track B Predictive Validity", "core_mandate": "Distinguish retrospective eval vs walk-forward OOT", "key_deliverables": "Track A divergence (rho=0.32–0.48 vs conv averages); Track B paired checks (0/36 all-ball superiority vs Conv SR/Econ); GBR rejected."},
        {"phase_id": "Phase 7.7", "phase_name": "Franchise Tactical Matchup Intelligence", "core_mandate": "Observable ball-by-ball Pace/Spin & RHB/LHB splits", "key_deliverables": "270-player evidence matrix & reliability-gated shortlists cleanly separated from point ranks."},
        {"phase_id": "Phase 7.8", "phase_name": "Clean-Environment Reproducibility & CI", "core_mandate": "Defect fixes, dependency locks & synthetic CI", "key_deliverables": "Historical Phase 7.8 snapshot: Tier 1–4 suite (153 tests across 14 modules) & 18/18 synthetic CI pass, SHA-256 locks (see QA Suite tab for live counts)."},
        {"phase_id": "Phase 7.9", "phase_name": "Executive Release & Research Synthesis", "core_mandate": "Dashboard Clarity Upgrade, Visuals & Final Verification", "key_deliverables": "5 dark-navy publication charts, Research & Evidence deep tables & isolated professional release dashboard."},
        {"phase_id": "Phase 7.10", "phase_name": "Independent PR Audit & Governance Closure", "core_mandate": "Remediate P7-R01..P7-R10 rigorously across code, tests & docs", "key_deliverables": "133/133 final_submission restored bit-identical, live Phase 5 sweeps, nested chronological Tests A–E (0.0), 10-rep parity, strict CI."},
        {"phase_id": "Phase 7.10.11", "phase_name": "Residual Scientific Integrity & Final PR Closure", "core_mandate": "Resolve P7-R11..P7-R16 across legacy OOT, live tests, invariance & Top-K", "key_deliverables": "Gated legacy OOT, stat_utils edge protection, 84/84 invariance + 3/3 neg controls, identity-aware Top-K & live Tier 3 verification."},
    ]

    wf_all = pd.concat([wf_base, wf_exp], ignore_index=True)
    corr_pert_csv = OUT_P7 / "corrections" / "phase_7_10" / "FUTURE_PERTURBATION_TEST_RESULTS.csv"
    if corr_pert_csv.exists():
        pert = pd.read_csv(corr_pert_csv)

    return _clean_json({
        "player_extra": player_extra,
        "p7_milestones": p7_milestones,
        "bootstrap_stability": stab.to_dict("records"),
        "bootstrap_mc": mc.to_dict("records"),
        "bootstrap_top10_compare": boot[boot["base_rank"] <= 10].to_dict("records"),
        "bootstrap_summary": p73_sum,
        "dynamic_par": dyn_par.to_dict("records"),
        "smoothing_real": p74_sum["real_smoothing_k"],
        "eb_review": eb_rev.to_dict("records"),
        "pressure_construct": p_const,
        "comp_residuals": comp_res.head(6).to_dict("records"),
        "loco": loco.to_dict("records"),
        "crossover_summary": cross_sum,
        "track_a": track_a,
        "repro_oot": repro_oot.head(6).to_dict("records"),
        "wf_all_impact": wf_all[wf_all["target"] == "target_all_impact"].to_dict("records"),
        "wf_hp_impact": wf_all[wf_all["target"] == "target_hp_impact"].to_dict("records"),
        "paired_all_impact": paired_cmp[paired_cmp["target"] == "target_all_impact"].to_dict("records") if not paired_cmp.empty else [],
        "ext_bootstrap_reps": ext_par_n,
        "tactical_shortlist": shortlist.to_dict("records"),
        "defects": defects.to_dict("records"),
        "perturbation": pert.to_dict("records"),
        "leakage_diff": orig_vs_safe.to_dict("records"),
        "cleanroom": p71["real_data_parity"],
        "test_summary": {
            "collected_total": collected_total,
            "synthetic_ci_collected": collected_synth,
            "requires_data_collected": collected_req,
            "modules": collected_mods,
            "executed_passed": int(exec_ev["passed"]) if full_matches_collection else None,
            "executed_failed": int(exec_ev.get("failed", 0)) if full_matches_collection else None,
            "executed_skipped": int(exec_ev.get("skipped", 0)) if full_matches_collection else None,
            "full_suite_status": (
                "VERIFIED" if (full_matches_collection and int(exec_ev.get("failed", 0)) == 0)
                else ("FAILED" if full_matches_collection else "UNVERIFIED")
            ),
            "ci_executed_passed": ci_passed if ci_matches_collection else None,
            "ci_executed_deselected": ci_deselected if ci_matches_collection else None,
            "ci_status": "VERIFIED" if ci_matches_collection else "UNVERIFIED",
        },
        "artifact_catalog": [
            {"name": "PHASE_7_10_MERGE_READINESS_REPORT.md", "desc": "Independent PR #1 audit closure gate & P7-R02 public exposure blocker report.", "scope": "Phase 7.10 Closure"},
            {"name": "MATHEMATICAL_AUDIT_REPORT.md", "desc": "Clean-room scalar reference parity (3.55e-14 Bat / 2.13e-14 Bowl) across 195,210 deliveries.", "scope": "Phase 7.1"},
            {"name": "NESTED_TEMPORAL_LEAKAGE_VERIFICATION.md", "desc": "Nested inner/outer boundary invariance & historical prior freezing (Tests A–E = 0.0).", "scope": "Phase 7.10.4–5"},
            {"name": "BOOTSTRAP_METHODOLOGY_AUDIT.md", "desc": "1,000-rep baseline/role-aware bootstrap + 10-replicate extended parity (<=4.97e-14).", "scope": "Phase 7.3 / 7.10.8"},
            {"name": "PRESSURE_CONSTRUCT_VALIDITY_REPORT.md", "desc": "Adversity intensity (6.86% wkt rate) vs WP leverage inverse distinction (-0.27/-0.38).", "scope": "Phase 7.4"},
            {"name": "SHRINKAGE_METHODOLOGY_REVIEW.md", "desc": "Empirical Bayes variance ratio review (implied kp 15.79 Bat / 53.33 Bowl vs Model C kp=5.0).", "scope": "Phase 7.4"},
            {"name": "CROSS_COMPETITION_CALIBRATION_REPORT.md", "desc": "IPL (+6.08) vs Emerging (-10.37) HP residual bias, crossover rho=0.13-0.16, and LOCO.", "scope": "Phase 7.5"},
            {"name": "STATISTICAL_CLAIM_RECONCILIATION.md", "desc": "Paired forecasting baselines (0/36 superiority over Conv SR/Econ), P7-R06 & P7-R07 audit.", "scope": "Phase 7.6 / 7.10.7"},
            {"name": "TACTICAL_ROLE_INTELLIGENCE_REPORT.md", "desc": "270-player observable pace/spin, RHB/LHB & Inn1/Inn2 tactical matchup splits.", "scope": "Phase 7.7"},
            {"name": "DATA_FREE_CI_VERIFICATION.md & ci.yml", "desc": "Locked requirements-lock (>=3.12), CRPI_STRICT_DATA_DIR=1 isolation (historical Phase 7.8 snapshot: 18/18 synthetic pass; live counts in QA Suite tab), 133/133 historical lock.", "scope": "Phase 7.8 / 7.10.9"},
            {"name": "LIVE_RESEARCH_EXECUTION_RESULTS.md", "desc": "Residual P7-R11..P7-R16 closure: causal CLI gate, stat_utils edge safeguards, 84/84 invariance, identity Top-K, Tier 1-4 verification.", "scope": "Phase 7.10.11"},
            {"name": "CRPI_V3_8_MASTER_FINAL_REPORT.md / .pdf", "desc": "Locked original competition submission report & 133/133 immutable historical deliverables.", "scope": "Historical Lock"},
        ],
    })


EXTRA_CSS = """
    /* Phase 7 Enhanced Research & Editorial Components */
    .p7-grid-2 { display: grid; grid-template-columns: repeat(2, 1fr); gap: 16px; margin-top: 14px; }
    .p7-grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; margin-top: 14px; }
    .p7-card { background: rgba(16, 25, 45, 0.72); border: 1px solid var(--border-subtle); border-radius: 10px; padding: 16px 18px; }
    .p7-card-title { font-size: 12px; font-weight: 700; text-transform: uppercase; letter-spacing: 0.05em; color: var(--rr-pink-light); margin-bottom: 8px; }
    .p7-stat-big { font-size: 24px; font-weight: 800; color: #FFFFFF; font-variant-numeric: tabular-nums; }
    .p7-stat-sub { font-size: 11.5px; color: var(--text-muted); margin-top: 4px; line-height: 1.45; }
    .p7-table-wrap { width: 100%; overflow-x: auto; -webkit-overflow-scrolling: touch; margin-top: 12px; }
    .p7-table { width: 100%; border-collapse: collapse; font-size: 12px; }
    .p7-table th { text-align: left; padding: 8px 10px; border-bottom: 1px solid var(--border-medium); color: var(--text-muted); font-size: 10.5px; text-transform: uppercase; letter-spacing: 0.04em; background: rgba(11,17,32,0.7); }
    .p7-table td { padding: 8px 10px; border-bottom: 1px solid rgba(255,255,255,0.05); color: var(--text-secondary); font-variant-numeric: tabular-nums; }
    .p7-table tr:hover td { background: rgba(255,255,255,0.03); }
    .p7-num-pill { font-size: 10px; font-weight: 800; color: var(--rr-pink-light); background: rgba(233,30,99,0.14); padding: 2px 7px; border-radius: 4px; font-variant-numeric: tabular-nums; flex-shrink: 0; }
    .p7-pill-ok { display: inline-block; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 4px; background: rgba(16,185,129,0.16); color: #34D399; }
    .p7-pill-warn { display: inline-block; font-size: 10px; font-weight: 700; padding: 2px 7px; border-radius: 4px; background: rgba(245,158,11,0.16); color: #FBBF24; }
    .p7-chart-box { margin-top: 16px; border: 1px solid var(--border-subtle); border-radius: 10px; padding: 12px; background: rgba(8,14,30,0.85); max-width: 100%; }
    .p7-chart-box img { width: 100%; height: auto; border-radius: 6px; display: block; }
    .p7-callout { border-left: 3px solid var(--rr-pink); background: rgba(233,30,99,0.06); padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 14px 0; font-size: 12.5px; color: var(--text-secondary); line-height: 1.55; overflow-wrap: anywhere; }
    #scatterTooltip { position: fixed; pointer-events: none; z-index: 500; background: rgba(8, 14, 30, 0.96); border: 1px solid var(--rr-pink); border-radius: 8px; padding: 8px 12px; font-size: 11.5px; color: #FFFFFF; box-shadow: 0 8px 24px rgba(0,0,0,0.65); display: none; min-width: 180px; }
    .research-layout > *, .research-content, .p7-card, .p7-grid-2 > *, .p7-grid-3 > *, .lab-workspace-grid > *, .hero-section > *, .top-performers-grid > *, .findings-grid > * { min-width: 0; }
    .p7-card, .p7-card code, #artifactLibraryContainer, #artifactLibraryContainer strong, #artifactLibraryContainer div, #timelineContainer, #timelineContainer > div, #timelineContainer > div > div { min-width: 0; max-width: 100%; overflow-wrap: anywhere; word-break: break-word; }
    .p7-artifact-row { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; padding: 10px 14px; background: rgba(22,34,61,0.35); border: 1px solid var(--border-subtle); border-radius: 6px; }
    /* C4-R01 Responsive Layout Containment (Zero global overflow-x:hidden) */
    .app-container, .page-destination, .hero-section, .hero-visual-card, .top-performers-panel, .scatter-plot-card, .comparison-card, .lab-table-container, .filter-input-group, .player-rank-card, .performer-row { max-width: 100%; min-width: 0; box-sizing: border-box; }
    .lab-table-container { overflow-x: auto; -webkit-overflow-scrolling: touch; }
    .h2h-selectors { display: grid; grid-template-columns: minmax(0, 1fr) auto minmax(0, 1fr); gap: 10px; align-items: center; }
    .select-input, .text-input, #h2hPlayerA, #h2hPlayerB { width: 100%; max-width: 100%; min-width: 0; box-sizing: border-box; text-overflow: ellipsis; }
    .nav-links, .hero-actions, .discipline-pills, .decomp-labels, .player-tags { flex-wrap: wrap; }
    .pipeline-track { flex-wrap: wrap; gap: 10px; }
    @media (max-width: 900px) {
      .p7-grid-2, .p7-grid-3 { grid-template-columns: 1fr; }
      .nav-inner { flex-wrap: wrap; height: auto; padding: 10px 16px; gap: 10px; }
      .nav-links { flex-wrap: wrap; gap: 4px; }
      .nav-controls { width: 100%; justify-content: flex-end; }
      .player-rank-card { grid-template-columns: 1fr !important; gap: 12px; align-items: flex-start; }
      .component-decomp-wrap { width: 100% !important; min-width: 0 !important; }
      .h2h-selectors { grid-template-columns: 1fr; }
      .vs-badge { justify-self: center; }
      .lab-filters-panel, .filter-controls-bar { grid-template-columns: 1fr !important; flex-direction: column !important; align-items: stretch !important; }
      .pipeline-stages, .glance-grid { grid-template-columns: repeat(2, 1fr) !important; }
    }
    @media (max-width: 768px) {
      .main-content, .page-destination, .research-layout, .research-sidebar, .research-content { max-width: 100%; min-width: 0; }
      .principal-stats-grid, .findings-grid, .pipeline-stages, .glance-grid { grid-template-columns: 1fr !important; }
      .pipeline-node, .glance-card { min-width: 0; max-width: 100%; }
      .performer-row { grid-template-columns: auto minmax(0, 1fr) auto !important; flex-wrap: wrap; gap: 8px; }
      .performer-tier-badge, .performer-metric { justify-self: start; }
      .app-container { padding: 16px 14px 40px; }
      .hero-content, .hero-visual-card { padding: 18px; }
      .profile-drawer { width: 100vw; max-width: 100vw; }
      canvas { max-width: 100%; }
    }
"""

NEW_RESEARCH_HTML = """    <!-- ====================================================================
         PAGE 5: RESEARCH & EVIDENCE (11 TECHNICAL SECTIONS — COMPLETE CLARITY)
         ==================================================================== -->
    <div id="page-research" class="page-destination">
      
      <div class="discipline-header">
        <div class="discipline-title-group">
          <h1 class="discipline-h1">Research & Evidence Repository</h1>
          <div class="discipline-desc">
            Complete end-to-end scientific documentation covering data engineering (826 matches), pressure validation, clean-room mathematical verification (3.55e-14 parity), nested chronological invariance (Tests A–E = 0.0), baseline-aware 1,000-rep bootstrap (10-rep extended parity), competition crossover, honest Track A/B forecasting comparisons, tactical splits, and tiered QA verification.
          </div>
        </div>
      </div>

      <div class="research-layout">
        <aside class="research-sidebar">
          <div class="research-tab-link active" onclick="switchResearchTab('tech-methodology')">
            <span>Methodology & Math</span>
            <span class="p7-num-pill">01</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-data-eng')">
            <span>Data & State Engine</span>
            <span class="p7-num-pill">02</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-baselines')">
            <span>Pressure & Par Models</span>
            <span class="p7-num-pill">03</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-experiments')">
            <span>Decision Register</span>
            <span class="p7-num-pill">04</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-timeline')">
            <span>Timeline (Ph 1 to 7.10)</span>
            <span class="p7-num-pill">05</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-sensitivity')">
            <span>Sensitivity & Tiers</span>
            <span class="p7-num-pill">06</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-bootstrap')">
            <span>Bootstrap & Role Risk</span>
            <span class="p7-num-pill">07</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-qa')">
            <span>Forecast & QA Suite</span>
            <span class="p7-num-pill">08</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-governance')">
            <span>Audit Defects & Locks</span>
            <span class="p7-num-pill">09</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-limitations')">
            <span>Limits & Governance</span>
            <span class="p7-num-pill">10</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-artifacts')">
            <span>Artifact Library</span>
            <span class="p7-num-pill">11</span>
          </div>
        </aside>

        <div class="research-content-area">
          
          <!-- Section 1: Methodology -->
          <div id="tech-methodology" class="tech-sub-section active">
            <h2 class="tech-title">01. Methodology & Clean-Room Mathematical Architecture</h2>
            <div class="tech-subtitle">Model C Specification (kp = 5.0, Uniform m_tier = 1.00) Verified Independently to Machine Precision</div>
            <p class="prose">
              <strong>What We Built & Why It Works:</strong> Conventional T20 averages conflate dead-rubber accumulation with high-pressure crisis execution. CRPI v3.8 evaluates every delivery under acute crisis (<strong>Q &gt;= 70.0</strong>) across three distinct statistical pillars standardized cleanly against a player's tactical role peers (<code>ddof = 1</code>).
            </p>
            <div class="math-formula-box">
Score_raw,i = 0.60 × Z_impact,i + 0.20 × Z_resilience,i - 0.20 × Z_mad,i
w_i         = n_HP_matches,i / ( n_HP_matches,i + 5.0 )
CRPI_final  = w_i × Score_raw,i + ( 1 - w_i ) × mu_role,raw
CRPI_score  = clip( 50.0 + 10.0 × CRPI_final, 0.0, 100.0 )
            </div>
            <div class="p7-grid-3">
              <div class="p7-card">
                <div class="p7-card-title">Clean-Room Bat Parity</div>
                <div class="p7-stat-big">3.55e-14</div>
                <div class="p7-stat-sub">Max score diff across all 881 batters (0 rank diffs vs locked CSV 7.11e-15).</div>
              </div>
              <div class="p7-card">
                <div class="p7-card-title">Clean-Room Bowl Parity</div>
                <div class="p7-stat-big">2.13e-14</div>
                <div class="p7-stat-sub">Max score diff across all 640 bowlers (<code>N_impact = N_legal - N_byes</code>).</div>
              </div>
              <div class="p7-card">
                <div class="p7-card-title">Data-Implied EB kp</div>
                <div class="p7-stat-big" id="p7EbHeaderStat">15.8 / 53.3</div>
                <div class="p7-stat-sub">True variance-ratio Empirical Bayes (<code>sigma^2/tau^2</code>); explains why Model C kp=5 stays Track A only.</div>
              </div>
            </div>
            <div class="p7-callout">
              <strong>Component Definitions:</strong> (1) <strong>Impact (60%):</strong> Context-adjusted runs added (batting) or prevented (bowling) per 100 direct/faced HP balls with wicket value = <code>10.0</code> runs. (2) <strong>Resilience (20%):</strong> Shift in HP strike rate / economy vs low-pressure baseline (<code>Q &lt; 30</code>; <code>Q &lt; 70</code> for Finishers & Death Specialists, smoothed with <code>k_res = 15</code> below 20 baseline balls) minus role mean. (3) <strong>Repeatability (-20%):</strong> Unscaled Median Absolute Deviation across qualifying matches (<code>&gt;= 5</code> bat / <code>&gt;= 6</code> bowl HP balls; role median fallback below 3 matches).
            </div>
            <div id="p7EbTableContainer"></div>
          </div>

          <!-- Section 2: Data Engineering -->
          <div id="tech-data-eng" class="tech-sub-section">
            <h2 class="tech-title">02. Data Engineering & Cricket State Reconstruction</h2>
            <div class="tech-subtitle">Exhaustive Accounting Reconciliation Across 883 Raw Fixtures to 826 Policy A Standard Matches</div>
            <p class="prose">
              Every raw delivery row (200,999 rows in <code>ball_by_ball.csv</code>) underwent ball-by-ball chronology validation (0 ordering anomalies between <code>overid/over_ball_num</code> and <code>innings_ball_num</code>). Rain-curtailed matches (<code>41</code> fixtures, including <code>scheduled_balls &lt; 120</code> stored directly in balls) and Super Over deliveries (<code>38</code> balls) were isolated from the core benchmark so distorted chase denominators never leak into hierarchical baselines.
            </p>
            <table class="p7-table">
              <thead><tr><th>Governance Partition / Metric</th><th>Count</th><th>Disposition & Methodological Justification</th></tr></thead>
              <tbody>
                <tr><td>Total Raw Fixtures Inspected</td><td><strong>883</strong></td><td>IPL (360) + International T20I (436) + Emerging Asia Cups (30) + Excluded/Shortened (57).</td></tr>
                <tr><td>Policy A Primary Matches (2022–2026)</td><td><strong>826</strong></td><td>Standard uninterrupted 20-over matches yielding <strong>195,210</strong> regular deliveries.</td></tr>
                <tr><td>High-Pressure Deliveries (Q &gt;= 70.0)</td><td><strong>60,219</strong></td><td>Top 30.85% deliveries across expanding strictly-causal year windows.</td></tr>
                <tr><td>Qualified Population (120b &amp; 10m HP)</td><td><strong>270</strong></td><td>129 Batters + 141 Bowlers (214 distinct human players; 56 dual-qualified).</td></tr>
                <tr><td>Extras Accounting Audit (0 Mismatches)</td><td><strong>11,832</strong></td><td>Wide (7,714), Overstep NB (576), Other NB (264), Legbyes (2,748), Byes (529), Penalty (1).</td></tr>
                <tr><td>Direct Bowling Impact Denominator</td><td><strong>N_legal - N_byes</strong></td><td>Neutral byes/legbyes/penalty contribute 0 bowler credit &amp; 0 denominator inflation.</td></tr>
              </tbody>
            </table>
          </div>

          <!-- Section 3: Pressure & Dynamic Par -->
          <div id="tech-baselines" class="tech-sub-section">
            <h2 class="tech-title">03. Pressure Construct Validity & Dynamic Par Alternatives</h2>
            <div class="tech-subtitle">Adversity Intensity Verification (6.86% Wicket Rate vs 4.32%) & Causal Par Validation</div>
            <p class="prose">
              <strong>How Pressure Works & What Phase 7.4 Proved:</strong> CRPI partitions match crisis at expanding percentile <code>Q &gt;= 70.0</code>, referencing 2022 burn-in (self-referenced through 2023) and strictly prior years <code>&lt; y</code> thereafter. Constructing a strictly causal L2 win-probability model (<code>&lt;= 2024 -&gt; 2025–2026</code>) uncovered a crucial distinction: CRPI measures <strong>execution adversity / trailing deficit</strong> (where wicket hazard spikes +59% relative!), which peaks later in steep chases rather than balanced 50-50 moments where single-ball win-probability leverage peaks.
            </p>
            <div id="p7ConstructTableContainer"></div>
            <div id="p7DynParTableContainer"></div>
            <div id="p7SensitivityChart1"></div>
          </div>

          <!-- Section 4: Decision Register -->
          <div id="tech-experiments" class="tech-sub-section">
            <h2 class="tech-title">04. Model Experiments & Architectural Decision Register</h2>
            <div class="tech-subtitle">Authoritative Model C Locks Plus Phase 7 Validation & Model Promotion Rulings</div>
            <div id="decisionRegisterContainer" style="display:flex; flex-direction:column; gap:12px;"></div>
          </div>

          <!-- Section 5: Timeline -->
          <div id="tech-timeline" class="tech-sub-section">
            <h2 class="tech-title">05. Complete Research Trajectory (Phase 1 through Phase 7.10)</h2>
            <div class="tech-subtitle">Every Phase Mandate, Mathematical Verification & Deliverable Across Full Project History</div>
            <div id="timelineContainer" style="display:flex; flex-direction:column; gap:12px;"></div>
          </div>

          <!-- Section 6: Sensitivity & Cross-Tier -->
          <div id="tech-sensitivity" class="tech-sub-section">
            <h2 class="tech-title">06. Parameter Sensitivity, Competition Bias & LOCO Stress Tests</h2>
            <div class="tech-subtitle">Genuine 36-Cell Grid, Live Phase 5 Recomputations (P7-R03 Fixed), Residual Bias & Paired Crossover</div>
            <p class="prose">
              Phase 7.4 and 7.10.3 replaced all legacy hardcoded sensitivity/tier constants in <code>phase5_validation_engine.py</code> with genuine executable computations across <code>Q in {65,70,75}</code>, smoothing <code>k in {15,30,60}</code> (<strong>10/10 Bat &amp; Bowl</strong> actual overlap), resilience specs (<code>Uniform Q&lt;50</code> shifts Bat overlap to <strong>6/10</strong>), and primary HP tier counts (<strong>8 IPL / 12 T20I</strong> Bowling vs hardcoded 13/7). Meanwhile Phase 7.5 revealed systemic competition residuals under uniform <code>m_tier=1.00</code> (<code>+6.08</code> IPL HP vs <code>-10.37</code> Emerging HP runs/100b) and weak paired cross-format correlation (<code>rho=0.16</code> Bat / <code>0.13</code> Bowl).
            </p>
            <div id="p7SensitivityTablesContainer"></div>
            <div id="p7CompChartWrap"></div>
          </div>

          <!-- Section 7: Bootstrap Uncertainty -->
          <div id="tech-bootstrap" class="tech-sub-section">
            <h2 class="tech-title">07. 1,000-Replicate Baseline-Aware & Role-Aware Bootstrap</h2>
            <div class="tech-subtitle">Vectorized Match-Multiplicity Engine (2.84e-14 Parity) & Role-Switching Fragility Discovery</div>
            <p class="prose">
              Historical Phase 6.2.3 bootstrap resampled matches with baselines and player roles frozen. Phase 7.3 built an exact match-multiplicity NumPy engine (<code>354.78 s</code> total, 134x speedup) refitting <code>determine_player_roles()</code>, dynamic par, expanding <code>Q &gt;= 70.0</code>, and 4-level lookups in all 1,000 draws. Across <strong>Kagiso Rabada</strong>, unconditional Top-10 retention shifts from <strong>23.2%</strong> (historical fixed) to <strong>20.7%</strong> (baseline-aware fixed-role, -2.5 pp) and to <strong>5.5%</strong> (baseline-aware dynamic-role, -15.2 pp alongside a <strong>55.9%</strong> role-switch frequency), separating baseline refitting from role-boundary refitting rather than attributing the entire decline solely to role switching; meanwhile core anchors hold firm (<strong>Abrar Ahmed 68.9%</strong>, <strong>Akeal Hosein Bowling 66.6%</strong>).
            </p>
            <div id="p7BootstrapTablesContainer"></div>
            <div id="p7BootChartWrap"></div>
          </div>

          <!-- Section 8: Forecasting & Tactical Intelligence -->
          <div id="tech-qa" class="tech-sub-section">
            <h2 class="tech-title">08. Track A/B Predictive Validity & Tactical Intelligence</h2>
            <div class="tech-subtitle">Leakage-Free Walk-Forward Forecasting (2025 &amp; 2026) Paired vs Conventional Career Benchmarks</div>
            <p class="prose">
              <strong>Separating Evaluation from Forecasting:</strong> Track A measures how differently Model C orders historical high-adversity performance compared to naive averages (<code>rho = 0.398</code> vs Conv SR, <code>0.393</code> vs -Econ; rank divergence does not itself imply predictive talent). Under strictly nested leakage-free Track B walk-forward testing (<code>P7-R04/R05/R07</code>), neither Model C nor Heavy EB (<code>k=300b</code>) / Ridge / Lasso beats <strong>Conventional Career SR/Econ</strong> in <code>0/36</code> paired all-delivery comparisons (95% CIs all span zero). CRPI remains strictly a retrospective descriptive framework while Track B stays exploratory, and shallow <code>GBR (depth=2)</code> is rejected for overfitting.
            </p>
            <div id="p7ForecastTablesContainer"></div>
            <div id="p7ForecastChartWrap"></div>
            <div id="p7TacticalChartWrap"></div>
          </div>

          <!-- Section 9: Defects, Temporal Audit & QA -->
          <div id="tech-governance" class="tech-sub-section">
            <h2 class="tech-title">09. Defect Closure Ledger, Chronological Perturbation &amp; Tiered QA Suite</h2>
            <div class="tech-subtitle">Full Engineering Transparency: Phase 7 Code/Audit Repairs, 10-Rep Parity &amp; Locked Isolation CI</div>
            <p class="prose">
              Independent PR #1 review (<code>P7-R01..R10</code>) and clean-room code audits identified and resolved production math/CI defects with <code>&lt;= 4.97e-14</code> bootstrap parity across 10 deterministic stress draws, <code>0.0</code> delta across all 5 nested chronological perturbation tests (<code>Tests A–E</code>), and strict <code>CRPI_STRICT_DATA_DIR=1</code> isolated synthetic CI enforcement.
            </p>
            <div id="p7DefectsAndQaContainer"></div>
          </div>

          <!-- Section 10: Limitations & IP Governance -->
          <div id="tech-limitations" class="tech-sub-section">
            <h2 class="tech-title">10. Governance Boundaries, IP Exposure (P7-R02 / CRPI-01) &amp; Responsible Limits</h2>
            <div class="tech-subtitle">Public Remote Exposure Accounting, Opponent-Strength Limits &amp; Non-Financial Mandate</div>
            <div class="p7-callout">
              <strong>PUBLIC GOVERNANCE RECORD (<code>P7-R02 / CRPI-01</code>):</strong> Upstream remote <code>github.com/G28I/CRPI-v3.8</code> is <code>PUBLIC</code>. Following the independent Phase 7.10 audit, the repository/project owner declared dataset ownership and explicitly authorized pushing <code>feat/phase-7-franchise-grade-scientific-validation</code> onto Draft PR #1 for review without auto-merging to <code>main</code>.
            </div>
            <div class="p7-grid-2">
              <div class="p7-card">
                <div class="p7-card-title">Statistical & Scouting Boundaries</div>
                <ul style="margin-left:18px; color:var(--text-secondary); line-height:1.65; font-size:12px;">
                  <li><strong>No Opponent-Quality Adjustment:</strong> Baselines control for tier, phase, innings, and wicket resource state, not bowler/batter opposition strength.</li>
                  <li><strong>Adversity vs WP Leverage:</strong> <code>Q &gt;= 70</code> emphasizes trailing deficit survival (<code>mean RRR=18.75</code>, <code>5.17 wkts</code>), which differs from 50-50 knife-edge leverage.</li>
                  <li><strong>Sub-Split Finite Sample Variance:</strong> Pace/spin and RHB/LHB matchup splits below 15 HP balls are masked (<code>NaN</code>); 15–50 ball splits carry sampling uncertainty.</li>
                  <li><strong>Boundary-Gate Volatility:</strong> Candidates with 13–16 HP matches (Wade 16m, Sai Kishore 13m) fail the 10m/120b gate in 6.3% / 24.6% of Phase 7.3 resamples.</li>
                </ul>
              </div>
              <div class="p7-card">
                <div class="p7-card-title">Franchise Analytical Guardrails</div>
                <ul style="margin-left:18px; color:var(--text-secondary); line-height:1.65; font-size:12px;">
                  <li><strong>Locked Historical Selections:</strong> Official Model C rankings (Top 10 Batters & Top 10 Bowlers) remain 100% unchanged as authoritative historical submission locks.</li>
                  <li><strong>Strict Zero-Auction Terminology:</strong> CRPI characterizes tactical on-field execution and reliability under pressure only; contract, salary, purse, or recruitment prescriptions are prohibited.</li>
                  <li><strong>Dual-Track Separation:</strong> Use Model C for retrospective evaluation; never present unregularized Model C as a single-season prospective predictor without Heavy EB shrinkage.</li>
                </ul>
              </div>
            </div>
          </div>

          <!-- Section 11: Artifact Library -->
          <div id="tech-artifacts" class="tech-sub-section">
            <h2 class="tech-title">11. Complete Project & Phase 7 Artifact Library</h2>
            <div class="tech-subtitle">Audited Master Reports, Phase 7 Research Datasets, Charts & Reproducibility Suites</div>
            <div id="artifactLibraryContainer" style="display:flex; flex-direction:column; gap:8px;"></div>
          </div>

        </div>
      </div>

    </div>"""


def main():
    base_json_path = SRC_DASH / "dashboard_data.json"
    base_data = json.loads(base_json_path.read_text(encoding="utf-8"))
    p7 = build_p7_payload(base_data)

    # Copy Phase 7 charts exclusively into professional_release/dashboard/charts/ (never touch final_submission/)
    for png in (OUT_P7 / "charts").glob("p7_*.png"):
        shutil.copy2(png, REL_CHARTS / png.name)

    # Save enriched JSON/JS strictly in professional_release/dashboard/ (allow_nan=False enforces zero NaN)
    enriched_data = _clean_json(dict(base_data))
    enriched_data["phase7"] = p7
    (REL_DASH / "dashboard_data.json").write_text(json.dumps(enriched_data, indent=2, allow_nan=False), encoding="utf-8")
    (REL_DASH / "dashboard_data.js").write_text("window.CRPI_DATA = " + json.dumps(enriched_data, allow_nan=False) + ";\n", encoding="utf-8")

    # Read immutable baseline dashboard template cleanly as read-only input
    html = (SRC_DASH / "index.html").read_text(encoding="utf-8")
    assert "window.CRPI_P7 =" not in html, "Immutable final_submission/dashboard/index.html must remain unpatched"

    # 0. Remove external Google Fonts links for offline reliability (C4-07) and use local system fallbacks
    for font_link in [
        '  <link rel="preconnect" href="https://fonts.googleapis.com">\n',
        '  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>\n',
        '  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">\n',
    ]:
        html = html.replace(font_link, "")
    html = html.replace("'Plus Jakarta Sans'", "'Inter', 'Segoe UI', -apple-system, BlinkMacSystemFont, system-ui")
    html = html.replace("'JetBrains Mono'", "'Consolas', 'SFMono-Regular', 'Cascadia Mono'")

    # 1. Inject EXTRA_CSS
    assert "    @media (max-width: 1024px) {" in html
    html = html.replace("    @media (max-width: 1024px) {", EXTRA_CSS + "\n    @media (max-width: 1024px) {", 1)

    # 2. Replace emoji clutter in Overview badges & footer
    html = html.replace('<div class="discipline-icon-badge batting-badge">🏏</div>', '<div class="discipline-icon-badge batting-badge" style="font-size:11px;font-weight:800;">BAT</div>')
    html = html.replace('<div class="discipline-icon-badge bowling-badge">🎯</div>', '<div class="discipline-icon-badge bowling-badge" style="font-size:11px;font-weight:800;">BOWL</div>')
    html = html.replace('made by Ch Ramakrishna with <span class="footer-heart">❤️</span>', 'made by Ch Ramakrishna with <span style="color:var(--rr-pink);font-weight:800;">Love</span>')
    html = html.replace('<div class="glance-title">12 Architectural Decisions</div>', '<div class="glance-title">Architectural Decisions & P7</div>')
    ts = p7["test_summary"]
    glance_txt = (
        f"{ts['executed_passed']} / {ts['collected_total']} passed ({ts['synthetic_ci_collected']} synthetic CI)"
        if ts["full_suite_status"] == "VERIFIED"
        else f"{ts['collected_total']} collected ({ts['synthetic_ci_collected']} synthetic CI; run pytest to verify)"
    )
    html = html.replace('<div class="glance-sub">136 / 136 tests passed (100%)</div>', f'<div class="glance-sub">{glance_txt}</div>')
    html = html.replace('<option value="crpi_score">CRPI Score (High to Low)</option>', '<option value="crpi_score">CRPI Score</option>')
    html = html.replace('<option value="mad">Repeatability (Lowest MAD)</option>', '<option value="mad">Repeatability (MAD)</option>')
    html = html.replace('<option value="unconditional_retention_prob">Retention Probability</option>', '<option value="unconditional_retention_prob">Phase 7.3 DR-BA Retention %</option>\n            <option value="qualified_rank">Qualified Rank</option>\n            <option value="player_name">Player Name</option>\n            <option value="discipline">Discipline</option>\n            <option value="role">Tactical Role</option>\n            <option value="reliability_tier">Reliability Tier</option>')
    html = html.replace('id="labSortSelect" class="select-input" onchange="applyLabFilters()"', 'id="labSortSelect" class="select-input" onchange="onLabSortSelectChange()"')
    html = html.replace('<th onclick="sortTableBy(\'unconditional_retention_prob\')">Retention %</th>', '<th onclick="sortTableBy(\'unconditional_retention_prob\')">DR-BA Ret % (P7.3)</th><th>Hist. P6.2.3 Ret</th>')

    # Update Overview 4 Key Analytical Findings cards cleanly with honest Phase 7 truth
    old_findings_start = '<div class="findings-grid">'
    old_findings_end = '<!-- Project at a Glance -->'
    s_i = html.index(old_findings_start)
    e_i = html.index(old_findings_end)
    new_findings = """<div class="findings-grid">
          <div class="finding-card">
            <div class="finding-tag">Phase 7.3 Role Sensitivity</div>
            <div class="finding-title">Dynamic Roles Expose Boundary Fragility</div>
            <div class="finding-body">
              Core anchors hold firm across 1,000 replicates (Abrar Ahmed 68.9%, Akeal Hosein 66.6%), whereas Kagiso Rabada moves from 23.2% (historical fixed) to 20.7% (baseline-aware fixed-role) and 5.5% (baseline-aware dynamic-role, 55.9% role-switch frequency).
            </div>
          </div>

          <div class="finding-card">
            <div class="finding-tag">Phase 7.4 Construct Audit</div>
            <div class="finding-title">Adversity Burden vs Win-Prob Leverage</div>
            <div class="finding-body">
              Q &gt;= 70 cleanly isolates high-adversity moments (6.86% wicket rate vs 4.32% low pressure, 18.75 RRR). Causal par validation cuts OOT Innings 1 MAE by 1.23 runs via trailing tier priors.
            </div>
          </div>

          <div class="finding-card">
            <div class="finding-tag">Phase 7.10 Dual-Track Audit</div>
            <div class="finding-title">Retrospective Eval (Not Future Superiority)</div>
            <div class="finding-body">
              Model C characterizes historical adversity performance cleanly (Track A), while leakage-free paired Track B evaluations (2025/2026) find 0/36 statistically reliable gains for EB/Ridge/Lasso over conventional career strike rate or economy.
            </div>
          </div>

          <div class="finding-card">
            <div class="finding-tag">Phase 7.7 Matchups</div>
            <div class="finding-title">Observable Pace/Spin &amp; Platoon Splits</div>
            <div class="finding-body">
              Ball-by-ball attribution highlights sharp asymmetry among top elites: Matthew Wade (+75.9 Pace / -4.0 Spin) vs Shashank Singh (+61.2 / +55.3), and Mahedi Hasan (+52.6 vs RHB / -2.4 vs LHB).
            </div>
          </div>
        </div>
      </section>

      """
    html = html[:s_i] + new_findings + html[e_i:]

    # 3. Replace Page 5 Research & Evidence HTML cleanly
    p5_start = html.index("    <!-- ====================================================================\n         PAGE 5: RESEARCH & EVIDENCE")
    p5_end = html.index("  </main>")
    html = html[:p5_start] + NEW_RESEARCH_HTML + "\n\n" + html[p5_end:]

    # Calibrate Page 1 terminology exclusively in Phase 7 professional release (P7-R07)
    page1_terminology_fixes = [
        ("hierarchical role par, Bayesian shrinkage (kp = 5.0)", "competition-tier par, fixed empirical-Bayes-style role shrinkage (kp = 5.0)"),
        ("with live required run-rates and win probabilities.", "tracking wickets, phase progress, and chase run-rate adversity."),
        ("exceeding the 70th percentile of match leverage (Q &gt;= 70).", "exceeding the 70th percentile of execution adversity (Q &gt;= 70)."),
        ("transforming ball-by-ball leverage into regularized crisis intelligence.", "transforming ball-by-ball execution adversity into regularized crisis intelligence."),
        ("parsed with live score state &amp; win probability.", "parsed with innings resource state &amp; run-rate deficit."),
        ("parsed with live score state & win probability.", "parsed with innings resource state & run-rate deficit."),
    ]
    for old_s, new_s in page1_terminology_fixes:
        html = html.replace(old_s, new_s)

    # 4. Inject scatterTooltip container before Footer
    assert "  <!-- Footer -->" in html, "Footer anchor missing"
    html = html.replace("  <!-- Footer -->", '  <div id="scatterTooltip"></div>\n\n  <!-- Footer -->', 1)

    # 5. Embed CRPI_P7 payload cleanly inside <script> and upgrade JS functions
    assert "    const D = window.CRPI_DATA;" in html, "CRPI_DATA const anchor missing"
    p7_script_inject = f"    window.CRPI_P7 = {json.dumps(p7)};\n"
    html = html.replace("    const D = window.CRPI_DATA;", p7_script_inject + "    const D = window.CRPI_DATA;\n    const P7 = (window.CRPI_P7 || {});", 1)

    # Upgrade renderOverviewPerformers, Batting/Bowling Cards, Lab Table, H2H Comparison, ResearchData, and openPlayerProfile cleanly
    perf_start = html.index("    function renderOverviewPerformers() {")
    r_start = html.index("    function renderResearchData() {")
    new_ui_renderers = r"""    function fmtSigned(v, d=1, suffix='') {
      const n = Number(v);
      if (v === null || v === undefined || !Number.isFinite(n)) return 'N/A';
      const sign = n > 0 ? '+' : (n < 0 ? '-' : '');
      return `${sign}${Math.abs(n).toFixed(d)}${suffix}`;
    }

    function getP7Extra(p, disc) {
      const discCap = String(disc || p.discipline || '').toLowerCase().startsWith('bat') ? 'Batting' : 'Bowling';
      return (P7.player_extra && P7.player_extra[`${discCap}|${p.player_id}`]) ? P7.player_extra[`${discCap}|${p.player_id}`] : null;
    }

    function fmtPctOrNA(v, d=1) {
      if (v === null || v === undefined) return 'N/A';
      const n = Number(v);
      return Number.isFinite(n) ? `${n.toFixed(d)}%` : 'N/A';
    }

    function getPrimaryDrRet(p, disc) {
      const ex = getP7Extra(p, disc);
      if (ex && ex.dr_ba_uncond_top10_pct !== null && ex.dr_ba_uncond_top10_pct !== undefined) {
        const n = Number(ex.dr_ba_uncond_top10_pct);
        if (Number.isFinite(n)) return n;
      }
      return null;
    }

    function renderOverviewPerformers() {
      const bList = document.getElementById('overviewBattingList');
      const wList = document.getElementById('overviewBowlingList');

      const batPlayers = overviewBattingExpanded ? D.top10_batters : D.top10_batters.slice(0, 5);
      const bowlPlayers = overviewBowlingExpanded ? D.top10_bowlers : D.top10_bowlers.slice(0, 5);

      bList.innerHTML = batPlayers.map(p => `
        <div class="performer-row" onclick="openPlayerProfile('${p.player_id}', 'batting')">
          <div class="performer-rank ${p.qualified_rank === 1 ? 'rank-1' : (p.qualified_rank <= 3 ? 'rank-2' : '')}">${p.qualified_rank}</div>
          <div class="performer-identity">
            <div class="performer-name">${p.player_name}</div>
            <div class="performer-role">${p.role}</div>
          </div>
          <div class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}" title="Historical Phase 6.2.3 Tier">${p.reliability_tier} (Hist. P6.2.3)</div>
          <div class="performer-metric">
            <div class="metric-main tabular">${fmtSigned(p.delta_sr, 1, ' SR')}</div>
            <div class="metric-sub tabular">${p.hp_balls} balls</div>
          </div>
          <div class="performer-score-badge">
            <div class="score-number tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="score-label">CRPI</div>
          </div>
        </div>
      `).join('');

      wList.innerHTML = bowlPlayers.map(p => `
        <div class="performer-row" onclick="openPlayerProfile('${p.player_id}', 'bowling')">
          <div class="performer-rank ${p.qualified_rank === 1 ? 'rank-1' : (p.qualified_rank <= 3 ? 'rank-2' : '')}">${p.qualified_rank}</div>
          <div class="performer-identity">
            <div class="performer-name">${p.player_name}</div>
            <div class="performer-role">${p.role}</div>
          </div>
          <div class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}" title="Historical Phase 6.2.3 Tier">${p.reliability_tier} (Hist. P6.2.3)</div>
          <div class="performer-metric">
            <div class="metric-main tabular">${fmtSigned(p.delta_econ, 2, ' RPO')}</div>
            <div class="metric-sub tabular">${p.hp_balls} balls</div>
          </div>
          <div class="performer-score-badge">
            <div class="score-number tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="score-label">CRPI</div>
          </div>
        </div>
      `).join('');
    }

    function toggleOverviewBatting() {
      overviewBattingExpanded = !overviewBattingExpanded;
      document.getElementById('btnToggleBattingExpand').innerText = overviewBattingExpanded ? 'Show Top 5 Batters ↑' : 'Show Full Top 10 Batters ↓';
      renderOverviewPerformers();
    }

    function toggleOverviewBowling() {
      overviewBowlingExpanded = !overviewBowlingExpanded;
      document.getElementById('btnToggleBowlingExpand').innerText = overviewBowlingExpanded ? 'Show Top 5 Bowlers ↑' : 'Show Full Top 10 Bowlers ↓';
      renderOverviewPerformers();
    }

    function renderBattingCards() {
      const container = document.getElementById('battingRankingCards');
      container.innerHTML = D.top10_batters.map(p => {
        const drRet = getPrimaryDrRet(p, 'batting');
        const histRet = p.unconditional_retention_prob * 100;
        return `
        <div class="player-rank-card" onclick="openPlayerProfile('${p.player_id}', 'batting')">
          <div class="rank-box ${p.qualified_rank === 1 ? 'r1' : ''}">#${p.qualified_rank}</div>
          <div class="player-main-info">
            <div class="player-name-large">${p.player_name}</div>
            <div class="player-tags">
              <span class="role-badge">${p.role}</span>
              <span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier} (Hist. P6.2.3)</span>
            </div>
          </div>
          <div class="component-decomp-wrap">
            <div class="decomp-labels">
              <span>Impact: <strong>${fmtSigned(p.impact_rate, 1)}</strong></span>
              <span>Resilience: <strong>${fmtSigned(p.delta_sr, 1, ' SR')}</strong></span>
              <span>MAD: <strong>${p.mad.toFixed(1)}</strong></span>
            </div>
            <div class="decomp-bar">
              <div class="bar-seg-impact" style="width: 60%;"></div>
              <div class="bar-seg-resilience" style="width: 25%;"></div>
              <div class="bar-seg-repeatability" style="width: 15%;"></div>
            </div>
          </div>
          <div class="player-stat-col">
            <div class="p-stat-val tabular">${p.hp_balls} HP Balls (${p.hp_matches}m)</div>
            <div class="p-stat-lbl">DR-BA Ret: <strong>${fmtPctOrNA(drRet, 1)}</strong> • Hist. P6.2.3: ${histRet.toFixed(1)}%</div>
          </div>
          <div class="crpi-score-badge">
            <div class="crpi-score-val tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="crpi-score-lbl">Model C</div>
          </div>
          <div class="action-arrow">Inspect Dossier →</div>
        </div>
      `;
      }).join('');
    }

    function renderBowlingCards() {
      const container = document.getElementById('bowlingRankingCards');
      container.innerHTML = D.top10_bowlers.map(p => {
        const drRet = getPrimaryDrRet(p, 'bowling');
        const histRet = p.unconditional_retention_prob * 100;
        return `
        <div class="player-rank-card" onclick="openPlayerProfile('${p.player_id}', 'bowling')">
          <div class="rank-box ${p.qualified_rank === 1 ? 'r1' : ''}">#${p.qualified_rank}</div>
          <div class="player-main-info">
            <div class="player-name-large">${p.player_name}</div>
            <div class="player-tags">
              <span class="role-badge">${p.role}</span>
              <span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier} (Hist. P6.2.3)</span>
            </div>
          </div>
          <div class="component-decomp-wrap">
            <div class="decomp-labels">
              <span>Impact: <strong>${fmtSigned(p.impact_rate, 1)}</strong></span>
              <span>Resilience: <strong>${fmtSigned(p.delta_econ, 2, ' RPO')}</strong></span>
              <span>MAD: <strong>${p.mad.toFixed(1)}</strong></span>
            </div>
            <div class="decomp-bar">
              <div class="bar-seg-impact" style="width: 60%; background:var(--rr-blue-light);"></div>
              <div class="bar-seg-resilience" style="width: 25%; background:var(--tier-high);"></div>
              <div class="bar-seg-repeatability" style="width: 15%; background:var(--gold-rank1);"></div>
            </div>
          </div>
          <div class="player-stat-col">
            <div class="p-stat-val tabular">${p.hp_balls} HP Balls (${p.hp_matches}m)</div>
            <div class="p-stat-lbl">DR-BA Ret: <strong>${fmtPctOrNA(drRet, 1)}</strong> • Hist. P6.2.3: ${histRet.toFixed(1)}%</div>
          </div>
          <div class="crpi-score-badge" style="background:rgba(14,165,233,0.08); border-color:rgba(14,165,233,0.25);">
            <div class="crpi-score-val tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="crpi-score-lbl" style="color:var(--rr-blue-light);">Model C</div>
          </div>
          <div class="action-arrow">Inspect Dossier →</div>
        </div>
      `;
      }).join('');
    }

    let filteredPlayers = [];

    function initPlayerLab() {
      populateLabRoleDropdown();
      populateH2HDropdowns();
      applyLabFilters();
      updateH2HComparison();
    }

    function populateLabRoleDropdown() {
      const select = document.getElementById('labRoleSelect');
      const roles = new Set([...D.batters.map(b => b.role), ...D.bowlers.map(w => w.role)]);
      roles.forEach(r => {
        const opt = document.createElement('option');
        opt.value = r;
        opt.innerText = r;
        select.appendChild(opt);
      });
    }

    function setLabDiscipline(disc) {
      labDiscipline = disc;
      document.querySelectorAll('.disc-pill').forEach(el => {
        el.classList.toggle('active', el.dataset.disc === disc);
      });
      applyLabFilters();
    }

    function onLabSortSelectChange() {
      const sel = document.getElementById('labSortSelect');
      labSortCol = sel.value;
      labSortAsc = (labSortCol === 'mad' || labSortCol === 'qualified_rank');
      applyLabFilters();
    }

    function _getSortValue(p, col) {
      if (col === 'unconditional_retention_prob') return getPrimaryDrRet(p, p.discipline);
      if (col === 'resilience') return p.delta_sr !== undefined ? p.delta_sr : p.delta_econ;
      return p[col];
    }

    function applyLabFilters() {
      const query = document.getElementById('labSearchInput').value.toLowerCase().trim();
      const roleFilter = document.getElementById('labRoleSelect').value;
      const tierFilter = document.getElementById('labTierSelect').value;

      let list = [];
      if (labDiscipline === 'batting' || labDiscipline === 'all') {
        list = list.concat(D.batters.map(p => ({ ...p, discipline: 'Batting' })));
      }
      if (labDiscipline === 'bowling' || labDiscipline === 'all') {
        list = list.concat(D.bowlers.map(p => ({ ...p, discipline: 'Bowling' })));
      }

      filteredPlayers = list.filter(p => {
        if (query && !p.player_name.toLowerCase().includes(query)) return false;
        if (roleFilter !== 'all' && p.role !== roleFilter) return false;
        if (tierFilter !== 'all' && p.reliability_tier !== tierFilter) return false;
        return true;
      });

      const isTextCol = (labSortCol === 'player_name' || labSortCol === 'discipline' || labSortCol === 'role' || labSortCol === 'reliability_tier');
      filteredPlayers.sort((a, b) => {
        const va = _getSortValue(a, labSortCol);
        const vb = _getSortValue(b, labSortCol);
        const aMissing = (va === null || va === undefined || (!isTextCol && !Number.isFinite(Number(va))));
        const bMissing = (vb === null || vb === undefined || (!isTextCol && !Number.isFinite(Number(vb))));
        if (aMissing && bMissing) return 0;
        if (aMissing) return 1;
        if (bMissing) return -1;
        let cmp = 0;
        if (isTextCol) {
          cmp = String(va).localeCompare(String(vb));
        } else {
          cmp = Number(va) - Number(vb);
        }
        if (cmp === 0) return Number(a.qualified_rank) - Number(b.qualified_rank);
        return labSortAsc ? cmp : -cmp;
      });

      renderLabTable();
      drawPlayerScatterCanvas();
    }

    function renderLabTable() {
      const tbody = document.getElementById('labTableBody');
      const countEl = document.getElementById('labTableCount');
      const sortLabels = {
        qualified_rank: 'Rank',
        player_name: 'Player Name',
        discipline: 'Discipline',
        role: 'Tactical Role',
        crpi_score: 'CRPI Score',
        hp_balls: 'HP Sample',
        resilience: 'Resilience',
        mad: 'Match MAD',
        unconditional_retention_prob: 'DR-BA Ret % (P7.3)',
        reliability_tier: 'Reliability Tier',
      };
      const dirLabel = labSortAsc ? 'Asc ↑' : 'Desc ↓';
      countEl.innerText = `Showing ${filteredPlayers.length} Records (${labDiscipline.toUpperCase()}) • Sorted by ${sortLabels[labSortCol] || labSortCol} (${dirLabel})`;

      document.querySelectorAll('.crpi-data-table thead th[onclick^="sortTableBy"]').forEach(th => {
        if (!th.dataset.baseLabel) {
          th.dataset.baseLabel = th.innerText.replace(/\s*[↑↓]$/, '').trim();
        }
        const oc = th.getAttribute('onclick') || '';
        const m = oc.match(/sortTableBy\('([^']+)'\)/);
        const col = m ? m[1] : '';
        if (col === labSortCol) {
          th.innerText = `${th.dataset.baseLabel} ${labSortAsc ? '↑' : '↓'}`;
          th.setAttribute('aria-sort', labSortAsc ? 'ascending' : 'descending');
        } else {
          th.innerText = th.dataset.baseLabel;
          th.removeAttribute('aria-sort');
        }
      });

      tbody.innerHTML = filteredPlayers.map(p => {
        const drRet = getPrimaryDrRet(p, p.discipline);
        const histRet = p.unconditional_retention_prob * 100;
        const resTxt = p.delta_sr !== undefined ? fmtSigned(p.delta_sr, 1, ' SR') : fmtSigned(p.delta_econ, 2, ' RPO');
        const resVal = p.delta_sr !== undefined ? p.delta_sr : p.delta_econ;
        return `
        <tr onclick="openPlayerProfile('${p.player_id}', '${p.discipline.toLowerCase()}')">
          <td class="tabular"><strong>#${p.qualified_rank}</strong></td>
          <td style="font-weight:700; color:#FFFFFF;">${p.player_name}</td>
          <td><span class="role-badge" style="color:${p.discipline === 'Batting' ? 'var(--rr-pink-light)' : 'var(--rr-blue-light)'};">${p.discipline}</span></td>
          <td>${p.role}</td>
          <td class="tabular" style="font-weight:700; color:#FFFFFF;">${p.crpi_score.toFixed(2)}</td>
          <td class="tabular">${p.hp_balls} b</td>
          <td class="tabular" style="color:${resVal >= 0 ? 'var(--tier-high)' : 'var(--text-muted)'};">${resTxt}</td>
          <td class="tabular">${p.mad.toFixed(1)}</td>
          <td class="tabular"><strong>${fmtPctOrNA(drRet, 1)}</strong></td>
          <td class="tabular" style="color:var(--text-muted);">${histRet.toFixed(1)}%</td>
          <td><span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier} (Hist. P6.2.3)</span></td>
        </tr>
      `;
      }).join('');
    }

    function sortTableBy(col) {
      if (labSortCol === col) {
        labSortAsc = !labSortAsc;
      } else {
        labSortCol = col;
        labSortAsc = (col === 'mad' || col === 'qualified_rank' || col === 'player_name' || col === 'discipline' || col === 'role' || col === 'reliability_tier');
      }
      const sel = document.getElementById('labSortSelect');
      if (sel && Array.from(sel.options).some(o => o.value === col)) {
        sel.value = col;
      }
      applyLabFilters();
    }

    function populateH2HDropdowns() {
      const selA = document.getElementById('h2hPlayerA');
      const selB = document.getElementById('h2hPlayerB');
      const allP = [...D.batters.map(p => ({ ...p, tag: '[BAT]' })), ...D.bowlers.map(p => ({ ...p, tag: '[BOWL]' }))];
      allP.forEach(p => {
        const optA = document.createElement('option');
        optA.value = p.player_id + '|' + (p.tag.includes('BAT') ? 'batting' : 'bowling');
        optA.innerText = `${p.tag} #${p.qualified_rank} ${p.player_name} (${p.crpi_score.toFixed(2)})`;
        const optB = optA.cloneNode(true);
        selA.appendChild(optA);
        selB.appendChild(optB);
      });
      selA.selectedIndex = 0;
      selB.selectedIndex = 1;
    }

    function updateH2HComparison() {
      const valA = document.getElementById('h2hPlayerA').value.split('|');
      const valB = document.getElementById('h2hPlayerB').value.split('|');
      const pA = (valA[1] === 'batting' ? D.batters : D.bowlers).find(x => x.player_id == valA[0]);
      const pB = (valB[1] === 'batting' ? D.batters : D.bowlers).find(x => x.player_id == valB[0]);
      if (!pA || !pB) return;

      const drA = getPrimaryDrRet(pA, valA[1]);
      const drB = getPrimaryDrRet(pB, valB[1]);
      const histA = pA.unconditional_retention_prob * 100;
      const histB = pB.unconditional_retention_prob * 100;
      const resA = pA.delta_sr !== undefined ? pA.delta_sr : pA.delta_econ;
      const resB = pB.delta_sr !== undefined ? pB.delta_sr : pB.delta_econ;

      const container = document.getElementById('h2hMetricsContainer');
      const metrics = [
        { label: 'CRPI Score', a: pA.crpi_score.toFixed(2), b: pB.crpi_score.toFixed(2), win: pA.crpi_score > pB.crpi_score ? 'a' : 'b' },
        { label: 'HP Sample (Balls)', a: pA.hp_balls, b: pB.hp_balls, win: pA.hp_balls > pB.hp_balls ? 'a' : 'b' },
        { label: 'Situational Impact', a: fmtSigned(pA.impact_rate, 1), b: fmtSigned(pB.impact_rate, 1), win: pA.impact_rate > pB.impact_rate ? 'a' : 'b' },
        { label: 'Role Resilience', a: pA.delta_sr !== undefined ? fmtSigned(resA, 1, ' SR') : fmtSigned(resA, 2, ' RPO'), b: pB.delta_sr !== undefined ? fmtSigned(resB, 1, ' SR') : fmtSigned(resB, 2, ' RPO'), win: resA > resB ? 'a' : 'b' },
        { label: 'Repeatability MAD', a: pA.mad.toFixed(1), b: pB.mad.toFixed(1), win: pA.mad < pB.mad ? 'a' : 'b' },
        { label: 'DR-BA Ret (P7.3)', a: fmtPctOrNA(drA, 1), b: fmtPctOrNA(drB, 1), win: (drA !== null && drB !== null && drA !== drB) ? (drA > drB ? 'a' : 'b') : '' },
        { label: 'Hist. P6.2.3 Ret', a: histA.toFixed(1) + '%', b: histB.toFixed(1) + '%', win: histA > histB ? 'a' : 'b' }
      ];

      container.innerHTML = metrics.map(m => `
        <div class="h2h-metric-row">
          <div class="h2h-val val-left tabular" style="color:${m.win === 'a' ? 'var(--tier-high)' : 'var(--text-secondary)'};">${m.a}</div>
          <div class="h2h-lbl">${m.label}</div>
          <div class="h2h-val val-right tabular" style="color:${m.win === 'b' ? 'var(--tier-high)' : 'var(--text-secondary)'};">${m.b}</div>
        </div>
      `).join('');
    }

    function switchResearchTab(tabId) {
      switchNav('research');
      document.querySelectorAll('.research-tab-link').forEach(el => {
        el.classList.toggle('active', el.getAttribute('onclick').includes(tabId));
      });
      document.querySelectorAll('.tech-sub-section').forEach(el => {
        el.classList.toggle('active', el.id === tabId);
      });
    }

"""
    html = html[:perf_start] + new_ui_renderers + html[r_start:]

    # Upgrade renderResearchData, openPlayerProfile, drawHeroPressureCanvas, drawPlayerScatterCanvas cleanly
    r_start = html.index("    function renderResearchData() {")
    r_end = html.index("    function openPlayerProfile(playerId, discipline) {")
    new_render_research = r"""    function _fmt(v, d=1) { return (v === null || v === undefined || Number.isNaN(v)) ? '—' : Number(v).toFixed(d); }

    function renderResearchData() {
      const decContainer = document.getElementById('decisionRegisterContainer');
      const allDecs = [
        ...(D.decision_register || []),
        {decision_id: 'P7-1', title: 'Dual-Track Separation & Honest Forecasting', phase_governing: '7.6 / 7.10.7', adopted_choice: 'Retain Model C strictly for Track A retrospective evaluation; mark Track B forecasting exploratory', rationale: 'Leakage-free paired bootstrap tests (0/36 Target B gains over Conventional Career SR/Econ) confirm neither CRPI nor shrinkage/linear ML establishes reliable predictive superiority.'},
        {decision_id: 'P7-2', title: 'Shallow ML Tree Rejection', phase_governing: '7.6', adopted_choice: 'Reject GBR (depth=2) on ~100-player panels', rationale: 'GBR underperformed regularized linear baselines across 2025/2026 OOT folds (rho -0.065 Batting 2026) due to small-N variance overfitting.'},
        {decision_id: 'P7-3', title: 'Clean Code Defect Remediation (Zero Drift)', phase_governing: '7.1 / 7.8', adopted_choice: 'Fixed DEF-P7-03..08 & DEF-P7-10 in src/ with <= 1e-13 identity check', rationale: 'Fixed empty-reference NaNs, >1.0 unseen-phase probability fallbacks, wide/Overstep raw fallbacks, lazy CI config imports.'},
        {decision_id: 'P7-4', title: 'P7-R02 / Owner Push Authorization & Lock', phase_governing: '7.0 / 7.10.2', adopted_choice: 'Preserve 133/133 final_submission bit-identically; update Draft PR #1 per owner authorization', rationale: 'Owner affirmed dataset ownership and directed pushing feat/phase-7-franchise-grade-scientific-validation to PR #1 without merging to main; historical deliverables remain immutable.'}
      ];
      decContainer.innerHTML = allDecs.map(d => {
        const title = d.title ?? d.area ?? 'Decision Record';
        const badge = d.phase_governing ? `Phase ${d.phase_governing}` : (d.status || 'Historical Record');
        const choice = d.adopted_choice ?? d.selected_approach ?? 'Not recorded';
        const rationale = d.rationale ?? d.reason ?? '';
        const evidenceHtml = d.evidence ? `<div style="font-size:11px; color:var(--text-muted); margin-top:4px;"><strong>Evidence:</strong> ${d.evidence}</div>` : '';
        return `
        <div class="p7-card">
          <div style="display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:6px; margin-bottom:6px;">
            <strong style="color:var(--rr-pink-light); font-size:12px;">DECISION #${d.decision_id}: ${title}</strong>
            <span style="font-size:10.5px; color:var(--text-muted);">${badge}</span>
          </div>
          <div style="font-size:12px; color:#FFFFFF; margin-bottom:4px;"><strong>Adopted Choice:</strong> ${choice}</div>
          <div style="font-size:11.5px; color:var(--text-secondary); line-height:1.45;">${rationale}</div>
          ${evidenceHtml}
        </div>`;
      }).join('');

      const timeContainer = document.getElementById('timelineContainer');
      const allPhases = [...(D.project_phases || []), ...(P7.p7_milestones || [])];
      timeContainer.innerHTML = allPhases.map(ph => {
        const phaseName = ph.phase_name ?? ph.title ?? '';
        const mandate = ph.core_mandate ?? ph.objective ?? ph.problem_solved ?? '';
        const deliverables = ph.key_deliverables ?? ([ph.outputs, ph.validation].filter(Boolean).join(' • ') || ph.work_performed || '');
        return `
        <div style="border-left:3px solid ${String(ph.phase_id).includes('7') ? '#38BDF8' : 'var(--rr-pink)'}; padding-left:14px; margin-bottom:8px;">
          <div style="font-size:11px; font-weight:700; color:${String(ph.phase_id).includes('7') ? '#38BDF8' : 'var(--rr-pink-light)'};">${ph.phase_id} • ${phaseName}</div>
          <div style="font-size:12.5px; font-weight:600; color:#FFFFFF; margin:2px 0;">${mandate}</div>
          <div style="font-size:11.5px; color:var(--text-secondary);">${deliverables}</div>
        </div>`;
      }).join('');

      // Section 1 EB Table
      if (P7.eb_review) {
        document.getElementById('p7EbTableContainer').innerHTML = `
          <div class="p7-card-title" style="margin-top:18px;">Variance-Components Empirical Bayes Shrinkage Audit (Phase 7.4)</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Discipline</th><th>Within-Player Match Var</th><th>True Skill tau^2</th><th>Data-Implied kp_EB</th><th>Locked kp</th><th>Spearman vs Model C</th><th>Top-10 Overlap</th></tr></thead>
            <tbody>${P7.eb_review.map(r => `<tr><td><strong>${r.discipline}</strong></td><td>${r.median_within_player_match_var}</td><td>${r.estimated_tau2_true}</td><td><strong>${r.implied_data_estimated_kp}</strong></td><td>${r.fixed_kp_model_c}</td><td>${r.spearman_rho_eb_vs_model_c}</td><td>${r.top10_overlap_eb_vs_model_c} / 10</td></tr>`).join('')}</tbody>
          </table></div>`;
      }

      // Section 3 Construct & Dynamic Par Tables
      if (P7.pressure_construct && P7.dynamic_par) {
        const csc = P7.pressure_construct.cricket_state_contrast;
        const wpl = P7.pressure_construct.wp_leverage_correlation;
        document.getElementById('p7ConstructTableContainer').innerHTML = `
          <div class="p7-card-title" style="margin-top:12px;">Empirical Cricket Pressure Strata (195,210 Deliveries) & Win-Prob Leverage Check</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Pressure Stratum</th><th>Deliveries (%)</th><th>Mean Wkts Down</th><th>Death Share</th><th>Inn2 Mean RRR</th><th>Runs/Ball</th><th>Wicket Rate</th></tr></thead>
            <tbody>${Object.entries(csc).map(([k, v]) => `<tr><td><strong>${k}</strong></td><td>${v.deliveries.toLocaleString()} (${v.pct_of_primary}%)</td><td>${v.mean_pre_wickets}</td><td>${v.pct_death_overs}%</td><td>${v.mean_inn2_rrr} RPO</td><td>${v.mean_team_runs_per_ball}</td><td><strong>${v.wicket_rate_pct}%</strong></td></tr>`).join('')}</tbody>
          </table></div>
          <div class="p7-callout"><strong>Win-Probability Leverage Correlation (OOT 2025–2026):</strong> Inn1 (Brier ${wpl[0].oot_wp_brier}, n=${wpl[0].oot_deliveries.toLocaleString()}): Spearman(Q, |dWP|) = <strong>${wpl[0].spearman_q_vs_wp_leverage}</strong>. Inn2 (Brier ${wpl[1].oot_wp_brier}, n=${wpl[1].oot_deliveries.toLocaleString()}): Spearman(Q, |dWP|) = <strong>${wpl[1].spearman_q_vs_wp_leverage}</strong>. Why negative? Q measures deep adversity (18.75 RPO, 5.17 wkts) where WP nears flat tails, whereas single-ball WP swing peaks in balanced 50-50 states (Moderate Q).</div>`;
        document.getElementById('p7DynParTableContainer').innerHTML = `
          <div class="p7-card-title" style="margin-top:14px;">Causal Dynamic Par Alternatives vs Fixed Tier Constants (2023–2026 OOT)</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Par Architecture</th><th>OOT Inn1 Par MAE</th><th>Projected Final MAE</th><th>HP Agreement</th><th>Bat rho vs Base (Overlap)</th><th>Bowl rho vs Base (Overlap)</th></tr></thead>
            <tbody>${P7.dynamic_par.map(r => `<tr><td><strong>${r.par_model}</strong></td><td>${r.oot_2023_2026_inn1_par_mae_runs}</td><td>${r.oot_projected_final_score_mae_runs}</td><td>${r.hp_classification_agreement_pct}%</td><td>${r.batting_rho_vs_base} (${r.batting_top10_overlap}/10)</td><td>${r.bowling_rho_vs_base} (${r.bowling_top10_overlap}/10)</td></tr>`).join('')}</tbody>
          </table></div>`;
      }

      // Section 6 Sensitivity, Competition Bias & LOCO
      if (P7.smoothing_real && P7.comp_residuals && P7.loco) {
        document.getElementById('p7SensitivityTablesContainer').innerHTML = `
          <div class="p7-grid-2">
            <div class="p7-card">
              <div class="p7-card-title">Genuine Lookup Smoothing (DEF-P7-01 Fixed)</div>
              <div class="p7-table-wrap"><table class="p7-table"><thead><tr><th>k</th><th>Bat rho</th><th>Bowl rho</th><th>Top10</th></tr></thead>
                <tbody>${P7.smoothing_real.map(s => `<tr><td>${s.smoothing_k}</td><td>${s.batting_rho}</td><td>${s.bowling_rho}</td><td>${s.batting_top10_overlap}/${s.bowling_top10_overlap}</td></tr>`).join('')}</tbody>
              </table></div>
            </div>
            <div class="p7-card">
              <div class="p7-card-title">Competition HP Residual Bias (m=1.00)</div>
              <div class="p7-table-wrap"><table class="p7-table"><thead><tr><th>Tier (Matches)</th><th>Runs/Ball</th><th>Bat HP Residual</th><th>Bowl HP Residual</th></tr></thead>
                <tbody>${P7.comp_residuals.slice(0,3).map(c => `<tr><td><strong>${c.comp_tier}</strong> (${c.matches})</td><td>${c.mean_team_runs_per_ball}</td><td>${c.mean_batter_residual_hp > 0 ? '+' : ''}${c.mean_batter_residual_hp}</td><td>${c.mean_bowler_run_residual_hp > 0 ? '+' : ''}${c.mean_bowler_run_residual_hp}</td></tr>`).join('')}</tbody>
              </table></div>
            </div>
          </div>
          <div class="p7-card-title" style="margin-top:16px;">Leave-One-Competition-Out (LOCO) Stress Test (0 ICC World Cups Present)</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Scenario</th><th>Matches (Gate)</th><th>Bat rho (Overlap)</th><th>Bowl rho (Overlap)</th></tr></thead>
            <tbody>${P7.loco.map(l => `<tr><td><strong>${l.scenario}</strong></td><td>${l.matches} (${l.qual_gate})</td><td>${l.batting_rho_vs_base} (${l.batting_top10_overlap}/10)</td><td>${l.bowling_rho_vs_base} (${l.bowling_top10_overlap}/10)</td></tr>`).join('')}</tbody>
          </table></div>`;
      }

      // Section 7 Bootstrap & Role Switching
      if (P7.bootstrap_stability && P7.bootstrap_top10_compare && P7.bootstrap_mc) {
        document.getElementById('p7BootstrapTablesContainer').innerHTML = `
          <div class="p7-card-title" style="margin-top:12px;">Phase 6.2.3 Fixed vs Phase 7.3 Baseline-Aware & Dynamic-Role Top-10 Cohort</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Cohort (N)</th><th>P6 Fixed Ret %</th><th>P7.3 Fixed-Role BA %</th><th>P7.3 Dynamic-Role BA %</th><th>Mean Role Switch %</th><th>P6 vs DR Width Ratio</th></tr></thead>
            <tbody>${P7.bootstrap_stability.map(s => `<tr><td><strong>${s.discipline}: ${s.cohort}</strong></td><td>${s.p6_mean_uncond_ret_pct}%</td><td>${s.fr_ba_mean_uncond_ret_pct}%</td><td><strong>${s.dr_ba_mean_uncond_ret_pct}%</strong></td><td>${s.mean_role_switch_pct}%</td><td>${s.median_width_ratio_dr_vs_p6}x</td></tr>`).join('')}</tbody>
          </table></div>
          <div class="p7-card-title" style="margin-top:16px;">Top-20 Official Leaders: Role-Switch Fragility & Conditional vs Baseline-Aware Retention</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Disc #</th><th>Player</th><th>P6 Uncond %</th><th>FR-BA %</th><th>DR-BA %</th><th>DR Eval %</th><th>Role Switch %</th><th>Cond CI90 (P7.3)</th></tr></thead>
            <tbody>${P7.bootstrap_top10_compare.map(r => `<tr><td>${r.discipline.slice(0,3)} #${r.base_rank}</td><td><strong>${r.player_name}</strong></td><td>${r.p6_uncond_top10_pct}%</td><td>${r.fr_ba_uncond_top10_pct}%</td><td><strong>${r.dr_ba_uncond_top10_pct}%</strong></td><td>${r.dr_ba_eval_pct}%</td><td style="color:${r.dr_ba_role_switch_pct >= 20 ? '#FBBF24' : 'inherit'}"><strong>${r.dr_ba_role_switch_pct}%</strong></td><td>[${r.dr_ba_ci90_low.toFixed(0)}, ${r.dr_ba_ci90_high.toFixed(0)}]</td></tr>`).join('')}</tbody>
          </table></div>
          <div class="p7-card-title" style="margin-top:16px;">Monte Carlo Convergence (Seed=42, Split-Half rho: Bat 0.979 / Bowl 0.950)</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Disc</th><th>B Replicates</th><th>Top10 Mean Uncond %</th><th>Top10 Mean CI90 Width</th><th>Drift vs Final</th><th>Max MCSE %</th></tr></thead>
            <tbody>${P7.bootstrap_mc.map(m => `<tr><td>${m.discipline}</td><td><strong>${m.iterations_B}</strong></td><td>${m.top10_mean_uncond_ret_pct}%</td><td>${m.top10_mean_ci90_width}</td><td>${m.max_ret_prob_drift_vs_final_pct}%</td><td>${m.max_mcse_pct}%</td></tr>`).join('')}</tbody>
          </table></div>`;
      }

      // Section 8 Track A/B Forecasting
      if (P7.track_a && P7.wf_all_impact) {
        const pairedLookup = {};
        (P7.paired_all_impact || []).forEach(r => { pairedLookup[`${r.fold}|${r.discipline}|${r.model}`] = r; });
        document.getElementById('p7ForecastTablesContainer').innerHTML = `
          <div class="p7-callout"><strong>Track A Retrospective Rank Divergence:</strong> Batters (n=${P7.track_a.batting_n}) CRPI vs Conv SR <strong>rho=${P7.track_a.batting_crpi_vs_conv_sr_spearman}</strong>, vs Conv Avg <strong>${P7.track_a.batting_crpi_vs_conv_avg_spearman}</strong>. Bowlers (n=${P7.track_a.bowling_n}) CRPI vs -Econ <strong>rho=${P7.track_a.bowling_crpi_vs_neg_conv_econ_spearman}</strong>, vs -SR <strong>${P7.track_a.bowling_crpi_vs_neg_conv_sr_spearman}</strong>. Note: low rank correlation indicates context conditioning differs from averages, not verified predictive skill.</div>
          <div class="p7-card-title" style="margin-top:12px;">Track B Leakage-Free Walk-Forward Forecasting Paired Against Conventional Career SR/Econ (Target B: Future All-Delivery Impact)</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>Fold</th><th>Disc (n)</th><th>Model</th><th>MAE</th><th>Spearman rho [95% CI]</th><th>Paired Delta rho vs Conv (Direction)</th></tr></thead>
            <tbody>${P7.wf_all_impact.filter(w => ['Baseline: Conventional Career SR/Econ','Baseline: Role-Mean Prior (Constant)','Baseline: Historical Model C CRPI','Baseline: Empirical Bayes (k=300 balls)','Experimental: Ridge (alpha=50, scaled)','Experimental: Lasso (alpha=0.5, scaled)','Experimental: Shallow GBR (depth=2)'].includes(w.model)).map(w => {
              const pr = pairedLookup[`${w.fold}|${w.discipline}|${w.model}`];
              const dirTxt = pr && pr.delta_spearman_direction ? ` (${pr.delta_spearman_direction})` : '';
              const pTxt = w.model === 'Baseline: Conventional Career SR/Econ' ? 'Reference Baseline' : (pr ? `${pr.delta_spearman_rho >= 0 ? '+' : ''}${pr.delta_spearman_rho} ${pr.delta_rho_95ci}${dirTxt}` : '—');
              return `<tr><td>${w.fold}</td><td>${w.discipline} (${w.eval_n})</td><td><strong>${w.model}</strong></td><td>${w.mae}</td><td style="color:${w.spearman_rho >= 0.16 ? '#34D399' : (w.spearman_rho < 0 ? '#F87171' : 'inherit')}"><strong>${w.spearman_rho}</strong> [${w.rho_95ci_low}, ${w.rho_95ci_high}]</td><td>${pTxt}</td></tr>`;
            }).join('')}</tbody>
          </table></div>`;
      }

      // Section 9 Defects, Temporal Audit & Tests
      if (P7.defects && P7.perturbation && P7.test_summary) {
        const ts = P7.test_summary;
        const fullBig = ts.full_suite_status === 'VERIFIED' ? `${ts.executed_passed} / ${ts.collected_total} Passed` : `${ts.collected_total} Collected (${ts.full_suite_status})`;
        const fullSub = ts.full_suite_status === 'VERIFIED'
          ? `Executed across ${ts.modules} modules (failed: ${ts.executed_failed}, skipped: ${ts.executed_skipped}; ${P7.ext_bootstrap_reps} extended bootstrap reps).`
          : `AST collected across ${ts.modules} modules (${ts.synthetic_ci_collected} synthetic_ci, ${ts.requires_data_collected} requires_data). Run full pytest to record current execution.`;
        const ciBig = ts.ci_status === 'VERIFIED' ? `${ts.ci_executed_passed} / ${ts.synthetic_ci_collected} Passed` : `${ts.synthetic_ci_collected} Collected (${ts.ci_status})`;
        const ciSub = ts.ci_status === 'VERIFIED'
          ? `Isolated workspace (<code>CRPI_STRICT_DATA_DIR=1</code>, deselected: ${ts.ci_executed_deselected}, locked <code>requirements-lock.txt</code>).`
          : `Isolated data-free CI execution status not matched to current collection.`;
        document.getElementById('p7DefectsAndQaContainer').innerHTML = `
          <div class="p7-grid-3">
            <div class="p7-card"><div class="p7-card-title">Full Local Verification</div><div class="p7-stat-big">${fullBig}</div><div class="p7-stat-sub">${fullSub}</div></div>
            <div class="p7-card"><div class="p7-card-title">Isolated Data-Free CI</div><div class="p7-stat-big">${ciBig}</div><div class="p7-stat-sub">${ciSub}</div></div>
            <div class="p7-card"><div class="p7-card-title">Nested Temporal Tests A–E</div><div class="p7-stat-big">0.0 Delta</div><div class="p7-stat-sub">All 5 outer/inner future-perturbation &amp; prior invariance tests passed strictly at 0.0.</div></div>
          </div>
          <div class="p7-card-title" style="margin-top:16px;">Phase 7 Confirmed Defect & Remediation Register</div>
          <div class="p7-table-wrap"><table class="p7-table">
            <thead><tr><th>ID</th><th>Location</th><th>Severity</th><th>Summary & Resolution Status</th></tr></thead>
            <tbody>${P7.defects.map(d => `<tr><td><strong>${d.defect_id}</strong></td><td><code>${d.source_location}</code></td><td><span class="${d.severity === 'High' ? 'p7-pill-warn' : 'p7-pill-ok'}">${d.severity}</span></td><td>${d.description} <strong>[${d.status}]</strong></td></tr>`).join('')}</tbody>
          </table></div>`;
      }

      // Optional chart embeds cleanly in professional_release or relative charts path
      const chartPrefix = window.location.pathname.includes('professional_release') ? 'charts/' : '../../phase_7/charts/';
      const embedMap = [
        ['p7SensitivityChart1', 'p7_parameter_sensitivity_and_eb.png', '36-Cell Parameter Sensitivity & Dynamic Par Validation'],
        ['p7CompChartWrap', 'p7_competition_bias_and_crossover.png', 'Competition HP Residual Bias & Within-Player Crossover'],
        ['p7BootChartWrap', 'p7_bootstrap_conditional_vs_baseline_aware.png', 'Phase 6.2.3 Fixed vs Phase 7.3 Dynamic-Role Baseline-Aware Retention'],
        ['p7ForecastChartWrap', 'p7_track_b_walkforward_forecasting.png', 'Track B Walk-Forward Forecasting (95% Bootstrap CIs vs Null)'],
        ['p7TacticalChartWrap', 'p7_tactical_matchup_quadrant.png', 'Phase 7.7 Observable Matchup Intelligence Quadrant'],
      ];
      embedMap.forEach(([elId, fname, cap]) => {
        const el = document.getElementById(elId);
        if (el) {
          el.innerHTML = `<div class="p7-chart-box"><img src="${chartPrefix}${fname}" alt="${cap}" onerror="this.parentElement.style.display='none'"/><div style="font-size:11px;color:var(--text-muted);margin-top:6px;text-align:center;">${cap}</div></div>`;
        }
      });

      const artContainer = document.getElementById('artifactLibraryContainer');
      const artifacts = P7.artifact_catalog || [];
      artContainer.innerHTML = artifacts.map(a => `
        <div class="p7-artifact-row">
          <div style="min-width:0; flex:1 1 240px;">
            <strong style="color:#FFFFFF; font-size:12.5px;">${a.name}</strong>
            <div style="font-size:11px; color:var(--text-muted);">${a.desc}</div>
          </div>
          <span class="p7-num-pill">${a.scope}</span>
        </div>
      `).join('');
    }

"""
    html = html[:r_start] + new_render_research + html[r_end:]

    # Upgrade openPlayerProfile to fix signed formatting, DR-BA primary vs Historical P6.2.3 uncertainty, and Phase 7.7 tactical splits
    op_start = html.index("    function openPlayerProfile(playerId, discipline) {")
    op_end = html.index("    function closeProfileDrawer(e) {")
    new_open_profile = r"""    function openPlayerProfile(playerId, discipline) {
      const pool = discipline === 'batting' ? D.batters : D.bowlers;
      const p = pool.find(x => x.player_id == playerId);
      if (!p) return;

      const discCap = discipline === 'batting' ? 'Batting' : 'Bowling';
      const ex = getP7Extra(p, discipline);
      const drRet = getPrimaryDrRet(p, discipline);
      const histRet = p.unconditional_retention_prob * 100;

      document.getElementById('drawerBadges').innerHTML = `
        <span class="role-badge" style="background:rgba(233,30,99,0.15); color:var(--rr-pink-light);">${p.role}</span>
        <span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier} (Hist. P6.2.3)</span>
        <span style="font-size:11px; font-weight:700; color:#FFFFFF;">Rank #${p.qualified_rank}</span>
      `;
      document.getElementById('drawerPlayerName').innerText = p.player_name;
      document.getElementById('drawerPlayerSub').innerText = `${discipline.toUpperCase()} DISCIPLINE • PLAYER ID: ${p.player_id} • HP DELIVERIES: ${p.hp_balls}`;

      const body = document.getElementById('drawerBody');
      body.innerHTML = `
        <div style="background:rgba(22,34,61,0.6); border:1px solid var(--border-medium); border-radius:12px; padding:20px; display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:12px;">
          <div>
            <div style="font-size:11px; font-weight:700; color:var(--text-muted); text-transform:uppercase;">Model C CRPI Score</div>
            <div style="font-size:36px; font-weight:800; color:#FFFFFF;" class="tabular">${p.crpi_score.toFixed(2)}</div>
            <div style="font-size:11.5px; color:var(--text-secondary);">Raw: ${p.crpi_raw.toFixed(2)} • Shrunk (kp=5.0): ${p.crpi_shrunk.toFixed(2)}</div>
          </div>
          <div style="text-align:right;">
            <div style="font-size:11px; font-weight:700; color:var(--rr-pink-light); text-transform:uppercase;">Phase 7.3 DR-BA Retention</div>
            <div style="font-size:24px; font-weight:800; color:var(--tier-high);" class="tabular">${fmtPctOrNA(drRet, 1)}</div>
            <div style="font-size:11px; color:var(--text-muted);">Hist. P6.2.3: ${histRet.toFixed(1)}% (Cond: ${(p.conditional_retention_prob * 100).toFixed(1)}%, ${p.top10_appearances}/${p.evaluations})</div>
          </div>
        </div>

        <div style="background:rgba(11,17,32,0.8); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
          <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:12px; text-transform:uppercase;">Score Component Decomposition</div>
          <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; text-align:center;">
            <div style="background:rgba(22,34,61,0.4); padding:10px; border-radius:6px;">
              <div style="font-size:10px; color:var(--text-muted); font-weight:700;">IMPACT (60%)</div>
              <div style="font-size:16px; font-weight:700; color:var(--rr-pink-light);" class="tabular">${fmtSigned(p.impact_rate, 1)}</div>
              <div style="font-size:10px; color:var(--text-dim);">Z = ${fmtSigned(p.z_impact, 2)}</div>
            </div>
            <div style="background:rgba(22,34,61,0.4); padding:10px; border-radius:6px;">
              <div style="font-size:10px; color:var(--text-muted); font-weight:700;">RESILIENCE (20%)</div>
              <div style="font-size:16px; font-weight:700; color:var(--rr-blue-light);" class="tabular">
                ${p.delta_sr !== undefined ? fmtSigned(p.delta_sr, 1, ' SR') : fmtSigned(p.delta_econ, 2, ' RPO')}
              </div>
              <div style="font-size:10px; color:var(--text-dim);">Z = ${fmtSigned(p.z_resilience, 2)}</div>
            </div>
            <div style="background:rgba(22,34,61,0.4); padding:10px; border-radius:6px;">
              <div style="font-size:10px; color:var(--text-muted); font-weight:700;">REPEATABILITY (-20%)</div>
              <div style="font-size:16px; font-weight:700; color:var(--tier-high);" class="tabular">${p.mad.toFixed(1)} MAD</div>
              <div style="font-size:10px; color:var(--text-dim);">Z = ${fmtSigned(p.z_mad, 2)}</div>
            </div>
          </div>
        </div>

        <div style="background:rgba(11,17,32,0.8); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
          <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:10px; text-transform:uppercase;">Historical Phase 6.2.3 Fixed-Role Bootstrap (1,000 Reps)</div>
          <div style="display:flex; justify-content:space-between; flex-wrap:wrap; gap:8px; font-size:12px; margin-bottom:8px;">
            <span>Median Rank: <strong style="color:#FFFFFF;">#${p.median_rank.toFixed(1)}</strong></span>
            <span>90% CI: <strong>[${p.rank_ci_90_low.toFixed(0)}, ${p.rank_ci_90_high.toFixed(0)}]</strong></span>
            <span>95% CI: <strong>[${p.rank_ci_95_low.toFixed(0)}, ${p.rank_ci_95_high.toFixed(0)}]</strong></span>
          </div>
          <div style="font-size:11.5px; color:var(--text-secondary); line-height:1.4;">
            Std Error of Rank: <strong>${p.std_rank.toFixed(1)}</strong> • Std Error of Score: <strong>${p.std_score.toFixed(2)}</strong> • Failed qualification draws: <strong>${p.failed_iterations}</strong>/1,000.
          </div>
        </div>

        <div style="background:rgba(11,17,32,0.8); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
          <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:10px; text-transform:uppercase;">Situational Sample &amp; Match Leverage</div>
          <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:10px; font-size:12px;">
            <div>High-Pressure Balls: <strong>${p.hp_balls}</strong></div>
            <div>High-Pressure Matches: <strong>${p.hp_matches}</strong></div>
            <div>${p.delta_sr !== undefined ? 'HP Strike Rate: <strong>' + p.hp_sr.toFixed(1) + '</strong>' : 'HP Economy: <strong>' + p.hp_econ.toFixed(2) + '</strong>'}</div>
            <div>${p.delta_sr !== undefined ? 'Base Expected SR: <strong>' + p.base_sr_adj.toFixed(1) + '</strong>' : 'Base Expected Econ: <strong>' + p.base_econ_adj.toFixed(2) + '</strong>'}</div>
          </div>
        </div>
      `;

      if (ex) {
        const mALbl = discCap === 'Batting' ? 'vs Pace HP Impact' : 'vs RHB HP Impact';
        const mBLbl = discCap === 'Batting' ? 'vs Spin HP Impact' : 'vs LHB HP Impact';
        const rateUnit = discCap === 'Batting' ? 'SR' : 'Econ';
        body.innerHTML += `
          <div style="background:rgba(16,25,45,0.85); border:1px solid var(--border-medium); border-radius:10px; padding:16px;">
            <div style="font-size:12px; font-weight:700; color:var(--rr-pink-light); margin-bottom:10px; text-transform:uppercase;">Phase 7.3 Dynamic-Role &amp; Baseline-Aware Stress Test</div>
            <div style="display:grid; grid-template-columns:repeat(3,1fr); gap:10px; text-align:center; font-size:12px;">
              <div><div style="font-size:10px;color:var(--text-muted);">DR-BA UNCOND</div><strong style="color:#FFFFFF;font-size:15px;">${fmtPctOrNA(ex.dr_ba_uncond_top10_pct, 1)}</strong></div>
              <div><div style="font-size:10px;color:var(--text-muted);">ROLE SWITCH</div><strong style="color:${(ex.dr_ba_role_switch_pct||0)>=20?'#FBBF24':'#34D399'};font-size:15px;">${_fmt(ex.dr_ba_role_switch_pct)}%</strong></div>
              <div><div style="font-size:10px;color:var(--text-muted);">DR COND CI90</div><strong style="color:#FFFFFF;font-size:15px;">[${_fmt(ex.dr_ba_ci90_low,0)}, ${_fmt(ex.dr_ba_ci90_high,0)}]</strong></div>
            </div>
          </div>
          <div style="background:rgba(11,17,32,0.85); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
            <div style="font-size:12px; font-weight:700; color:#38BDF8; margin-bottom:10px; text-transform:uppercase;">Phase 7.7 Observable Matchup &amp; Phase Intelligence (${ex.handed_or_style || 'N/A'})</div>
            <div style="display:grid; grid-template-columns:repeat(2,1fr); gap:10px; font-size:12px;">
              <div>Phase Mix: <strong>PP ${_fmt(ex.pp_share_pct)}% • Mid ${_fmt(ex.mid_share_pct)}% • Death ${_fmt(ex.death_share_pct)}%</strong></div>
              <div>Setting vs Chasing: <strong>Inn1 ${fmtSigned(ex.inn1_impact, 1)} • Inn2 ${fmtSigned(ex.inn2_impact, 1)}</strong></div>
              <div>${mALbl}: <strong>${fmtSigned(ex.vs_pace_or_rhb_impact, 1)}</strong> (${rateUnit} ${_fmt(ex.vs_pace_or_rhb_rate)} / ${ex.vs_pace_or_rhb_balls}b)</div>
              <div>${mBLbl}: <strong>${fmtSigned(ex.vs_spin_or_lhb_impact, 1)}</strong> (${rateUnit} ${_fmt(ex.vs_spin_or_lhb_rate)} / ${ex.vs_spin_or_lhb_balls}b)</div>
            </div>
          </div>`;
      }
      document.getElementById('profileDrawerOverlay').classList.add('active');
    }

"""
    html = html[:op_start] + new_open_profile + html[op_end:]

    # Upgrade Hero Canvas (true 270-player real scatter plot instead of evenly-spaced schematic dots) + interactive Player Lab Scatter hover/click!
    canvas_start = html.index("    function drawHeroPressureCanvas() {")
    canvas_end = html.rindex("  </script>")
    assert canvas_end > canvas_start, "Invalid script closing tag slice boundary"
    new_canvases = r"""    function _computeScatterDomains() {
      const allPts = [...(D.batters || []), ...(D.bowlers || [])];
      const maxBalls = Math.max(900, ...allPts.map(p => Number(p.hp_balls) || 0));
      const minScore = Math.min(...allPts.map(p => Number(p.crpi_score) || 50));
      const maxScore = Math.max(...allPts.map(p => Number(p.crpi_score) || 50));
      const xMin = 0;
      const xMax = Math.ceil(maxBalls / 50) * 50;
      const yMin = Math.floor(minScore - 1);
      const yMax = Math.ceil(maxScore + 1);
      window._crpiScatterDomains = { xMin, xMax, yMin, yMax };
      return { xMin, xMax, yMin, yMax };
    }

    function drawHeroPressureCanvas() {
      const cvs = document.getElementById('heroPressureCanvas');
      if (!cvs || cvs.offsetWidth <= 0 || cvs.offsetHeight <= 0) return;
      const ctx = cvs.getContext('2d');
      const dpr = Math.max(1, window.devicePixelRatio || 1);
      const width = cvs.offsetWidth, height = cvs.offsetHeight;
      cvs.width = Math.round(width * dpr);
      cvs.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, width, height);

      const { xMin, xMax, yMin, yMax } = _computeScatterDomains();
      const padL = 42, padR = 18, padT = 22, padB = 28;
      const plotW = width - padL - padR, plotH = height - padT - padB;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = 1;
      for (let x = padL; x < width - padR; x += 55) { ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, height - padB); ctx.stroke(); }
      for (let y = padT; y < height - padB; y += 36) { ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(width - padR, y); ctx.stroke(); }

      const gateX = padL + ((120 - xMin) / (xMax - xMin)) * plotW;
      ctx.strokeStyle = 'rgba(233, 30, 99, 0.45)';
      ctx.setLineDash([4, 4]);
      ctx.beginPath(); ctx.moveTo(gateX, padT); ctx.lineTo(gateX, height - padB); ctx.stroke();
      ctx.setLineDash([]);
      ctx.fillStyle = '#FF4081';
      ctx.font = '600 9.5px sans-serif';
      ctx.fillText('120-BALL QUAL GATE | Q >= 70.0', gateX + 6, height - padB - 8);

      ctx.fillStyle = '#94A3B8';
      ctx.fillText(`HP Balls (${xMin} -> ${xMax})`, Math.max(padL, width / 2 - 48), height - 8);

      const mapPt = (p) => ({
        x: padL + ((p.hp_balls - xMin) / (xMax - xMin)) * plotW,
        y: (height - padB) - ((p.crpi_score - yMin) / (yMax - yMin)) * plotH,
      });

      const heroPts = [];
      D.batters.forEach(p => {
        const pt = mapPt(p);
        heroPts.push({ player_id: p.player_id, player_name: p.player_name, hp_balls: p.hp_balls, crpi_score: p.crpi_score, x: pt.x, y: pt.y });
        ctx.fillStyle = p.is_official_top10 ? '#E91E63' : 'rgba(233, 30, 99, 0.35)';
        ctx.beginPath(); ctx.arc(pt.x, pt.y, p.is_official_top10 ? 4.5 : 2.3, 0, Math.PI * 2); ctx.fill();
        if (p.is_official_top10) { ctx.strokeStyle = '#FBBF24'; ctx.lineWidth = 1.2; ctx.stroke(); }
      });
      D.bowlers.forEach(p => {
        const pt = mapPt(p);
        heroPts.push({ player_id: p.player_id, player_name: p.player_name, hp_balls: p.hp_balls, crpi_score: p.crpi_score, x: pt.x, y: pt.y });
        ctx.fillStyle = p.is_official_top10 ? '#38BDF8' : 'rgba(56, 189, 248, 0.35)';
        ctx.beginPath(); ctx.arc(pt.x, pt.y, p.is_official_top10 ? 4.5 : 2.3, 0, Math.PI * 2); ctx.fill();
        if (p.is_official_top10) { ctx.strokeStyle = '#FBBF24'; ctx.lineWidth = 1.2; ctx.stroke(); }
      });
      window._heroScatterPts = heroPts;
      window._heroScatterPlotRect = { padL, padR, padT, padB, width, height };
    }

    let scatterScreenPts = [];
    function drawPlayerScatterCanvas() {
      const cvs = document.getElementById('playerScatterCanvas');
      if (!cvs || cvs.offsetWidth <= 0 || cvs.offsetHeight <= 0) return;
      const ctx = cvs.getContext('2d');
      const dpr = Math.max(1, window.devicePixelRatio || 1);
      const width = cvs.offsetWidth, height = cvs.offsetHeight;
      cvs.width = Math.round(width * dpr);
      cvs.height = Math.round(height * dpr);
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      ctx.clearRect(0, 0, width, height);

      const { xMin, xMax, yMin, yMax } = _computeScatterDomains();
      const padL = 45, padR = 20, padT = 20, padB = 30;
      const plotW = width - padL - padR, plotH = height - padT - padB;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = 1;
      for (let y = padT; y <= height - padB; y += 40) { ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(width - padR, y); ctx.stroke(); }
      for (let x = padL; x <= width - padR; x += 60) { ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, height - padB); ctx.stroke(); }

      ctx.fillStyle = '#64748B';
      ctx.font = '600 10px sans-serif';
      ctx.fillText(`HP Balls Faced / Bowled (${xMin} -> ${xMax})`, Math.max(padL, width / 2 - 75), height - 10);
      ctx.save(); ctx.translate(15, height / 2 + 45); ctx.rotate(-Math.PI / 2); ctx.fillText(`CRPI Model C Score (${yMin} -> ${yMax})`, 0, 0); ctx.restore();

      scatterScreenPts = [];
      filteredPlayers.forEach(p => {
        const nx = (p.hp_balls - xMin) / (xMax - xMin);
        const ny = (p.crpi_score - yMin) / (yMax - yMin);
        const px = padL + nx * plotW;
        const py = (height - padB) - ny * plotH;
        scatterScreenPts.push({ px, py, p });

        ctx.fillStyle = p.discipline === 'Batting' ? 'rgba(233, 30, 99, 0.72)' : 'rgba(14, 165, 233, 0.72)';
        ctx.beginPath(); ctx.arc(px, py, 3.6, 0, Math.PI * 2); ctx.fill();
        if (p.is_official_top10) {
          ctx.strokeStyle = '#F59E0B'; ctx.lineWidth = 1.8;
          ctx.beginPath(); ctx.arc(px, py, 6, 0, Math.PI * 2); ctx.stroke();
        }
      });
      window._labScatterPts = scatterScreenPts.map(it => ({ player_id: it.p.player_id, player_name: it.p.player_name, discipline: it.p.discipline, hp_balls: it.p.hp_balls, crpi_score: it.p.crpi_score, x: it.px, y: it.py }));
      window._labScatterPlotRect = { padL, padR, padT, padB, width, height };

      if (!cvs._p7Bound) {
        cvs._p7Bound = true;
        const tip = document.getElementById('scatterTooltip');
        cvs.addEventListener('mousemove', (ev) => {
          const rect = cvs.getBoundingClientRect();
          const mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
          let best = null, bestD = 144;
          for (const item of scatterScreenPts) {
            const d2 = (item.px - mx) ** 2 + (item.py - my) ** 2;
            if (d2 < bestD) { bestD = d2; best = item; }
          }
          if (best && tip) {
            const p = best.p;
            tip.style.display = 'block';
            tip.style.left = Math.min(window.innerWidth - 200, ev.clientX + 12) + 'px';
            tip.style.top = Math.max(8, ev.clientY - 10) + 'px';
            const drRet = getPrimaryDrRet(p, p.discipline);
            const histRet = p.unconditional_retention_prob * 100;
            tip.innerHTML = `<strong>#${p.qualified_rank} ${p.player_name}</strong><br/><span style="color:#94A3B8;">${p.discipline} • ${p.role}</span><br/>CRPI: <strong>${p.crpi_score.toFixed(2)}</strong> • ${p.hp_balls}b<br/>DR-BA Ret: <strong>${fmtPctOrNA(drRet, 1)}</strong> • Hist P6.2.3: ${histRet.toFixed(1)}%`;
            cvs.style.cursor = 'pointer';
          } else if (tip) {
            tip.style.display = 'none';
            cvs.style.cursor = 'default';
          }
        });
        cvs.addEventListener('mouseleave', () => { if (tip) tip.style.display = 'none'; });
        cvs.addEventListener('click', (ev) => {
          const rect = cvs.getBoundingClientRect();
          const mx = ev.clientX - rect.left, my = ev.clientY - rect.top;
          let best = null, bestD = 144;
          for (const item of scatterScreenPts) {
            const d2 = (item.px - mx) ** 2 + (item.py - my) ** 2;
            if (d2 < bestD) { bestD = d2; best = item; }
          }
          if (best) openPlayerProfile(String(best.p.player_id), best.p.discipline.toLowerCase());
        });
      }
    }
    if (!window._crpiResizeBound) {
      window._crpiResizeBound = true;
      window.addEventListener('resize', () => { drawHeroPressureCanvas(); drawPlayerScatterCanvas(); });
    }
"""
    html = html[:canvas_start] + new_canvases + html[canvas_end:]
    assert html.count("function openPlayerProfile(") == 1, "Duplicate openPlayerProfile detected"
    assert html.count("function renderResearchData(") == 1, "Duplicate renderResearchData detected"
    assert html.count("window.CRPI_P7 =") == 1, "Duplicate CRPI_P7 payload detected"

    # Write exclusively to professional_release/dashboard/index.html (zero writes to final_submission/)
    (REL_DASH / "index.html").write_text(html, encoding="utf-8")
    print("Successfully built Phase 7 upgraded dashboard (strictly separate from historical submission):")
    print("  ->", REL_DASH / "index.html")


if __name__ == "__main__":
    main()
