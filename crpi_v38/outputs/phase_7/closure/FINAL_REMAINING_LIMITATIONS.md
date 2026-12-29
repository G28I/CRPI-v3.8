# FINAL_REMAINING_LIMITATIONS.md — Honest Disclosure of Scientific & Governance Boundaries

1. **Public Repository Exposure & Third-Party Redistribution Rights (`P7-R02` / `CRPI-01`):**
   - `https://github.com/G28I/CRPI-v3.8` remains **`PUBLIC`** (`isPrivate: false`).
   - Although the project owner asserted dataset ownership on `2026-12-09` and authorized pushing Draft PR #1 (`#1`), **no third-party Rajasthan Royals, Unstop, or Cricsheet open-source redistribution license file** is attached in the repository.
   - Raw competition CSVs (`Data/*.csv`), processed Parquets (`crpi_v38/data/processed/*.parquet`), and competition-derived Markdown, PDF, PPTX, PNG, CSV, JSON, JavaScript, and HTML artifacts remain publicly reachable in Git history (`main@585ea00a` and PR #1) until the owner executes **Option A** (set repository `PRIVATE`) or **Option B** (full-history purge across all restricted formats).

2. **Prospective Predictive Validity (`Track B`):**
   - Across `80` walk-forward forecasting rows and `72` paired comparisons (`36` all-delivery `target_all_impact` comparisons), **zero** models achieve statistically significant Spearman improvement over `Conventional Career SR/Econ`.
   - Only **two** exploratory high-pressure (`target_hp_impact`) comparisons show positive intervals, and historical Model C exhibits lower rank correlation than `Conventional Career SR/Econ` in **`8/8`** comparisons.
   - Therefore, CRPI Model C is validated strictly as a **retrospective contextual evaluation index (`Track A`)**, not a superior out-of-time forecasting model.

3. **Role-Switching & Baseline-Refit Fragility (`Phase 7.3`):**
   - Under baseline-aware, dynamic-role bootstrap resampling (`DR-BA`), borderline/multi-role players show substantial Top-10 retention sensitivity (e.g., **Kagiso Rabada**: `23.2%` Historical P6.2.3 fixed-role -> `20.7%` baseline-refitted fixed-role -> `5.5%` DR-BA, with `55.9%` role-switch rate).

4. **Competition-Tier Calibration (`Phase 7.5`):**
   - Under the locked historical uniform multiplier (`m_tier = 1.00`), systematic high-pressure residual bias persists between IPL (`+6.08` runs/100b) and Emerging competitions (`-10.37` runs/100b), and paired cross-format correlation is weak (`rho = 0.13–0.16`).

5. **Pressure Construct Scope (`Phase 7.4`):**
   - `Q >= 70.0` measures execution adversity (high required run rate / wicket loss, `6.86%` wicket rate, `18.75` mean Inn2 RRR), which is inversely correlated (`rho = -0.27 / -0.38`) with single-ball win-probability leverage (`|dWP|`).

6. **Platform Coverage Note:**
   - Stage 5 browser verification was executed on Windows Chromium (`120/120` viewport/destination checks, `270/270` profiles, `20` click-sort checks). Linux Chromium was not directly executed in this environment, though CSS containment (`min-width: 0`, `overflow-wrap: anywhere`) and Playwright checks directly address the Linux `364px` timeline finding.
