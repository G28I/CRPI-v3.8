# CRPI v3.8 — Player Evidence Dossier
## #01 Batting Point Estimate: Matthew Wade

**Discipline:** Batting  
**Assigned Tactical Role:** Finisher  
**Model C Point Rank:** #1 (CRPI Score: **61.30**)  
**Model D Sensitivity Rank:** #1 (CRPI Score: 60.73)  
**Reliability Classification:** **SAMPLE-SENSITIVE**  
**Bootstrap Top-10 Retention:** **76.9%** (Median Rank: **#5.0**, 90% CI: **[1.0, 127.0]**)  

---

### 1. Executive Assessment
Matthew Wade ranks **#1** among all 129 qualified batters in the primary 826-match population under the approved Model C architecture ($CRPI = 61.30$). Evaluated across 16 independent pressure matches (208 high-pressure deliveries), Matthew Wade exhibits an impact rate of +63.20 runs added per 100 batter balls faced and a role-adjusted resilience delta of +43.16 runs/100b. Under full-pipeline block bootstrap validation, this candidate is classified as **Sample-Sensitive**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.82` (Raw Impact Rate: `+63.20 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.34` (Role-Adjusted Delta SR (strike-rate points): `+43.16`)
  - **Standardized Repeatability ($Z_{mad}$):** `-0.62` (Match MAD: `51.99`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.82) + 0.20(+1.34) - 0.20(-0.62) = 1.4825$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{n_i}{n_i + k_p} = \frac{16}{16 + 5.0} = 0.762$$
  $$CRPI_{\text{shrunk}, i} = w_i \cdot CRPI_{\text{raw}, i} + (1 - w_i) \cdot \mu_{\text{role}, i} = 0.762 \times 1.4825 + (1 - 0.762) \times 0.0 = 1.1295$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 1.1295, 0, 100) = \mathbf{61.30}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 16 matches
- **High-Pressure Balls Faced:** 208 balls
- **High-Pressure Runs Scored:** 324 runs
- **High-Pressure Dismissals:** 6 outs
- **High-Pressure Strike Rate:** 155.77
- **High-Pressure Batting Average:** 54.00 runs/out

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs:** 295.6 runs (142.1 exp SR)
- **Actual Runs Scored:** 324 runs (155.8 act SR)
- **Situational Expected Dismissals:** 16.31 outs
- **Actual Dismissals Incurred:** 6 outs
- **Net Situational Runs Added ($NRA$):** **+131.5 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Finisher Baseline Strike Rate:** 113.92 (194 baseline balls with $Q < 70.0$, comprising 144 IPL deliveries and 50 T20I deliveries)
- **Role Prior Smoothed Base Strike Rate:** 113.92 ($k = 15.0$, Role Base: 137.75)
- **High-Pressure Crisis Strike Rate ($Q \ge 70.0$):** 155.77 (208 high-pressure balls)
- **Raw Crisis Delta:** +41.85 runs/100 balls
- **Tactical Role Benchmark Delta:** -1.31 runs/100 balls
- **Role-Adjusted Resilience Metric:** **+43.16 runs/100 balls**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 51.99 runs/100 balls
- **Qualified Batters Population Median MAD:** 64.54 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** -0.62
- **Consistency Assessment:** Significantly more consistent than population median (cushions match volatility).

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 208 balls across 16 matches.
- **Qualification Threshold:** Exceeds both 120 balls (208 >= 120) and 10 matches (16 >= 10).
- **Shrinkage Factor Applied:** 0.762 (Regresses raw score toward role population mean by 23.8%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#1**
- **Bootstrap Median Rank:** **#5.0**
- **Rank Displacement (Median - Point):** +4.0 positions
- **90% Confidence Interval:** **[1.0, 127.0]** (Width: 126.0 ranks)
- **95% Confidence Interval:** **[1.0, 127.0]**
- **Top-10 Retention Probability:** **76.9%** (769 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Pressure Metric Directionality ($Q$):** Situational pressure percentile rank ($0.0 \le Q \le 100.0$, where higher $Q$ indicates greater crisis pressure).
- **High-Pressure Crisis State ($Q \ge 70.0$):** Exactly 208 balls faced (all in T20Is; 0 in IPL, where maximum observed $Q$ was 63.67).
- **Finisher Resilience Baseline State ($Q < 70.0$):** Exactly 194 balls faced (144 IPL deliveries [100% of his IPL sample] + 50 T20I deliveries).
- **Total Primary Population Exposure:** 208 crisis balls ($Q \ge 70.0$) + 194 baseline balls ($Q < 70.0$) = **402 total balls faced**.
- **Indian Premier League (Tier 1.00):** 0 crisis balls (0.0%). Note: Wade batted in 11 regular IPL matches (144 balls faced, all $Q < 70.0$).
- **International T20I (Tier 0.95):** 208 crisis balls (100.0%) across 16 matches:
  - **2022:** 9 matches, 108 high-pressure balls faced (51.92%) — **All 108 balls occurred in bilateral T20Is; exactly 0 high-pressure balls in the 2022 ICC Men's T20 World Cup.**
  - **2023:** 4 matches, 76 high-pressure balls faced (36.54%) — all bilateral T20Is.
  - **2024:** 3 matches, 24 high-pressure balls faced (11.54%) — all bilateral T20Is.
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **61.30** vs Model D Score = **60.73** (Difference: +0.57, exact delivery-weighted tier multiplier $m_{\text{tier}} = 0.9500$).

---

### 10. Strongest Supporting Evidence
1. Delivered +131.5 net runs added above situational baseline across 16 pressure matches.
2. High-pressure strike rate of 155.8 vs situational role expectation of 137.7 (Resilience: +43.16).
3. Achieved Impact Rate of +63.20 runs added per 100 high-pressure balls faced (Z = +1.82).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 127.0] with median rank #5.0.
2. Top-10 retention probability under 1,000 resamples is 76.9%, indicating vulnerability to match configuration.
3. Competition exposure: 0 IPL high-pressure balls (0%), 208 T20I high-pressure balls (100%).
4. Temporal concentration: 108 of 208 pressure balls (51.92%) occurred in 2022 (9 bilateral matches; 0 in 2022 T20 World Cup); minimal modern 2024 sample (24 balls).
5. Exposure caveat: 100% of his high-pressure sample is heavily concentrated in bilateral T20I cricket.

---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **SAMPLE-SENSITIVE**
- **Strategic Recommendation:** High retention (76.9%) but wide [1, 127] CI; 16 independent matches with 108 of 208 HP balls (51.92%) in 2022 across 9 bilateral T20I matches (2022: 9 matches / 108 balls, 2023: 4 matches / 76 balls, 2024: 3 matches / 24 balls; exactly 0 in 2022 T20 World Cup, and 0 HP balls in IPL).
