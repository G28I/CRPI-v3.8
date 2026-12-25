"""
run_phase7_10_11_invariance.py
Phase 7.10.11 (P7-R13) Live Complete Temporal Invariance & Raw-State Provenance Runner.

Writes deliverables to:
  crpi_v38/outputs/phase_7/corrections/phase_7_10_11/
"""

import sys
import time
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR
from crpi_v38.research.phase_7.forecasting.chronological_forecasting import (
    audit_raw_state_provenance,
    validate_complete_temporal_invariance,
)

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10_11"
OUT_DIR.mkdir(parents=True, exist_ok=True)


def main():
    t0 = time.perf_counter()
    print("Loading primary_state.parquet for P7-R13 complete invariance & provenance verification...", flush=True)
    primary_state = pd.read_parquet(PROCESSED_DATA_DIR / "primary_state.parquet")

    print("Running raw match-state provenance stripping audit (cutoff=2024)...", flush=True)
    prov_df = audit_raw_state_provenance(primary_state, cutoff_year=2024)
    prov_df.to_csv(OUT_DIR / "RAW_STATE_PROVENANCE_AUDIT.csv", index=False)
    stripped = prov_df[prov_df["stripped_before_chronological_split"]]["column_name"].tolist()
    print(f"Stripped precomputed columns from primary_state.parquet before split: {stripped}", flush=True)

    print("Running full 13-scenario invariance suite (Folds 2025/2026 x Batting/Bowling x Both Targets)...", flush=True)
    inv_df, neg_df = validate_complete_temporal_invariance(primary_state, verbose=True)

    inv_df.to_csv(OUT_DIR / "COMPLETE_TEMPORAL_INVARIANCE_RESULTS.csv", index=False)
    neg_df.to_csv(OUT_DIR / "NEGATIVE_CONTROL_TEST_RESULTS.csv", index=False)

    assert len(inv_df) == 84, f"Expected 84 invariance rows (4 inner + 80 outer), found {len(inv_df)}"
    assert bool(inv_df["player_identity_invariance"].all())
    assert bool(inv_df["feature_invariance"].all())
    assert bool(inv_df["parameter_invariance"].all())
    assert bool(inv_df["prediction_invariance"].all())
    assert float(inv_df["max_numerical_diff"].max()) == 0.0
    assert len(neg_df) == 3 and bool(neg_df["detected_defect"].all())

    report_lines = [
        "# Phase 7.10.11 — Complete Historical State & Prediction Invariance Report (`P7-R13`)",
        "",
        "## 1. Raw Match-State Input Provenance Trace (`primary_state.parquet`)",
        "",
        f"- Total input columns inspected: `{len(prov_df)}` (deliveries: `{len(primary_state):,}`).",
        f"- Precomputed multi-season columns embedded by `etl_utils.reconstruct_match_state()` and explicitly stripped by `chronological_engine._prepare_base_cols(..., strip_precomputed_fitted=True)` prior to any temporal split: `{stripped}`.",
        "- Verification: Corrupting all precomputed role columns across 100% of historical and future deliveries produces **`0.0` maximum numerical difference** across historical state lookup tables, role maps, pressure percentiles, and expected-remaining tables.",
        "- Remaining delivery/match state columns (including `inn1_total` / `target` / `required_run_rate` evaluated strictly within historical cutoff `year <= cutoff_year` or contemporaneously for Innings 2 chase context inside `target_year`) carry zero cross-cutoff future leakage.",
        "",
        "## 2. Adversarial Invariance Coverage Summary (`COMPLETE_TEMPORAL_INVARIANCE_RESULTS.csv`)",
        "",
        f"- Total invariance checks executed on `primary_state.parquet`: **`{len(inv_df)}`** (`4` inner-fold cutoff checks + `10` future perturbations × `2` folds × `2` disciplines × `2` targets = `80` full-pipeline checks).",
        "- Disciplines covered: **Batting & Bowling**.",
        "- Targets covered: **`target_hp_impact` & `target_all_impact`**.",
        "- Folds covered: **`Train <= 2024 -> Test 2025` & `Train <= 2025 -> Test 2026`** (plus inner cutoffs `<= 2023` & `<= 2024`).",
        f"- Maximum observed numerical delta across ALL `{len(inv_df)}` checks (populations, schemas, NaN masks, complete feature matrices, all fitted state tables/maps, Ridge/Lasso/GBR/univariable baselines, scalers, imputations, and all 10 prediction columns): **`{float(inv_df['max_numerical_diff'].max()):.1e}`** (`100% VERIFIED_INVARIANT`).",
        "",
        "## 3. Negative-Control Defect Detection (`NEGATIVE_CONTROL_TEST_RESULTS.csv`)",
        "",
    ]
    for _, r in neg_df.iterrows():
        report_lines.append(
            f"- **`{r['control_id']}`** ({r['defect_injected']}): status = **`{r['status']}`** (`{r['diagnostic_excerpt']}`)"
        )
    report_lines.extend([
        "",
        "## 4. Clearance Gate (`P7-R13`)",
        "",
        f"- Runtime: `{time.perf_counter() - t0:.1f}s` on full `primary_state.parquet`.",
        "- Valid future perturbations preserving exact historical populations, state, features & predictions: **84 / 84 PASS (0.0 delta)**.",
        "- Negative-control defect detections: **3 / 3 PASS_DETECTED**.",
        "- **P7-R13 Status:** **CLOSED & VERIFIED**.",
    ])
    (OUT_DIR / "HISTORICAL_STATE_INVARIANCE_REPORT.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )
    print(f"\nCompleted P7-R13 live invariance verification in {time.perf_counter() - t0:.1f}s.")


if __name__ == "__main__":
    main()
