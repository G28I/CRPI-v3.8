"""
render_report_pdf.py
CRPI v3.8 — Publication-Grade HTML and PDF Report Generator with Native MathML Rendering.
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Converts the master methodology report into publication-grade styled HTML with:
- Full mathematical typesetting: all LaTeX display and inline formulas converted to native MathML
- Rajasthan Royals executive branding and color calibration
- Embedded 300 DPI publication charts
- Renders an official publication PDF via headless Chrome/Edge with modern engine.
"""

import sys
import os
import subprocess
from pathlib import Path
import re
import latex2mathml.converter

REPORT_MD_PATH = Path("CRPI_V3_8_MASTER_FINAL_REPORT.md")
HTML_OUT_PATH = Path("crpi_v38/outputs/final_submission/CRPI_v3_8_Master_Methodology_Report.html")
PDF_OUT_PATH = Path("crpi_v38/outputs/final_submission/CRPI_v3_8_Master_Methodology_Report.pdf")

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"),
]


def convert_math_to_mathml(md_text: str):
    """
    Extract and convert all LaTeX display and inline math into native MathML.
    Returns: (text_with_placeholders, display_map, inline_map)
    """
    display_map = {}
    inline_map = {}
    
    # 1. Process Display Math $$...$$
    def repl_display(match):
        raw_latex = match.group(1).strip()
        idx = len(display_map)
        try:
            mml = latex2mathml.converter.convert(raw_latex)
            mml = mml.replace('display="inline"', 'display="block"')
            html = f'<div class="math-display">{mml}</div>'
        except Exception as e:
            html = f'<div class="math-display"><pre class="math-fallback">{raw_latex}</pre></div>'
        key = f"___DISPLAY_MATH_{idx}___"
        display_map[key] = html
        return f"\n\n{key}\n\n"
        
    md_text = re.sub(r'\$\$(.+?)\$\$', repl_display, md_text, flags=re.DOTALL)
    
    # 2. Process Inline Math $...$
    def repl_inline(match):
        raw_latex = match.group(1).strip()
        idx = len(inline_map)
        try:
            mml = latex2mathml.converter.convert(raw_latex)
            html = f'<span class="math-inline">{mml}</span>'
        except Exception as e:
            html = f'<span class="math-inline"><code>{raw_latex}</code></span>'
        key = f"___INLINE_MATH_{idx}___"
        inline_map[key] = html
        return key
        
    md_text = re.sub(r'(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)', repl_inline, md_text)
    
    return md_text, display_map, inline_map


def md_to_html(md_text: str) -> str:
    # First extract all mathematical equations to protect them from markdown parsing
    md_text, display_map, inline_map = convert_math_to_mathml(md_text)
    
    lines = md_text.split('\n')
    html_lines = []
    in_table = False
    in_code = False
    in_list = False
    
    for line in lines:
        line_s = line.strip()
        
        # Code block handling
        if line_s.startswith('```'):
            if in_code:
                html_lines.append('</pre>')
                in_code = False
            else:
                if in_table:
                    html_lines.append('</tbody></table></div>')
                    in_table = False
                if in_list:
                    html_lines.append('</ul>')
                    in_list = False
                html_lines.append('<pre class="code-block">')
                in_code = True
            continue
            
        if in_code:
            html_lines.append(line)
            continue
            
        # Display Math Placeholder check
        if line_s in display_map:
            if in_table:
                html_lines.append('</tbody></table></div>')
                in_table = False
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(display_map[line_s])
            continue
            
        # Table handling
        if '|' in line and not line_s.startswith('#'):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            parts = [p.strip() for p in line.split('|')[1:-1]]
            if not in_table:
                html_lines.append('<div class="table-container"><table>')
                html_lines.append('<thead><tr>' + ''.join(f'<th>{p}</th>' for p in parts) + '</tr></thead><tbody>')
                in_table = True
                continue
            elif all(set(p).issubset({'-', ':', ' '}) for p in parts if p):
                continue
            else:
                html_lines.append('<tr>' + ''.join(f'<td>{p}</td>' for p in parts) + '</tr>')
                continue
        elif in_table:
            html_lines.append('</tbody></table></div>')
            in_table = False
            
        # List handling
        if line_s.startswith('- ') or line_s.startswith('* '):
            if not in_list:
                html_lines.append('<ul class="bullet-list">')
                in_list = True
            html_lines.append(f'<li>{line_s[2:]}</li>')
            continue
        elif in_list and line_s == '':
            html_lines.append('</ul>')
            in_list = False

        # Headers
        if line_s.startswith('# '):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<h1 class="doc-title">{line_s[2:]}</h1>')
        elif line_s.startswith('## '):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<h2 class="section-title">{line_s[3:]}</h2>')
        elif line_s.startswith('### '):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<h3 class="subsection-title">{line_s[4:]}</h3>')
        elif line_s.startswith('#### '):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append(f'<h4 class="sub-subsection-title">{line_s[5:]}</h4>')
        elif line_s.startswith('---'):
            if in_list:
                html_lines.append('</ul>')
                in_list = False
            html_lines.append('<hr class="divider"/>')
        elif line_s == '':
            html_lines.append('<div class="spacer"></div>')
        else:
            html_lines.append(f'<p>{line}</p>')
            
    if in_table:
        html_lines.append('</tbody></table></div>')
    if in_list:
        html_lines.append('</ul>')
        
    body_html = '\n'.join(html_lines)
    
    # Inline formatting replacements
    body_html = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', body_html)
    body_html = re.sub(r'\*(.+?)\*', r'<em>\1</em>', body_html)
    body_html = re.sub(r'`(.+?)`', r'<code>\1</code>', body_html)
    
    # Restore inline math placeholders
    for k, v in inline_map.items():
        body_html = body_html.replace(k, v)
        
    return body_html


def build_publication_html(body_html: str) -> str:
    charts_rel_dir = "charts"
    
    # Embed 300 DPI publication images
    replacements = [
        ("Figure Reference: Batting Impact vs Resilience: outputs/final_submission/charts/batting_impact_vs_resilience.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/batting_impact_vs_resilience.png" alt="Batting Impact vs Resilience"/><p class="caption">Figure 1: Batting Pressure Impact Rate vs Role-Adjusted Resilience (Model C, N=129 qualified batters).</p></div>'),
        ("Figure Reference: Bowling Impact vs Resilience: outputs/final_submission/charts/bowling_impact_vs_resilience.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/bowling_impact_vs_resilience.png" alt="Bowling Impact vs Resilience"/><p class="caption">Figure 2: Bowling Pressure Impact Rate vs Role-Adjusted Resilience (Model C, N=141 qualified bowlers).</p></div>'),
        ("Figure Reference: Bootstrap Rank Caterpillar Plots: outputs/final_submission/charts/bootstrap_rank_intervals_caterpillar.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/bootstrap_rank_intervals_caterpillar.png" alt="Bootstrap Rank Uncertainty"/><p class="caption">Figure 3: 1,000-Replicate Stratified Match Bootstrap Rank Uncertainty Distributions (Median Rank & 90% CI).</p></div>'),
        ("Figure Reference: Top-10 Retention Probabilities: outputs/final_submission/charts/top10_retention_probabilities.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/top10_retention_probabilities.png" alt="Top 10 Retention"/><p class="caption">Figure 4: Bootstrap Top-10 Retention Probability by Objective Reliability Classification.</p></div>'),
        ("Figure Reference: Model C vs Model D Ranking Comparison\nArtifact Path: outputs/final_submission/charts/model_c_vs_model_d_rankings.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/model_c_vs_model_d_rankings.png" alt="Model C vs Model D"/><p class="caption">Figure 5: Model C vs Model D Ranking and Score Sensitivity Comparison.</p></div>'),
        ("Figure Reference: Pressure Threshold Sensitivity and Population Trade-off\nArtifact Path: outputs/final_submission/charts/pressure_threshold_sensitivity.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/pressure_threshold_sensitivity.png" alt="Pressure Sensitivity"/><p class="caption">Figure 6: High-Pressure Deliveries and Qualified Pool Size across Cutoffs Q in [65, 80].</p></div>'),
        ("Figure Reference: Competition Exposure Distribution across shortlisted candidates\nArtifact Path: outputs/final_submission/charts/competition_distribution.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/competition_distribution.png" alt="Competition Distribution"/><p class="caption">Figure 7: Competition Exposure Share (IPL vs T20I vs Emerging) across Top 10 Candidates.</p></div>'),
        ("Figure Reference: Component Score Decomposition for Top 10 Batters & Bowlers\nArtifact Path: outputs/final_submission/charts/player_crpi_decomposition.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/player_crpi_decomposition.png" alt="CRPI Decomposition"/><p class="caption">Figure 8: Standardized Component Score Decomposition: Impact (60%), Resilience (20%), MAD (-20%).</p></div>'),
        ("Figure Reference: Match-Level Repeatability MAD vs Population Benchmarks\nArtifact Path: outputs/final_submission/charts/match_dispersion_mad.png",
         f'<div class="figure-container"><img src="{charts_rel_dir}/match_dispersion_mad.png" alt="Match Dispersion MAD"/><p class="caption">Figure 9: Match-Level Repeatability MAD relative to Qualified Population Medians.</p></div>'),
    ]
    
    for pat, tag in replacements:
        body_html = body_html.replace(pat, tag)

    html = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<meta name="author" content="Ramakrishna Chitiprolu"/>
<title>CRPI v3.8 — Comprehensive Methodology & Results Report</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 18mm 15mm 20mm 15mm;
    @top-right {{
      content: "CRPI v3.8 — Methodology Report";
      font-size: 8pt;
      color: #888888;
      font-family: sans-serif;
    }}
    @bottom-center {{
      content: "Page " counter(page) " of " counter(pages);
      font-size: 8pt;
      color: #888888;
      font-family: sans-serif;
    }}
  }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    font-size: 9.2pt;
    line-height: 1.5;
    color: #1a1a24;
    background: #ffffff;
    margin: 0;
    padding: 0;
  }}
  .doc-title {{
    color: #004B87;
    font-size: 20pt;
    font-weight: 800;
    border-bottom: 2.5pt solid #E81B76;
    padding-bottom: 4pt;
    margin-top: 0;
    margin-bottom: 8pt;
  }}
  .section-title {{
    color: #004B87;
    font-size: 13pt;
    font-weight: 700;
    border-bottom: 1pt solid #dddddd;
    padding-bottom: 3pt;
    margin-top: 16pt;
    margin-bottom: 6pt;
    page-break-after: avoid;
  }}
  .subsection-title {{
    color: #E81B76;
    font-size: 10.5pt;
    font-weight: 700;
    margin-top: 10pt;
    margin-bottom: 4pt;
    page-break-after: avoid;
  }}
  .sub-subsection-title {{
    color: #333333;
    font-size: 9.5pt;
    font-weight: 700;
    margin-top: 8pt;
    margin-bottom: 3pt;
    page-break-after: avoid;
  }}
  p {{
    margin: 0 0 6pt 0;
    text-align: justify;
  }}
  .bullet-list {{
    margin: 4pt 0 8pt 18pt;
    padding: 0;
  }}
  .bullet-list li {{
    margin-bottom: 3pt;
    line-height: 1.45;
  }}
  .table-container {{
    margin: 8pt 0 10pt 0;
    page-break-inside: avoid;
  }}
  table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.8pt;
    line-height: 1.3;
  }}
  th {{
    background-color: #004B87;
    color: #ffffff;
    font-weight: 700;
    padding: 4pt 6pt;
    text-align: left;
    border: 0.5pt solid #cccccc;
  }}
  th math, th .math-inline, th .math-inline math * {{
    color: #ffffff !important;
    fill: #ffffff !important;
  }}
  td {{
    padding: 3.5pt 6pt;
    border: 0.5pt solid #e0e0e0;
  }}
  tr:nth-child(even) {{
    background-color: #f7f9fb;
  }}
  .code-block {{
    background-color: #f4f6f8;
    border: 0.5pt solid #d0d7de;
    border-radius: 3pt;
    padding: 6pt;
    font-family: Consolas, "Liberation Mono", Menlo, Courier, monospace;
    font-size: 7.5pt;
    white-space: pre-wrap;
    margin: 6pt 0;
    page-break-inside: avoid;
  }}
  .figure-container {{
    text-align: center;
    margin: 10pt 0 12pt 0;
    page-break-inside: avoid;
  }}
  .figure-container img {{
    max-width: 92%;
    height: auto;
    border: 0.5pt solid #e0e0e0;
    border-radius: 3pt;
  }}
  .caption {{
    font-size: 7.5pt;
    color: #555555;
    font-style: italic;
    margin-top: 3pt;
  }}
  hr.divider {{
    border: none;
    border-top: 1pt solid #e0e0e0;
    margin: 12pt 0;
  }}
  .spacer {{
    height: 4pt;
  }}
  strong {{
    color: #0b1a30;
  }}
  code {{
    background-color: #f1f3f5;
    padding: 1pt 3pt;
    border-radius: 2pt;
    font-family: Consolas, monospace;
    font-size: 8.5pt;
  }}
  
  /* Mathematical Typesetting */
  .math-display {{
    background-color: #f8fafc;
    border-left: 3.5pt solid #004B87;
    border-right: 0.5pt solid #e2e8f0;
    border-top: 0.5pt solid #e2e8f0;
    border-bottom: 0.5pt solid #e2e8f0;
    border-radius: 0 4pt 4pt 0;
    padding: 8pt 14pt;
    margin: 8pt 0 10pt 0;
    text-align: center;
    page-break-inside: avoid;
    font-size: 11pt;
    box-shadow: 0 1pt 2pt rgba(0, 75, 135, 0.04);
  }}
  .math-display math {{
    font-family: "Cambria Math", "Latin Modern Math", "STIX Two Math", "Segoe UI Symbol", serif;
  }}
  .math-inline {{
    font-family: "Cambria Math", "Latin Modern Math", "STIX Two Math", "Segoe UI Symbol", serif;
    font-size: 1.02em;
    color: #003366;
    padding: 0 1pt;
    white-space: nowrap;
  }}
  .math-inline math {{
    vertical-align: -0.1em;
  }}
</style>
</head>
<body>
{body_html}
</body>
</html>"""
    return html


def render_pdf():
    print(f"Reading markdown from: {REPORT_MD_PATH}")
    with open(REPORT_MD_PATH, "r", encoding="utf-8") as f:
        md_text = f.read()
        
    print("Converting Markdown to publication HTML with native MathML...")
    body_html = md_to_html(md_text)
    full_html = build_publication_html(body_html)
    
    with open(HTML_OUT_PATH, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"Saved styled HTML to: {HTML_OUT_PATH}")

    # Find browser binary
    browser_bin = None
    for p in CHROME_PATHS:
        if p.exists():
            browser_bin = p
            break
            
    if not browser_bin:
        print("ERROR: Neither Chrome nor Edge executable found on system!")
        return False
        
    print(f"Rendering publication PDF via headless Chromium: {browser_bin}")
    import tempfile
    import shutil
    temp_pdf = Path(tempfile.gettempdir()) / "CRPI_v3_8_Master_Methodology_Report.pdf"
    if temp_pdf.exists():
        try:
            temp_pdf.unlink()
        except Exception:
            pass

    cmd = [
        str(browser_bin),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--run-all-compositor-stages-before-draw",
        "--no-pdf-header-footer",
        f"--print-to-pdf={temp_pdf.resolve()}",
        f"file:///{HTML_OUT_PATH.resolve().as_posix()}"
    ]
    
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        print("Browser error:", res.stderr)
        return False
        
    if temp_pdf.exists() and temp_pdf.stat().st_size > 1000:
        shutil.copyfile(temp_pdf, PDF_OUT_PATH)
        print(f"SUCCESS: Rendered publication PDF ({PDF_OUT_PATH.stat().st_size:,} bytes) at: {PDF_OUT_PATH}")
        return True
    else:
        print("ERROR: PDF was not created or is empty.")
        return False


if __name__ == "__main__":
    render_pdf()
