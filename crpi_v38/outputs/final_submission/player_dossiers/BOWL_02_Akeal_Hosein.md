# CRPI v3.8 — Player Evidence Dossier
## #02 Bowling Point Estimate: Akeal Hosein

**Discipline:** Bowling  
**Assigned Tactical Role:** Multi-Phase  
**Model C Point Rank:** #2 (CRPI Score: **60.53**)  
**Model D Sensitivity Rank:** #2 (CRPI Score: 60.08)  
**Reliability Classification:** **STRONG SHORTLIST EVIDENCE**  
**Bootstrap Top-10 Retention:** **66.9%** (Median Rank: **#7.0**, 90% CI: **[1.0, 32.0]**)  

---

### 1. Executive Assessment
Akeal Hosein ranks **#2** among all 141 qualified bowlers in the primary 826-match population under the approved Model C architecture ($CRPI = 60.53$). Evaluated across 33 independent pressure matches (276 legal balls, 276 direct impact deliveries), Akeal Hosein exhibits an impact rate of +49.90 runs prevented per 100 eligible direct bowling-impact opportunities and a role-adjusted resilience delta of +2.35 RPO. Under full-pipeline block bootstrap validation, this candidate is classified as **Strong Shortlist Evidence**.

---

### 2. CRPI Score Decomposition (Model C)
The CRPI scoring engine combines three orthogonal, standardized dimensions weighted strictly according to approved governance rules:
- **Component Weights:** Impact Rate (60%), Resilience (20%), Match Repeatability MAD (-20%).
- **Standardized Component Metrics:**
  - **Standardized Impact ($Z_{imp}$):** `+1.67` (Raw Impact Rate: `+49.90 runs/100b`)
  - **Standardized Resilience ($Z_{res}$):** `+1.33` (Role-Adjusted Delta Econ (runs per over): `+2.35`)
  - **Standardized Repeatability ($Z_{mad}$):** `+0.26` (Match MAD: `79.97`)
- **Composite Raw Score:**
  $$CRPI_{raw} = 0.60(+1.67) + 0.20(+1.33) - 0.20(+0.26) = 1.2123$$
- **Empirical Bayes Shrinkage Adjustment ($k_p = 5.0$):**
  $$w_i = \frac{N_{matches}}{N_{matches} + k_p} = \frac{33}{33 + 5.0} = 0.868$$
  $$CRPI_{shrunk} = 0.868 \times 1.2123 = 1.0528$$
- **Final Transformed Rating:**
  $$CRPI_{Score} = \operatorname{clip}(50.0 + 10.0 \times 1.0528, 0, 100) = \mathbf{60.53}$$

---

### 3. Match-Level Pressure Performance
- **High-Pressure Matches:** 33 matches
- **High-Pressure Legal Deliveries:** 276 balls
- **High-Pressure Direct Impact Deliveries ($N_{impact}$):** 276 balls (Neutral extras excluded from direct impact)
- **High-Pressure Runs Conceded:** 260 runs
- **High-Pressure Wickets Taken:** 20 wickets
- **High-Pressure Economy Rate:** 5.65 RPO
- **High-Pressure Bowling Average:** 13.00 runs/wkt

---

### 4. Expected versus Actual Performance
- **Situational Expected Runs Conceded:** 328.1 runs (7.13 exp RPO)
- **Actual Runs Conceded:** 260 runs (5.65 act RPO)
- **Situational Expected Wickets:** 13.04 wickets
- **Actual Wickets Taken:** 20 wickets
- **Net Situational Runs Prevented ($NRP$):** **+137.7 runs** ($w_{wkt} = 3.50$)

---

### 5. Resilience Analysis
- **Unadjusted Low-Pressure Base Economy Rate:** 7.67 RPO (628 low-pressure balls)
- **Role Prior Smoothed Base Economy:** 7.67 RPO ($k = 15.0$, Role Base: 8.25 RPO)
- **High-Pressure Crisis Economy:** 5.65 RPO
- **Raw Crisis Delta Economy:** +2.02 RPO (Positive indicates tighter economy under pressure)
- **Tactical Role Benchmark Delta:** -0.33 RPO
- **Role-Adjusted Resilience Metric:** **+2.35 RPO**

---

### 6. Match-to-Match Repeatability & Dispersion
- **Match-Level MAD:** 79.97 runs/100 balls
- **Qualified Bowlers Population Median MAD:** 71.82 runs/100 balls
- **Dispersion Z-Score ($Z_{mad}$):** +0.26
- **Consistency Assessment:** Higher match-to-match variance than population median; economy varies significantly across match contexts.

---

### 7. Sample-Size Evidence & Exposure Bounds
- **Total Primary High-Pressure Exposure:** 276 legal balls across 33 matches.
- **Qualification Threshold:** Exceeds both 120 legal balls (276 >= 120) and 10 matches (33 >= 10).
- **Shrinkage Factor Applied:** 0.868 (Regresses raw score toward role population mean by 13.2%).

---

### 8. Bootstrap Uncertainty Profile (1,000 Resamples)
- **Point-Estimate Rank:** **#2**
- **Bootstrap Median Rank:** **#7.0**
- **Rank Displacement (Median - Point):** +5.0 positions
- **90% Confidence Interval:** **[1.0, 32.0]** (Width: 31.0 ranks)
- **95% Confidence Interval:** **[1.0, 32.0]**
- **Top-10 Retention Probability:** **66.9%** (669 / 1,000 bootstrap draws)

---

### 9. Competition Coverage & Cross-League Exposure
- **Indian Premier League (Tier 1.00):** 43 balls (15.6%)
- **International T20I (Tier 0.95):** 233 balls (84.4%)
- **Emerging Leagues (Tier 0.85):** 0 balls (0.0%)
- **Model Sensitivity:** Model C Score = **60.53** vs Model D Score = **60.08** (Difference: +0.45).

---

### 10. Strongest Supporting Evidence
1. Delivered +137.7 net runs prevented below situational baseline across 33 pressure matches.
2. High-pressure economy of 5.65 vs situational role expectation of 8.25 (Resilience: +2.35 RPO).
3. Achieved Impact Rate of +49.90 runs prevented per 100 direct impact deliveries (Z = +1.67).

---

### 11. Strongest Contradictory Evidence & Red-Team Assessment
1. Bootstrap 90% rank interval spans [1.0, 32.0] with median rank #7.0.
2. Top-10 retention probability under 1,000 resamples is 66.9%.
3. Competition exposure: 43 IPL balls (16%), 233 T20I balls (84%).


---

### 12. Final Assessment & Governance Verdict
- **Reliability Classification:** **STRONG SHORTLIST EVIDENCE**
- **Strategic Recommendation:** Elite control anchor (66.9% retention, median 7.0, [1, 32] CI).
