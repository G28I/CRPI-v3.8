# MODEL_SELECTION_DECISION_REGISTER.md — Promotion vs Rejection Criteria (Phase 7.6)

**Stage:** Phase 7.6 — Quantitative Model Selection Governance

| Candidate Framework | Track / Intended Purpose | Empirical Performance Summary | Decision Status | Governing Rationale |
|---|---|---|---|---|
| **Model C (`kp=5.0, m=1.00, 60/20/20`)** | **Track A Retrospective Evaluator** | Verified to `7.11e-15`; clean-room `rho=0.32–0.48` vs raw box stats | **RETAINED & LOCKED** | Authoritative historical RR competition benchmark for retrospective clutch reliability. |
| **Role-Mean Prior (Constant Baseline)** | Track B Null Benchmark | $\rho = -0.116\text{ to }+0.227$ across folds; unstable | **BENCHMARK ONLY** | Null baseline proving skill ranking beyond positional prior alone. |
| **Heavy Empirical Bayes (`k=300 balls`, All-Delivery Baseline)** | **Track B Companion Prior** | `+0.178` (`2025` Bat All), `+0.216` (`2025` Bowl All), `+0.187` (`2026` Bowl All) | **PROMOTED AS TRACK B PROSPECTIVE PRIOR** | Lowest variance/complexity trade-off without overfitted ML weights; transparent Bayes weighting. |
| **L1/L2 Regularized Linear (`Ridge alpha=500`, `Lasso alpha=1.0`)** | Track B Multi-Feature Linear | `+0.270/+0.305` (`2025` Bowl All), `+0.218/+0.219` (`2026` Bat All) | **APPROVED ANALYST EXPERIMENTAL BENCHMARK** | Useful prospective complement when conditioned on multi-season full-delivery stats + HP splits. |
| **Shallow Gradient Boosting (`GBR depth=2, n=40`)** | Experimental Non-Linear ML | Worse MAE & weaker OOT $\rho$ (`-0.065` Bat `2026`, `0.041` Bat `2025`) | **REJECTED** | Overfits ~100-player noisy T20 panels; fails parsimony and generalization criteria. |
