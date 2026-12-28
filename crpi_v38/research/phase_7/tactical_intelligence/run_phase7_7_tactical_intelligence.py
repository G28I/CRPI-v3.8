"""
run_phase7_7_tactical_intelligence.py
Phase 7.7 — Franchise Decision-Support & Data-Grounded Tactical Matchup Intelligence.
Strictly extracted from observable ball_by_ball features (pace vs spin, batter handedness,
phase effectiveness, chasing vs defending, venue consistency) with zero fabricated player traits.
"""

import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "crpi_v38"))

from crpi_v38.src.config import PROCESSED_DATA_DIR, OUTPUTS_DIR
from crpi_v38.src.crpi_scoring import (
    calculate_batting_crpi,
    calculate_bowling_crpi,
    compute_bowling_economy,
    compute_bowling_tactical_impact,
)

OUT_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "tactical_intelligence"


def compute_player_intelligence_matrix(df: pd.DataFrame, out_dir: Path = OUT_DIR):
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    # primary_pressure_baseline.parquet already carries pace_or_spin, batting_type, and bowling_type
    m_df = df

    bat_c = calculate_batting_crpi(df, use_tier_multiplier=False)
    bowl_c = calculate_bowling_crpi(df, use_tier_multiplier=False)

    # Primary uncertainty source: Phase 7.3 dynamic-role baseline-aware bootstrap
    p7_boot = pd.read_csv(OUTPUTS_DIR / "phase_7" / "bootstrap" / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv")
    p7_boot_map = p7_boot.set_index(["discipline", "player_id"]).to_dict("index")

    # Historical fixed-role comparison metrics (Phase 6.2.3)
    boot_bat = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "corrected_model_c_bootstrap_batters.csv").set_index("player_id")
    boot_bowl = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "corrected_model_c_bootstrap_bowlers.csv").set_index("player_id")
    denom_df = pd.read_csv(OUTPUTS_DIR / "final_submission" / "phase_6_2_3" / "bootstrap_retention_denominator_reconciliation.csv")
    denom_map = denom_df.set_index(["discipline", "player_id"]).to_dict("index")

    rows = []
    # 1. Qualified Batters Tactical Profile
    qb = bat_c[bat_c["is_qualified"]].sort_values("qualified_rank")
    for _, r in qb.iterrows():
        pid = r["player_id"]
        sub = m_df[(m_df["striker_id"] == pid) & (m_df["is_high_pressure"]) & (m_df["is_batter_ball_faced"])]
        bu = boot_bat.loc[pid] if pid in boot_bat.index else {}
        dm = denom_map.get(("Batting", pid), {})
        p7b = p7_boot_map.get(("Batting", pid), {})

        # Matchup: vs Pace vs Spin
        pace_sub = sub[sub["pace_or_spin"].astype(str).str.lower().str.contains("pace|fast|seam|medium", na=False)]
        spin_sub = sub[sub["pace_or_spin"].astype(str).str.lower().str.contains("spin|slow|break|orthodox|chinaman|leg", na=False)]
        # Context: Chase (Inn 2) vs Defend Setting (Inn 1)
        inn1 = sub[sub["innings"] == 1]
        inn2 = sub[sub["innings"] == 2]
        # Phase shares
        pp_b = int((sub["phase"] == "powerplay").sum())
        mid_b = int((sub["phase"] == "middle").sum())
        dth_b = int((sub["phase"] == "death").sum())
        n_b = max(1, len(sub))

        def sr_of(s):
            return round(float(s["batter_runs"].sum() / len(s) * 100.0), 1) if len(s) >= 15 else np.nan

        def imp_of(s):
            if len(s) < 15:
                return np.nan
            exp_r = s["expected_batter_runs"].fillna(0)
            exp_o = s["expected_batter_out"].fillna(0)
            add = (s["batter_runs"] - exp_r) - 10.0 * (s["is_batter_out_int"] - exp_o)
            return round(float(add.sum() / len(s) * 100.0), 1)

        handed = sub["batting_type"].dropna().mode()
        hand_str = str(handed.iloc[0]) if len(handed) else "Unknown"

        rows.append({
            "discipline": "Batting",
            "qualified_rank": int(r["qualified_rank"]),
            "player_id": pid,
            "player_name": r["player_name"],
            "role": r["role"],
            "handed_or_style": hand_str,
            "crpi_score": round(float(r["crpi_score"]), 2),
            "hp_balls": int(r["hp_balls"]),
            "hp_matches": int(r["hp_matches"]),
            "bootstrap_source": "Phase 7.3 Dynamic-Role Baseline-Aware (1,000 reps)",
            "uncond_retention_pct": round(float(p7b["dr_ba_uncond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_uncond_top10_pct")) else np.nan,
            "cond_retention_pct": round(float(p7b["dr_ba_cond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_cond_top10_pct")) else np.nan,
            "qual_prob_pct": round(float(p7b["dr_ba_eval_pct"]), 1) if pd.notna(p7b.get("dr_ba_eval_pct")) else np.nan,
            "median_rank": float(p7b["dr_ba_median_rank"]) if pd.notna(p7b.get("dr_ba_median_rank")) else np.nan,
            "ci_90_low": float(p7b["dr_ba_ci90_low"]) if pd.notna(p7b.get("dr_ba_ci90_low")) else np.nan,
            "ci_90_high": float(p7b["dr_ba_ci90_high"]) if pd.notna(p7b.get("dr_ba_ci90_high")) else np.nan,
            "role_switch_pct": round(float(p7b["dr_ba_role_switch_pct"]), 1) if pd.notna(p7b.get("dr_ba_role_switch_pct")) else np.nan,
            "p6_fixed_uncond_retention_pct": round(float(dm["unconditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("unconditional_top10_probability")) else np.nan,
            "p6_fixed_cond_retention_pct": round(float(dm["conditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("conditional_top10_probability")) else np.nan,
            "p6_fixed_median_rank": float(bu.get("median_rank", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_low": float(bu.get("rank_ci_90_low", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_high": float(bu.get("rank_ci_90_high", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "historical_p6_fixed_role_reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY",
            "reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "pp_share_pct": round(pp_b / n_b * 100.0, 1),
            "mid_share_pct": round(mid_b / n_b * 100.0, 1),
            "death_share_pct": round(dth_b / n_b * 100.0, 1),
            "vs_pace_or_rhb_balls": len(pace_sub),
            "vs_pace_or_rhb_rate": sr_of(pace_sub),
            "vs_pace_or_rhb_impact": imp_of(pace_sub),
            "vs_spin_or_lhb_balls": len(spin_sub),
            "vs_spin_or_lhb_rate": sr_of(spin_sub),
            "vs_spin_or_lhb_impact": imp_of(spin_sub),
            "inn1_balls": len(inn1),
            "inn1_impact": imp_of(inn1),
            "inn2_balls": len(inn2),
            "inn2_impact": imp_of(inn2),
        })

    # 2. Qualified Bowlers Tactical Profile
    qw = bowl_c[bowl_c["is_qualified"]].sort_values("qualified_rank")
    for _, r in qw.iterrows():
        pid = r["player_id"]
        # Do NOT filter out illegal deliveries before numerator calculations (wides/no-balls carry bowler-chargeable runs)
        sub = m_df[(m_df["bowler_id"] == pid) & (m_df["is_high_pressure"])]
        sub_legal = sub[sub["is_legal"].astype(bool)]
        bu = boot_bowl.loc[pid] if pid in boot_bowl.index else {}
        dm = denom_map.get(("Bowling", pid), {})
        p7b = p7_boot_map.get(("Bowling", pid), {})

        rhb_sub = sub[sub["batting_type"].astype(str).str.upper().str.contains("RHB|RIGHT", na=False)]
        lhb_sub = sub[sub["batting_type"].astype(str).str.upper().str.contains("LHB|LEFT", na=False)]
        inn1 = sub[sub["innings"] == 1]
        inn2 = sub[sub["innings"] == 2]

        # Preserve legal-ball-based phase exposure percentages
        pp_b = int((sub_legal["phase"] == "powerplay").sum())
        mid_b = int((sub_legal["phase"] == "middle").sum())
        dth_b = int((sub_legal["phase"] == "death").sum())
        n_b = max(1, len(sub_legal))

        def econ_of(s):
            val = compute_bowling_economy(s, min_legal_balls=15)
            return round(float(val), 2) if pd.notna(val) else np.nan

        def bowl_imp_of(s):
            val = compute_bowling_tactical_impact(s, min_legal_balls=15)
            return round(float(val), 1) if pd.notna(val) else np.nan

        btype = sub["bowling_type"].dropna().mode()
        bstyle = str(btype.iloc[0]) if len(btype) else "Unknown"

        rows.append({
            "discipline": "Bowling",
            "qualified_rank": int(r["qualified_rank"]),
            "player_id": pid,
            "player_name": r["player_name"],
            "role": r["role"],
            "handed_or_style": bstyle,
            "crpi_score": round(float(r["crpi_score"]), 2),
            "hp_balls": int(r["hp_balls"]),
            "hp_matches": int(r["hp_matches"]),
            "bootstrap_source": "Phase 7.3 Dynamic-Role Baseline-Aware (1,000 reps)",
            "uncond_retention_pct": round(float(p7b["dr_ba_uncond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_uncond_top10_pct")) else np.nan,
            "cond_retention_pct": round(float(p7b["dr_ba_cond_top10_pct"]), 1) if pd.notna(p7b.get("dr_ba_cond_top10_pct")) else np.nan,
            "qual_prob_pct": round(float(p7b["dr_ba_eval_pct"]), 1) if pd.notna(p7b.get("dr_ba_eval_pct")) else np.nan,
            "median_rank": float(p7b["dr_ba_median_rank"]) if pd.notna(p7b.get("dr_ba_median_rank")) else np.nan,
            "ci_90_low": float(p7b["dr_ba_ci90_low"]) if pd.notna(p7b.get("dr_ba_ci90_low")) else np.nan,
            "ci_90_high": float(p7b["dr_ba_ci90_high"]) if pd.notna(p7b.get("dr_ba_ci90_high")) else np.nan,
            "role_switch_pct": round(float(p7b["dr_ba_role_switch_pct"]), 1) if pd.notna(p7b.get("dr_ba_role_switch_pct")) else np.nan,
            "p6_fixed_uncond_retention_pct": round(float(dm["unconditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("unconditional_top10_probability")) else np.nan,
            "p6_fixed_cond_retention_pct": round(float(dm["conditional_top10_probability"]) * 100.0, 1) if pd.notna(dm.get("conditional_top10_probability")) else np.nan,
            "p6_fixed_median_rank": float(bu.get("median_rank", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_low": float(bu.get("rank_ci_90_low", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "p6_fixed_ci_90_high": float(bu.get("rank_ci_90_high", np.nan)) if isinstance(bu, pd.Series) else np.nan,
            "historical_p6_fixed_role_reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "dynamic_reliability_classification": "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY",
            "reliability_tier": dm.get("reliability_tier", "Unclassified"),
            "pp_share_pct": round(pp_b / n_b * 100.0, 1),
            "mid_share_pct": round(mid_b / n_b * 100.0, 1),
            "death_share_pct": round(dth_b / n_b * 100.0, 1),
            "vs_pace_or_rhb_balls": int(rhb_sub["is_legal"].astype(bool).sum()),
            "vs_pace_or_rhb_rate": econ_of(rhb_sub),
            "vs_pace_or_rhb_impact": bowl_imp_of(rhb_sub),
            "vs_spin_or_lhb_balls": int(lhb_sub["is_legal"].astype(bool).sum()),
            "vs_spin_or_lhb_rate": econ_of(lhb_sub),
            "vs_spin_or_lhb_impact": bowl_imp_of(lhb_sub),
            "inn1_balls": int(inn1["is_legal"].astype(bool).sum()),
            "inn1_impact": bowl_imp_of(inn1),
            "inn2_balls": int(inn2["is_legal"].astype(bool).sum()),
            "inn2_impact": bowl_imp_of(inn2),
        })

    mat = pd.DataFrame(rows)
    mat.to_csv(out_dir / "PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv", index=False)

    short_df = build_reliability_aware_shortlist(mat, top_n=15)
    short_df.to_csv(out_dir / "RELIABILITY_AWARE_SHORTLIST_ANALYSIS.csv", index=False)
    write_tactical_reports(mat, out_dir=out_dir)
    return mat


def build_reliability_aware_shortlist(mat: pd.DataFrame, top_n: int = 15) -> pd.DataFrame:
    """
    Build the reliability-aware shortlist using Phase 7.3 dynamic-role baseline-aware
    unconditional retention with deterministic tie-breaking (uncond_retention_pct desc,
    crpi_score desc, player_id asc). Keeps Batting and Bowling strictly separate.
    """
    short_rows = []
    for disc in ["Batting", "Bowling"]:
        sub = mat[mat["discipline"] == disc].copy()
        if len(sub) == 0:
            continue
        assert sub["player_id"].notna().all() and sub["player_id"].is_unique, (
            f"Duplicate or null player_id in {disc} matrix"
        )
        rel_sorted = sub.sort_values(
            ["uncond_retention_pct", "crpi_score", "player_id"],
            ascending=[False, False, True],
            na_position="last",
        ).head(top_n)
        for rank_rel, (_, rr) in enumerate(rel_sorted.iterrows(), start=1):
            ci_str = (
                f"[{rr['ci_90_low']:.0f}, {rr['ci_90_high']:.0f}]"
                if pd.notna(rr["ci_90_low"]) and pd.notna(rr["ci_90_high"])
                else "NA"
            )
            short_rows.append({
                "discipline": disc,
                "reliability_order": rank_rel,
                "point_rank": int(rr["qualified_rank"]),
                "player_id": int(rr["player_id"]),
                "player_name": rr["player_name"],
                "role": rr["role"],
                "crpi_score": rr["crpi_score"],
                "hp_matches": rr["hp_matches"],
                "hp_balls": rr["hp_balls"],
                "bootstrap_source": rr.get("bootstrap_source", "Phase 7.3 Dynamic-Role Baseline-Aware (1,000 reps)"),
                "uncond_retention_pct": rr["uncond_retention_pct"],
                "cond_retention_pct": rr.get("cond_retention_pct", np.nan),
                "qual_prob_pct": rr.get("qual_prob_pct", np.nan),
                "median_rank": rr["median_rank"],
                "ci_90": ci_str,
                "role_switch_pct": rr.get("role_switch_pct", np.nan),
                "p6_fixed_uncond_retention_pct": rr.get("p6_fixed_uncond_retention_pct", np.nan),
                "historical_p6_fixed_role_reliability_tier": rr.get("historical_p6_fixed_role_reliability_tier", rr.get("reliability_tier", "Unclassified")),
                "dynamic_reliability_classification": rr.get("dynamic_reliability_classification", "NOT_DEFINED_HISTORICAL_P6_TIER_ONLY"),
                "reliability_tier": rr.get("reliability_tier", "Unclassified"),
            })
    return pd.DataFrame(short_rows)


def _fmt_imp(v) -> str:
    return f"{float(v):+.1f}" if pd.notna(v) else "NaN"


def _fmt_rate(v, dec: int = 1) -> str:
    return f"{float(v):.{dec}f}" if pd.notna(v) else "NaN"


def write_tactical_reports(mat: pd.DataFrame, out_dir: Path = OUT_DIR) -> None:
    """Regenerate tactical intelligence markdown reports directly from the evidence matrix."""
    out_dir = Path(out_dir)
    bat10 = mat[(mat["discipline"] == "Batting") & (mat["qualified_rank"] <= 10)].sort_values("qualified_rank")
    bowl10 = mat[(mat["discipline"] == "Bowling") & (mat["qualified_rank"] <= 10)].sort_values("qualified_rank")

    lines = [
        "# TACTICAL_ROLE_INTELLIGENCE_REPORT.md — Observable Matchup, Phase & Innings Profiling",
        "",
        f"**Stage:** Phase 7.7 / Stage 1 Closure — Tactical Role Intelligence Matrix (`{len(mat)}` Qualified Records)  ",
        "**Backing Data:** [PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv](PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv)",
        "",
        "*Methodological Note: Every rate and split below is computed strictly from observable ball-by-ball fields (`pace_or_spin`, `batting_type`, `bowling_type`, `phase`, `innings`) on high-pressure (`Q >= 70`) deliveries. Bowling economy and tactical impact include bowler-chargeable runs from wides and no-balls with legal-ball denominators (`>= 15` legal balls gate).*",
        "",
        "---",
        "",
        "## 1. Top 10 Batters — Tactical Matchup & Innings Context Profiles (CRPI Impact = runs added / 100b)",
        "",
        "| Rank | Batter | Role (Hand) | Death Share | `vs Pace` Impact (SR) | `vs Spin` Impact (SR) | Setting `Inn 1` Impact | Chasing `Inn 2` Impact |",
        "|---:|---|---|---:|---:|---:|---:|---:|",
    ]
    for _, r in bat10.iterrows():
        lines.append(
            f"| {int(r['qualified_rank'])} | {r['player_name']} | {r['role']} ({r['handed_or_style']}) | "
            f"{r['death_share_pct']:.1f}% | **{_fmt_imp(r['vs_pace_or_rhb_impact'])}** ({_fmt_rate(r['vs_pace_or_rhb_rate'], 1)}) | "
            f"**{_fmt_imp(r['vs_spin_or_lhb_impact'])}** ({_fmt_rate(r['vs_spin_or_lhb_rate'], 1)}) | "
            f"{_fmt_imp(r['inn1_impact'])} | {_fmt_imp(r['inn2_impact'])} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 2. Top 10 Bowlers — Handedness & Phase Containment Profiles (CRPI Impact = runs prevented / 100b)",
        "",
        "| Rank | Bowler | Role (Style) | PP / Death Share (%) | `vs RHB` Impact (Econ) | `vs LHB` Impact (Econ) | `Inn 1` / `Inn 2` Impact |",
        "|---:|---|---|---:|---:|---:|---:|",
    ])
    for _, r in bowl10.iterrows():
        lines.append(
            f"| {int(r['qualified_rank'])} | {r['player_name']} | {r['role']} ({r['handed_or_style']}) | "
            f"{r['pp_share_pct']:.1f}% / {r['death_share_pct']:.1f}% | "
            f"**{_fmt_imp(r['vs_pace_or_rhb_impact'])}** ({_fmt_rate(r['vs_pace_or_rhb_rate'], 2)}) | "
            f"**{_fmt_imp(r['vs_spin_or_lhb_impact'])}** ({_fmt_rate(r['vs_spin_or_lhb_rate'], 2)}) | "
            f"{_fmt_imp(r['inn1_impact'])} / {_fmt_imp(r['inn2_impact'])} |"
        )

    (out_dir / "TACTICAL_ROLE_INTELLIGENCE_REPORT.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    # Contextual comparisons derived strictly from mat
    by_name_bat = mat[mat["discipline"] == "Batting"].set_index("player_name")
    by_name_bowl = mat[mat["discipline"] == "Bowling"].set_index("player_name")

    def _b(name):
        return by_name_bat.loc[name]

    def _w(name):
        return by_name_bowl.loc[name]

    wade, shashank, tilak = _b("Matthew Wade"), _b("Shashank Singh"), _b("Namboori Tilak Varma")
    russell, miller, ashutosh = _b("Andre Russell"), _b("David Miller"), _b("Ashutosh Sharma")
    abrar, narine, mahedi = _w("Abrar Ahmed"), _w("Sunil Narine"), _w("Mahedi Hasan")
    sai, kuldeep, rabada = _w("Sai Kishore"), _w("Kuldeep Yadav"), _w("Kagiso Rabada")

    comp_lines = [
        "# CONTEXTUAL_PLAYER_COMPARISON_REPORT.md — Multi-Axis Comparison Case Studies",
        "",
        "**Stage:** Phase 7.7 / Stage 1 Closure — Contextual Player Evaluation Beyond Raw Rank  ",
        "**Backing Data:** [PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv](PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv), [EMERGING_CROSSOVER_CORRECTED.csv](../competition_calibration/EMERGING_CROSSOVER_CORRECTED.csv)",
        "",
        "---",
        "",
        "## 1. Illustrative Pairwise Tactical Contrasts (Derived from Corrected Matrix)",
        "",
        "1. **Pace Finisher Polarity vs Balanced Symmetry:**",
        f"   - **Matthew Wade (`#{int(wade['qualified_rank'])}`)** scores `{wade['crpi_score']:.2f}` (`{int(wade['hp_matches'])}m`, `{int(wade['hp_balls'])}b`) behind pace death hitting (`{_fmt_imp(wade['vs_pace_or_rhb_impact'])}` vs pace, `{_fmt_rate(wade['vs_pace_or_rhb_rate'], 1)}` SR, `{_fmt_imp(wade['inn2_impact'])}` Inn 2) vs `{_fmt_imp(wade['vs_spin_or_lhb_impact'])}` vs spin (`{_fmt_rate(wade['vs_spin_or_lhb_rate'], 1)}` SR) across `{wade['death_share_pct']:.1f}%` death overs.",
        f"   - **Shashank Singh (`#{int(shashank['qualified_rank'])}`, `{shashank['crpi_score']:.2f}`)** and **Namboori Tilak Varma (`#{int(tilak['qualified_rank'])}`, `{tilak['crpi_score']:.2f}`)** provide symmetric pace/spin splits (`{_fmt_imp(shashank['vs_pace_or_rhb_impact'])} / {_fmt_imp(shashank['vs_spin_or_lhb_impact'])}` and `{_fmt_imp(tilak['vs_pace_or_rhb_impact'])} / {_fmt_imp(tilak['vs_spin_or_lhb_impact'])}`).",
        "2. **Innings Context Polarization:**",
        f"   - **Andre Russell (`#{int(russell['qualified_rank'])}`)** records `{_fmt_imp(russell['inn1_impact'])}` in Innings 1 (`{int(russell['inn1_balls'])}b`) vs `{_fmt_imp(russell['inn2_impact'])}` in Innings 2 (`{int(russell['inn2_balls'])}b`).",
        f"   - **David Miller (`#{int(miller['qualified_rank'])}`)** and **Ashutosh Sharma (`#{int(ashutosh['qualified_rank'])}`)** record `{_fmt_imp(miller['inn2_impact'])}` and `{_fmt_imp(ashutosh['inn2_impact'])}` in Innings 2 vs `{_fmt_imp(miller['inn1_impact'])}` and `{_fmt_imp(ashutosh['inn1_impact'])}` in Innings 1.",
        "3. **Spinner Matchup Neutrality vs Platoon Specialist:**",
        f"   - **Abrar Ahmed (`{_fmt_imp(abrar['vs_pace_or_rhb_impact'])}` vs RHB [`{_fmt_rate(abrar['vs_pace_or_rhb_rate'], 2)}` econ], `{_fmt_imp(abrar['vs_spin_or_lhb_impact'])}` vs LHB [`{_fmt_rate(abrar['vs_spin_or_lhb_rate'], 2)}` econ])** and **Sunil Narine (`{_fmt_imp(narine['vs_pace_or_rhb_impact'])}` vs RHB [`{_fmt_rate(narine['vs_pace_or_rhb_rate'], 2)}` econ], `{_fmt_imp(narine['vs_spin_or_lhb_impact'])}` vs LHB [`{_fmt_rate(narine['vs_spin_or_lhb_rate'], 2)}` econ])** hold positive impact across both batting hands, whereas **Mahedi Hasan (`{_fmt_imp(mahedi['vs_pace_or_rhb_impact'])}` vs RHB, `{_fmt_imp(mahedi['vs_spin_or_lhb_impact'])}` vs LHB)** shows sharp handedness sensitivity.",
        "4. **Gate-Sensitive Leaders vs Deep-Sample Anchors (Phase 7.3 DR-BA Uncertainty):**",
        f"   - **Sai Kishore (`#{int(sai['qualified_rank'])}`, `{int(sai['hp_matches'])}m`, `{sai['crpi_score']:.2f}`)** holds `{sai['uncond_retention_pct']:.1f}%` DR-BA Top-10 retention (`[{sai['ci_90_low']:.0f}, {sai['ci_90_high']:.0f}]`, P6.2.3 fixed `{sai['p6_fixed_uncond_retention_pct']:.1f}%`), while **Abrar Ahmed (`#{int(abrar['qualified_rank'])}`, `{int(abrar['hp_matches'])}m`, `{abrar['crpi_score']:.2f}`)** holds `{abrar['uncond_retention_pct']:.1f}%` (`[{abrar['ci_90_low']:.0f}, {abrar['ci_90_high']:.0f}]`).",
        f"   - **Kuldeep Yadav (`#{int(kuldeep['qualified_rank'])}`, `{int(kuldeep['hp_matches'])}m`, `{int(kuldeep['hp_balls'])}b`)** holds `{kuldeep['uncond_retention_pct']:.1f}%` DR-BA retention (`[{kuldeep['ci_90_low']:.0f}, {kuldeep['ci_90_high']:.0f}]`) ahead of **Kagiso Rabada (`#{int(rabada['qualified_rank'])}`)** at `{rabada['uncond_retention_pct']:.1f}%` (`[{rabada['ci_90_low']:.0f}, {rabada['ci_90_high']:.0f}]`, P6.2.3 fixed `{rabada['p6_fixed_uncond_retention_pct']:.1f}%`, `{rabada['role_switch_pct']:.1f}%` role-switch frequency).",
    ]
    (out_dir / "CONTEXTUAL_PLAYER_COMPARISON_REPORT.md").write_text("\n".join(comp_lines) + "\n", encoding="utf-8")


def main():
    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")
    mat = compute_player_intelligence_matrix(df)
    print("Generated tactical intelligence matrix rows:", len(mat))
    print("\nTop 10 Batters Tactical Splits (vs Pace / vs Spin / Inn1 / Inn2):")
    print(mat[(mat["discipline"] == "Batting") & (mat["qualified_rank"] <= 10)][
        ["qualified_rank", "player_name", "role", "handed_or_style", "vs_pace_or_rhb_impact", "vs_spin_or_lhb_impact", "inn1_impact", "inn2_impact"]
    ].rename(columns={"vs_pace_or_rhb_impact": "vs_pace_imp", "vs_spin_or_lhb_impact": "vs_spin_imp"}).to_string(index=False))
    print("\nTop 10 Bowlers Tactical Splits (vs RHB / vs LHB):")
    print(mat[(mat["discipline"] == "Bowling") & (mat["qualified_rank"] <= 10)][
        ["qualified_rank", "player_name", "role", "handed_or_style", "pp_share_pct", "death_share_pct", "vs_pace_or_rhb_impact", "vs_spin_or_lhb_impact"]
    ].rename(columns={"vs_pace_or_rhb_impact": "vs_rhb_imp", "vs_spin_or_lhb_impact": "vs_lhb_imp"}).to_string(index=False))


if __name__ == "__main__":
    main()
