# CRPI v3.8 — Cricket Pressure Reliability Intelligence Dashboard
## Official Rajasthan Royals | SupeRR Selector Season 2 (Round 1) Interface

**Product Version:** CRPI v3.8 (Complete Design Reset)  
**Author:** Ramakrishna Chitiprolu  
**Target Audience:** Rajasthan Royals Senior Leadership, Cricket Analytics Group, and Technical Evaluators  
**Primary Model Configuration:** Model C ($k_p = 5.0$, uniform tier multiplier $m_{\text{tier}} \equiv 1.00$)  
**Data Scope:** Policy A, 826 Completed Standard 20-Over Matches (195,210 regular deliveries, 60,219 high-pressure deliveries, 2022–2026)  
**Signature Attribution:** *made by Ch Ramakrishna with Love*

---

## 1. Executive Product Overview

The **CRPI v3.8 Intelligence Dashboard** is a standalone, client-side sports analytics product designed for executive presentation and technical evaluation by Rajasthan Royals decision-makers. It delivers an intuitive, editorial interface to explore cricket's most reliable performers under extreme match crisis ($Q \ge 70.0$).

### Key Highlights of the Design Reset:
- **Zero Generic Admin Clutter:** Clean, deliberate design built on a deep royal navy background (`#060913`, `#0B1120`, `#10192D`), selective Rajasthan Royals pink accents (`#E91E63`), champagne gold for #1 rankings, and crisp translucent elevated surfaces.
- **Strict Information Architecture:** Exactly five primary navigation destinations, eliminating confusing tab sprawl and cognitive overload.
- **Dual Presentation Modes:**
  - **Executive Mode:** High-level takeaways, core findings, official rankings, and clean visual storytelling for franchise leadership.
  - **Analyst Mode:** Direct mathematical formulas, $z$-score distributions, shrinkage regularizations ($k_p=5.0$), replicate-by-replicate bootstrap metrics, and audit tables for quantitative evaluators.
- **Zero External Dependencies / True Portability:** Standalone single-file HTML application (`index.html`) with an embedded fallback dataset and standalone script support (`dashboard_data.js`), operating seamlessly offline and online without build steps or web servers.

---

## 2. Five Primary Navigation Destinations

### Page 1: Overview
- **Hero Landscape:** Strategic introduction with active status indicator, category tag, and an interactive Canvas visualization mapping the pressure crisis landscape ($Q \ge 70.0$).
- **Compact Principal Statistics (4 Core KPIs Only):**
  1. **826** Primary Policy A Matches (2022–2026)
  2. **195,210** Regular Reconstructed Deliveries
  3. **60,219** High-Pressure Deliveries ($Q \ge 70.0$ Crisis Percentile)
  4. **270** Qualified Discipline Records (129 Batting + 141 Bowling)
- **Official Top Performers Split:** Side-by-side presentation of the official 10 Batters and 10 Bowlers, displaying Top 5 initially with a toggle to expand all 10. Clicking any player opens their deep-dive analytical profile.
- **Horizontal Analytical Pipeline:** 6-step interactive workflow:
  `DATA` → `PRESSURE` → `IMPACT` → `RESILIENCE` → `REPEATABILITY` → `CRPI RANKING`.
- **Key Analytical Findings:** 4 high-impact findings (Pace Resilience Death Overs Par Correction, Bootstrap Anchors Stability, Naman Dhir Sample Integrity, Model C Backtesting Parity).
- **Project at a Glance:** Quick-jump links into technical research modules.

### Page 2: Batting Intelligence
- Refined ranking cards for the 10 official batters:
  1. Matthew Wade (61.30)
  2. Tim David (59.39)
  3. Naman Dhir (59.27)
  4. Namboori Tilak Varma (58.79)
  5. Tristan Stubbs (58.07)
  6. Shashank Singh (57.90)
  7. Suryakumar Yadav (57.03)
  8. Ashutosh Sharma (56.56)
  9. Andre Russell (56.34)
  10. David Miller (56.04)
- **Visual Features:** Proportional horizontal score breakdown (Impact 60%, Resilience 20%, Repeatability -20%), high-pressure sample density, and 95% bootstrap confidence intervals.
- **Dedicated Player Profile Drawer:** Full score decomposition, situational strike rate par comparison, bootstrap rank distribution, conditional vs unconditional retention breakdown, and qualitative scouting notes.

### Page 3: Bowling Intelligence
- Dedicated bowling architecture highlighting run suppression under crisis:
  1. Sai Kishore (61.91)
  2. Akeal Hosein (60.53)
  3. Abrar Ahmed (60.28)
  4. Sunil Narine (59.25)
  5. Mohammad Nawaz (58.78)
  6. Sufiyan Muqeem (58.54)
  7. Mahedi Hasan (57.83)
  8. Kagiso Rabada (57.74)
  9. Jamie Overton (57.54)
  10. Mohit Sharma (56.67)
- **Prominent Resilience Sign Convention Banner:** Explicitly documents that `Resilience = base_econ_adj - hp_econ > 0` represents runs prevented per over relative to situational expectation under acute crisis.
- **Bowling Profile Drill-Down:** Crisis economy vs role par economy, wickets, dot ball pressure creation, and death overs volatility damping.

### Page 4: Player Lab (Analytical Workspace)
- Interactive multi-dimensional workspace for all 270 qualified discipline records.
- **Multi-Parameter Controls:** Discipline toggle (All 270 / Batting 129 / Bowling 141), tactical role filter, reliability tier filter, real-time search, and multi-column sorting.
- **Interactive Scatter Plot:** High-Pressure Deliveries (sample density) vs CRPI Score, with role-colored scatter nodes, gold glowing rings for official Top 10, and hover inspection.
- **Head-to-Head Comparison Matrix:** Side-by-side comparative analysis of any two players with win/loss delta badges across 6 core metrics.
- **Full Filterable Data Table:** Paginated view with instant click-to-profile drawer.

### Page 5: Research & Evidence Repository
Tabbed technical repository containing all 11 audited documentation modules:
1. **Methodology & Mathematical Architecture:** $Z$-score equations, shrinkage formulation ($k_p=5.0$), and Model C lock.
2. **Data Engineering & Cricket State Reconstruction:** Ball-by-ball leverage parsing across 826 matches (195,210 balls).
3. **Pressure Identification & Expected Baselines:** Continuous leverage metric $Q$ and $70.0$ threshold partition.
4. **Model Experiments & Decision Register:** 12 authoritative architectural decisions.
5. **Full Project Phase Timeline:** Chronological milestone logs (Phases 1 through 6.2.3).
6. **Statistical Sensitivity Analyses:** Smoothing, shrinkage parameter sweeps, and LOCO tests.
7. **Bootstrap Uncertainty & Retention Denominators:** 1,000-replicate Monte Carlo simulation, conditional vs unconditional retention.
8. **Validation & Quality Assurance:** 136/136 automated tests passed (100% pass rate).
9. **Governance & Standards:** Strict parameters lock and prohibition of auction/recruitment/purse terminology.
10. **Limitations & Responsible Interpretation:** Small-sample cautions (e.g. Naman Dhir) and boundary conditions.
11. **Project Artifact Library:** Verifiable register of all official markdown reports, CSV datasets, and execution scripts.

---

## 3. How to Launch and Explore

### Option A: Direct Browser File Launch (Zero Installation)
Simply double-click or open [index.html](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/dashboard/index.html) in any modern web browser (Google Chrome, Microsoft Edge, Safari, Firefox).

```bash
# Windows PowerShell command to launch in default browser:
Start-Process "crpi_v38/outputs/final_submission/dashboard/index.html"
```

### Option B: Local Web Server (Optional)
```bash
# Run a quick local HTTP server:
python -m http.server 8000 --directory crpi_v38/outputs/final_submission/dashboard/
# Open browser at: http://localhost:8000
```

---

## 4. Visual QA Screenshots

High-resolution screenshots for all five primary destinations have been captured in the `screenshots/` directory:
- [Page 1: Overview](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/dashboard/screenshots/page1_overview.png)
- [Page 2: Batting Intelligence](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/dashboard/screenshots/page2_batting.png)
- [Page 3: Bowling Intelligence](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/dashboard/screenshots/page3_bowling.png)
- [Page 4: Player Lab](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/dashboard/screenshots/page4_player_lab.png)
- [Page 5: Research & Evidence](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/final_submission/dashboard/screenshots/page5_research.png)

---

## 5. Statistical Governance & Compliance

- **Primary Model Lock:** Model C ($k_p = 5.0$, uniform $m_{\text{tier}} \equiv 1.00$).
- **Dataset Accounting:** Strict Policy A (826 completed matches, 195,210 regular deliveries).
- **Official Top-10 Batting:** 1. Wade, 2. David, 3. Dhir, 4. Tilak, 5. Stubbs, 6. Shashank, 7. SKY, 8. Ashutosh, 9. Russell, 10. Miller.
- **Official Top-10 Bowling:** 1. Sai Kishore, 2. Hosein, 3. Abrar, 4. Narine, 5. Nawaz, 6. Muqeem, 7. Mahedi, 8. Rabada, 9. Overton, 10. Mohit Sharma.
- **Prohibition of Auction Terminology:** The entire interface contains strictly zero auction, recruitment, purse, bidding, or acquisition terminology.

---

*made by Ch Ramakrishna with Love*
