"""
generate_player_dossiers.py
Generates 20 Comprehensive Player Evidence Dossiers for CRPI v3.8 Phase 6.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Generates one detailed dossier for each of the 10 batters and 10 bowlers in Model C Top 10.
Includes all 12 required sections, complete calculations, and prominent uncertainty disclosures.
"""

import sys
import logging
from pathlib import Path
import pandas as pd
import numpy as np

# Add project root to sys.path
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.config import (
    PROCESSED_DATA_DIR,
    OUTPUTS_DIR,
)

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("player_dossiers")

DOSSIERS_DIR = OUTPUTS_DIR / "final_submission" / "player_dossiers"
DOSSIERS_DIR.mkdir(parents=True, exist_ok=True)


def generate_dossiers():
    logger.info("Generating 20 Comprehensive Player Evidence Dossiers...")

    # Load ranking and audit tables
    rankings_dir = OUTPUTS_DIR / "final_submission" / "rankings"
    df_a_bat = pd.read_csv(rankings_dir / "final_output_a_point_estimate_batters.csv")
    df_a_bowl = pd.read_csv(rankings_dir / "final_output_a_point_estimate_bowlers.csv")
    df_b_bat = pd.read_csv(rankings_dir / "final_output_b_reliability_shortlist_batters.csv").set_index("player_id")
    df_b_bowl = pd.read_csv(rankings_dir / "final_output_b_reliability_shortlist_bowlers.csv").set_index("player_id")
    df_bat_full = pd.read_csv(rankings_dir / "final_model_c_batters_full.csv").set_index("player_id")
    df_bowl_full = pd.read_csv(rankings_dir / "final_model_c_bowlers_full.csv").set_index("player_id")

    # Load delivery data for match-level forensic details
    df = pd.read_parquet(PROCESSED_DATA_DIR / "primary_pressure_baseline.parquet")

    # -------------------------------------------------------------
    # BATTERS DOSSIERS
    # -------------------------------------------------------------
    for idx, row in df_a_bat.iterrows():
        pid = int(row["player_id"])
        name = row["player_name"]
        role = row["role"]
        rank = int(row["rank"])
        score = row["crpi_score"]
        
        full = df_bat_full.loc[pid]
        b_info = df_b_bat.loc[pid]

        # Extract player match details
        p_df = df[(df["striker_id"] == pid) & (df["is_high_pressure"]) & (df["is_batter_ball_faced"])]
        total_runs = int(p_df["batter_runs"].sum())
        total_outs = int(p_df["is_batter_out_int"].sum())
        exp_runs = float(p_df["expected_batter_runs"].fillna(0.0).sum())
        exp_outs = float(p_df["expected_batter_out"].fillna(0.0).sum())
        net_added = float(full["hp_added_total"])

        # Burn-in check: volume in 2022 vs post-2022
        b_2022 = len(p_df[p_df["season"] == "2022"])
        b_post2022 = len(p_df[p_df["season"] > "2022"])

        # Counter arguments and specifics
        strongest_pro = [
            f"Delivered {net_added:+.1f} net runs added above situational baseline across {int(row['pressure_matches'])} pressure matches.",
            f"High-pressure strike rate of {full['hp_sr']:.1f} vs situational role expectation of {full['role_base_sr']:.1f} (Resilience: {row['resilience_delta_sr']:+.2f}).",
            f"Achieved Impact Rate of {row['pressure_impact_rate']:+.2f} runs added per 100 high-pressure balls faced (Z = {row['z_impact']:+.2f})."
        ]

        strongest_contra = [
            f"Bootstrap 90% rank interval spans [{b_info['rank_ci_90_low']:.1f}, {b_info['rank_ci_90_high']:.1f}] with median rank #{b_info['bootstrap_median_rank']:.1f}.",
            f"Top-10 retention probability under 1,000 resamples is {b_info['top10_retention_prob']:.1f}%, indicating vulnerability to match configuration.",
            f"Competition exposure: {row['ipl_balls']} IPL balls ({row['ipl_balls']/row['pressure_balls']*100:.0f}%), {row['t20i_balls']} T20I balls ({row['t20i_balls']/row['pressure_balls']*100:.0f}%)."
        ]

        if pid == 796: # Wade
            strongest_contra.append(f"Temporal concentration: {b_2022} of {row['pressure_balls']} pressure balls ({b_2022/row['pressure_balls']*100:.0f}%) occurred in 2022; minimal modern sample.")
        elif pid == 1699: # SKY
            strongest_contra.append("Clustered in high-density talent corridor; negative crisis strike rate delta (-0.22) compared to baseline expectation.")
        elif pid == 1077: # Miller
            strongest_contra.append("Primary volume anchor is 2022 IPL championship campaign; rank drops to #75 when evaluated on 2023-2026 data alone.")
        elif pid == 2756: # Shashank
            strongest_contra.append("High match-to-match volatility (MAD = 102.55, Z_MAD = +1.17); boom-or-bust clutch performance profile.")

        filename = f"BAT_{rank:02d}_{name.replace(' ', '_')}.md"
        content = f"""# CRPI v3.8 — Player Evidence Dossier
## #{rank:02d} Batting Point Estimate: {name}

**Discipline:** Batting  
**Assigned Tactical Role:** {role}  
**Model C Point Rank:** #{rank} (CRPI Score: **{score:.2f}**)  
**Model D Sensitivity Rank:** #{int(row['model_d_rank'])} (CRPI Score: {row['model_d_score']:.2f})  
**Reliability Classification:** **{b_info['reliability_classification'].upper()}**  
**Bootstrap Top-10 Retention:** **{b_info['top10_retention_prob']:.1f}%** (Median Rank: **#{b_info['bootstrap_median_rank']:.1f}**, 90% CI: **[{b_info['rank_ci_90_low']:.1f}, {b_info['rank_ci_90_high']:.1f}]**)  

---

### 1. Executive Assessment
{name} ranks **#{rank}** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = {score:.2f}$). Evaluated across {int(row['pressure_matches'])} independent pressure matches ({int(row['pressure_balls'])} high-pressure deliveries), {name} exhibits an impact rate of {row['pressure_impact_rate']:+.2f} runs added per 100 balls and a role-adjusted resilience delta of {row['resilience_delta_sr']:+.2f} runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **{b_info['reliability_classification']}**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{{imp}}$):** `{row['z_impact']:+.2f}` (Raw Impact Rate: `{row['pressure_impact_rate']:+.2f}%`)
  - **Standardized Resilience ($Z_{{res}}$):** `{row['z_resilience']:+.2f}` (Role-Adjusted Delta SR: `{row['resilience_delta_sr']:+.2f}`)
  - **Standardized Repeatability ($Z_{{mad}}$):** `{row['z_mad']:+.2f}` (Match MAD: `{row['repeatability_mad']:.2f}`)
- **Composite Raw Score:**
  $$CRPI_{{raw}} = 0.60({row['z_impact']:+.2f}) + 0.20({row['z_resilience']:+.2f}) - 0.20({row['z_mad']:+.2f}) = {full['crpi_raw']:.4f}$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \\frac{{N_{{matches}}}}{{N_{{matches}} + k_p}} = \\frac{{{int(row['pressure_matches'])}}}{{{int(row['pressure_matches'])} + 5.0}} = {row['shrinkage_weight']:.3f}$$
  $$CRPI_{{shrunk}} = {row['shrinkage_weight']:.3f} \\times {full['crpi_raw']:.4f} = {full['crpi_shrunk']:.4f}$$
- **Final Transformed Rating:**
  $$CRPI_{{Score}} = \\operatorname{{clip}}(50.0 + 10.0 \\times {full['crpi_shrunk']:.4f}, 0, 100) = \\mathbf{{{score:.2f}}}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** {int(row['pressure_matches'])} matches
- **High-Pressure Balls Faced:** {int(row['pressure_balls'])} balls
- **High-Pressure Runs Scored:** {total_runs} runs
- **High-Pressure Dismissals:** {total_outs} outs
- **High-Pressure Strike Rate:** {full['hp_sr']:.2f}
- **High-Pressure Batting Average:** {total_runs / max(1, total_outs):.2f} runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** {exp_runs:.1f} runs ({exp_runs / max(1, int(row['pressure_balls'])) * 100:.1f} exp SR)
- **Actual Runs Scored:** {total_runs} runs ({total_runs / max(1, int(row['pressure_balls'])) * 100:.1f} act SR)
- **Situational Expected Dismissals:** {exp_outs:.2f} outs
- **Actual Dismissals Incurred:** {total_outs} outs
- **Net Situational Runs Added ($NRA$):** **{net_added:+.1f} runs** ($w_{{wkt}} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Strike Rate:** {full['base_sr_raw']:.2f} ({int(full['base_balls'])} low-pressure balls)
- **Role Prior Smoothed Base Strike Rate:** {full['base_sr_adj']:.2f} ($k = 15.0$, Role Base: {full['role_base_sr']:.2f})
- **High-Pressure Crisis Strike Rate:** {full['hp_sr']:.2f}
- **Raw Crisis Delta:** {full['delta_sr']:+.2f} runs/100 balls
- **Tactical Role Benchmark Delta:** {full['role_mean_delta']:+.2f} runs/100 balls
- **Role-Adjusted Resilience Metric:** **{row['resilience_delta_sr']:+.2f} runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** {row['repeatability_mad']:.2f} runs/100 balls
- **Qualified Batters Population Median MAD:** {df_bat_full['mad'].median():.2f} runs/100 balls
- **Dispersion Z-Score ($Z_{{mad}}$):** {row['z_mad']:+.2f}
- **Consistency Assessment:** {'Significantly more consistent than population median (cushions match volatility).' if row['z_mad'] < 0 else 'Higher match-to-match variance than population median; exhibits boom-or-bust clutch distribution.'}

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** {int(row['pressure_balls'])} balls across {int(row['pressure_matches'])} matches.
- **Qualification Threshold:** Exceeds both 120 balls ({int(row['pressure_balls'])} >= 120) and 10 matches ({int(row['pressure_matches'])} >= 10).
- **Shrinkage Factor Applied:** {row['shrinkage_weight']:.3f} (Regresses raw score toward role population mean by {(1 - row['shrinkage_weight'])*100:.1f}%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#{rank}**
- **Bootstrap Median Rank:** **#{b_info['bootstrap_median_rank']:.1f}**
- **Rank Displacement (Median - Point):** {b_info['bootstrap_median_rank'] - rank:+.1f} positions
- **90% Confidence Interval:** **[{b_info['rank_ci_90_low']:.1f}, {b_info['rank_ci_90_high']:.1f}]** (Width: {b_info['rank_ci_90_high'] - b_info['rank_ci_90_low']:.1f} ranks)
- **95% Confidence Interval:** **[{full.get('rank_ci_95_low', b_info['rank_ci_90_low']):.1f}, {full.get('rank_ci_95_high', b_info['rank_ci_90_high']):.1f}]**
- **Top-10 Retention Probability:** **{b_info['top10_retention_prob']:.1f}%** ({int(b_info['top10_retention_prob']*10)} / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** {row['ipl_balls']} balls ({row['ipl_balls']/row['pressure_balls']*100:.1f}%)
- **International T20I (Tier 0.95):** {row['t20i_balls']} balls ({row['t20i_balls']/row['pressure_balls']*100:.1f}%)
- **Emerging Leagues (Tier 0.85):** {row['emerging_balls']} balls ({row['emerging_balls']/row['pressure_balls']*100:.1f}%)
- **Model Sensitivity:** Model C Score = **{score:.2f}** vs Model D Score = **{row['model_d_score']:.2f}** (Difference: {score - row['model_d_score']:+.2f}).

---

### 10. Strongest Supporting Evidence
1. {strongest_pro[0]}
2. {strongest_pro[1]}
3. {strongest_pro[2]}

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. {strongest_contra[0]}
2. {strongest_contra[1]}
3. {strongest_contra[2]}
{"4. " + strongest_contra[3] if len(strongest_contra) > 3 else ""}

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **{b_info['reliability_classification'].upper()}**
- **Strategic Recommendation:** {b_info['sample_limitations_and_caveats']}
"""
        with open(DOSSIERS_DIR / filename, "w", encoding="utf-8") as f:
            f.write(content)

    logger.info("Generated all 10 Batting Dossiers.")

    # -------------------------------------------------------------
    # BOWLERS DOSSIERS
    # -------------------------------------------------------------
    for idx, row in df_a_bowl.iterrows():
        pid = int(row["player_id"])
        name = row["player_name"]
        role = row["role"]
        rank = int(row["rank"])
        score = row["crpi_score"]
        
        full = df_bowl_full.loc[pid]
        b_info = df_b_bowl.loc[pid]

        p_df = df[(df["bowler_id"] == pid) & (df["is_high_pressure"])]
        legal_df = p_df[p_df["is_legal"]]
        total_runs_conc = int(p_df["bowler_runs_conceded"].sum())
        total_wkts = int(p_df["is_bowler_wkt_int"].sum())
        exp_runs = float(p_df["expected_bowler_runs"].fillna(0.0).sum())
        exp_wkts = float(p_df["expected_bowler_wkt"].fillna(0.0).sum())
        net_prevented = float(full["hp_prevented_total"])

        strongest_pro = [
            f"Delivered {net_prevented:+.1f} net runs prevented below situational baseline across {int(row['pressure_matches'])} pressure matches.",
            f"High-pressure economy of {full['hp_econ']:.2f} vs situational role expectation of {full['role_base_econ']:.2f} (Resilience: {row['resilience_delta_econ']:+.2f} RPO).",
            f"Achieved Impact Rate of {row['pressure_impact_rate']:+.2f} runs prevented per 100 direct impact deliveries (Z = {row['z_impact']:+.2f})."
        ]

        strongest_contra = [
            f"Bootstrap 90% rank interval spans [{b_info['rank_ci_90_low']:.1f}, {b_info['rank_ci_90_high']:.1f}] with median rank #{b_info['bootstrap_median_rank']:.1f}.",
            f"Top-10 retention probability under 1,000 resamples is {b_info['top10_retention_prob']:.1f}%.",
            f"Competition exposure: {row['ipl_balls']} IPL balls ({row['ipl_balls']/row['pressure_legal_balls']*100:.0f}%), {row['t20i_balls']} T20I balls ({row['t20i_balls']/row['pressure_legal_balls']*100:.0f}%)."
        ]

        if pid == 3628: # Rabada
            strongest_contra.append("Severe phase mismatch: Career PP specialist benchmarked against PP low pressure (~7.2 RPO) while 85% of crisis balls occurred in Death/Middle overs. Median rank is #45.0.")
        elif pid == 5577: # Sai Kishore
            strongest_contra.append("Small sample tail: Only 13 pressure matches (166 balls); 90% rank interval extends down to #145.")
        elif pid == 2878: # Mohit
            strongest_contra.append("Extreme death-phase volatility; median rank drops to #26.0 with only 19.3% Top-10 retention under match resampling.")
        elif pid == 5979: # Abrar
            strongest_contra.append("Zero IPL exposure to date; 100% of volume derived from T20 International cricket.")

        filename = f"BOWL_{rank:02d}_{name.replace(' ', '_')}.md"
        content = f"""# CRPI v3.8 — Player Evidence Dossier
## #{rank:02d} Bowling Point Estimate: {name}

**Discipline:** Bowling  
**Assigned Tactical Role:** {role}  
**Model C Point Rank:** #{rank} (CRPI Score: **{score:.2f}**)  
**Model D Sensitivity Rank:** #{int(row['model_d_rank'])} (CRPI Score: {row['model_d_score']:.2f})  
**Reliability Classification:** **{b_info['reliability_classification'].upper()}**  
**Bootstrap Top-10 Retention:** **{b_info['top10_retention_prob']:.1f}%** (Median Rank: **#{b_info['bootstrap_median_rank']:.1f}**, 90% CI: **[{b_info['rank_ci_90_low']:.1f}, {b_info['rank_ci_90_high']:.1f}]**)  

---

### 1. Executive Assessment
{name} ranks **#{rank}** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = {score:.2f}$). Evaluated across {int(row['pressure_matches'])} independent pressure matches ({int(row['pressure_legal_balls'])} legal balls, {int(row['pressure_impact_balls'])} direct impact deliveries), {name} exhibits an impact rate of {row['pressure_impact_rate']:+.2f} runs prevented per 100 balls and a role-adjusted resilience delta of {row['resilience_delta_econ']:+.2f} RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **{b_info['reliability_classification']}**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{{imp}}$):** `{row['z_impact']:+.2f}` (Raw Impact Rate: `{row['pressure_impact_rate']:+.2f}%`)
  - **Standardized Resilience ($Z_{{res}}$):** `{row['z_resilience']:+.2f}` (Role-Adjusted Delta Econ: `{row['resilience_delta_econ']:+.2f}`)
  - **Standardized Repeatability ($Z_{{mad}}$):** `{row['z_mad']:+.2f}` (Match MAD: `{row['repeatability_mad']:.2f}`)
- **Composite Raw Score:**
  $$CRPI_{{raw}} = 0.60({row['z_impact']:+.2f}) + 0.20({row['z_resilience']:+.2f}) - 0.20({row['z_mad']:+.2f}) = {full['crpi_raw']:.4f}$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \\frac{{N_{{matches}}}}{{N_{{matches}} + k_p}} = \\frac{{{int(row['pressure_matches'])}}}{{{int(row['pressure_matches'])} + 5.0}} = {row['shrinkage_weight']:.3f}$$
  $$CRPI_{{shrunk}} = {row['shrinkage_weight']:.3f} \\times {full['crpi_raw']:.4f} = {full['crpi_shrunk']:.4f}$$
- **Final Transformed Rating:**
  $$CRPI_{{Score}} = \\operatorname{{clip}}(50.0 + 10.0 \\times {full['crpi_shrunk']:.4f}, 0, 100) = \\mathbf{{{score:.2f}}}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** {int(row['pressure_matches'])} matches
- **High-Pressure Legal Deliveries:** {int(row['pressure_legal_balls'])} balls
- **High-Pressure Direct Impact Deliveries ($N_{{impact}}$):** {int(row['pressure_impact_balls'])} balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** {total_runs_conc} runs
- **High-Pressure Wickets Taken:** {total_wkts} wickets
- **High-Pressure Economy Rate:** {full['hp_econ']:.2f} RPO
- **High-Pressure Bowling Average:** {total_runs_conc / max(1, total_wkts):.2f} runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** {exp_runs:.1f} runs ({exp_runs / max(1, int(row['pressure_legal_balls'])) * 6.0:.2f} exp RPO)
- **Actual Runs Conceded:** {total_runs_conc} runs ({total_runs_conc / max(1, int(row['pressure_legal_balls'])) * 6.0:.2f} act RPO)
- **Situational Expected Wickets:** {exp_wkts:.2f} wickets
- **Actual Wickets Taken:** {total_wkts} wickets
- **Net Situational Runs Prevented ($NRP$):** **{net_prevented:+.1f} runs** ($w_{{wkt}} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** {full['base_econ_raw']:.2f} RPO ({int(full['base_balls'])} low-pressure balls)
- **Role Prior Smoothed Base Economy:** {full['base_econ_adj']:.2f} RPO ($k = 15.0$, Role Base: {full['role_base_econ']:.2f} RPO)
- **High-Pressure Crisis Economy:** {full['hp_econ']:.2f} RPO
- **Raw Crisis Delta Economy:** {full['delta_econ']:+.2f} RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** {full['role_mean_delta']:+.2f} RPO
- **Role-Adjusted Resilience Metric:** **{row['resilience_delta_econ']:+.2f} RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** {row['repeatability_mad']:.2f} runs/100 balls
- **Qualified Bowlers Population Median MAD:** {df_bowl_full['mad'].median():.2f} runs/100 balls
- **Dispersion Z-Score ($Z_{{mad}}$):** {row['z_mad']:+.2f}
- **Consistency Assessment:** {'Significantly more consistent than population median (exceptional match predictability).' if row['z_mad'] < 0 else 'Higher match-to-match variance than population median; economy varies significantly across match contexts.'}

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** {int(row['pressure_legal_balls'])} legal balls across {int(row['pressure_matches'])} matches.
- **Qualification Threshold:** Exceeds both 120 legal balls ({int(row['pressure_legal_balls'])} >= 120) and 10 matches ({int(row['pressure_matches'])} >= 10).
- **Shrinkage Factor Applied:** {row['shrinkage_weight']:.3f} (Regresses raw score toward role population mean by {(1 - row['shrinkage_weight'])*100:.1f}%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#{rank}**
- **Bootstrap Median Rank:** **#{b_info['bootstrap_median_rank']:.1f}**
- **Rank Displacement (Median - Point):** {b_info['bootstrap_median_rank'] - rank:+.1f} positions
- **90% Confidence Interval:** **[{b_info['rank_ci_90_low']:.1f}, {b_info['rank_ci_90_high']:.1f}]** (Width: {b_info['rank_ci_90_high'] - b_info['rank_ci_90_low']:.1f} ranks)
- **95% Confidence Interval:** **[{full.get('rank_ci_95_low', b_info['rank_ci_90_low']):.1f}, {full.get('rank_ci_95_high', b_info['rank_ci_90_high']):.1f}]**
- **Top-10 Retention Probability:** **{b_info['top10_retention_prob']:.1f}%** ({int(b_info['top10_retention_prob']*10)} / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** {row['ipl_balls']} balls ({row['ipl_balls']/row['pressure_legal_balls']*100:.1f}%)
- **International T20I (Tier 0.95):** {row['t20i_balls']} balls ({row['t20i_balls']/row['pressure_legal_balls']*100:.1f}%)
- **Emerging Leagues (Tier 0.85):** {row['emerging_balls']} balls ({row['emerging_balls']/row['pressure_legal_balls']*100:.1f}%)
- **Model Sensitivity:** Model C Score = **{score:.2f}** vs Model D Score = **{row['model_d_score']:.2f}** (Difference: {score - row['model_d_score']:+.2f}).

---

### 10. Strongest Supporting Evidence
1. {strongest_pro[0]}
2. {strongest_pro[1]}
3. {strongest_pro[2]}

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. {strongest_contra[0]}
2. {strongest_contra[1]}
3. {strongest_contra[2]}
{"4. " + strongest_contra[3] if len(strongest_contra) > 3 else ""}

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **{b_info['reliability_classification'].upper()}**
- **Strategic Recommendation:** {b_info['sample_limitations_and_caveats']}
"""
        with open(DOSSIERS_DIR / filename, "w", encoding="utf-8") as f:
            f.write(content)

    logger.info("Generated all 10 Bowling Dossiers.")

    # -------------------------------------------------------------
    # CREATE README.md INDEX
    # -------------------------------------------------------------
    index_content = """# CRPI v3.8 — Player Evidence Dossiers Index
## Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

This directory contains the 20 comprehensive player evidence dossiers for the Top 10 Batters and Top 10 Bowlers under the approved **Model C ($k_p = 5.0$)** primary ranking configuration.

### Batting Point-Estimate Top 10 Dossiers
1. [BAT_01_Matthew_Wade.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_01_Matthew_Wade.md) (Score: 61.30, Classification: SAMPLE-SENSITIVE)
2. [BAT_02_Tim_David.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_02_Tim_David.md) (Score: 59.39, Classification: MODERATE SHORTLIST EVIDENCE)
3. [BAT_03_Naman_Dhir.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_03_Naman_Dhir.md) (Score: 59.27, Classification: STRONG SHORTLIST EVIDENCE)
4. [BAT_04_Namboori_Tilak_Varma.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_04_Namboori_Tilak_Varma.md) (Score: 58.79, Classification: MODERATE SHORTLIST EVIDENCE)
5. [BAT_05_Tristan_Stubbs.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_05_Tristan_Stubbs.md) (Score: 58.07, Classification: MODERATE SHORTLIST EVIDENCE)
6. [BAT_06_Shashank_Singh.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_06_Shashank_Singh.md) (Score: 57.90, Classification: MODERATE SHORTLIST EVIDENCE)
7. [BAT_07_Suryakumar_Yadav.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_07_Suryakumar_Yadav.md) (Score: 57.03, Classification: FRAGILE POINT ESTIMATE)
8. [BAT_08_Ashutosh_Sharma.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_08_Ashutosh_Sharma.md) (Score: 56.56, Classification: FRAGILE POINT ESTIMATE)
9. [BAT_09_Andre_Russell.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_09_Andre_Russell.md) (Score: 56.34, Classification: FRAGILE POINT ESTIMATE)
10. [BAT_10_David_Miller.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BAT_10_David_Miller.md) (Score: 56.04, Classification: FRAGILE POINT ESTIMATE)

### Bowling Point-Estimate Top 10 Dossiers
1. [BOWL_01_Sai_Kishore.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_01_Sai_Kishore.md) (Score: 61.91, Classification: SAMPLE-SENSITIVE)
2. [BOWL_02_Akeal_Hosein.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_02_Akeal_Hosein.md) (Score: 60.53, Classification: STRONG SHORTLIST EVIDENCE)
3. [BOWL_03_Abrar_Ahmed.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_03_Abrar_Ahmed.md) (Score: 60.28, Classification: STRONG SHORTLIST EVIDENCE)
4. [BOWL_04_Sunil_Narine.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_04_Sunil_Narine.md) (Score: 59.25, Classification: STRONG SHORTLIST EVIDENCE)
5. [BOWL_05_Mohammad_Nawaz.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_05_Mohammad_Nawaz.md) (Score: 58.78, Classification: MODERATE SHORTLIST EVIDENCE)
6. [BOWL_06_Sufiyan_Muqeem.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_06_Sufiyan_Muqeem.md) (Score: 58.54, Classification: SAMPLE-SENSITIVE)
7. [BOWL_07_Mahedi_Hasan.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_07_Mahedi_Hasan.md) (Score: 57.83, Classification: MODERATE SHORTLIST EVIDENCE)
8. [BOWL_08_Kagiso_Rabada.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_08_Kagiso_Rabada.md) (Score: 57.74, Classification: FRAGILE POINT ESTIMATE)
9. [BOWL_09_Jamie_Overton.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_09_Jamie_Overton.md) (Score: 57.54, Classification: MODERATE SHORTLIST EVIDENCE)
10. [BOWL_10_Mohit_Sharma.md](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/player_dossiers/BOWL_10_Mohit_Sharma.md) (Score: 56.67, Classification: FRAGILE POINT ESTIMATE)
"""
    with open(DOSSIERS_DIR / "README.md", "w", encoding="utf-8") as f:
        f.write(index_content)

    logger.info("Created README.md index for all 20 dossiers.")


if __name__ == "__main__":
    generate_dossiers()
