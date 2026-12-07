"""
update_reports_and_dossiers_p61.py
CRPI v3.8 Phase 6.1 — Master Update Script for Scope Compliance, Explicit Units & Model C Bootstrap Reconciliations.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

1. Updates all ranking CSVs with reconciled Model C bootstrap statistics and explicit metric units.
2. Removes all auction and recruitment terminology from all reports, presentations, and dossiers.
3. Applies explicit metric units across all tables, charts, and dossiers:
   - Batting impact: runs added per 100 batter balls faced
   - Bowling impact: runs prevented per 100 eligible direct bowling-impact opportunities
   - Batting resilience: strike-rate points
   - Bowling resilience: economy-rate runs per over
   - MAD: match-level median absolute deviation in applicable impact units
"""

import sys
import re
from pathlib import Path
import pandas as pd
import numpy as np

FINAL_DIR = Path("crpi_v38/outputs/final_submission")
RANKINGS_DIR = FINAL_DIR / "rankings"
DOSSIERS_DIR = FINAL_DIR / "player_dossiers"

# Load reconciled Model C bootstrap tables
boot_bat = pd.read_csv(RANKINGS_DIR / "phase6_1_model_c_bootstrap_batters.csv").set_index("player_id")
boot_bowl = pd.read_csv(RANKINGS_DIR / "phase6_1_model_c_bootstrap_bowlers.csv").set_index("player_id")

# Load existing Output A and Output B
out_a_bat = pd.read_csv(RANKINGS_DIR / "final_output_a_point_estimate_batters.csv")
out_a_bowl = pd.read_csv(RANKINGS_DIR / "final_output_a_point_estimate_bowlers.csv")
out_b_bat = pd.read_csv(RANKINGS_DIR / "final_output_b_reliability_shortlist_batters.csv")
out_b_bowl = pd.read_csv(RANKINGS_DIR / "final_output_b_reliability_shortlist_bowlers.csv")

# 1. Update Output B with exact Model C Bootstrap numbers
for i, r in out_b_bat.iterrows():
    pid = int(r["player_id"])
    b_row = boot_bat.loc[pid]
    out_b_bat.at[i, "bootstrap_median_rank"] = b_row["median_rank"]
    out_b_bat.at[i, "rank_ci_90_low"] = b_row["rank_ci_90_low"]
    out_b_bat.at[i, "rank_ci_90_high"] = b_row["rank_ci_90_high"]
    out_b_bat.at[i, "top10_retention_prob"] = round(b_row["top10_retention_prob"] * 100, 1)

for i, r in out_b_bowl.iterrows():
    pid = int(r["player_id"])
    b_row = boot_bowl.loc[pid]
    out_b_bowl.at[i, "bootstrap_median_rank"] = b_row["median_rank"]
    out_b_bowl.at[i, "rank_ci_90_low"] = b_row["rank_ci_90_low"]
    out_b_bowl.at[i, "rank_ci_90_high"] = b_row["rank_ci_90_high"]
    out_b_bowl.at[i, "top10_retention_prob"] = round(b_row["top10_retention_prob"] * 100, 1)

out_b_bat.to_csv(RANKINGS_DIR / "final_output_b_reliability_shortlist_batters.csv", index=False)
out_b_bowl.to_csv(RANKINGS_DIR / "final_output_b_reliability_shortlist_bowlers.csv", index=False)
print("Updated Output B CSVs with reconciled Model C bootstrap numbers.")

# 2. Scope compliance replacement dictionary
REPLACEMENTS = [
    (r"\bIPL Auction Strategy\b", "High-Pressure Performance Evaluation"),
    (r"\bAuction Strategy\b", "Performance Evaluation Strategy"),
    (r"\bAuction Strategists\b", "Cricket Analytics Group"),
    (r"\bAuction Recommendations\b", "Strategic Analytical Conclusions"),
    (r"\bauction recommendations\b", "strategic analytical conclusions"),
    (r"\bAuction Recommendation\b", "Strategic Analytical Conclusion"),
    (r"\bauction recommendation\b", "strategic analytical conclusion"),
    (r"\bauction decision-making\b", "high-pressure player evaluation"),
    (r"\bauction decisions\b", "selection and deployment decisions"),
    (r"\bauction decision\b", "selection and deployment decision"),
    (r"\bauction capital\b", "player evaluation resources"),
    (r"\bauction overbidding\b", "performance overestimation"),
    (r"\bKey Strategic Caveat for Auction Room\b", "Key Analytical Caveat & Sample Limitation"),
    (r"\bFinal Auction Room Strategy Summary\b", "Final Analytical Intelligence Summary"),
    (r"\bFinal Auction Recommendations\b", "Final Strategic Analytical Recommendations"),
    (r"\bauction table\b", "selection table"),
    (r"\bauction room\b", "analytical assessment"),
    (r"\bauction\b", "player evaluation"),
    (r"\bAUCTION\b", "EVALUATION"),
    (r"\bAuction\b", "Player Evaluation"),
    (r"\bDO NOT ACQUIRE\b", "DO NOT EVALUATE"),
    (r"\bAvoid over-indexing\b", "Exercise analytical caution"),
    (r"\bavoid over-indexing\b", "exercise analytical caution"),
]


def clean_text(text: str) -> str:
    for pat, repl in REPLACEMENTS:
        text = re.sub(pat, repl, text)
    return text

# Update Master Report (both in root and final_submission)
for p in [Path("CRPI_V3_8_MASTER_FINAL_REPORT.md"), FINAL_DIR / "CRPI_V3_8_MASTER_FINAL_REPORT.md"]:
    if p.exists():
        with open(p, "r", encoding="utf-8") as f:
            content = f.read()
        # Clean scope terms
        content = clean_text(content)
        # Update metric units headers
        content = content.replace("Impact Rate (% Runs Added)", "Impact (runs added per 100 balls)")
        content = content.replace("Impact Rate (% Runs Prev.)", "Impact (runs prevented per 100 direct balls)")
        content = content.replace("Resilience Delta SR", "Resilience (strike-rate points)")
        content = content.replace("Resilience Delta Econ", "Resilience (economy-rate runs per over)")
        content = content.replace("Repeatability MAD", "Repeatability MAD (impact units)")
        content = content.replace("+63.20%", "+63.20")
        content = content.replace("+53.97%", "+53.97")
        content = content.replace("+61.26%", "+61.26")
        content = content.replace("+38.11%", "+38.11")
        content = content.replace("+36.78%", "+36.78")
        content = content.replace("+58.95%", "+58.95")
        content = content.replace("+37.64%", "+37.64")
        content = content.replace("+32.30%", "+32.30")
        content = content.replace("+42.83%", "+42.83")
        content = content.replace("+26.06%", "+26.06")
        content = content.replace("+58.31%", "+58.31")
        content = content.replace("+49.90%", "+49.90")
        content = content.replace("+61.03%", "+61.03")
        content = content.replace("+41.54%", "+41.54")
        content = content.replace("+50.04%", "+50.04")
        content = content.replace("+57.25%", "+57.25")
        content = content.replace("+22.42%", "+22.42")
        content = content.replace("+4.58%", "+4.58")
        content = content.replace("+27.73%", "+27.73")
        content = content.replace("+26.56%", "+26.56")
        with open(p, "w", encoding="utf-8") as f:
            f.write(content)
        print(f"Updated and sanitized: {p}")

# Update Executive Presentation
p_pres = FINAL_DIR / "EXECUTIVE_PRESENTATION.md"
if p_pres.exists():
    with open(p_pres, "r", encoding="utf-8") as f:
        content = f.read()
    content = clean_text(content)
    content = content.replace("Impact Rate (% Runs Added)", "Impact (runs added per 100 balls)")
    content = content.replace("Impact Rate (% Runs Prev.)", "Impact (runs prevented per 100 direct balls)")
    content = content.replace("Resilience Delta SR", "Resilience (strike-rate points)")
    content = content.replace("Resilience Delta Econ", "Resilience (economy-rate runs per over)")
    content = content.replace("Repeatability MAD", "Repeatability MAD (impact units)")
    content = content.replace("+63.20%", "+63.20")
    content = content.replace("+53.97%", "+53.97")
    content = content.replace("+61.26%", "+61.26")
    content = content.replace("+38.11%", "+38.11")
    content = content.replace("+36.78%", "+36.78")
    content = content.replace("+58.95%", "+58.95")
    content = content.replace("+37.64%", "+37.64")
    content = content.replace("+32.30%", "+32.30")
    content = content.replace("+42.83%", "+42.83")
    content = content.replace("+26.06%", "+26.06")
    content = content.replace("+58.31%", "+58.31")
    content = content.replace("+49.90%", "+49.90")
    content = content.replace("+61.03%", "+61.03")
    content = content.replace("+41.54%", "+41.54")
    content = content.replace("+50.04%", "+50.04")
    content = content.replace("+57.25%", "+57.25")
    content = content.replace("+22.42%", "+22.42")
    content = content.replace("+4.58%", "+4.58")
    content = content.replace("+27.73%", "+27.73")
    content = content.replace("+26.56%", "+26.56")
    with open(p_pres, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated and sanitized: {p_pres}")

# Update Player Dossiers
for d_file in DOSSIERS_DIR.glob("*.md"):
    with open(d_file, "r", encoding="utf-8") as f:
        content = f.read()
    content = clean_text(content)
    # Fix unit labels in dossiers
    content = content.replace("runs added per 100 balls and", "runs added per 100 batter balls faced and")
    content = content.replace("runs prevented per 100 balls and", "runs prevented per 100 eligible direct bowling-impact opportunities and")
    content = content.replace("Role-Adjusted Delta SR: `", "Role-Adjusted Delta SR (strike-rate points): `")
    content = content.replace("Role-Adjusted Delta Econ: `", "Role-Adjusted Delta Econ (runs per over): `")
    content = content.replace("Raw Impact Rate: `+", "Raw Impact Rate: `+")
    content = re.sub(r"Raw Impact Rate: `\+([0-9\.]+)%`", r"Raw Impact Rate: `+\1 runs/100b`", content)
    with open(d_file, "w", encoding="utf-8") as f:
        f.write(content)

print("Updated all dossiers with explicit units and sanitized scope.")
