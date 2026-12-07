"""
generate_phase6_charts.py
Publication-Grade Visualizations for CRPI v3.8 Phase 6 Final Submission.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Generates 9 high-resolution figures in outputs/charts/ and outputs/final_submission/charts/.
"""

import sys
import logging
from pathlib import Path
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    OUTPUTS_DIR,
    PHASE5_EXPERIMENTAL_DIR,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("phase6_charts")

FINAL_CHARTS_DIR = OUTPUTS_DIR / "final_submission" / "charts"
PUBLIC_CHARTS_DIR = OUTPUTS_DIR / "charts"
FINAL_CHARTS_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_CHARTS_DIR.mkdir(parents=True, exist_ok=True)

# Styling setup
plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
plt.rcParams['font.sans-serif'] = 'DejaVu Sans'
plt.rcParams['axes.edgecolor'] = '#cccccc'
plt.rcParams['axes.linewidth'] = 0.8

# Color palette: Rajasthan Royals Royal Blue & Pink theme accents
RR_BLUE = "#004B87"
RR_PINK = "#E81B76"
RR_GOLD = "#D4AF37"
RR_DARK = "#1A1A24"
TIER_COLORS = {
    "Strong Shortlist Evidence": "#2E7D32",       # Forest Green
    "Moderate Shortlist Evidence": "#1565C0",     # Cobalt Blue
    "Sample-Sensitive": "#E65100",                # Amber / Orange
    "Fragile Point Estimate": "#C62828"           # Crimson Red
}


def save_fig(fig, filename):
    for d in [FINAL_CHARTS_DIR, PUBLIC_CHARTS_DIR]:
        path = d / filename
        fig.savefig(path, dpi=300, bbox_inches='tight')
    logger.info(f"Saved chart: {filename}")
    plt.close(fig)


def generate_all_charts():
    logger.info("Generating Phase 6 publication-quality figures...")

    # Load datasets
    rankings_dir = OUTPUTS_DIR / "final_submission" / "rankings"
    df_bat_full = pd.read_csv(rankings_dir / "final_model_c_batters_full.csv")
    df_bowl_full = pd.read_csv(rankings_dir / "final_model_c_bowlers_full.csv")
    df_a_bat = pd.read_csv(rankings_dir / "final_output_a_point_estimate_batters.csv")
    df_a_bowl = pd.read_csv(rankings_dir / "final_output_a_point_estimate_bowlers.csv")
    df_b_bat = pd.read_csv(rankings_dir / "final_output_b_reliability_shortlist_batters.csv")
    df_b_bowl = pd.read_csv(rankings_dir / "final_output_b_reliability_shortlist_bowlers.csv")
    df_comp = pd.read_csv(rankings_dir / "final_model_comparison_c_vs_d.csv")
    df_press = pd.read_csv(PHASE5_EXPERIMENTAL_DIR / "phase5_pressure_sensitivity.csv")

    # ---------------------------------------------------------
    # Chart 1: Batting Impact vs Resilience
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.scatter(
        df_bat_full["impact_rate"],
        df_bat_full["resilience"],
        s=df_bat_full["hp_balls"] * 0.4,
        c="#bbbbcc",
        alpha=0.5,
        edgecolors="none",
        label="Qualified Batters (N=129)"
    )
    # Highlight Top 10
    scatter_top = ax.scatter(
        df_a_bat["pressure_impact_rate"],
        df_a_bat["resilience_delta_sr"],
        s=df_a_bat["pressure_balls"] * 0.8,
        c=RR_PINK,
        alpha=0.9,
        edgecolors=RR_DARK,
        linewidths=1.2,
        label="Model C Top 10 Batters"
    )
    for _, r in df_a_bat.iterrows():
        offset_y = 2.5 if r["rank"] % 2 == 0 else -3.5
        ax.annotate(
            f"#{int(r['rank'])} {r['player_name']}",
            (r["pressure_impact_rate"], r["resilience_delta_sr"]),
            xytext=(0, offset_y),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=RR_DARK,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#cccccc", alpha=0.85)
        )
    ax.axvline(0, color="#888888", linestyle="--", linewidth=0.8)
    ax.axhline(0, color="#888888", linestyle="--", linewidth=0.8)
    ax.set_title("CRPI v3.8 — Batting Pressure Impact vs Role-Adjusted Resilience (Model C)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Pressure Impact Rate (runs added per 100 batter balls faced)", fontsize=11)
    ax.set_ylabel("Role-Adjusted Resilience (strike-rate points vs role peer benchmark)", fontsize=11)
    ax.legend(frameon=True, loc="upper left")
    save_fig(fig, "batting_impact_vs_resilience.png")

    # ---------------------------------------------------------
    # Chart 2: Bowling Impact vs Resilience
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 6.5))
    ax.scatter(
        df_bowl_full["impact_rate"],
        df_bowl_full["resilience"],
        s=df_bowl_full["hp_balls"] * 0.4,
        c="#bbbbcc",
        alpha=0.5,
        edgecolors="none",
        label="Qualified Bowlers (N=141)"
    )
    # Highlight Top 10
    ax.scatter(
        df_a_bowl["pressure_impact_rate"],
        df_a_bowl["resilience_delta_econ"],
        s=df_a_bowl["pressure_legal_balls"] * 0.8,
        c=RR_BLUE,
        alpha=0.9,
        edgecolors=RR_DARK,
        linewidths=1.2,
        label="Model C Top 10 Bowlers"
    )
    for _, r in df_a_bowl.iterrows():
        offset_y = 0.12 if r["rank"] % 2 == 0 else -0.18
        ax.annotate(
            f"#{int(r['rank'])} {r['player_name']}",
            (r["pressure_impact_rate"], r["resilience_delta_econ"]),
            xytext=(0, offset_y * 30),
            textcoords="offset points",
            ha="center",
            fontsize=8.5,
            fontweight="bold",
            color=RR_DARK,
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#cccccc", alpha=0.85)
        )
    ax.axvline(0, color="#888888", linestyle="--", linewidth=0.8)
    ax.axhline(0, color="#888888", linestyle="--", linewidth=0.8)
    ax.set_title("CRPI v3.8 — Bowling Pressure Impact vs Role-Adjusted Resilience (Model C)", fontsize=13, fontweight="bold", pad=12)
    ax.set_xlabel("Pressure Impact Rate (runs prevented per 100 eligible direct impact opportunities)", fontsize=11)
    ax.set_ylabel("Role-Adjusted Resilience (economy-rate runs per over vs role peer benchmark)", fontsize=11)
    ax.legend(frameon=True, loc="upper left")
    save_fig(fig, "bowling_impact_vs_resilience.png")

    # ---------------------------------------------------------
    # Chart 3: Bootstrap Rank Intervals (Caterpillar Plot)
    # ---------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 7), sharey=True)

    # Batting Caterpillar
    y_pos_bat = np.arange(len(df_b_bat))
    ax1.errorbar(
        df_b_bat["bootstrap_median_rank"],
        y_pos_bat,
        xerr=[
            df_b_bat["bootstrap_median_rank"] - df_b_bat["rank_ci_90_low"],
            df_b_bat["rank_ci_90_high"] - df_b_bat["bootstrap_median_rank"]
        ],
        fmt='o',
        color=RR_PINK,
        ecolor="#E81B76",
        elinewidth=2.5,
        capsize=4,
        label="Median Rank & 90% CI"
    )
    ax1.scatter(
        df_b_bat["point_rank"],
        y_pos_bat,
        color=RR_DARK,
        marker='D',
        s=45,
        zorder=5,
        label="Point-Estimate Rank"
    )
    ax1.set_yticks(y_pos_bat)
    ax1.set_yticklabels([f"#{r['point_rank']} {r['player_name']}" for _, r in df_b_bat.iterrows()], fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("Rank (1 = Best)", fontsize=11)
    ax1.set_title("Batters Top 10: Bootstrap Rank Uncertainty (1,000 Draws)", fontsize=11, fontweight="bold")
    ax1.axvline(10, color="red", linestyle=":", linewidth=1, label="Top 10 Boundary")
    ax1.legend(loc="lower right", frameon=True)

    # Bowling Caterpillar
    y_pos_bowl = np.arange(len(df_b_bowl))
    ax2.errorbar(
        df_b_bowl["bootstrap_median_rank"],
        y_pos_bowl,
        xerr=[
            df_b_bowl["bootstrap_median_rank"] - df_b_bowl["rank_ci_90_low"],
            df_b_bowl["rank_ci_90_high"] - df_b_bowl["bootstrap_median_rank"]
        ],
        fmt='o',
        color=RR_BLUE,
        ecolor="#004B87",
        elinewidth=2.5,
        capsize=4,
        label="Median Rank & 90% CI"
    )
    ax2.scatter(
        df_b_bowl["point_rank"],
        y_pos_bowl,
        color=RR_DARK,
        marker='D',
        s=45,
        zorder=5,
        label="Point-Estimate Rank"
    )
    ax2.set_yticks(y_pos_bowl)
    ax2.set_yticklabels([f"#{r['point_rank']} {r['player_name']}" for _, r in df_b_bowl.iterrows()], fontsize=9.5)
    ax2.set_xlabel("Rank (1 = Best)", fontsize=11)
    ax2.set_title("Bowlers Top 10: Bootstrap Rank Uncertainty (1,000 Draws)", fontsize=11, fontweight="bold")
    ax2.axvline(10, color="red", linestyle=":", linewidth=1, label="Top 10 Boundary")
    ax2.legend(loc="lower right", frameon=True)

    fig.suptitle("CRPI v3.8 — Full-Pipeline Bootstrap Rank Uncertainty Distribution", fontsize=13, fontweight="bold", y=0.98)
    save_fig(fig, "bootstrap_rank_intervals_caterpillar.png")

    # ---------------------------------------------------------
    # Chart 4: Top-10 Retention Probabilities
    # ---------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), sharex=True)

    # Batters
    colors_bat = [TIER_COLORS.get(r["reliability_classification"], "#888888") for _, r in df_b_bat.iterrows()]
    bars1 = ax1.barh(y_pos_bat, df_b_bat["top10_retention_prob"], color=colors_bat, height=0.65)
    ax1.set_yticks(y_pos_bat)
    ax1.set_yticklabels([f"#{r['point_rank']} {r['player_name']}" for _, r in df_b_bat.iterrows()], fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("Bootstrap Top-10 Retention Probability (%)", fontsize=11)
    ax1.set_title("Batters Top 10 Retention", fontsize=11, fontweight="bold")
    for bar in bars1:
        w = bar.get_width()
        ax1.text(w + 1.5, bar.get_y() + bar.get_height()/2, f"{w:.1f}%", va='center', fontsize=8.5, fontweight="bold")
    ax1.set_xlim(0, 100)

    # Bowlers
    colors_bowl = [TIER_COLORS.get(r["reliability_classification"], "#888888") for _, r in df_b_bowl.iterrows()]
    bars2 = ax2.barh(y_pos_bowl, df_b_bowl["top10_retention_prob"], color=colors_bowl, height=0.65)
    ax2.set_yticks(y_pos_bowl)
    ax2.set_yticklabels([f"#{r['point_rank']} {r['player_name']}" for _, r in df_b_bowl.iterrows()], fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("Bootstrap Top-10 Retention Probability (%)", fontsize=11)
    ax2.set_title("Bowlers Top 10 Retention", fontsize=11, fontweight="bold")
    for bar in bars2:
        w = bar.get_width()
        ax2.text(w + 1.5, bar.get_y() + bar.get_height()/2, f"{w:.1f}%", va='center', fontsize=8.5, fontweight="bold")

    # Custom Legend
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=c, label=l) for l, c in TIER_COLORS.items()]
    fig.legend(handles=legend_elements, loc='upper center', bbox_to_anchor=(0.5, 1.05), ncol=4, frameon=True, fontsize=9.5)
    fig.suptitle("CRPI v3.8 — 1,000-Iteration Bootstrap Top-10 Retention by Reliability Tier", fontsize=13, fontweight="bold", y=1.12)
    save_fig(fig, "top10_retention_probabilities.png")

    # ---------------------------------------------------------
    # Chart 5: Model C vs Model D Ranking Comparison
    # ---------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 6))

    # Batters
    comp_b = df_comp[df_comp["discipline"] == "Batting"]
    ax1.plot([0, 1], [comp_b["model_c_rank"], comp_b["model_d_rank"]], marker='o', color=RR_PINK, alpha=0.7, linewidth=2)
    ax1.set_xticks([0, 1])
    ax1.set_xticklabels(["Model C\n(Primary, Parsimonious)", "Model D\n(Tier Multiplier)"], fontsize=10, fontweight="bold")
    ax1.set_ylabel("Rank (1 = Best)", fontsize=11)
    ax1.set_yticks(range(1, 11))
    ax1.invert_yaxis()
    ax1.set_title("Batting Top 10: Model C vs D (100% Invariant)", fontsize=11, fontweight="bold")
    for _, r in comp_b.iterrows():
        ax1.text(-0.05, r["model_c_rank"], f"{r['player_name']} ({r['model_c_score']:.2f})", ha="right", va="center", fontsize=8.5)
        ax1.text(1.05, r["model_d_rank"], f"{r['model_d_score']:.2f}", ha="left", va="center", fontsize=8.5)

    # Bowlers
    comp_bw = df_comp[df_comp["discipline"] == "Bowling"]
    ax2.plot([0, 1], [comp_bw["model_c_rank"], comp_bw["model_d_rank"]], marker='o', color=RR_BLUE, alpha=0.7, linewidth=2)
    ax2.set_xticks([0, 1])
    ax2.set_xticklabels(["Model C\n(Primary, Parsimonious)", "Model D\n(Tier Multiplier)"], fontsize=10, fontweight="bold")
    ax2.set_yticks(range(1, 11))
    ax2.invert_yaxis()
    ax2.set_title("Bowling Top 10: Model C vs D (Mahedi/Rabada Crossover)", fontsize=11, fontweight="bold")
    for _, r in comp_bw.iterrows():
        ax2.text(-0.05, r["model_c_rank"], f"{r['player_name']} ({r['model_c_score']:.2f})", ha="right", va="center", fontsize=8.5)
        ax2.text(1.05, r["model_d_rank"], f"{r['model_d_score']:.2f}", ha="left", va="center", fontsize=8.5)

    fig.suptitle("CRPI v3.8 — Model C vs Model D Sensitivity Comparison", fontsize=13, fontweight="bold", y=0.98)
    save_fig(fig, "model_c_vs_model_d_rankings.png")

    # ---------------------------------------------------------
    # Chart 6: Pressure-Threshold Sensitivity
    # ---------------------------------------------------------
    fig, ax = plt.subplots(figsize=(10, 5.5))
    cutoffs = df_press["pressure_threshold_q"].tolist()
    hp_balls = df_press["hp_deliveries_count"].tolist()
    qual_bat = df_press["batting_qualified"].tolist()
    qual_bowl = df_press["bowling_qualified"].tolist()

    ax.plot(cutoffs, hp_balls, marker='s', color=RR_DARK, linewidth=2, label="High-Pressure Deliveries")
    ax.set_xlabel(r"Pressure Cutoff Percentile ($Q$)", fontsize=11)
    ax.set_ylabel("Total High-Pressure Deliveries", fontsize=11, color=RR_DARK)
    ax.set_xticks(cutoffs)
    ax.set_xticklabels([f"Q={c:.0f}%\n({b:,} balls)" for c, b in zip(cutoffs, hp_balls)])
    ax.axvline(70.0, color="red", linestyle="--", linewidth=1.2, label="Approved Baseline (Q=70.0)")

    ax2 = ax.twinx()
    ax2.plot(cutoffs, qual_bat, marker='o', color=RR_PINK, linewidth=2, linestyle="-.", label="Qualified Batters")
    ax2.plot(cutoffs, qual_bowl, marker='^', color=RR_BLUE, linewidth=2, linestyle="-.", label="Qualified Bowlers")
    ax2.set_ylabel("Qualified Player Pool Size (>=120b, >=10m)", fontsize=11)
    ax2.grid(False)

    lines, labels = ax.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax.legend(lines + lines2, labels + labels2, loc="upper right", frameon=True)
    ax.set_title(r"CRPI v3.8 — Pressure Threshold Sensitivity & Population Trade-Off ($Q \in [65, 80]$)", fontsize=12, fontweight="bold", pad=12)
    save_fig(fig, "pressure_threshold_sensitivity.png")

    # ---------------------------------------------------------
    # Chart 7: Competition Exposure Distribution
    # ---------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), sharex=True)

    # Batters
    p_ipl_b = df_a_bat["ipl_balls"] / df_a_bat["pressure_balls"] * 100
    p_t20_b = df_a_bat["t20i_balls"] / df_a_bat["pressure_balls"] * 100
    p_emg_b = df_a_bat["emerging_balls"] / df_a_bat["pressure_balls"] * 100

    ax1.barh(y_pos_bat, p_ipl_b, label="IPL (Tier 1.00)", color="#1F77B4", height=0.65)
    ax1.barh(y_pos_bat, p_t20_b, left=p_ipl_b, label="T20I (Tier 0.95)", color="#FF7F0E", height=0.65)
    ax1.barh(y_pos_bat, p_emg_b, left=p_ipl_b + p_t20_b, label="Emerging (Tier 0.85)", color="#2CA02C", height=0.65)
    ax1.set_yticks(y_pos_bat)
    ax1.set_yticklabels([f"#{r['rank']} {r['player_name']}" for _, r in df_a_bat.iterrows()], fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("High-Pressure Delivery Share (%)", fontsize=11)
    ax1.set_title("Batters Competition Distribution", fontsize=11, fontweight="bold")
    ax1.set_xlim(0, 100)

    # Bowlers
    p_ipl_bw = df_a_bowl["ipl_balls"] / df_a_bowl["pressure_legal_balls"] * 100
    p_t20_bw = df_a_bowl["t20i_balls"] / df_a_bowl["pressure_legal_balls"] * 100
    p_emg_bw = df_a_bowl["emerging_balls"] / df_a_bowl["pressure_legal_balls"] * 100

    ax2.barh(y_pos_bowl, p_ipl_bw, label="IPL", color="#1F77B4", height=0.65)
    ax2.barh(y_pos_bowl, p_t20_bw, left=p_ipl_bw, label="T20I", color="#FF7F0E", height=0.65)
    ax2.barh(y_pos_bowl, p_emg_bw, left=p_ipl_bw + p_t20_bw, label="Emerging", color="#2CA02C", height=0.65)
    ax2.set_yticks(y_pos_bowl)
    ax2.set_yticklabels([f"#{r['rank']} {r['player_name']}" for _, r in df_a_bowl.iterrows()], fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("High-Pressure Delivery Share (%)", fontsize=11)
    ax2.set_title("Bowlers Competition Distribution", fontsize=11, fontweight="bold")

    ax1.legend(loc="lower left", frameon=True)
    fig.suptitle("CRPI v3.8 — Competition Tier Distribution Across Shortlisted Candidates", fontsize=13, fontweight="bold", y=0.98)
    save_fig(fig, "competition_distribution.png")

    # ---------------------------------------------------------
    # Chart 8: Player-Level CRPI Component Decomposition
    # ---------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), sharey=True)

    # Batters
    c_imp_b = 0.60 * df_a_bat["z_impact"]
    c_res_b = 0.20 * df_a_bat["z_resilience"]
    c_mad_b = -0.20 * df_a_bat["z_mad"]

    ax1.barh(y_pos_bat, c_imp_b, label="Impact (60%)", color="#2B5B84", height=0.6)
    ax1.barh(y_pos_bat, c_res_b, left=c_imp_b, label="Resilience (20%)", color="#E81B76", height=0.6)
    ax1.barh(y_pos_bat, c_mad_b, left=c_imp_b + c_res_b, label="Repeatability MAD (-20%)", color="#D4AF37", height=0.6)
    ax1.set_yticks(y_pos_bat)
    ax1.set_yticklabels([f"#{r['rank']} {r['player_name']}" for _, r in df_a_bat.iterrows()], fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("CRPI Raw Score Contribution", fontsize=11)
    ax1.set_title("Batters Component Contributions", fontsize=11, fontweight="bold")
    ax1.axvline(0, color="#666666", linestyle="--", linewidth=0.8)

    # Bowlers
    c_imp_bw = 0.60 * df_a_bowl["z_impact"]
    c_res_bw = 0.20 * df_a_bowl["z_resilience"]
    c_mad_bw = -0.20 * df_a_bowl["z_mad"]

    ax2.barh(y_pos_bowl, c_imp_bw, label="Impact (60%)", color="#2B5B84", height=0.6)
    ax2.barh(y_pos_bowl, c_res_bw, left=c_imp_bw, label="Resilience (20%)", color="#004B87", height=0.6)
    ax2.barh(y_pos_bowl, c_mad_bw, left=c_imp_bw + c_res_bw, label="Repeatability MAD (-20%)", color="#D4AF37", height=0.6)
    ax2.set_yticks(y_pos_bowl)
    ax2.set_yticklabels([f"#{r['rank']} {r['player_name']}" for _, r in df_a_bowl.iterrows()], fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("CRPI Raw Score Contribution", fontsize=11)
    ax2.set_title("Bowlers Component Contributions", fontsize=11, fontweight="bold")
    ax2.axvline(0, color="#666666", linestyle="--", linewidth=0.8)

    ax1.legend(loc="lower right", frameon=True)
    fig.suptitle("CRPI v3.8 — Component Score Decomposition: Impact (60%), Resilience (20%), MAD (20%)", fontsize=13, fontweight="bold", y=0.98)
    save_fig(fig, "player_crpi_decomposition.png")

    # ---------------------------------------------------------
    # Chart 9: Match Dispersion MAD Comparison
    # ---------------------------------------------------------
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6))

    # Batters MAD
    ax1.barh(y_pos_bat, df_a_bat["repeatability_mad"], color=RR_PINK, alpha=0.85, height=0.65)
    ax1.axvline(df_bat_full["mad"].median(), color="black", linestyle="--", label=f"Population Median ({df_bat_full['mad'].median():.1f} runs/100b)")
    ax1.set_yticks(y_pos_bat)
    ax1.set_yticklabels([f"#{r['rank']} {r['player_name']}" for _, r in df_a_bat.iterrows()], fontsize=9.5)
    ax1.invert_yaxis()
    ax1.set_xlabel("Match-Level Repeatability MAD (runs added per 100 balls)", fontsize=11)
    ax1.set_title("Batters Match-to-Match Repeatability MAD", fontsize=11, fontweight="bold")
    ax1.legend(loc="lower right", frameon=True)

    # Bowlers MAD
    ax2.barh(y_pos_bowl, df_a_bowl["repeatability_mad"], color=RR_BLUE, alpha=0.85, height=0.65)
    ax2.axvline(df_bowl_full["mad"].median(), color="black", linestyle="--", label=f"Population Median ({df_bowl_full['mad'].median():.1f} runs/100b)")
    ax2.set_yticks(y_pos_bowl)
    ax2.set_yticklabels([f"#{r['rank']} {r['player_name']}" for _, r in df_a_bowl.iterrows()], fontsize=9.5)
    ax2.invert_yaxis()
    ax2.set_xlabel("Match-Level Repeatability MAD (runs prevented per 100 balls)", fontsize=11)
    ax2.set_title("Bowlers Match-to-Match Repeatability MAD", fontsize=11, fontweight="bold")
    ax2.legend(loc="lower right", frameon=True)

    fig.suptitle("CRPI v3.8 — Match-Level Repeatability MAD vs Population Benchmarks", fontsize=13, fontweight="bold", y=0.98)
    save_fig(fig, "match_dispersion_mad.png")

    logger.info("All 9 publication figures generated and saved successfully.")


if __name__ == "__main__":
    generate_all_charts()
