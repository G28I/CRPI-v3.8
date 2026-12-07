"""
generate_presentation_pptx.py
CRPI v3.8 Phase 6.1 — Generates editable Executive Presentation PPTX.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Generates a 15-slide, 16:9 widescreen, publication-grade PowerPoint deck
with strictly scope-compliant terminology (zero auction/recruitment terms).
"""

import sys
from pathlib import Path
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

OUTPUT_PATH = Path("crpi_v38/outputs/final_submission/CRPI_v3_8_Executive_Presentation.pptx")
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

# RR Colors
COLOR_BLUE = RGBColor(0, 75, 135)     # #004B87
COLOR_PINK = RGBColor(232, 27, 118)   # #E81B76
COLOR_DARK = RGBColor(26, 26, 36)     # #1A1A24
COLOR_MUTED = RGBColor(100, 100, 110)
COLOR_WHITE = RGBColor(255, 255, 255)
COLOR_LIGHT_BG = RGBColor(245, 247, 250)


def create_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank_layout = prs.slide_layouts[6]

    def add_header(slide, title_text, category_text="CRICKET PRESSURE RELIABILITY INTELLIGENCE (CRPI v3.8)"):
        # Header banner
        header_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(1.1))
        tf = header_box.text_frame
        tf.word_wrap = True
        tf.margin_left = tf.margin_top = tf.margin_right = tf.margin_bottom = 0
        
        p_cat = tf.paragraphs[0]
        p_cat.text = category_text.upper()
        p_cat.font.size = Pt(10)
        p_cat.font.bold = True
        p_cat.font.color.rgb = COLOR_PINK
        
        p_title = tf.add_paragraph()
        p_title.text = title_text
        p_title.font.size = Pt(22)
        p_title.font.bold = True
        p_title.font.color.rgb = COLOR_BLUE

    def add_card(slide, left, top, width, height, bg_color=COLOR_LIGHT_BG):
        shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, left, top, width, height)
        shape.fill.solid()
        shape.fill.fore_color.rgb = bg_color
        shape.line.color.rgb = RGBColor(220, 225, 230)
        shape.line.width = Pt(1)
        return shape

    # -------------------------------------------------------------
    # SLIDE 1: Title Slide
    # -------------------------------------------------------------
    s1 = prs.slides.add_slide(blank_layout)
    bg1 = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg1.fill.solid()
    bg1.fill.fore_color.rgb = COLOR_BLUE
    bg1.line.fill.background()

    tb1 = s1.shapes.add_textbox(Inches(1.2), Inches(2.0), Inches(11.0), Inches(3.5))
    tf1 = tb1.text_frame
    tf1.word_wrap = True
    
    p = tf1.paragraphs[0]
    p.text = "CRPI v3.8 — EXECUTIVE PRESENTATION"
    p.font.size = Pt(36)
    p.font.bold = True
    p.font.color.rgb = COLOR_WHITE
    
    p2 = tf1.add_paragraph()
    p2.text = "Cricket Pressure Reliability Intelligence for High-Pressure Performance Evaluation"
    p2.font.size = Pt(20)
    p2.font.color.rgb = COLOR_PINK
    
    p3 = tf1.add_paragraph()
    p3.text = "\nRajasthan Royals | SupeRR Selector Season 2 (Round 1)\nModel C Primary Architecture (kp = 5.0, Hierarchical Baselines, Dynamic Empirical Bayes Shrinkage)\nOfficial Final Release — Signed off by Project Owner | November 2026"
    p3.font.size = Pt(13)
    p3.font.color.rgb = RGBColor(200, 220, 240)

    # -------------------------------------------------------------
    # SLIDE 2: The Core Problem
    # -------------------------------------------------------------
    s2 = prs.slides.add_slide(blank_layout)
    add_header(s2, "The Core Problem: Why Traditional T20 Metrics Fail in Pressure")
    
    add_card(s2, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    tb = s2.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Flaws of Conventional Metrics"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_PINK
    
    points = [
        "Aggregate Strike Rates Lie: A strike rate of 150.0 compiled in dead rubbers is valued identically to 150.0 against elite death bowling in a chase.",
        "Economy Rates Ignore Match State: Conceding 9.00 RPO defending 140 in the powerplay is poor; conceding 9.00 RPO defending 12 in the final over is match-winning.",
        "Sample-Size Neglect: Conventional leaderboards are dominated by small-sample anomalies (e.g. 30 balls at 220 SR) that collapse under regression.",
        "Tactical Role Blindness: Evaluating death bowlers or finishers against team-wide averages penalizes players shouldering the hardest overs."
    ]
    for pt in points:
        p = tf.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(12)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(10)

    add_card(s2, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    tb2 = s2.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "The CRPI Solution"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    sol_points = [
        "Delivery-by-Delivery Context: Measures performance relative to the exact historical expected baseline for that innings, phase, wickets fallen, and pressure state.",
        "Orthogonal Dimensions: Combines Situational Impact (60%), Role Resilience (20%), and Match Repeatability MAD (-20%).",
        "Empirical Bayes Regularization: Shrinks small samples toward tactical role means using independent match count (kp = 5.0).",
        "Dual-Shortlist Transparency: Evaluates pure point estimates alongside 1,000-replicate bootstrap retention probabilities."
    ]
    for pt in sol_points:
        p = tf2.add_paragraph()
        p.text = f"• {pt}"
        p.font.size = Pt(12)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(10)

    # -------------------------------------------------------------
    # SLIDE 3: Architecture Overview
    # -------------------------------------------------------------
    s3 = prs.slides.add_slide(blank_layout)
    add_header(s3, "CRPI v3.8 Architecture: Three Pillars of Pressure Performance")
    
    pillars = [
        ("1. PRESSURE IMPACT RATE (60%)", COLOR_BLUE, [
            "Batting: Runs added per 100 balls faced relative to situational baseline.",
            "Bowling: Runs prevented per 100 eligible direct impact opportunities.",
            "Wicket valuation weight: 3.50 runs.",
            "Direct Bowling Exposure: N_impact = N_legal - N_byes (neutral extras excluded)."
        ]),
        ("2. ROLE RESILIENCE (20%)", COLOR_PINK, [
            "Measures clutch elevation above ordinary baseline.",
            "Batting: Delta strike rate (SR points) vs role peer benchmark.",
            "Bowling: Delta economy rate (runs per over) vs role peer benchmark.",
            "DEC-06 Role Stratification: Non-HP Q < 70 for Finishers/Death Specialists; Q < 30 for others."
        ]),
        ("3. REPEATABILITY MAD (-20%)", COLOR_DARK, [
            "Match-level Median Absolute Deviation of performance rates.",
            "Evaluated across matches with >=5 balls (bat) or >=6 balls (bowl).",
            "Penalizes boom-or-bust volatile performers.",
            "Rewards steady, dependable match-in, match-out contributors."
        ])
    ]
    for i, (p_title, p_col, p_desc) in enumerate(pillars):
        x = Inches(0.8 + i * 4.0)
        add_card(s3, x, Inches(1.8), Inches(3.7), Inches(5.0))
        tb = s3.shapes.add_textbox(x + Inches(0.2), Inches(2.0), Inches(3.3), Inches(4.5))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        p.text = p_title
        p.font.size = Pt(14)
        p.font.bold = True
        p.font.color.rgb = p_col
        p.space_after = Pt(14)
        for desc in p_desc:
            p = tf.add_paragraph()
            p.text = f"• {desc}"
            p.font.size = Pt(11)
            p.font.color.rgb = COLOR_DARK
            p.space_after = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 4: Pressure Quantification
    # -------------------------------------------------------------
    s4 = prs.slides.add_slide(blank_layout)
    add_header(s4, "Match-State Reconstruction & Pressure Quantification (Q >= 70.0)")
    
    add_card(s4, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tb = s4.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(11.1), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Pressure Index Formulation (PI) & Crisis Population Selection"
    p.font.size = Pt(16)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    body_pts = [
        "Chasing Innings Formulation: PI = Leverage * (Required Run Rate / Par Economy) * (10.0 / (Wickets in Hand + 1.0))",
        "Defending Innings Formulation: PI = Leverage * (Projected Score / Par Score) * (Overs Remaining / (Wickets in Hand + 1.0))",
        "High-Pressure Boundary (Q >= 70.0): Deliveries ranked by percentile within competition-season cohorts. Deliveries at or above the 70th percentile represent acute match pressure.",
        "Primary Population Audited Volume (Policy A Standard 20-Over Matches):",
        "  - Total Matches: 826 primary completed matches (shortened rain fixtures quarantined).",
        "  - Total Deliveries: 195,210 balls | Legal Deliveries: 186,934 balls.",
        "  - High-Pressure Deliveries (Q >= 70): 60,219 balls (30.8% of population).",
        "  - High-Pressure Legal Balls: 57,369 balls | Neutral Extras (Byes/Leg-byes): 1,041 balls.",
        "  - Eligible Direct Bowling Impact Opportunities (N_impact): 56,328 deliveries."
    ]
    for pt in body_pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 5: Expected-Performance Modeling & Extras Decoupling
    # -------------------------------------------------------------
    s5 = prs.slides.add_slide(blank_layout)
    add_header(s5, "Expected-Performance Modeling: Decoupling Batting, Bowling & Extras")
    
    add_card(s5, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tb = s5.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(11.1), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    
    p = tf.paragraphs[0]
    p.text = "Hierarchical Lookup Engine with Parent-Mean Smoothing (DEC-02)"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    items = [
        "Decoupled Models: Separate hierarchical lookups for Expected Batter Runs (off bat), Expected Bowler Runs (runs conceded + penalty), and Expected Team Runs.",
        "Hierarchical Fallback (k = 30 smoothing): Cell (Season, Tier, Innings, Phase, Wickets, Pressure) -> Parent (Tier, Phase, Wickets) -> Global (Phase).",
        "Complete Event Attribution Rules:",
        "  • Off-the-Bat Scoring (e.g. 4 runs): Batter credited (+4.0 - E_bat); Bowler debited (E_bowl - 4.0).",
        "  • No-Ball Boundary (4 runs): Batter credited (+4.0 - E_bat); Bowler debited (E_bowl - 5.0) [4 bat + 1 penalty]. No double-counting.",
        "  • Standard Wide (1 run): Bowler debited (E_bowl - 1.0 = -1.0 run debit). Ball excluded from legal denominator.",
        "  • Neutral Extras (Byes / Leg-Byes): Batter evaluated (0.0 - E_bat); Bowler assigned 0.0 direct impact and excluded from N_impact denominator."
    ]
    for it in items:
        p = tf.add_paragraph()
        p.text = it
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 6: Role Resilience & Repeatability MAD
    # -------------------------------------------------------------
    s6 = prs.slides.add_slide(blank_layout)
    add_header(s6, "Role-Adjusted Resilience & Match Repeatability MAD")
    
    add_card(s6, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    tb = s6.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Role-Stratified Resilience (DEC-06)"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_PINK
    
    res_pts = [
        "The Baseline Problem: Finishers and Death Specialists enter when pressure is already high; benchmarking against Q < 30 creates sample extinction.",
        "Approved Solution: Finishers/Death Specialists benchmarked against ordinary non-HP (Q < 70); Top/Middle Order benchmarked against relaxed (Q < 30).",
        "Prior Smoothing: Blends thin individual baselines (<20 balls) with tactical role mean (k = 15.0).",
        "Formula: Resilience = (Metric_HP - Metric_Base) - Role_Mean_Delta."
    ]
    for pt in res_pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    add_card(s6, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    tb2 = s6.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "Match-Level Repeatability MAD"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    mad_pts = [
        "Non-Parametric Stability: Uses Median Absolute Deviation (MAD) of performance rates across qualified matches.",
        "Batting Qualification: Matches with >=5 HP balls.",
        "Bowling Qualification: Matches with >=6 HP balls.",
        "Formula: MAD_i = median(|Rate_m - median(Rate)|).",
        "Separates Dependable Anchors (e.g. Tristan Stubbs MAD 43.69, Sai Kishore MAD 17.74) from Volatile Clustered Performers (e.g. Shashank Singh MAD 102.55)."
    ]
    for pt in mad_pts:
        p = tf2.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 7: Empirical Bayes Shrinkage & Model C Lock
    # -------------------------------------------------------------
    s7 = prs.slides.add_slide(blank_layout)
    add_header(s7, "Model Selection: Why Model C (kp = 5.0) Was Locked as Primary")
    
    add_card(s7, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tb = s7.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(11.1), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Empirical Bayes Shrinkage & The Four-Model Comparison"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    pts = [
        "Shrinkage Formulation: w_i = n_i / (n_i + 5.0), CRPI_shrunk = w_i * CRPI_raw + (1 - w_i) * mu_role. Regresses raw composite scores toward tactical role population mean based on independent match exposure.",
        "Model Comparison Matrix: Evaluated Model A (Raw), Model B (Tier Mult), Model C (Shrinkage), Model D (Tier Mult + Shrinkage).",
        "Decisive Findings for Model C Lock:",
        "  1. Statistical Equivalence: Model C and Model D share rho = 0.99982 and 100% identical Top 10 membership in both disciplines.",
        "  2. Mathematical Flaw in Model D: Applying a tier discount factor (m_tier < 1.0) to negative scores compressed them toward zero, artificially flattering lower-tier underperformers.",
        "  3. Parsimony: Contextual baselines already condition on league tier in Phase 3. Adding heuristic multipliers introduces double-counting risk.",
        "  4. Final Decision: Model C (kp = 5.0, uniform m_tier = 1.00) locked as primary; Model D retained as sensitivity alternative."
    ]
    for pt in pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 8: Dual-Shortlist Framework
    # -------------------------------------------------------------
    s8 = prs.slides.add_slide(blank_layout)
    add_header(s8, "The Dual-Shortlist Framework: Point Estimates vs Reliability Shortlist")
    
    add_card(s8, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    tb = s8.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "OUTPUT A — Point-Estimate Top 10"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_PINK
    
    pts = [
        "Pure Mathematical Ranking: Evaluates raw Model C scores across 2022-2026 primary data.",
        "Answers: 'Who achieved the highest adjusted historical score under the model?'",
        "Includes All 10 Qualified Leaders regardless of sample uncertainty.",
        "Maintains complete algorithmic fidelity without human cherry-picking."
    ]
    for pt in pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(12)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(10)

    add_card(s8, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    tb2 = s8.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "OUTPUT B — Reliability-Qualified Shortlist"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    pts2 = [
        "Uncertainty-Adjusted Evidence: Filters point estimates through 1,000-replicate block bootstrap.",
        "Answers: 'How much statistical confidence should Rajasthan Royals place in this candidate?'",
        "Objective Reliability Tiers:",
        "  • Strong Shortlist Evidence (Retention >=60%, compact CI, robust match count).",
        "  • Moderate Shortlist Evidence (Retention 30-59%, solid median rank <=18).",
        "  • Sample-Sensitive (High retention but wide interval or thin sample <20 matches).",
        "  • Fragile Point Estimate (Retention <25%, median rank displacement >=25 spots)."
    ]
    for pt in pts2:
        p = tf2.add_paragraph()
        p.text = pt
        p.font.size = Pt(12)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(8)

    # -------------------------------------------------------------
    # SLIDE 9: Batting Output A Table
    # -------------------------------------------------------------
    s9 = prs.slides.add_slide(blank_layout)
    add_header(s9, "Batting Output A — Point-Estimate Top 10 (Model C Primary)")
    
    # Table shape
    rows, cols = 11, 7
    left, top, width, height = Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2)
    table_shape = s9.shapes.add_table(rows, cols, left, top, width, height)
    tbl = table_shape.table
    tbl.columns[0].width = Inches(0.8)
    tbl.columns[1].width = Inches(2.6)
    tbl.columns[2].width = Inches(1.8)
    tbl.columns[3].width = Inches(1.3)
    tbl.columns[4].width = Inches(2.0)
    tbl.columns[5].width = Inches(1.8)
    tbl.columns[6].width = Inches(1.4)

    headers = ["Rank", "Player Name", "Tactical Role", "CRPI Score", "Impact (runs/100b)", "Resilience (SR pts)", "Matches / Balls"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER

    data_bat = [
        ("1", "Matthew Wade", "Finisher", "61.30", "+63.20", "+43.16", "16m / 208b"),
        ("2", "Tim David", "Finisher", "59.39", "+53.97", "-3.29", "46m / 520b"),
        ("3", "Naman Dhir", "Top Order", "59.27", "+61.26", "+42.83", "22m / 234b"),
        ("4", "Namboori Tilak Varma", "Middle Order", "58.79", "+38.11", "+46.82", "52m / 873b"),
        ("5", "Tristan Stubbs", "Finisher", "58.07", "+36.78", "+14.46", "42m / 557b"),
        ("6", "Shashank Singh", "Finisher", "57.90", "+58.95", "+24.04", "30m / 376b"),
        ("7", "Suryakumar Yadav", "Middle Order", "57.03", "+37.64", "+0.80", "44m / 578b"),
        ("8", "Ashutosh Sharma", "Finisher", "56.56", "+32.30", "+13.89", "25m / 296b"),
        ("9", "Andre Russell", "Finisher", "56.34", "+42.83", "-7.84", "42m / 502b"),
        ("10", "David Miller", "Middle Order", "56.04", "+26.06", "+32.89", "55m / 652b"),
    ]
    for i, row in enumerate(data_bat):
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10.5)
            p.alignment = PP_ALIGN.CENTER if j in [0, 3, 4, 5, 6] else PP_ALIGN.LEFT
            if i % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(240, 245, 250)

    # -------------------------------------------------------------
    # SLIDE 10: Batting Output B Shortlist
    # -------------------------------------------------------------
    s10 = prs.slides.add_slide(blank_layout)
    add_header(s10, "Batting Output B — Reliability-Qualified Evidence Shortlist")
    
    rows, cols = 11, 7
    table_shape = s10.shapes.add_table(rows, cols, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.1)
    tbl.columns[1].width = Inches(2.2)
    tbl.columns[2].width = Inches(1.0)
    tbl.columns[3].width = Inches(1.1)
    tbl.columns[4].width = Inches(1.6)
    tbl.columns[5].width = Inches(1.1)
    tbl.columns[6].width = Inches(2.6)

    headers = ["Reliability Tier", "Player Name", "Point Rank", "Median", "90% Rank CI", "Retention", "Key Analytical Caveat"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER

    data_b_bat = [
        ("Moderate Evidence", "Naman Dhir", "#3", "6.0", "[1.0, 37.1]", "69.4%", "Compact interval; 22m (<25 strict threshold for Strong)."),
        ("Moderate Evidence", "Tilak Varma", "#4", "11.0", "[2.0, 32.0]", "48.5%", "Core spine anchor; 873 balls cushion variance."),
        ("Moderate Evidence", "Tim David", "#2", "15.0", "[2.0, 64.0]", "38.9%", "Boundary threat; slight resilience drag (-3.29)."),
        ("Moderate Evidence", "Shashank Singh", "#6", "15.0", "[1.0, 61.0]", "38.9%", "High match dispersion (MAD 102.55); feast/famine."),
        ("Moderate Evidence", "Tristan Stubbs", "#5", "17.0", "[3.0, 59.0]", "32.3%", "Elite consistency (MAD 43.69); reliable finisher."),
        ("Sample-Sensitive", "Matthew Wade", "#1", "5.0", "[1.0, 127.0]", "76.9%", "100% in bilateral T20Is (0 in 2022 T20 WC, 0 in IPL); wide tail."),
        ("Fragile Estimate", "Suryakumar Yadav", "#7", "23.0", "[5.0, 64.1]", "16.0%", "Clustered in talent shoulder; negative crisis delta."),
        ("Fragile Estimate", "Ashutosh Sharma", "#8", "34.0", "[6.0, 92.0]", "12.8%", "Thin sample size (25m); high rank dispersion."),
        ("Fragile Estimate", "Andre Russell", "#9", "30.0", "[3.0, 96.0]", "21.4%", "Boundary reliant; negative resilience (-7.84)."),
        ("Fragile Estimate", "David Miller", "#10", "26.0", "[6.0, 73.1]", "14.7%", "2022 title campaign was primary rating anchor."),
    ]
    for i, row in enumerate(data_b_bat):
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            p.alignment = PP_ALIGN.CENTER if j in [2, 3, 4, 5] else PP_ALIGN.LEFT
            if i % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(240, 245, 250)

    # -------------------------------------------------------------
    # SLIDE 11: Bowling Output A Table
    # -------------------------------------------------------------
    s11 = prs.slides.add_slide(blank_layout)
    add_header(s11, "Bowling Output A — Point-Estimate Top 10 (Model C Primary)")
    
    rows, cols = 11, 7
    table_shape = s11.shapes.add_table(rows, cols, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(0.8)
    tbl.columns[1].width = Inches(2.4)
    tbl.columns[2].width = Inches(2.0)
    tbl.columns[3].width = Inches(1.3)
    tbl.columns[4].width = Inches(2.0)
    tbl.columns[5].width = Inches(1.8)
    tbl.columns[6].width = Inches(1.4)

    headers = ["Rank", "Player Name", "Tactical Role", "CRPI Score", "Impact (runs/100b)", "Resilience (RPO)", "Matches / Balls"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(11)
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER

    data_bowl = [
        ("1", "Sai Kishore", "Middle Specialist", "61.91", "+58.31", "+2.71", "13m / 166b"),
        ("2", "Akeal Hosein", "Multi-Phase", "60.53", "+49.90", "+2.35", "33m / 276b"),
        ("3", "Abrar Ahmed", "Middle Specialist", "60.28", "+61.03", "+2.17", "26m / 308b"),
        ("4", "Sunil Narine", "Middle Specialist", "59.25", "+41.54", "+2.33", "34m / 448b"),
        ("5", "Mohammad Nawaz", "Middle Specialist", "58.78", "+50.04", "+1.35", "23m / 253b"),
        ("6", "Sufiyan Muqeem", "Middle Specialist", "58.54", "+57.25", "+0.30", "16m / 232b"),
        ("7", "Mahedi Hasan", "Multi-Phase", "57.83", "+22.42", "+1.93", "25m / 233b"),
        ("8", "Kagiso Rabada", "Powerplay Specialist", "57.74", "+4.58", "+1.16", "42m / 350b"),
        ("9", "Jamie Overton", "Middle Specialist", "57.54", "+27.73", "+3.99", "18m / 239b"),
        ("10", "Mohit Sharma", "Death Specialist", "56.67", "+26.56", "+1.05", "24m / 292b"),
    ]
    for i, row in enumerate(data_bowl):
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(10.5)
            p.alignment = PP_ALIGN.CENTER if j in [0, 3, 4, 5, 6] else PP_ALIGN.LEFT
            if i % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(240, 245, 250)

    # -------------------------------------------------------------
    # SLIDE 12: Bowling Output B Shortlist
    # -------------------------------------------------------------
    s12 = prs.slides.add_slide(blank_layout)
    add_header(s12, "Bowling Output B — Reliability-Qualified Evidence Shortlist")
    
    rows, cols = 11, 7
    table_shape = s12.shapes.add_table(rows, cols, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tbl = table_shape.table
    tbl.columns[0].width = Inches(2.1)
    tbl.columns[1].width = Inches(2.2)
    tbl.columns[2].width = Inches(1.0)
    tbl.columns[3].width = Inches(1.1)
    tbl.columns[4].width = Inches(1.6)
    tbl.columns[5].width = Inches(1.1)
    tbl.columns[6].width = Inches(2.6)

    headers = ["Reliability Tier", "Player Name", "Point Rank", "Median", "90% Rank CI", "Retention", "Key Analytical Caveat"]
    for j, h in enumerate(headers):
        cell = tbl.cell(0, j)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = COLOR_BLUE
        p = cell.text_frame.paragraphs[0]
        p.font.bold = True
        p.font.size = Pt(10.5)
        p.font.color.rgb = COLOR_WHITE
        p.alignment = PP_ALIGN.CENTER

    data_b_bowl = [
        ("Strong Evidence", "Abrar Ahmed", "#3", "5.0", "[1.0, 17.0]", "85.0%", "Most robust rank evidence; elite middle choke."),
        ("Strong Evidence", "Sunil Narine", "#4", "8.0", "[2.0, 23.0]", "62.7%", "Premier control anchor; 448 IPL crisis balls."),
        ("Strong Evidence", "Akeal Hosein", "#2", "7.0", "[1.0, 32.0]", "66.9%", "Multi-phase spinner; 0 byes conceded in crisis."),
        ("Moderate Evidence", "Mohammad Nawaz", "#5", "10.0", "[1.0, 56.0]", "52.7%", "Dependable middle choke; solid median rank #10."),
        ("Moderate Evidence", "Jamie Overton", "#9", "11.0", "[2.0, 55.1]", "46.8%", "Highest bowling resilience (+3.99 RPO); enforcer."),
        ("Moderate Evidence", "Mahedi Hasan", "#7", "16.0", "[4.0, 50.0]", "30.6%", "Economical multi-phase option; low MAD (43.02)."),
        ("Sample-Sensitive", "Sai Kishore", "#1", "4.0", "[1.0, 145.0]", "75.9%", "Thin sample tail: 13 matches (166 balls)."),
        ("Sample-Sensitive", "Sufiyan Muqeem", "#6", "10.0", "[1.0, 106.2]", "51.4%", "High raw impact (+57.25); wide CI across 16m."),
        ("Fragile Estimate", "Mohit Sharma", "#10", "26.0", "[4.0, 98.0]", "19.3%", "Death-phase volatility; wide interval [4, 98]."),
        ("Fragile Estimate", "Kagiso Rabada", "#8", "45.0", "[11.0, 107.0]", "4.4%", "Tactical phase shift; median #45, #10 under phase matching."),
    ]
    for i, row in enumerate(data_b_bowl):
        for j, val in enumerate(row):
            cell = tbl.cell(i + 1, j)
            cell.text = val
            p = cell.text_frame.paragraphs[0]
            p.font.size = Pt(9.5)
            p.alignment = PP_ALIGN.CENTER if j in [2, 3, 4, 5] else PP_ALIGN.LEFT
            if i % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = RGBColor(240, 245, 250)

    # -------------------------------------------------------------
    # SLIDE 13: Bootstrap Case Studies (Abrar vs Rabada)
    # -------------------------------------------------------------
    s13 = prs.slides.add_slide(blank_layout)
    add_header(s13, "Bootstrap Uncertainty Case Studies: Abrar Ahmed vs Kagiso Rabada")
    
    add_card(s13, Inches(0.8), Inches(1.6), Inches(5.6), Inches(5.2))
    tb = s13.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(5.0), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Case Study 1: Abrar Ahmed (Strong Evidence)"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    pts = [
        "Point Rank: #3 (CRPI Score: 60.28).",
        "Bootstrap Median Rank: #5.0 | Top-10 Retention: 85.0%.",
        "90% Confidence Interval: [1.0, 17.0] (Width: 16 ranks).",
        "Statistical Profile: Outstanding middle-overs choke. Concedes only 6.18 RPO in high pressure while taking 23 wickets in 308 balls.",
        "Analytical Conclusion: The single most statistically robust bowler in the global population under resampling."
    ]
    for pt in pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(8)

    add_card(s13, Inches(6.8), Inches(1.6), Inches(5.7), Inches(5.2))
    tb2 = s13.shapes.add_textbox(Inches(7.1), Inches(1.8), Inches(5.1), Inches(4.8))
    tf2 = tb2.text_frame
    tf2.word_wrap = True
    p = tf2.paragraphs[0]
    p.text = "Case Study 2: Kagiso Rabada (Fragile Estimate)"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_PINK
    
    pts2 = [
        "Point Rank: #8 (CRPI Score: 57.74).",
        "Bootstrap Median Rank: #45.0 | Top-10 Retention: 4.4%.",
        "90% Confidence Interval: [11.0, 107.0] (Width: 96 ranks).",
        "The Technical Mechanism: Classified as Powerplay Specialist (56.8% career balls in PP). In high pressure, however, 85.8% of deliveries occurred in Death/Middle overs.",
        "Benchmarked against ~7.2 RPO powerplay economy, inflating delta economy in point estimates. Under resampling, this artifact collapsed.",
        "Analytical Conclusion: Cannot be evaluated as a top-tier clutch bowler without explicit disclosure of phase shift."
    ]
    for pt in pts2:
        p = tf2.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 14: Temporal Stability & Robustness
    # -------------------------------------------------------------
    s14 = prs.slides.add_slide(blank_layout)
    add_header(s14, "Temporal Stability, Scoring Inflation Drift & Robustness")
    
    add_card(s14, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tb = s14.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(11.1), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Out-of-Time Backtesting & Multi-Season Signal Extraction"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_BLUE
    
    pts = [
        "Single-Season Noise: Evaluating models trained on 2022-2024 against 2025 alone yields rho = +0.15 (batting) and rho = +0.03 (bowling). In 2026 alone, rho = -0.16 (batting) and rho = +0.01 (bowling).",
        "Explanation: A single T20 season provides only 20 to 45 pressure balls per player. At this micro-sample scale, binomial event noise completely dominates player ranks.",
        "Cumulative Multi-Season Signal: Expanding-window evaluations demonstrate robust multi-season stability:",
        "  • 2022-2024 vs 2022-2025: rho = 0.8665 (Batting), rho = 0.8556 (Bowling).",
        "  • 2022-2025 vs 2022-2026: rho = 0.8862 (Batting), rho = 0.9295 (Bowling).",
        "  • Confirms CRPI successfully extracts underlying pressure skill once multi-year samples accumulate.",
        "Scoring Inflation Drift: Residuals drift from -0.001 in 2022 to +0.107 in 2026 runs/ball due to modern T20 boundary acceleration. Season-conditioned lookups absorb this drift cleanly."
    ]
    for pt in pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    # -------------------------------------------------------------
    # SLIDE 15: Critical Strategic Limitations & Recommendations
    # -------------------------------------------------------------
    s15 = prs.slides.add_slide(blank_layout)
    add_header(s15, "Critical Strategic Limitations & Analytical Conclusions")
    
    add_card(s15, Inches(0.8), Inches(1.6), Inches(11.7), Inches(5.2))
    tb = s15.shapes.add_textbox(Inches(1.1), Inches(1.8), Inches(11.1), Inches(4.8))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = "Analytical Governance Disclosures & Strategic Recommendations"
    p.font.size = Pt(15)
    p.font.bold = True
    p.font.color.rgb = COLOR_PINK
    
    pts = [
        "1. Historical Measure, Not Deterministic Projection: CRPI v3.8 evaluates historical delivery-by-delivery reliability under pressure (2022-2026). It is not an unconditional guarantee of future outcomes.",
        "2. Talent Density Shoulder: Batters ranked #7 through #20 are packed into a narrow 1.87-point score corridor. Substantial rank churn in this cohort is expected under resampling.",
        "3. Tactical Role Specialization: Never deploy a middle-overs control spinner (e.g. Sunil Narine, Abrar Ahmed) as a primary death bowler based solely on an aggregate CRPI rating.",
        "4. Primary Batting Analytical Anchor: Namboori Tilak Varma (#4, Score 58.79) represents the most dependable multi-year domestic spine anchor in the pool (873 pressure balls, 52 matches, 48.5% retention).",
        "5. Primary Bowling Analytical Anchor: Abrar Ahmed (#3, Score 60.28) represents the highest-confidence bowling candidate across the global population (85.0% retention, median rank #5.0, [1, 17] CI).",
        "6. Analytical Caution: Do not over-index on Kagiso Rabada (#8) or Matthew Wade (#1) without pricing in their substantial bootstrap rank volatility."
    ]
    for pt in pts:
        p = tf.add_paragraph()
        p.text = pt
        p.font.size = Pt(11.5)
        p.font.color.rgb = COLOR_DARK
        p.space_after = Pt(6)

    prs.save(OUTPUT_PATH)
    print(f"Saved editable PowerPoint presentation to: {OUTPUT_PATH}")


if __name__ == "__main__":
    create_deck()
