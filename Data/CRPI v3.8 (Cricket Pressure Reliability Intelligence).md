CRPI v3.8 — Final Master Plan

Rajasthan Royals | SupeRR Selector Season 2

Final methodology specification

Ready for implementation

We have enough theoretical discussion. This is the version we will execute. Further changes will only be made if actual data validation reveals a material problem.

I've consolidated the previous decisions and resolved the latest three mathematical issues. There are four execution stages, two independent ranking engines and one common validation framework.

CRPI v3.8 – Master Execution Plan

Cricket Pressure Reliability Intelligence

SupeRR Selector Season 2 | Rajasthan Royals

Project Objective
Identify and rank:

The ten most reliable batters under pressure.
The ten most reliable bowlers under pressure.
The analysis will use Rajasthan Royals' proprietary ball-by-ball dataset covering IPL, T20 International and emerging T20 competitions.

The primary objective is to measure how effectively players perform when match conditions become difficult, how their performance changes relative to appropriate role benchmarks, and whether their contributions are repeatable across matches.

The final recommendations must be transparent, statistically defensible, reproducible and understandable to professional cricket analysts.

2. Core Analytical Philosophy

Our methodology is built around three questions:

Pressure Impact: How much does the player contribute in difficult situations compared with what would normally be expected?

Pressure Resilience: Does the player maintain or improve their performance when pressure increases, compared with other players performing the same role?

Repeatability: Does the player deliver consistently across separate matches, rather than relying on isolated exceptional performances?

These three dimensions form the Cricket Pressure Reliability Index (CRPI).

3. Dataset and Competition Coverage

The supplied data contains:

200,999 delivery records.
883 match metadata records.
867 matches with ball-by-ball data.
Approximately 958 unique players appearing as batter or bowler.
The four main competition sources:

IPL 2022–2026.
T20 International 2022–2026.
Men's T20 Emerging Teams Asia Cup 2024.
Asia Cup Rising Stars 2025.
Both emerging competitions will be included as supplementary talent-discovery and pressure-performance sources.

Their smaller sample sizes and competition differences will be explicitly accounted for.

We will examine players who participate in both emerging competitions to investigate repeatability across tournaments.

We will not assume that emerging-tournament participants are necessarily young, because birth dates are not provided in the supplied dataset.

4. Final Technical Architecture: Four Execution Stages

All calculations will be implemented through four modular Python stages.

Stage 01 – ETL and State Engine

File: 01_etl_state.py

Responsibilities:

Import and validate the original seven files.
Check missing values and duplicates.
Validate player and competition IDs.
Reconstruct reliable innings score trajectories.
Validate extras and legal-delivery logic.
Correct dismissal attribution.
Identify DLS and shortened matches.
Establish the 2022 reference burn-in.
Establish chronological match ordering.
Classify batting and bowling roles.
Create the master delivery-state dataset.
Output: master_state_df.

Acceptance requirement: Every retained delivery must have a reliable player identity, competition identity and relevant pre-delivery match state.

Stage 02 – Baselines and Pressure Engine

File: 02_baselines_pressure.py

Responsibilities:

Calculate dynamic first-innings par projections.
Calculate second-innings chase difficulty.
Build separate batting and bowling pressure indices.
Normalise pressure within innings cohorts using percentiles.
Construct phase-dependent wicket-resource matrices.
Build hierarchical expected-performance lookup tables.
Apply fixed MVP smoothing.
Generate expected batting and bowling performance.
Output: pressure_baseline_df.

Acceptance requirement: Pressure and expected-performance reference values must use historically permissible information.

Stage 03 – CRPI Calculator

File: 03_crpi_calculator.py

Responsibilities:

Calculate pressure batting impact.
Calculate pressure bowling impact.
Calculate role-relative resilience.
Calculate match-level repeatability.
Measure MAD.
Standardise scoring components.
Apply the MAD directional inversion.
Apply one sample-size confidence adjustment.
Produce separate batting and bowling rankings.
Calculate supplementary all-rounder intelligence.
Output: raw_rankings_df.

Acceptance requirement: All components must have consistent scales and directions.

Stage 04 – Validation and Output

File: 04_validation_output.py

Responsibilities:

Temporal backtesting.
Pressure threshold sensitivity.
Lookup smoothing sensitivity.
Wicket-resource band sensitivity.
Weight sensitivity.
Match-level bootstrap.
Competition sensitivity.
Red-Team analysis.
Generate final ranking CSV files.
Generate player evidence cards.
Generate charts and report assets.
Output:

batter_rankings.csv
bowler_rankings.csv
player_profiles/
validation_results/
charts/
Final methodology report.
Supporting functions will be maintained in modular Python files under src/. We will avoid duplicated calculations and unnecessary notebook-to-notebook CSV transfers.

5. Data Integrity and Exclusion Rules

The first implementation task is data validation.

5.1 Extras

Validate the relationship between:

runs
extras_type
extras1_runs
extras_2_runs
Do not interpret category codes as actual extra-run quantities.

5.2 Legal deliveries

Correctly account for:

Wides.
No-balls.
Legal deliveries.
Byes.
Leg-byes.
Penalty runs.
5.3 Wickets

Use the actual dismissed-player identifier.

Distinguish bowler-credited wickets from run-outs and other dismissals not credited to the bowler.

5.4 Match exclusions

Exclude from the primary analytical population:

Matches where either innings was scheduled for fewer than 18 overs.
Matches using DLS or revised targets.
Matches whose relevant scoring conditions cannot be reliably reconstructed.
Verify whether revised-over fields are stored in overs or balls before applying automated filters.

Maintain a separate exclusion ledger documenting each match and reason.

Use the least destructive exclusion policy: an unreliable delivery or innings should not automatically invalidate unrelated player statistics.

Super Overs will be excluded from primary rankings and retained for optional supplementary analysis.

6. Historical Reference and Chronological Integrity

All reference calculations must respect historical availability.

6.1 2022 Burn-in

Use the complete 2022 season as the initial reference calibration year for:

Competition scoring distributions.
Venue par references.
Expected-performance baselines.
Pressure distributions.
Role benchmarks.
2022 is explicitly treated as an in-sample calibration exception.

We will produce a sensitivity ranking excluding 2022 player-performance evidence to test whether the final shortlist depends excessively on this exception.

6.2 2023–2026

Use a strict expanding historical window.

For any match after 2022:

Venue references use earlier matches only.
Competition references use earlier matches only.
Lookup baselines use earlier eligible deliveries only.
Pressure percentiles use earlier match situations only.
Standardisation references use the appropriate historically available population.
No future match information may enter an earlier match's evaluation.

7. Pressure Detection Engine

Use separate raw pressure calculations for first and second innings.

7.1 First-innings pressure

Use a dynamic par projection.

Estimate expected final score using historical:

Competition scoring.
Venue scoring where adequately supported.
Current score.
Overs remaining.
Phase.
Wickets lost.
Wicket-resource state.
Calculate:

Projected Final Score = Current Score + Expected Remaining Runs.

Par Deficit = Historical Par Score − Projected Final Score.

Combine the par deficit with wicket scarcity and remaining opportunity to determine first-innings task difficulty.

7.2 Second-innings pressure

Calculate:

Runs required.
Balls remaining.
Required run rate.
Expected achievable scoring rate.
Wickets remaining.
Remaining batting resources.
Evaluate how difficult the chase is using the scoring demand relative to historically achievable scoring under comparable conditions.

7.3 Pressure normalisation

Never directly compare a raw par deficit with a raw required-run-rate difference.

Calculate first-innings and second-innings pressure independently.

Convert each into a historical percentile on a common 0–100 presentation scale.

Pressure percentiles must be chronologically valid and must not automatically classify every knockout delivery as high pressure.

8. Expected-Performance Lookup Engine

Do not start with CatBoost or LightGBM.

The initial model will use transparent hierarchical lookup tables.

8.1 Wicket-resource matrix

PhaseNormal / StrongWarningCriticalPowerplay0–123+Middle overs0–23–45+Death overs0–45–67+

For shortened innings, use the applicable official phase allocation only if the match is included in supplementary analysis. Do not use conventional 20-over pacing baselines for shortened matches.

8.2 Hierarchical reference tables

Use:

Broad T20 phase baseline.
Competition and phase baseline.
Competition, innings and phase baseline.
Competition, innings, phase and resource-state baseline.
Use parent-mean smoothing for insufficiently populated groups.

8.3 Fixed MVP smoothing constant

The lookup engine will use:

k = 30 deliveries.

Expected Value = (n × Local Mean + 30 × Parent Mean) / (n + 30).

This is a fixed initial heuristic, not an optimised parameter.

We will test k = 15, 30 and 60 after the initial pipeline works.

We will also check independent match coverage so that one match with many deliveries does not create a false impression of a reliable reference population.

9. CRPI Scoring

The three components must be standardised before applying weights.

9.1 Batting CRPI

Pressure Impact: 60%.
Role-relative Resilience: 20%.
Match Repeatability: 20%.
9.2 Bowling CRPI

Pressure-adjusted Bowling Impact: 60%.
Role-relative Resilience: 20%.
Match Repeatability: 20%.
9.3 Standardised calculation

Z-impact = (Impact − Population Mean) / Population Standard Deviation.

Z-resilience = (Resilience − Population Mean) / Population Standard Deviation.

Z-MAD = (MAD − Population Mean) / Population Standard Deviation.

Final raw CRPI:

CRPI = 0.6 × Z-impact + 0.2 × Z-resilience − 0.2 × Z-MAD.

Higher pressure impact and resilience are favourable. Lower dispersion, represented by MAD, is favourable.

All standardisation populations must be appropriate for discipline and role, with sufficient sample evidence and chronological restrictions.

The primary ranking must be placed on a defensible common comparison scale across competitions. Competition-specific Z-scores must not be pooled blindly.

10. Repeatability and Sample-Size Confidence

These two mechanisms must remain separate.

Repeatability

Calculate pressure impact for each independent match.

Measure its dispersion using Median Absolute Deviation (MAD).

Lower MAD indicates greater consistency.

MAD measures variance only. It does not directly penalise the player for having fewer matches.

Where player observations are insufficient to estimate dispersion, use a role-population reference and flag low confidence instead of treating a one-match MAD of zero as perfect consistency.

Sample-Size Confidence Adjustment

Apply one adjustment to the raw CRPI score:

Weight = n / (n + k_p).

Adjusted CRPI = Weight × Player Raw CRPI + (1 − Weight) × Role-Population CRPI.

Here:

n = independent pressure matches.
k_p = documented player-volume shrinkage parameter.
This is separate from lookup smoothing k = 30.

The parameter will be established through the training population and sensitivity-tested.

Do not apply a second volume penalty inside repeatability.

11. Role-Adjusted Resilience

Compare each player against similar players performing similar tasks.

Examples:

Openers against openers.
Finishers against finishers.
Middle-order batters against middle-order batters.
Powerplay bowlers against powerplay bowlers.
Death specialists against death specialists.
For each role, assess how much performance changes from ordinary situations to pressure situations.

A death bowler must not be compared with a powerplay bowler merely because they face different circumstances.

If within-player ordinary-pressure exposure is insufficient, use a suitable role-population benchmark and reduce confidence.

Never invent a player-specific ordinary baseline.

12. All-Rounder Intelligence

All-rounders will be categorised as:

Batting all-rounders.
Bowling all-rounders.
Balanced all-rounders.
The raw batting-average-minus-bowling-average differential is retired.

Instead:

Calculate Batting CRPI independently.
Calculate Bowling CRPI independently.
Calculate opportunity and evidence confidence separately.
Use role- and competition-specific standardized contribution scores for supplementary combined analysis.
Supplementary ARI:

ARI = (Batting Z-score + Bowling Z-score) / 2.

Use only when evidence is sufficient in both disciplines and when the reference populations are meaningfully comparable.

For players participating in multiple competition families, calculate discipline-specific standardized scores with capped weights based on relevant pressure opportunities:

Batting: pressure balls faced and separate pressure matches.
Bowling: legal pressure deliveries bowled and separate pressure matches.
Do not combine insufficient evidence into a misleading score.

All-rounder status gives no automatic bonus or penalty in either required ranking.

13. Emerging Competition Analysis

Include both emerging competitions.

Actions:

Build competition-aware reference tables.
Evaluate players independently.
Adjust for limited sample evidence.
Investigate the players appearing in both tournaments.
Examine cross-tournament pressure consistency.
Compare with relevant IPL and T20I evidence.
Test rankings with and without emerging competition information.
If the emerging competitions cannot be reliably calibrated to a common performance scale, preserve them as supplementary evidence and do not allow a local emerging-tournament Z-score to dominate the overall ranking.

14. Validation

Validation is mandatory.

Use temporal validation:

2022: Reference burn-in.
2023–2024: Development and expanding-history evaluation.
2025: Out-of-time validation.
2026: Out-of-time evaluation.
Use match-level splits rather than random delivery-level splits.

Test:

Chronological leakage.
Pressure threshold sensitivity.
Lookup smoothing sensitivity.
Wicket-band sensitivity.
CRPI weight sensitivity.
Emerging competition inclusion/exclusion.
2022 burn-in inclusion/exclusion.
Player sample confidence.
Ranking stability using match-level bootstrap.
Do not accept a sophisticated model simply because its output looks better.

15. Red-Team Assessment

For every top-ten player, document:

Strongest supporting evidence.
Strongest contradictory evidence.
Number of independent pressure matches.
Match-to-match consistency.
Competition coverage.
Role and phase limitations.
Sample confidence.
Ranking stability.
For batters, investigate failures against different bowling types, collapses and acceleration requirements.

For bowlers, investigate runs conceded, credited wickets, phase difficulty, boundary prevention and repeated pressure performance.

16. Final Deliverables

The final submission will contain:

Deliverable A: Top 10 pressure-performing batters, ordered from 1 to 10.

Deliverable B: Top 10 pressure-performing bowlers, ordered from 1 to 10.

Deliverable C: A professional methodology report of approximately 14 pages.

Deliverable D: Reproducible analytical code and player-level evidence tables.

An interactive dashboard is optional and must not delay the required submission.

The report will include:

Executive summary.
Problem interpretation and dataset coverage.
Data-quality audit.
Pressure definition.
First-innings methodology.
Second-innings methodology.
Expected-performance reference system.
CRPI scoring and reliability.
Emerging competition analysis.
Top 10 batters.
Top 10 bowlers.
Player-level case studies.
Validation and limitations.
Conclusion and reproducibility.
17. Final Acceptance Criteria

Before submission, verify:

Original RR files remain unchanged.
Match states are sufficiently reliable.
DLS and shortened matches are excluded from primary analysis.
Chronological restrictions are enforced.
First and second innings are separately calibrated.
Lookup groups are sufficiently populated or smoothed.
MAD is directionally inverted.
Repeatability and sample volume are separated.
All-rounders are evaluated independently in both disciplines.
Emerging competition data is handled transparently.
Final rankings survive reasonable sensitivity testing.
Every selected player has a documented evidence profile.
Unstop dropdown selections match the report.
18. Execution Priority

The order of work is fixed:

Stage 1: Complete ETL, score reconstruction and the 2022 reference dataset.

Stage 2: Build dynamic par, pressure classification and hierarchical expected-performance lookups.

Stage 3: Calculate impact, resilience, repeatability, confidence and CRPI rankings.

Stage 4: Validate, challenge, finalise and submit the two rankings with the methodology report.

No new major model feature will be added unless actual data inspection identifies a material analytical problem.

Final Project Commitment

CRPI v3.8 is designed to identify players who deliver meaningful, repeatable contributions when cricket matches become difficult.

Our priority is not maximum algorithmic complexity.

Our priority is accurate match context, appropriate role comparisons, reliable performance measurement, defensible rankings and clear communication.

Final objective: Ten pressure-performing batters and ten pressure-performing bowlers, supported by an analytical methodology that can be independently understood and challenged.

The final decisions I want to make explicit

There are three safeguards that matter more than the version number:

Cross-competition fairness: Competition-specific Z-scores cannot simply be pooled. We must calibrate to a common scale or retain emerging-tournament evidence as supplementary.
2022 burn-in transparency: The complete 2022 reference period is an acknowledged in-sample exception. We will test the final rankings without 2022 evidence.
No double penalty: MAD measures consistency; sample shrinkage measures evidence volume. A player must not be penalised twice for limited appearances.
Final plan established