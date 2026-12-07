# SHRINKAGE_METHODOLOGY_REVIEW.md — Variance-Ratio Empirical Bayes vs Fixed `kp = 5.0`

**Stage:** Phase 7.4 — Shrinkage Methodology Audit  
**Backing Data:** [empirical_bayes_variance_ratio_review.csv](file:///c:/Users/ramak/OneDrive/Desktop/rr_auction/crpi_v38/outputs/phase_7/sensitivity/empirical_bayes_variance_ratio_review.csv)

---

## 1. Variance-Components Audit

Model C uses an intuitive fixed match shrinkage prior $w_m = \frac{m}{m + k_p}$ with $k_p = 5.0$ high-pressure matches toward the player's role peer mean. Under classical Empirical Bayes random-effects theory, the MSE-optimal shrinkage parameter on raw per-match performance equals the ratio of **within-player match-to-match noise variance** ($\hat{\sigma}^2_{\text{within}}$) to **true between-player skill variance** ($\hat{\tau}^2_{\text{between}} = \text{Var}_{\text{obs}} - \hat{\sigma}^2_{\text{within}} / \bar{m}$):

$$k_{p,\text{EB}} = \frac{\hat{\sigma}^2_{\text{within}}}{\hat{\tau}^2_{\text{between}}}$$

Directly estimating both variance components across qualified players (`hp_balls >= 5` bat / `6` bowl per match) yields:

| Discipline | Median Within-Player Match Var ($\hat{\sigma}^2$) | Observed Between-Player Var | Estimated True Skill Var ($\hat{\tau}^2$) | Data-Implied $k_{p,\text{EB}}$ | Locked Model C $k_p$ | Spearman $\rho$ (EB vs Model C) | Top-10 Overlap (EB vs Model C) |
|---|---:|---:|---:|---:|---:|---:|---:|
| **Batting** (`n=129`) | 8,601.21 | 851.99 | 544.80 | **15.79** | 5.0 | 0.99702 | **10 / 10** |
| **Bowling** (`n=141`) | 12,228.64 | 663.74 | 229.31 | **53.33** | 5.0 | 0.99229 | **8 / 10** |

---

## 2. Practical Consequences for Franchise Decision-Makers

1. **Why Match-Level T20 Pressure Variance Is Huge:** Individual T20 high-pressure innings or 1–2 over death spells exhibit median match-to-match impact variance of `8,601` (batting) and `12,229` (bowling) runs-per-100-balls squared — roughly **16x to 53x larger** than true persistent skill separation (`545` / `229`).
2. **Retrospective vs Prospective Divergence:**
   - Using $k_p = 5.0$ gives a `13`-match bowler $72.2\%$ weight on their observed record and a `16`-match batter $76.2\%$ weight. Under pure MSE-optimal Empirical Bayes ($k_{p,\text{EB}} = 53.33$ bowling / $15.79$ batting), a `13`-match bowler receives only $19.6\%$ weight!
   - Replacing $k_p = 5.0$ with Empirical Bayes $k_{p,\text{EB}}$ leaves global rank order very tight ($\rho = 0.997$ batting, $\rho = 0.992$ bowling), preserving all `10/10` batters while rotating **`2/10` low-match bowlers** out of the Top 10 toward larger-sample anchors (`30–54` matches).
3. **Reconciliation with Model C Lock & Phase 7.6 Forecasting:**
   - **`kp = 5.0` remains locked** for Competition Model C so genuine short-sample breakout performers meeting `>= 120b / >= 10m` are fairly visible alongside `High/Moderate Reliability` caveats.
   - **Prospective next-season forecasting (Phase 7.6)** directly confirms this variance-ratio diagnosis: heavy Empirical Bayes shrinkage (`k=300 balls`) beats lightly shrunk historical CRPI (`kp = 5.0`) out-of-time precisely because T20 match noise dominates small samples.
