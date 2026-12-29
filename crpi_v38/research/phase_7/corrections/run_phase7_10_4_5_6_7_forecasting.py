"""
run_phase7_10_4_5_6_7_forecasting.py
Phase 7.10.4–7.10.7 Unified Verification & Execution Runner:
  - Phase 7.10.4 (P7-R04): Nested inner & outer chronological boundary leakage tests (Tests A-E)
  - Phase 7.10.5 (P7-R05): Historical prior invariance & prediction-vs-evaluation coverage accounting
  - Phase 7.10.6 (P7-R06): Exact reproduction / forensic reconciliation of Phase 5.1 OOT metrics (+0.1457/+0.0253/-0.1639/+0.0087)
  - Phase 7.10.7 (P7-R07): Corrected walk-forward forecasting + 1,000-rep paired baseline comparisons & 95% CIs

Writes deliverables strictly under:
  crpi_v38/outputs/phase_7/corrections/phase_7_10/
and refreshed corrected forecasting outputs under:
  crpi_v38/outputs/phase_7/predictive_research/
"""

import json
import sys
import time
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.src.crpi_scoring import calculate_batting_crpi, calculate_bowling_crpi
from crpi_v38.src.stat_utils import safe_kendall, safe_spearman, top_k_player_ids
from crpi_v38.research.phase_7.forecasting.chronological_forecasting import (
    build_inner_fold,
    build_outer_fold,
    fit_and_freeze_predictions,
    evaluate_with_paired_bootstrap,
    validate_temporal_boundaries,
)

CORR_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10"
PRED_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "predictive_research"
CORR_DIR.mkdir(parents=True, exist_ok=True)
PRED_DIR.mkdir(parents=True, exist_ok=True)


def reconcile_historical_oot_metrics(
    primary_base: pd.DataFrame,
    allow_legacy_contaminated_reproduction: bool = False,
) -> pd.DataFrame:
    """
    Phase 7.10.6 (P7-R06): LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE.
    Forensic tracing of PHASE_5_1_FINAL_STATISTICAL_AUDIT.md lines 118-121:
      2025 Bat:  n=82, rho=+0.1457, p=0.1915, tau=+0.1009, top10_overlap=0/10
      2025 Bowl: n=90, rho=+0.0253, p=0.8126, tau=+0.0182, top10_overlap=0/10
      2026 Bat:  n=58, rho=-0.1639, p=0.2189, tau=-0.1059, top10_overlap=0/10
      2026 Bowl: n=64, rho=+0.0087, p=0.9459, tau=-0.0069, top10_overlap=1/10
    Requires explicit opt-in via allow_legacy_contaminated_reproduction=True.
    """
    if not allow_legacy_contaminated_reproduction:
        raise RuntimeError(
            "LEGACY CONTAMINATED REPRODUCTION BLOCKED (P7-R11): "
            "reconcile_historical_oot_metrics() intentionally evaluates primary_pressure_baseline.parquet. "
            "Pass allow_legacy_contaminated_reproduction=True explicitly for forensic reproduction."
        )
    targets = [
        ("2025", "Batting", 82, 0.1457, 0.1915, 0.1009, 0),
        ("2025", "Bowling", 90, 0.0253, 0.8126, 0.0182, 0),
        ("2026", "Batting", 58, -0.1639, 0.2189, -0.1059, 0),
        ("2026", "Bowling", 64, 0.0087, 0.9459, -0.0069, 1),
    ]
    rows = []
    tr_df = primary_base[primary_base["year"] <= 2024]
    for tm_flag, model_lbl in [(True, "Model D (Historical Phase 5 Candidate)"), (False, "Model C (Locked Final Model)")]:
        tr_bat = calculate_batting_crpi(tr_df, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=tm_flag)
        tr_bowl = calculate_bowling_crpi(tr_df, min_balls_qualify=50, min_matches_qualify=5, use_tier_multiplier=tm_flag)
        tr_b_q = tr_bat[tr_bat["is_qualified"]].copy()
        tr_w_q = tr_bowl[tr_bowl["is_qualified"]].copy()

        for te_yr, disc, rep_n, rep_rho, rep_p, rep_tau, rep_ov in targets:
            te_df = primary_base[primary_base["year"] == int(te_yr)]
            if disc == "Batting":
                te_res = calculate_batting_crpi(te_df, min_balls_qualify=25, min_matches_qualify=3, use_tier_multiplier=tm_flag)
                tr_sub = tr_b_q
            else:
                te_res = calculate_bowling_crpi(te_df, min_balls_qualify=25, min_matches_qualify=3, use_tier_multiplier=tm_flag)
                tr_sub = tr_w_q
            te_sub = te_res[te_res["is_qualified"]].copy()
            m = tr_sub.merge(te_sub, on="player_id", suffixes=("_tr", "_te"))
            sp = safe_spearman(m["crpi_score_tr"], m["crpi_score_te"], min_samples=3)
            kd = safe_kendall(m["crpi_score_tr"], m["crpi_score_te"], min_samples=3)
            rho, pval, tau = sp["rho"], sp["p_value"], kd["tau"]
            t10 = (
                len(top_k_player_ids(tr_sub, "crpi_score", k=10).intersection(top_k_player_ids(te_sub, "crpi_score", k=10)))
                if len(tr_sub) >= 10 and len(te_sub) >= 10
                else np.nan
            )
            abs_diff = abs(round(float(rho), 4) - rep_rho) if np.isfinite(rho) else np.nan
            status = (
                "HISTORICAL RESULT — EXACT REPRODUCTION (4-DEC MATCH)"
                if (tm_flag and len(m) == rep_n and np.isfinite(abs_diff) and abs_diff == 0.0 and np.isfinite(tau) and round(float(tau), 4) == rep_tau)
                else "COMPARATIVE REFERENCE (MODEL C)"
            )
            rows.append({
                "evaluation_season": int(te_yr),
                "discipline": disc,
                "model_tested": model_lbl,
                "provenance_classification": "LEGACY HISTORICAL REPRODUCTION — NOT LEAKAGE-FREE",
                "train_gate": "year<=2024: >=50 HP balls, >=5 matches",
                "test_gate": f"year=={te_yr}: >=25 HP balls, >=3 matches",
                "reported_n": rep_n,
                "reproduced_n": int(len(m)),
                "reported_spearman_rho": rep_rho,
                "reproduced_spearman_rho": round(float(rho), 4) if np.isfinite(rho) else np.nan,
                "spearman_status": sp["status"],
                "abs_rho_diff": round(abs_diff, 6) if np.isfinite(abs_diff) else np.nan,
                "reported_pval": rep_p,
                "reproduced_pval": round(float(pval), 4) if np.isfinite(pval) else np.nan,
                "reported_tau": rep_tau,
                "reproduced_tau": round(float(tau), 4) if np.isfinite(tau) else np.nan,
                "kendall_status": kd["status"],
                "reported_top10_overlap": rep_ov,
                "reproduced_top10_overlap": int(t10) if np.isfinite(t10) else np.nan,
                "source_artifact": "PHASE_5_1_FINAL_STATISTICAL_AUDIT.md:118-121",
                "reproduction_command": "python -u crpi_v38/research/phase_7/corrections/run_phase7_10_4_5_6_7_forecasting.py",
                "clearance_status": status,
                "cause_explanation": "PHASE_5_1 computed correlations on Model D (tier multiplier active) with (50b/5m) historical train vs (25b/3m) OOT gates on precomputed primary_pressure_baseline.parquet.",
            })
    return pd.DataFrame(rows)


def main():
    t0 = time.perf_counter()
    print("Loading primary_state.parquet & primary_pressure_baseline.parquet...", flush=True)
    primary_state = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")
    primary_base = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")

    # 1. Phase 7.10.4 + 7.10.5 Perturbation Invariance Tests (Tests A-E)
    print("Running Tests A-E (Nested Chronological & Prior Perturbation Invariance)...", flush=True)
    pert_df = validate_temporal_boundaries(primary_state)
    pert_df.to_csv(CORR_DIR / "FUTURE_PERTURBATION_TEST_RESULTS.csv", index=False)

    # Specifically write historical prior invariance verification table
    prior_rows = []
    for _, r in pert_df.iterrows():
        prior_rows.append({
            "invariance_test": r["test_id"],
            "scenario": r["description"],
            "max_abs_prior_and_prediction_delta": r["max_abs_diff"],
            "invariance_pass": bool(r["invariance_pass"]),
        })
    pd.DataFrame(prior_rows).to_csv(CORR_DIR / "HISTORICAL_PRIOR_INVARIANCE_RESULTS.csv", index=False)
    assert pert_df["invariance_pass"].all(), f"Perturbation invariance failure detected:\n{pert_df}"

    # 2. Phase 7.10.6 Historical OOT Metric Reconciliation (explicit opt-in to forensic reproduction)
    print("Running Phase 7.10.6 Historical Predictive Metric Reconciliation (LEGACY REPRODUCTION)...", flush=True)
    recon_df = reconcile_historical_oot_metrics(primary_base, allow_legacy_contaminated_reproduction=True)
    recon_df.to_csv(CORR_DIR / "HISTORICAL_PREDICTIVE_METRIC_RECONCILIATION.csv", index=False)

    # 3. Phase 7.10.4 + 7.10.5 + 7.10.7 Clean Walk-Forward Forecasting + Paired Comparisons
    print("Running Leakage-Free Walk-Forward Forecasting & Paired Bootstrap (1,000 draws)...", flush=True)
    all_perf = []
    all_paired = []
    all_cov = []

    for tr_end, te_yr in [(2024, 2025), (2025, 2026)]:
        inner_fold = build_inner_fold(primary_state, tr_end)
        outer_fold = build_outer_fold(primary_state, tr_end, te_yr)
        fold_lbl = f"Train<= {tr_end} -> Test {te_yr}"

        for disc in ("Batting", "Bowling"):
            fut_targets = outer_fold["bat_targets"] if disc == "Batting" else outer_fold["bowl_targets"]
            for target_col, min_hist_b, min_fu_b, min_in_fu in [
                ("target_hp_impact", 100, 20, 15),
                ("target_all_impact", 100, 60, 25),
            ]:
                preds_df, _ = fit_and_freeze_predictions(
                    inner_fold=inner_fold,
                    outer_fold=outer_fold,
                    discipline=disc,
                    target_col=target_col,
                    min_hist_b=min_hist_b,
                    min_inner_fu_b=min_in_fu,
                )
                perf_rows, paired_rows, cov = evaluate_with_paired_bootstrap(
                    preds_df=preds_df,
                    fut_targets=fut_targets,
                    fold_label=fold_lbl,
                    discipline=disc,
                    target_col=target_col,
                    min_fu_b=min_fu_b,
                    n_boot=1000,
                    seed=42,
                )
                all_perf.extend(perf_rows)
                all_paired.extend(paired_rows)
                all_cov.append(cov)

    perf_df = pd.DataFrame(all_perf)
    paired_df = pd.DataFrame(all_paired)
    cov_df = pd.DataFrame(all_cov)

    perf_df.to_csv(CORR_DIR / "CORRECTED_FORECASTING_RESULTS.csv", index=False)
    paired_df.to_csv(CORR_DIR / "PAIRED_BASELINE_COMPARISON_RESULTS.csv", index=False)
    cov_df.to_csv(CORR_DIR / "FORECASTING_COVERAGE_REPORT.csv", index=False)

    corr_11_dir = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10_11"
    corr_11_dir.mkdir(parents=True, exist_ok=True)
    paired_df.to_csv(corr_11_dir / "CORRECTED_PAIRED_BASELINE_COMPARISONS.csv", index=False)

    # Update phase_7/predictive_research outputs strictly from leakage-free runs (Phase 4 Step 11 prerequisite)
    base_only = perf_df[perf_df["model"].str.startswith("Baseline")].copy()
    exp_only = perf_df[perf_df["model"].str.startswith("Experimental")].copy()
    base_only.to_csv(PRED_DIR / "BASELINE_MODEL_COMPARISON.csv", index=False)
    exp_only.to_csv(PRED_DIR / "EXPERIMENTAL_MODEL_RESULTS.csv", index=False)
    recon_df.to_csv(PRED_DIR / "reported_oot_reproduction.csv", index=False)

    elapsed = time.perf_counter() - t0
    print(f"\nCompleted Stages 7.10.4–7.10.7 in {elapsed:.1f}s")
    print("\n--- Perturbation Tests (Tests A-E) ---")
    print(pert_df.to_string(index=False))
    print("\n--- Prediction vs Evaluation Coverage ---")
    print(cov_df.to_string(index=False))
    print("\n--- Target B (All-Delivery Impact) Paired vs Conventional Career SR/Econ ---")
    p_all = paired_df[paired_df["target"] == "target_all_impact"]
    print(p_all[["fold", "discipline", "model", "delta_mae", "delta_mae_95ci", "delta_spearman_rho", "delta_rho_95ci", "statistically_distinct_from_conv_at_95pct"]].to_string(index=False))


if __name__ == "__main__":
    main()
