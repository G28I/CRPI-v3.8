"""
generate_phase7_charts.py
Generates 5 publication-grade analytical figures cleanly styled in CRPI v3.8 Deep Royal Navy & RR Pink
saved to crpi_v38/outputs/phase_7/charts/. Strictly sourced from verified Phase 7 CSV/JSON outputs.
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[4]
OUT_P7 = ROOT / "crpi_v38" / "outputs" / "phase_7"
CHARTS = OUT_P7 / "charts"
CHARTS.mkdir(parents=True, exist_ok=True)

NAVY_BG = "#080E1E"
CARD_BG = "#0E172E"
GRID_CLR = "#1E293B"
TEXT_MAIN = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
RR_PINK = "#E91E63"
GOLD = "#FBBF24"
CYAN = "#38BDF8"
EMERALD = "#10B981"
SLATE = "#64748B"

plt.rcParams.update({
    "figure.facecolor": NAVY_BG,
    "axes.facecolor": CARD_BG,
    "axes.edgecolor": GRID_CLR,
    "axes.labelcolor": TEXT_MAIN,
    "xtick.color": TEXT_MUTED,
    "ytick.color": TEXT_MUTED,
    "text.color": TEXT_MAIN,
    "grid.color": GRID_CLR,
    "grid.linestyle": "--",
    "grid.linewidth": 0.6,
    "font.sans-serif": ["DejaVu Sans", "Segoe UI", "Arial"],
    "font.size": 10,
})


def chart_bootstrap_comparison():
    df = pd.read_csv(OUT_P7 / "bootstrap" / "CONDITIONAL_VS_BASELINE_AWARE_BOOTSTRAP.csv")
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"wspace": 0.34})
    for ax, disc in zip(axes, ["Batting", "Bowling"]):
        sub = df[(df["discipline"] == disc) & (df["base_rank"] <= 10)].sort_values("base_rank", ascending=True)
        y = np.arange(len(sub))[::-1]
        labels = [f"#{r.base_rank} {r.player_name} ({r.dr_ba_role_switch_pct:.0f}% sw)" if r.dr_ba_role_switch_pct >= 10 else f"#{r.base_rank} {r.player_name}" for _, r in sub.iterrows()]

        ax.hlines(y, sub["p6_uncond_top10_pct"], sub["dr_ba_uncond_top10_pct"], color=SLATE, lw=2.2, alpha=0.85, zorder=2)
        ax.scatter(sub["p6_uncond_top10_pct"], y, color=CYAN, s=75, label="Phase 6.2.3 (Fixed Baseline/Role)", zorder=3)
        ax.scatter(sub["fr_ba_uncond_top10_pct"], y, color=GOLD, marker="D", s=45, label="Phase 7.3 Fixed-Role Baseline-Aware", zorder=4)
        ax.scatter(sub["dr_ba_uncond_top10_pct"], y, color=RR_PINK, s=85, label="Phase 7.3 Dynamic-Role Baseline-Aware", zorder=5)

        ax.set_yticks(y)
        ax.set_yticklabels(labels, fontsize=9.5)
        ax.set_xlim(0, 92)
        ax.grid(axis="x", alpha=0.5)
        ax.axvline(50.0, color=EMERALD, ls=":", lw=1.2, alpha=0.7)
        ax.set_xlabel("Unconditional Top-10 Retention Probability (% across N=1,000)")
        ax.set_title(f"{disc} Top 10: Fixed vs Baseline/Role-Aware Retention", fontweight="bold", pad=10, color=TEXT_MAIN)
        for yi, (_, rr) in zip(y, sub.iterrows()):
            if abs(rr["p6_uncond_top10_pct"] - rr["dr_ba_uncond_top10_pct"]) >= 8 or rr["dr_ba_role_switch_pct"] >= 30:
                ax.text(max(rr["p6_uncond_top10_pct"], rr["dr_ba_uncond_top10_pct"]) + 1.8, yi,
                        f"{rr['p6_uncond_top10_pct']:.1f}% -> {rr['dr_ba_uncond_top10_pct']:.1f}%",
                        va="center", fontsize=8.3, color=GOLD)

    fig.legend(*axes[1].get_legend_handles_labels(), loc="lower center", ncol=3, frameon=True, facecolor=NAVY_BG, edgecolor=GRID_CLR, fontsize=8.8, bbox_to_anchor=(0.5, -0.02))
    fig.suptitle("CRPI v3.8 Phase 7.3 — Bootstrap Retention Impact of Baseline Refitting & Role Switching", fontsize=13.5, fontweight="bold", y=0.98)
    fig.savefig(CHARTS / "p7_bootstrap_conditional_vs_baseline_aware.png", dpi=180, bbox_inches="tight", facecolor=NAVY_BG)
    plt.close(fig)


def chart_parameter_sensitivity_and_eb():
    inter = pd.read_csv(OUT_P7 / "sensitivity" / "PARAMETER_INTERACTION_RESULTS.csv")
    dyn = pd.read_csv(OUT_P7 / "sensitivity" / "DYNAMIC_PAR_COMPARISON.csv")

    fig, axes = plt.subplots(1, 2, figsize=(16.0, 6.0), gridspec_kw={"wspace": 0.44})
    # Panel A: 36-cell interaction heatmap sorted numerically by (weights, kp)
    sub_b = inter.copy()
    w_order = ["50/25/25", "60/20/20 (Ref)", "70/15/15"]
    sub_b["w_rank"] = sub_b["weights"].map({w: i for i, w in enumerate(w_order)})
    sub_b["col_key"] = sub_b["weights"].str.replace(" (Ref)", "", regex=False) + "\nkp=" + sub_b["kp"].map(lambda x: f"{x:.0f}")
    col_order = (
        sub_b[["w_rank", "kp", "col_key"]]
        .drop_duplicates()
        .sort_values(["w_rank", "kp"])["col_key"]
        .tolist()
    )
    piv = sub_b.pivot(index="pressure_Q", columns="col_key", values="bat_rho_vs_ref")[col_order]
    im = axes[0].imshow(piv.values, aspect="auto", cmap="magma", vmin=0.87, vmax=1.00)
    axes[0].set_xticks(np.arange(piv.shape[1]))
    axes[0].set_xticklabels(piv.columns, rotation=38, ha="right", fontsize=8)
    axes[0].set_yticks(np.arange(piv.shape[0]))
    axes[0].set_yticklabels([f"Q >= {q:.0f}" for q in piv.index], fontsize=9.5)
    for i in range(piv.shape[0]):
        for j in range(piv.shape[1]):
            v = piv.values[i, j]
            axes[0].text(j, i, f"{v:.3f}", ha="center", va="center", color="white" if v < 0.96 else "#080E1E", fontsize=7.5, fontweight="bold")
    cbar = fig.colorbar(im, ax=axes[0], orientation="horizontal", fraction=0.055, pad=0.22)
    cbar.set_label("Batting Spearman rho vs Ref", color=TEXT_MAIN)
    axes[0].set_title("36-Cell Interaction Grid: Q Cutoff Dominates Weights & kp", fontweight="bold", pad=10)

    # Panel B: Dynamic Par OOT MAE vs Base
    dyn_s = dyn.sort_values("oot_2023_2026_inn1_par_mae_runs", ascending=True)
    y = np.arange(len(dyn_s))
    colors = [RR_PINK if "trailing" in m or "expanding" in m else (CYAN if m != "fixed_tier" else SLATE) for m in dyn_s["par_model"]]
    bars = axes[1].barh(y, dyn_s["oot_2023_2026_inn1_par_mae_runs"], color=colors, height=0.58)
    axes[1].set_yticks(y)
    axes[1].set_yticklabels(dyn_s["par_model"], fontsize=9.5)
    axes[1].set_xlim(28.5, 32.2)
    axes[1].grid(axis="x", alpha=0.5)
    axes[1].set_xlabel("OOT 2023–2026 Innings 1 Par MAE (Runs)")
    axes[1].set_title("Causal Dynamic Par Alternatives vs Fixed Tier Constants", fontweight="bold", pad=10)
    for bar, (_, r) in zip(bars, dyn_s.iterrows()):
        axes[1].text(bar.get_width() + 0.08, bar.get_y() + bar.get_height() / 2,
                     f"{r['oot_2023_2026_inn1_par_mae_runs']:.2f} | HP agree {r['hp_classification_agreement_pct']:.1f}%",
                     va="center", fontsize=8.3, color=TEXT_MAIN)

    fig.suptitle("CRPI v3.8 Phase 7.4 — Genuine Multi-Parameter Sensitivity & Causal Par Validation", fontsize=13, fontweight="bold", y=0.98)
    fig.savefig(CHARTS / "p7_parameter_sensitivity_and_eb.png", dpi=180, bbox_inches="tight", facecolor=NAVY_BG)
    plt.close(fig)


def chart_competition_bias_and_crossover():
    res = pd.read_csv(OUT_P7 / "competition_calibration" / "COMPETITION_RESIDUAL_DIAGNOSTICS.csv")
    cross = pd.read_csv(OUT_P7 / "competition_calibration" / "PLAYER_CROSSOVER_ANALYSIS.csv")

    fig, axes = plt.subplots(1, 2, figsize=(14.5, 5.8), gridspec_kw={"wspace": 0.28})
    # Panel A: HP Batter residual bias across tiers
    tiers = res[res["comp_tier"].isin(["IPL", "T20I", "Emerging"])].copy()
    x = np.arange(len(tiers))
    vals = tiers["mean_batter_residual_hp"].values * 100.0
    cols = [RR_PINK if v > 0 else CYAN for v in vals]
    bars = axes[0].bar(x, vals, color=cols, width=0.52)
    axes[0].axhline(0, color=TEXT_MUTED, lw=1)
    axes[0].set_xticks(x)
    axes[0].set_xticklabels([f"{t}\n({m} matches)" for t, m in zip(tiers["comp_tier"], tiers["matches"])])
    axes[0].grid(axis="y", alpha=0.5)
    axes[0].set_ylim(-12.2, 7.2)
    axes[0].set_ylabel("Mean HP Batting Run Residual (runs / 100 balls)")
    axes[0].set_title("HP Residual Bias (Uniform m=1.00)", fontweight="bold", pad=10)
    for bar, v in zip(bars, vals):
        axes[0].text(bar.get_x() + bar.get_width() / 2, v + (0.35 if v >= 0 else -1.15), f"{v:+.2f}", ha="center", fontweight="bold", fontsize=9.5)

    # Panel B: Paired IPL vs T20I Crossover Scatter (Batting & Bowling)
    for disc, col, mk in [("Batting", RR_PINK, "o"), ("Bowling", CYAN, "^")]:
        sub = cross[cross["discipline"] == disc]
        axes[1].scatter(sub["ipl_impact_rate"], sub["t20i_impact_rate"], color=col, marker=mk, alpha=0.78, s=55, label=f"{disc} (n={len(sub)})")
    lims = [-140, 120]
    axes[1].plot(lims, lims, ls="--", color=GOLD, lw=1.2, label="1:1 Parity Line")
    axes[1].axhline(0, color=GRID_CLR, lw=1)
    axes[1].axvline(0, color=GRID_CLR, lw=1)
    axes[1].set_xlim(lims)
    axes[1].set_ylim(lims)
    axes[1].grid(True, alpha=0.4)
    axes[1].set_xlabel("IPL HP Impact Rate (runs / 100b)")
    axes[1].set_ylabel("T20I HP Impact Rate (runs / 100b)")
    axes[1].set_title("Within-Player Crossover (>=40b Both): rho = 0.13–0.16", fontweight="bold", pad=10)
    axes[1].legend(loc="lower right", frameon=True, facecolor=NAVY_BG, edgecolor=GRID_CLR, fontsize=8.5)

    fig.suptitle("CRPI v3.8 Phase 7.5 — Competition Residual Calibration & Cross-Format Transferability", fontsize=13, fontweight="bold", y=0.98)
    fig.savefig(CHARTS / "p7_competition_bias_and_crossover.png", dpi=180, bbox_inches="tight", facecolor=NAVY_BG)
    plt.close(fig)


def chart_track_b_walkforward():
    base = pd.read_csv(OUT_P7 / "predictive_research" / "BASELINE_MODEL_COMPARISON.csv")
    exp = pd.read_csv(OUT_P7 / "predictive_research" / "EXPERIMENTAL_MODEL_RESULTS.csv")
    df = pd.concat([base, exp], ignore_index=True)

    # Plot Target B (all-delivery future impact) across Conventional Baseline vs Shrinkage/CRPI/ML
    sel_models = [
        "Baseline: Conventional Career SR/Econ",
        "Baseline: Role-Mean Prior (Constant)",
        "Baseline: Historical Model C CRPI",
        "Baseline: Empirical Bayes (k=300 balls)",
        "Experimental: Ridge (alpha=50, scaled)",
        "Experimental: Lasso (alpha=0.5, scaled)",
        "Experimental: Shallow GBR (depth=2)",
    ]
    short_names = {
        "Baseline: Conventional Career SR/Econ": "Conv Career SR/Econ",
        "Baseline: Role-Mean Prior (Constant)": "Role-Mean Null",
        "Baseline: Historical Model C CRPI": "Historical CRPI C",
        "Baseline: Empirical Bayes (k=300 balls)": "Heavy EB (k=300b)",
        "Experimental: Ridge (alpha=50, scaled)": "Ridge (alpha=50)",
        "Experimental: Lasso (alpha=0.5, scaled)": "Lasso (alpha=0.5)",
        "Experimental: Shallow GBR (depth=2)": "Shallow GBR (d=2)",
    }
    sub = df[df["model"].isin(sel_models) & (df["target"] == "target_all_impact")].copy()
    sub["label"] = sub["model"].map(short_names)

    fig, axes = plt.subplots(2, 2, figsize=(15, 9), sharex=True, gridspec_kw={"hspace": 0.26, "wspace": 0.25})
    panels = [
        ("Train<= 2024 -> Test 2025", "Batting"),
        ("Train<= 2024 -> Test 2025", "Bowling"),
        ("Train<= 2025 -> Test 2026", "Batting"),
        ("Train<= 2025 -> Test 2026", "Bowling"),
    ]
    order_labels = list(short_names.values())
    for ax, (fld, disc) in zip(axes.ravel(), panels):
        p = sub[(sub["fold"] == fld) & (sub["discipline"] == disc)].set_index("label").reindex(order_labels)
        y = np.arange(len(order_labels))[::-1]
        for yi, lbl in zip(y, order_labels):
            r = p.loc[lbl]
            col = CYAN if "Conv" in lbl else (EMERALD if ("EB" in lbl or "Ridge" in lbl or "Lasso" in lbl) else (RR_PINK if "CRPI" in lbl else (GOLD if "GBR" in lbl else SLATE)))
            ax.plot([r["rho_95ci_low"], r["rho_95ci_high"]], [yi, yi], color=col, lw=2.4, alpha=0.85)
            ax.scatter(r["spearman_rho"], yi, color=col, s=75, zorder=4)
        ax.axvline(0.0, color=TEXT_MAIN, ls="--", lw=1.1, alpha=0.7)
        ax.set_yticks(y)
        ax.set_yticklabels(order_labels, fontsize=9)
        ax.set_xlim(-0.48, 0.55)
        ax.grid(True, alpha=0.4)
        n_ev = int(p["eval_n"].dropna().iloc[0])
        ax.set_title(f"{fld} | {disc} All-Impact (n={n_ev})", fontweight="bold", fontsize=10.5)
    axes[1, 0].set_xlabel("Out-of-Time Spearman rho (with 95% Bootstrap CI)")
    axes[1, 1].set_xlabel("Out-of-Time Spearman rho (with 95% Bootstrap CI)")
    fig.suptitle("CRPI v3.8 Phase 7.10 Track B — Leakage-Free Walk-Forward Comparisons (No Superiority Over Conv Stats)", fontsize=13.0, fontweight="bold", y=0.97)
    fig.savefig(CHARTS / "p7_track_b_walkforward_forecasting.png", dpi=180, bbox_inches="tight", facecolor=NAVY_BG)
    plt.close(fig)


def chart_tactical_matchup_quadrant():
    mat = pd.read_csv(OUT_P7 / "tactical_intelligence" / "PLAYER_INTELLIGENCE_EVIDENCE_MATRIX.csv")
    fig, axes = plt.subplots(1, 2, figsize=(15, 6.2), gridspec_kw={"wspace": 0.28})

    # Batters Top 15: vs Pace vs vs Spin HP Impact
    bat = mat[(mat["discipline"] == "Batting") & (mat["qualified_rank"] <= 15)].dropna(subset=["vs_pace_or_rhb_impact", "vs_spin_or_lhb_impact"])
    axes[0].scatter(bat["vs_pace_or_rhb_impact"], bat["vs_spin_or_lhb_impact"],
                    s=bat["uncond_retention_pct"] * 3.5 + 30, color=RR_PINK, alpha=0.85, edgecolors=GOLD, linewidth=1.1)
    bat_offsets = {4: (2.0, 2.5), 5: (2.2, -4.5), 7: (-16.0, 2.0), 14: (-18.0, 3.8), 2: (1.5, -3.5), 1: (-6.0, 4.0)}
    for _, r in bat.iterrows():
        rk = int(r["qualified_rank"])
        dx, dy = bat_offsets.get(rk, (1.4, 1.2))
        axes[0].text(r["vs_pace_or_rhb_impact"] + dx, r["vs_spin_or_lhb_impact"] + dy,
                     f"#{rk} {r['player_name'].split()[-1]}", fontsize=8.3, color=TEXT_MAIN)
    axes[0].axhline(0, color=SLATE, ls="--", lw=1)
    axes[0].axvline(0, color=SLATE, ls="--", lw=1)
    axes[0].set_xlim(-18, 92)
    axes[0].grid(True, alpha=0.4)
    axes[0].set_xlabel("HP Impact vs Pace (runs added / 100b)")
    axes[0].set_ylabel("HP Impact vs Spin (runs added / 100b)")
    axes[0].set_title("Top-15 Batters: Pace vs Spin Execution Quadrant (size ~ retention)", fontweight="bold", pad=10, fontsize=10)

    # Bowlers Top 15: vs RHB vs vs LHB HP Impact
    bowl = mat[(mat["discipline"] == "Bowling") & (mat["qualified_rank"] <= 15)].dropna(subset=["vs_pace_or_rhb_impact", "vs_spin_or_lhb_impact"])
    axes[1].scatter(bowl["vs_pace_or_rhb_impact"], bowl["vs_spin_or_lhb_impact"],
                    s=bowl["uncond_retention_pct"] * 3.5 + 30, color=CYAN, alpha=0.85, edgecolors=GOLD, linewidth=1.1)
    bowl_offsets = {12: (-14.0, 3.0), 4: (2.2, -1.5), 10: (1.5, -3.0), 2: (-13.5, 4.2), 6: (-9.5, -5.5)}
    for _, r in bowl.iterrows():
        rk = int(r["qualified_rank"])
        dx, dy = bowl_offsets.get(rk, (1.3, 1.2))
        axes[1].text(r["vs_pace_or_rhb_impact"] + dx, r["vs_spin_or_lhb_impact"] + dy,
                     f"#{rk} {r['player_name'].split()[-1]}", fontsize=8.3, color=TEXT_MAIN)
    axes[1].axhline(0, color=SLATE, ls="--", lw=1)
    axes[1].axvline(0, color=SLATE, ls="--", lw=1)
    axes[1].set_xlim(-2, 82)
    axes[1].grid(True, alpha=0.4)
    axes[1].set_xlabel("HP Impact vs RHB (runs prevented / 100b)")
    axes[1].set_ylabel("HP Impact vs LHB (runs prevented / 100b)")
    axes[1].set_title("Top-15 Bowlers: RHB vs LHB Matchup Quadrant (size ~ retention)", fontweight="bold", pad=10, fontsize=10)

    fig.suptitle("CRPI v3.8 Phase 7.7 — Observable Ball-by-Ball Tactical Matchup Intelligence", fontsize=13.5, fontweight="bold", y=0.98)
    fig.savefig(CHARTS / "p7_tactical_matchup_quadrant.png", dpi=180, bbox_inches="tight", facecolor=NAVY_BG)
    plt.close(fig)


def main():
    chart_bootstrap_comparison()
    chart_parameter_sensitivity_and_eb()
    chart_competition_bias_and_crossover()
    chart_track_b_walkforward()
    chart_tactical_matchup_quadrant()
    print("Generated 5 Phase 7 publication charts in", CHARTS)


if __name__ == "__main__":
    main()
