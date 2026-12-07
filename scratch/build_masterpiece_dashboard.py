"""
build_masterpiece_dashboard.py
CRPI v3.8 — Complete Dashboard Design Reset Builder
Rajasthan Royals | SupeRR Selector Season 2 (Round 1)

Generates a standalone, high-performance HTML/CSS/JS dashboard application at:
crpi_v38/outputs/final_submission/dashboard/index.html
"""

import json
import os
from pathlib import Path

DATA_JSON_PATH = Path("crpi_v38/outputs/final_submission/dashboard/dashboard_data.json")
OUTPUT_HTML_PATH = Path("crpi_v38/outputs/final_submission/dashboard/index.html")

def build_dashboard():
    print(f"Reading dataset from: {DATA_JSON_PATH}")
    with open(DATA_JSON_PATH, "r", encoding="utf-8") as f:
        data = json.load(f)

    data_json_str = json.dumps(data)

    print("Building HTML...")
    # Read template or build with placeholder replacement
    template = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8"/>
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <meta name="author" content="Ramakrishna Chitiprolu"/>
  <title>CRPI v3.8 — Cricket Pressure Reliability Intelligence | Rajasthan Royals</title>
  
  <!-- Modern Typography Stack -->
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  
  <style>
    /* ==========================================================================
       CRPI v3.8 DESIGN SYSTEM: Deep Royal Navy + RR Pink Calibrated Palette
       ========================================================================== */
    :root {
      --bg-midnight: #060913;
      --bg-base: #0B1120;
      --bg-surface: #10192D;
      --bg-elevated: #16223D;
      --bg-card: rgba(16, 25, 45, 0.7);
      --bg-card-hover: rgba(22, 34, 61, 0.85);
      --border-subtle: rgba(255, 255, 255, 0.07);
      --border-medium: rgba(255, 255, 255, 0.12);
      --border-highlight: rgba(233, 30, 99, 0.4);
      
      /* Rajasthan Royals Brand Accent Hierarchy */
      --rr-pink: #E91E63;
      --rr-pink-glow: rgba(233, 30, 99, 0.25);
      --rr-pink-light: #FF4081;
      --rr-pink-deep: #C2185B;
      --rr-blue: #004B87;
      --rr-blue-light: #0284C7;
      
      /* Elite Tiers & Status Accents */
      --gold-rank1: #F59E0B;
      --gold-gradient: linear-gradient(135deg, #F59E0B, #D97706);
      --tier-high: #10B981;
      --tier-high-bg: rgba(16, 185, 129, 0.12);
      --tier-moderate: #0EA5E9;
      --tier-moderate-bg: rgba(14, 165, 233, 0.12);
      --tier-evidence: #F59E0B;
      --tier-evidence-bg: rgba(245, 158, 11, 0.12);
      --tier-sensitive: #EF4444;
      --tier-sensitive-bg: rgba(239, 68, 68, 0.12);
      
      /* Typography */
      --text-primary: #F8FAFC;
      --text-secondary: #94A3B8;
      --text-muted: #64748B;
      --text-dim: #475569;
      
      /* Shadows & Transitions */
      --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.3);
      --shadow-md: 0 4px 12px rgba(0, 0, 0, 0.4);
      --shadow-lg: 0 10px 30px rgba(0, 0, 0, 0.5);
      --shadow-pink: 0 0 20px rgba(233, 30, 99, 0.2);
      --transition-fast: 0.18s cubic-bezier(0.16, 1, 0.3, 1);
      --transition-smooth: 0.3s cubic-bezier(0.16, 1, 0.3, 1);
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
    }

    body {
      font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
      background-color: var(--bg-midnight);
      background-image: 
        radial-gradient(circle at 15% 10%, rgba(233, 30, 99, 0.05) 0%, transparent 40%),
        radial-gradient(circle at 85% 20%, rgba(0, 75, 135, 0.08) 0%, transparent 45%),
        radial-gradient(circle at 50% 80%, rgba(14, 165, 233, 0.04) 0%, transparent 50%);
      background-attachment: fixed;
      color: var(--text-primary);
      line-height: 1.55;
      font-size: 14px;
      -webkit-font-smoothing: antialiased;
      overflow-x: hidden;
    }

    .tabular {
      font-family: 'JetBrains Mono', monospace;
      font-variant-numeric: tabular-nums;
    }

    /* Global Container */
    .app-container {
      max-width: 1440px;
      margin: 0 auto;
      padding: 0 28px 80px 28px;
    }

    /* Header & Navigation */
    header.top-nav {
      position: sticky;
      top: 0;
      z-index: 100;
      background: rgba(6, 9, 19, 0.88);
      backdrop-filter: blur(16px);
      -webkit-backdrop-filter: blur(16px);
      border-bottom: 1px solid var(--border-subtle);
      margin-bottom: 24px;
    }

    .nav-inner {
      max-width: 1440px;
      margin: 0 auto;
      padding: 12px 28px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 20px;
    }

    .brand-section {
      display: flex;
      align-items: center;
      gap: 14px;
      text-decoration: none;
      color: var(--text-primary);
    }

    .rr-badge-icon {
      width: 36px;
      height: 36px;
      background: linear-gradient(135deg, var(--rr-pink), var(--rr-blue));
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-weight: 800;
      font-size: 15px;
      color: #fff;
      box-shadow: var(--shadow-pink);
    }

    .brand-title-group {
      display: flex;
      flex-direction: column;
    }

    .brand-title {
      font-size: 15px;
      font-weight: 700;
      letter-spacing: -0.01em;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .version-pill {
      font-size: 10px;
      font-weight: 700;
      padding: 1px 6px;
      background: rgba(233, 30, 99, 0.18);
      color: var(--rr-pink-light);
      border: 1px solid rgba(233, 30, 99, 0.3);
      border-radius: 4px;
      letter-spacing: 0.04em;
    }

    .brand-subtitle {
      font-size: 11px;
      color: var(--text-secondary);
      font-weight: 500;
    }

    nav.nav-links {
      display: flex;
      align-items: center;
      gap: 6px;
      background: rgba(16, 25, 45, 0.6);
      padding: 4px;
      border-radius: 10px;
      border: 1px solid var(--border-subtle);
    }

    .nav-item {
      padding: 8px 16px;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--text-secondary);
      text-decoration: none;
      border-radius: 7px;
      transition: all var(--transition-fast);
      display: flex;
      align-items: center;
      gap: 7px;
      cursor: pointer;
    }

    .nav-item:hover {
      color: var(--text-primary);
      background: rgba(255, 255, 255, 0.05);
    }

    .nav-item.active {
      color: #fff;
      background: var(--rr-pink);
      box-shadow: 0 2px 10px rgba(233, 30, 99, 0.35);
    }

    .nav-controls {
      display: flex;
      align-items: center;
      gap: 12px;
    }

    .mode-toggle-group {
      display: flex;
      align-items: center;
      background: rgba(16, 25, 45, 0.9);
      padding: 3px;
      border-radius: 20px;
      border: 1px solid var(--border-medium);
    }

    .mode-btn {
      padding: 5px 12px;
      font-size: 11.5px;
      font-weight: 600;
      color: var(--text-muted);
      border: none;
      background: transparent;
      border-radius: 16px;
      cursor: pointer;
      transition: all var(--transition-fast);
    }

    .mode-btn.active {
      color: #fff;
      background: rgba(255, 255, 255, 0.12);
      box-shadow: 0 1px 4px rgba(0, 0, 0, 0.2);
    }

    .mode-btn.analyst-active {
      background: linear-gradient(135deg, #0284C7, #004B87);
      color: #fff;
    }

    .page-destination {
      display: none;
      opacity: 0;
      transition: opacity var(--transition-smooth);
    }

    .page-destination.active {
      display: block;
      opacity: 1;
    }

    /* ==========================================================================
       PAGE 1: OVERVIEW
       ========================================================================== */
    .hero-section {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 28px;
      margin-bottom: 28px;
      background: linear-gradient(135deg, rgba(16, 25, 45, 0.75) 0%, rgba(11, 17, 32, 0.9) 100%);
      border: 1px solid var(--border-medium);
      border-radius: 16px;
      padding: 36px 40px;
      position: relative;
      overflow: hidden;
      box-shadow: var(--shadow-lg);
    }

    .hero-section::before {
      content: '';
      position: absolute;
      top: 0;
      left: 0;
      width: 4px;
      height: 100%;
      background: linear-gradient(to bottom, var(--rr-pink), var(--rr-blue));
    }

    .hero-content {
      display: flex;
      flex-direction: column;
      justify-content: center;
      gap: 16px;
      z-index: 2;
    }

    .hero-tag-badge {
      display: inline-flex;
      align-items: center;
      gap: 8px;
      font-size: 11px;
      font-weight: 700;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--rr-pink-light);
      background: rgba(233, 30, 99, 0.12);
      border: 1px solid rgba(233, 30, 99, 0.25);
      padding: 4px 12px;
      border-radius: 20px;
      width: fit-content;
    }

    .hero-title {
      font-size: 42px;
      font-weight: 800;
      letter-spacing: -0.025em;
      line-height: 1.1;
      color: #FFFFFF;
    }

    .hero-title span {
      background: linear-gradient(135deg, #FFFFFF 30%, #E2E8F0 70%, var(--rr-pink-light) 100%);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
    }

    .hero-subtitle {
      font-size: 18px;
      font-weight: 600;
      color: var(--text-secondary);
      letter-spacing: -0.01em;
    }

    .hero-statement {
      font-size: 14.5px;
      color: var(--text-secondary);
      line-height: 1.6;
      max-width: 600px;
    }

    .hero-actions {
      display: flex;
      gap: 14px;
      margin-top: 8px;
    }

    .btn-primary {
      background: var(--rr-pink);
      color: #fff;
      font-size: 13px;
      font-weight: 700;
      padding: 10px 22px;
      border-radius: 8px;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: none;
      cursor: pointer;
      box-shadow: 0 4px 14px rgba(233, 30, 99, 0.35);
      transition: all var(--transition-fast);
    }

    .btn-primary:hover {
      background: var(--rr-pink-light);
      transform: translateY(-1px);
    }

    .btn-secondary {
      background: rgba(255, 255, 255, 0.06);
      color: var(--text-primary);
      font-size: 13px;
      font-weight: 600;
      padding: 10px 20px;
      border-radius: 8px;
      text-decoration: none;
      display: inline-flex;
      align-items: center;
      gap: 8px;
      border: 1px solid var(--border-medium);
      cursor: pointer;
      transition: all var(--transition-fast);
    }

    .btn-secondary:hover {
      background: rgba(255, 255, 255, 0.1);
    }

    .hero-visual-card {
      background: rgba(11, 17, 32, 0.85);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 20px;
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      position: relative;
    }

    .visual-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 12px;
    }

    .visual-title {
      font-size: 12px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.06em;
      color: var(--text-secondary);
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .pressure-pulse-dot {
      width: 8px;
      height: 8px;
      background: var(--rr-pink);
      border-radius: 50%;
      box-shadow: 0 0 8px var(--rr-pink);
    }

    #heroPressureCanvas {
      width: 100%;
      height: 220px;
      border-radius: 8px;
      background: rgba(6, 9, 19, 0.6);
      display: block;
    }

    .visual-footer-legend {
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-size: 11px;
      color: var(--text-muted);
      margin-top: 10px;
    }

    .legend-item {
      display: flex;
      align-items: center;
      gap: 6px;
    }

    .legend-color {
      width: 10px;
      height: 10px;
      border-radius: 3px;
    }

    /* 4 Principal Statistics Row */
    .principal-stats-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 18px;
      margin-bottom: 32px;
    }

    .stat-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 22px 24px;
      display: flex;
      flex-direction: column;
      gap: 6px;
      transition: all var(--transition-fast);
      position: relative;
    }

    .stat-card:hover {
      border-color: var(--border-medium);
      transform: translateY(-2px);
      background: var(--bg-card-hover);
    }

    .stat-label {
      font-size: 11.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--text-muted);
    }

    .stat-value {
      font-size: 34px;
      font-weight: 800;
      color: #FFFFFF;
      letter-spacing: -0.02em;
      line-height: 1.1;
    }

    .stat-detail {
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.4;
      margin-top: 4px;
    }

    /* Sections */
    .section-container {
      margin-bottom: 36px;
    }

    .section-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-end;
      margin-bottom: 18px;
    }

    .section-heading {
      font-size: 20px;
      font-weight: 800;
      color: #FFFFFF;
      letter-spacing: -0.015em;
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .section-heading-sub {
      font-size: 13px;
      color: var(--text-muted);
      font-weight: 500;
    }

    /* Pipeline */
    .pipeline-wrapper {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 26px 28px;
      box-shadow: var(--shadow-md);
    }

    .pipeline-stages {
      display: grid;
      grid-template-columns: repeat(6, 1fr);
      gap: 12px;
      position: relative;
    }

    .pipeline-node {
      background: rgba(22, 34, 61, 0.45);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 16px 14px;
      display: flex;
      flex-direction: column;
      gap: 8px;
      transition: all var(--transition-fast);
      cursor: pointer;
      position: relative;
    }

    .pipeline-node:hover {
      border-color: var(--rr-pink);
      background: rgba(22, 34, 61, 0.8);
      transform: translateY(-2px);
    }

    .pipeline-step-badge {
      font-size: 10px;
      font-weight: 800;
      color: var(--rr-pink-light);
      background: rgba(233, 30, 99, 0.15);
      padding: 2px 7px;
      border-radius: 4px;
      width: fit-content;
    }

    .pipeline-step-name {
      font-size: 13.5px;
      font-weight: 700;
      color: #FFFFFF;
      letter-spacing: 0.02em;
    }

    .pipeline-step-desc {
      font-size: 11px;
      color: var(--text-secondary);
      line-height: 1.4;
    }

    .pipeline-formula {
      font-family: 'JetBrains Mono', monospace;
      font-size: 10px;
      color: var(--text-muted);
      background: rgba(6, 9, 19, 0.6);
      padding: 4px 6px;
      border-radius: 4px;
      margin-top: 4px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    /* Top Performers Split */
    .top-performers-grid {
      display: grid;
      grid-template-columns: 1fr 1fr;
      gap: 24px;
      margin-bottom: 36px;
    }

    .performer-column {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 24px 26px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }

    .column-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding-bottom: 14px;
      border-bottom: 1px solid var(--border-subtle);
    }

    .column-title-group {
      display: flex;
      align-items: center;
      gap: 10px;
    }

    .discipline-icon-badge {
      width: 28px;
      height: 28px;
      border-radius: 6px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 13px;
      font-weight: 800;
    }

    .batting-badge {
      background: rgba(233, 30, 99, 0.15);
      color: var(--rr-pink-light);
      border: 1px solid rgba(233, 30, 99, 0.3);
    }

    .bowling-badge {
      background: rgba(14, 165, 233, 0.15);
      color: var(--rr-blue-light);
      border: 1px solid rgba(14, 165, 233, 0.3);
    }

    .column-title {
      font-size: 16px;
      font-weight: 700;
      color: #FFFFFF;
    }

    .column-count {
      font-size: 12px;
      color: var(--text-muted);
    }

    .performer-list {
      display: flex;
      flex-direction: column;
      gap: 8px;
    }

    .performer-row {
      display: grid;
      grid-template-columns: 32px 1.4fr 1fr 80px 70px;
      align-items: center;
      gap: 12px;
      padding: 10px 14px;
      background: rgba(22, 34, 61, 0.35);
      border: 1px solid var(--border-subtle);
      border-radius: 8px;
      transition: all var(--transition-fast);
      cursor: pointer;
    }

    .performer-row:hover {
      background: rgba(22, 34, 61, 0.75);
      border-color: var(--border-medium);
      transform: translateX(2px);
    }

    .performer-rank {
      font-size: 13px;
      font-weight: 800;
      text-align: center;
      width: 26px;
      height: 26px;
      line-height: 26px;
      border-radius: 6px;
      background: rgba(255, 255, 255, 0.06);
      color: var(--text-secondary);
    }

    .rank-1 {
      background: var(--gold-gradient);
      color: #000;
      box-shadow: 0 0 10px rgba(245, 158, 11, 0.4);
    }

    .rank-2, .rank-3 {
      background: rgba(255, 255, 255, 0.15);
      color: #FFFFFF;
    }

    .performer-identity {
      display: flex;
      flex-direction: column;
    }

    .performer-name {
      font-size: 13.5px;
      font-weight: 700;
      color: #FFFFFF;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
    }

    .performer-role {
      font-size: 11px;
      color: var(--text-muted);
    }

    .performer-tier-badge {
      font-size: 10px;
      font-weight: 700;
      padding: 3px 8px;
      border-radius: 4px;
      text-align: center;
      white-space: nowrap;
      width: fit-content;
    }

    .tier-High-Reliability {
      background: var(--tier-high-bg);
      color: var(--tier-high);
      border: 1px solid rgba(16, 185, 129, 0.25);
    }

    .tier-Moderate-Reliability {
      background: var(--tier-moderate-bg);
      color: var(--tier-moderate);
      border: 1px solid rgba(14, 165, 233, 0.25);
    }

    .tier-Moderate-Shortlist-Evidence {
      background: var(--tier-evidence-bg);
      color: var(--tier-evidence);
      border: 1px solid rgba(245, 158, 11, 0.25);
    }

    .tier-Sample-Sensitive {
      background: var(--tier-sensitive-bg);
      color: var(--tier-sensitive);
      border: 1px solid rgba(239, 68, 68, 0.25);
    }

    .performer-metric {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }

    .metric-main {
      font-size: 12px;
      font-weight: 600;
      color: var(--text-secondary);
    }

    .metric-sub {
      font-size: 10px;
      color: var(--text-muted);
    }

    .performer-score-badge {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
    }

    .score-number {
      font-size: 15px;
      font-weight: 800;
      color: #FFFFFF;
      letter-spacing: -0.01em;
    }

    .score-label {
      font-size: 9px;
      font-weight: 700;
      color: var(--text-muted);
      text-transform: uppercase;
    }

    .expand-list-btn {
      padding: 9px;
      font-size: 12px;
      font-weight: 600;
      color: var(--text-secondary);
      background: rgba(255, 255, 255, 0.04);
      border: 1px solid var(--border-subtle);
      border-radius: 8px;
      cursor: pointer;
      text-align: center;
      transition: all var(--transition-fast);
      margin-top: 4px;
    }

    .expand-list-btn:hover {
      background: rgba(255, 255, 255, 0.08);
      color: #FFFFFF;
    }

    /* Findings Grid */
    .findings-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 18px;
      margin-bottom: 36px;
    }

    .finding-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 22px;
      display: flex;
      flex-direction: column;
      gap: 10px;
      border-top: 3px solid var(--rr-pink);
    }

    .finding-tag {
      font-size: 10.5px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      color: var(--rr-pink-light);
    }

    .finding-title {
      font-size: 14.5px;
      font-weight: 700;
      color: #FFFFFF;
      line-height: 1.35;
    }

    .finding-body {
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.5;
    }

    /* Glance Grid */
    .glance-grid {
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 16px;
    }

    .glance-card {
      background: rgba(16, 25, 45, 0.5);
      border: 1px solid var(--border-subtle);
      border-radius: 10px;
      padding: 18px 20px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      text-decoration: none;
      color: var(--text-primary);
      transition: all var(--transition-fast);
      cursor: pointer;
    }

    .glance-card:hover {
      background: rgba(22, 34, 61, 0.8);
      border-color: var(--border-medium);
      transform: translateY(-2px);
    }

    .glance-info {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .glance-title {
      font-size: 13.5px;
      font-weight: 700;
      color: #FFFFFF;
    }

    .glance-sub {
      font-size: 11px;
      color: var(--text-muted);
    }

    .glance-arrow {
      color: var(--rr-pink-light);
      font-size: 16px;
      font-weight: 700;
    }

    /* ==========================================================================
       PAGES 2 & 3: BATTING & BOWLING
       ========================================================================== */
    .discipline-header {
      background: linear-gradient(135deg, rgba(16, 25, 45, 0.8) 0%, rgba(11, 17, 32, 0.95) 100%);
      border: 1px solid var(--border-medium);
      border-radius: 14px;
      padding: 26px 32px;
      margin-bottom: 24px;
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .discipline-title-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .discipline-h1 {
      font-size: 26px;
      font-weight: 800;
      color: #FFFFFF;
      letter-spacing: -0.015em;
    }

    .discipline-desc {
      font-size: 13px;
      color: var(--text-secondary);
      max-width: 750px;
      line-height: 1.5;
    }

    .info-callout-banner {
      background: rgba(0, 75, 135, 0.15);
      border: 1px solid rgba(14, 165, 233, 0.35);
      border-left: 4px solid var(--rr-blue-light);
      border-radius: 10px;
      padding: 16px 20px;
      margin-bottom: 24px;
      display: flex;
      align-items: flex-start;
      gap: 14px;
    }

    .callout-icon {
      font-size: 18px;
      color: var(--rr-blue-light);
      margin-top: 2px;
    }

    .callout-content {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .callout-title {
      font-size: 13px;
      font-weight: 700;
      color: #FFFFFF;
    }

    .callout-text {
      font-size: 12px;
      color: var(--text-secondary);
      line-height: 1.5;
    }

    .ranked-cards-container {
      display: flex;
      flex-direction: column;
      gap: 12px;
      margin-bottom: 36px;
    }

    .player-rank-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 18px 24px;
      display: grid;
      grid-template-columns: 46px 1.4fr 1.8fr 1.2fr 100px 90px;
      align-items: center;
      gap: 20px;
      transition: all var(--transition-fast);
      cursor: pointer;
    }

    .player-rank-card:hover {
      background: var(--bg-card-hover);
      border-color: var(--border-medium);
      transform: translateY(-2px);
      box-shadow: var(--shadow-md);
    }

    .rank-box {
      width: 40px;
      height: 40px;
      border-radius: 8px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 16px;
      font-weight: 800;
      background: rgba(255, 255, 255, 0.05);
      color: var(--text-secondary);
    }

    .rank-box.r1 {
      background: var(--gold-gradient);
      color: #000;
      box-shadow: 0 2px 10px rgba(245, 158, 11, 0.4);
    }

    .player-main-info {
      display: flex;
      flex-direction: column;
      gap: 4px;
    }

    .player-name-large {
      font-size: 16px;
      font-weight: 700;
      color: #FFFFFF;
    }

    .player-tags {
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .role-badge {
      font-size: 11px;
      font-weight: 600;
      color: var(--text-muted);
      background: rgba(255, 255, 255, 0.05);
      padding: 2px 7px;
      border-radius: 4px;
    }

    .component-decomp-wrap {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .decomp-labels {
      display: flex;
      justify-content: space-between;
      font-size: 11px;
      color: var(--text-muted);
    }

    .decomp-bar {
      height: 7px;
      background: rgba(255, 255, 255, 0.06);
      border-radius: 4px;
      overflow: hidden;
      display: flex;
    }

    .bar-seg-impact {
      background: var(--rr-pink);
    }

    .bar-seg-resilience {
      background: var(--rr-blue-light);
    }

    .bar-seg-repeatability {
      background: var(--tier-high);
    }

    .player-stat-col {
      display: flex;
      flex-direction: column;
      gap: 2px;
    }

    .p-stat-val {
      font-size: 13px;
      font-weight: 700;
      color: var(--text-primary);
    }

    .p-stat-lbl {
      font-size: 10.5px;
      color: var(--text-muted);
    }

    .crpi-score-badge {
      display: flex;
      flex-direction: column;
      align-items: flex-end;
      background: rgba(233, 30, 99, 0.08);
      border: 1px solid rgba(233, 30, 99, 0.25);
      padding: 8px 12px;
      border-radius: 8px;
    }

    .crpi-score-val {
      font-size: 20px;
      font-weight: 800;
      color: #FFFFFF;
      line-height: 1.1;
    }

    .crpi-score-lbl {
      font-size: 9px;
      font-weight: 700;
      color: var(--rr-pink-light);
      text-transform: uppercase;
      letter-spacing: 0.04em;
    }

    .action-arrow {
      font-size: 14px;
      color: var(--text-muted);
      text-align: right;
    }

    /* ==========================================================================
       PAGE 4: PLAYER LAB
       ========================================================================== */
    .lab-controls-panel {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 20px 24px;
      margin-bottom: 24px;
      display: grid;
      grid-template-columns: 1.4fr 1fr 1fr 1fr 1fr;
      gap: 16px;
      align-items: center;
    }

    .filter-input-group {
      display: flex;
      flex-direction: column;
      gap: 6px;
    }

    .filter-label {
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.04em;
      color: var(--text-muted);
    }

    .search-input, .select-input {
      background: rgba(6, 9, 19, 0.8);
      border: 1px solid var(--border-medium);
      color: #FFFFFF;
      padding: 9px 12px;
      border-radius: 7px;
      font-size: 12.5px;
      outline: none;
      font-family: inherit;
      transition: border-color var(--transition-fast);
    }

    .search-input:focus, .select-input:focus {
      border-color: var(--rr-pink);
    }

    .discipline-pills {
      display: flex;
      background: rgba(6, 9, 19, 0.8);
      padding: 3px;
      border-radius: 8px;
      border: 1px solid var(--border-medium);
    }

    .disc-pill {
      flex: 1;
      text-align: center;
      padding: 6px 10px;
      font-size: 11.5px;
      font-weight: 600;
      color: var(--text-muted);
      border: none;
      background: transparent;
      border-radius: 6px;
      cursor: pointer;
      transition: all var(--transition-fast);
    }

    .disc-pill.active {
      background: var(--rr-pink);
      color: #FFFFFF;
    }

    .lab-workspace-grid {
      display: grid;
      grid-template-columns: 1.15fr 0.85fr;
      gap: 24px;
      margin-bottom: 28px;
    }

    .scatter-plot-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 22px 24px;
      display: flex;
      flex-direction: column;
      gap: 14px;
    }

    .chart-header-row {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }

    .chart-title {
      font-size: 14px;
      font-weight: 700;
      color: #FFFFFF;
    }

    #playerScatterCanvas {
      width: 100%;
      height: 360px;
      background: rgba(6, 9, 19, 0.6);
      border-radius: 8px;
      display: block;
    }

    .comparison-card {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 22px 24px;
      display: flex;
      flex-direction: column;
      gap: 16px;
    }

    .h2h-selectors {
      display: grid;
      grid-template-columns: 1fr auto 1fr;
      align-items: center;
      gap: 12px;
    }

    .vs-badge {
      font-size: 11px;
      font-weight: 800;
      color: var(--rr-pink-light);
      background: rgba(233, 30, 99, 0.15);
      width: 28px;
      height: 28px;
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
    }

    .h2h-metrics-table {
      display: flex;
      flex-direction: column;
      gap: 10px;
    }

    .h2h-metric-row {
      display: grid;
      grid-template-columns: 70px 1fr 70px;
      align-items: center;
      gap: 10px;
      padding: 8px 12px;
      background: rgba(22, 34, 61, 0.35);
      border-radius: 6px;
    }

    .h2h-val {
      font-size: 12.5px;
      font-weight: 700;
    }

    .val-left {
      text-align: left;
    }

    .val-right {
      text-align: right;
    }

    .h2h-lbl {
      font-size: 11px;
      font-weight: 600;
      color: var(--text-muted);
      text-align: center;
    }

    .lab-table-container {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 20px 24px;
      overflow-x: auto;
    }

    table.crpi-data-table {
      width: 100%;
      border-collapse: collapse;
      font-size: 12.5px;
    }

    table.crpi-data-table th {
      background: rgba(11, 17, 32, 0.9);
      color: var(--text-secondary);
      font-size: 11px;
      font-weight: 700;
      text-transform: uppercase;
      letter-spacing: 0.05em;
      padding: 12px 14px;
      text-align: left;
      border-bottom: 1px solid var(--border-medium);
      cursor: pointer;
      user-select: none;
    }

    table.crpi-data-table th:hover {
      color: #FFFFFF;
    }

    table.crpi-data-table td {
      padding: 12px 14px;
      border-bottom: 1px solid var(--border-subtle);
      color: var(--text-secondary);
    }

    table.crpi-data-table tr:hover td {
      background: rgba(22, 34, 61, 0.5);
      color: #FFFFFF;
      cursor: pointer;
    }

    /* ==========================================================================
       PAGE 5: RESEARCH & EVIDENCE
       ========================================================================== */
    .research-layout {
      display: grid;
      grid-template-columns: 280px 1fr;
      gap: 28px;
    }

    .research-sidebar {
      display: flex;
      flex-direction: column;
      gap: 6px;
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 16px;
      position: sticky;
      top: 80px;
      height: fit-content;
    }

    .research-tab-link {
      padding: 10px 14px;
      font-size: 12.5px;
      font-weight: 600;
      color: var(--text-secondary);
      border-radius: 8px;
      text-decoration: none;
      display: flex;
      align-items: center;
      justify-content: space-between;
      transition: all var(--transition-fast);
      cursor: pointer;
    }

    .research-tab-link:hover {
      background: rgba(255, 255, 255, 0.05);
      color: #FFFFFF;
    }

    .research-tab-link.active {
      background: rgba(233, 30, 99, 0.15);
      color: var(--rr-pink-light);
      border: 1px solid rgba(233, 30, 99, 0.3);
    }

    .research-content-area {
      background: var(--bg-card);
      border: 1px solid var(--border-subtle);
      border-radius: 14px;
      padding: 32px 36px;
    }

    .tech-sub-section {
      display: none;
    }

    .tech-sub-section.active {
      display: block;
    }

    .tech-title {
      font-size: 24px;
      font-weight: 800;
      color: #FFFFFF;
      margin-bottom: 8px;
      letter-spacing: -0.015em;
    }

    .tech-subtitle {
      font-size: 14px;
      color: var(--text-muted);
      margin-bottom: 24px;
      padding-bottom: 16px;
      border-bottom: 1px solid var(--border-subtle);
    }

    .math-formula-box {
      background: rgba(6, 9, 19, 0.7);
      border: 1px solid rgba(0, 75, 135, 0.3);
      border-left: 4px solid var(--rr-blue-light);
      border-radius: 8px;
      padding: 16px 20px;
      margin: 16px 0;
      font-family: 'JetBrains Mono', monospace;
      font-size: 13px;
      color: #E2E8F0;
      line-height: 1.6;
    }

    .prose {
      font-size: 13.5px;
      color: var(--text-secondary);
      line-height: 1.7;
      margin-bottom: 16px;
    }

    .prose strong {
      color: #FFFFFF;
    }

    /* Profile Drawer */
    .profile-drawer-overlay {
      position: fixed;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(0, 0, 0, 0.75);
      backdrop-filter: blur(8px);
      z-index: 200;
      opacity: 0;
      visibility: hidden;
      transition: all var(--transition-smooth);
    }

    .profile-drawer-overlay.active {
      opacity: 1;
      visibility: visible;
    }

    .profile-drawer {
      position: fixed;
      top: 0;
      right: 0;
      width: 620px;
      max-width: 90vw;
      height: 100%;
      background: var(--bg-surface);
      border-left: 1px solid var(--border-medium);
      box-shadow: -10px 0 40px rgba(0, 0, 0, 0.7);
      z-index: 210;
      transform: translateX(100%);
      transition: transform var(--transition-smooth);
      overflow-y: auto;
      padding: 32px 36px;
      display: flex;
      flex-direction: column;
      gap: 24px;
    }

    .profile-drawer-overlay.active .profile-drawer {
      transform: translateX(0);
    }

    .drawer-header {
      display: flex;
      justify-content: space-between;
      align-items: flex-start;
      padding-bottom: 20px;
      border-bottom: 1px solid var(--border-subtle);
    }

    .drawer-close-btn {
      background: rgba(255, 255, 255, 0.08);
      border: none;
      color: #FFFFFF;
      width: 32px;
      height: 32px;
      border-radius: 8px;
      font-size: 18px;
      cursor: pointer;
      display: flex;
      align-items: center;
      justify-content: center;
      transition: all var(--transition-fast);
    }

    .drawer-close-btn:hover {
      background: rgba(255, 255, 255, 0.15);
    }

    .drawer-player-title {
      font-size: 24px;
      font-weight: 800;
      color: #FFFFFF;
    }

    .drawer-badges-row {
      display: flex;
      align-items: center;
      gap: 8px;
      margin-top: 6px;
    }

    /* Footer */
    footer.app-footer {
      margin-top: 80px;
      border-top: 1px solid var(--border-subtle);
      padding: 36px 0 24px 0;
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 16px;
      text-align: center;
    }

    .footer-tribute {
      font-size: 14.5px;
      font-weight: 700;
      letter-spacing: -0.01em;
      color: #FFFFFF;
      display: flex;
      align-items: center;
      gap: 8px;
    }

    .footer-heart {
      color: var(--rr-pink);
      animation: pulseHeart 1.5s infinite;
      display: inline-block;
    }

    @keyframes pulseHeart {
      0% { transform: scale(1); }
      50% { transform: scale(1.25); }
      100% { transform: scale(1); }
    }

    .footer-governance {
      font-size: 11.5px;
      color: var(--text-muted);
      max-width: 800px;
      line-height: 1.6;
    }

    .analyst-only {
      display: none;
    }

    body.analyst-mode .analyst-only {
      display: block;
    }

    body.analyst-mode .exec-only {
      display: none;
    }

    @media (max-width: 1024px) {
      .hero-section {
        grid-template-columns: 1fr;
      }
      .principal-stats-grid {
        grid-template-columns: repeat(2, 1fr);
      }
      .top-performers-grid {
        grid-template-columns: 1fr;
      }
      .findings-grid {
        grid-template-columns: repeat(2, 1fr);
      }
      .lab-workspace-grid {
        grid-template-columns: 1fr;
      }
      .research-layout {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>

  <!-- Top Navigation -->
  <header class="top-nav">
    <div class="nav-inner">
      <a href="#overview" class="brand-section">
        <div class="rr-badge-icon">RR</div>
        <div class="brand-title-group">
          <div class="brand-title">
            CRPI <span class="version-pill">v3.8</span>
          </div>
          <div class="brand-subtitle">Pressure Reliability Intelligence</div>
        </div>
      </a>

      <nav class="nav-links">
        <a class="nav-item active" data-dest="overview">Overview</a>
        <a class="nav-item" data-dest="batting">Batting Intelligence</a>
        <a class="nav-item" data-dest="bowling">Bowling Intelligence</a>
        <a class="nav-item" data-dest="player-lab">Player Lab</a>
        <a class="nav-item" data-dest="research">Research & Evidence</a>
      </nav>

      <div class="nav-controls">
        <div class="mode-toggle-group">
          <button class="mode-btn active" id="btnModeExec">Executive</button>
          <button class="mode-btn" id="btnModeAnalyst">Analyst</button>
        </div>
      </div>
    </div>
  </header>

  <main class="app-container">

    <!-- ====================================================================
         PAGE 1: OVERVIEW
         ==================================================================== -->
    <div id="page-overview" class="page-destination active">
      
      <!-- Hero Section -->
      <section class="hero-section">
        <div class="hero-content">
          <div class="hero-tag-badge">
            <span class="pressure-pulse-dot"></span>
            Rajasthan Royals | SupeRR Selector Season 2 | Round 1
          </div>
          <h1 class="hero-title">
            CRPI <span>v3.8</span>
          </h1>
          <div class="hero-subtitle">Cricket Pressure Reliability Intelligence</div>
          <p class="hero-statement">
            A data-driven quantitative framework identifying and evaluating cricket's most reliable performers under extreme match pressure (Q &gt;= 70.0). Benchmarked with hierarchical role par, Bayesian shrinkage (kp = 5.0), and validated across 1,000 bootstrap replicates.
          </p>
          <div class="hero-actions">
            <button class="btn-primary" onclick="switchNav('batting')">Explore Official Batting Top 10 →</button>
            <button class="btn-secondary" onclick="switchNav('bowling')">Explore Official Bowling Top 10 →</button>
          </div>
        </div>

        <div class="hero-visual-card">
          <div class="visual-header">
            <div class="visual-title">
              <span class="pressure-pulse-dot"></span>
              Pressure Landscape (Q &gt;= 70 Crisis Zone)
            </div>
            <div class="badge-status" style="font-size:10px; color:var(--text-muted);">826 Matches • 2022–2026</div>
          </div>
          <canvas id="heroPressureCanvas"></canvas>
          <div class="visual-footer-legend">
            <div class="legend-item"><div class="legend-color" style="background:var(--rr-pink);"></div> Batting Leaders (Pink)</div>
            <div class="legend-item"><div class="legend-color" style="background:var(--rr-blue-light);"></div> Bowling Leaders (Cyan)</div>
            <div class="legend-item"><div class="legend-color" style="background:rgba(255,255,255,0.2);"></div> Population Contour</div>
          </div>
        </div>
      </section>

      <!-- 4 Principal Statistics Row -->
      <section class="principal-stats-grid">
        <div class="stat-card">
          <div class="stat-label">Primary Matches</div>
          <div class="stat-value tabular">826</div>
          <div class="stat-detail">Strict Policy A population spanning IPL and international T20s (2022–2026).</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Regular Deliveries</div>
          <div class="stat-value tabular">195,210</div>
          <div class="stat-detail">Exhaustive delivery reconstruction with live required run-rates and win probabilities.</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">High-Pressure Deliveries</div>
          <div class="stat-value tabular">60,219</div>
          <div class="stat-detail">Deliveries bowled strictly in crisis states exceeding the 70th percentile of match leverage (Q &gt;= 70).</div>
        </div>
        <div class="stat-card">
          <div class="stat-label">Qualified Discipline Records</div>
          <div class="stat-value tabular">270</div>
          <div class="stat-detail">129 Batting + 141 Bowling identities meeting rigorous sample qualification thresholds.</div>
        </div>
      </section>

      <!-- Official Top Performers: Batting & Bowling Side-by-Side -->
      <section class="section-container">
        <div class="section-header">
          <div>
            <div class="section-heading">Official Top Performers</div>
            <div class="section-heading-sub">Locked primary Model C selections (kp = 5.0, uniform tier multiplier = 1.00). Click any player to inspect full analytical profile.</div>
          </div>
        </div>

        <div class="top-performers-grid">
          <!-- Batting Top 10 Column -->
          <div class="performer-column">
            <div class="column-header">
              <div class="column-title-group">
                <div class="discipline-icon-badge batting-badge">🏏</div>
                <div class="column-title">Batting Reliability Leaders</div>
              </div>
              <div class="column-count">Top 10 Official</div>
            </div>
            <div class="performer-list" id="overviewBattingList">
              <!-- Dynamically Populated -->
            </div>
            <button class="expand-list-btn" id="btnToggleBattingExpand" onclick="toggleOverviewBatting()">Show Full Top 10 Batters ↓</button>
          </div>

          <!-- Bowling Top 10 Column -->
          <div class="performer-column">
            <div class="column-header">
              <div class="column-title-group">
                <div class="discipline-icon-badge bowling-badge">🎯</div>
                <div class="column-title">Bowling Reliability Leaders</div>
              </div>
              <div class="column-count">Top 10 Official</div>
            </div>
            <div class="performer-list" id="overviewBowlingList">
              <!-- Dynamically Populated -->
            </div>
            <button class="expand-list-btn" id="btnToggleBowlingExpand" onclick="toggleOverviewBowling()">Show Full Top 10 Bowlers ↓</button>
          </div>
        </div>
      </section>

      <!-- How CRPI Works: Horizontal Analytical Pipeline -->
      <section class="section-container">
        <div class="section-header">
          <div>
            <div class="section-heading">How CRPI Works</div>
            <div class="section-heading-sub">Six-stage mathematical pipeline transforming ball-by-ball leverage into regularized crisis intelligence.</div>
          </div>
        </div>

        <div class="pipeline-wrapper">
          <div class="pipeline-stages">
            <div class="pipeline-node" onclick="switchResearchTab('tech-methodology')">
              <div class="pipeline-step-badge">STAGE 1</div>
              <div class="pipeline-step-name">DATA</div>
              <div class="pipeline-step-desc">826 matches, 195,210 deliveries parsed with live score state & win probability.</div>
              <div class="pipeline-formula">Policy A • 2022–26</div>
            </div>

            <div class="pipeline-node" onclick="switchResearchTab('tech-baselines')">
              <div class="pipeline-step-badge">STAGE 2</div>
              <div class="pipeline-step-name">PRESSURE</div>
              <div class="pipeline-step-desc">Continuous crisis index Q in [0, 100] isolating the top 30.8% acute moments.</div>
              <div class="pipeline-formula">Q &gt;= 70.0 Crisis</div>
            </div>

            <div class="pipeline-node" onclick="switchResearchTab('tech-methodology')">
              <div class="pipeline-step-badge">STAGE 3</div>
              <div class="pipeline-step-name">IMPACT</div>
              <div class="pipeline-step-desc">Net runs added (batters) or prevented (bowlers) per 100 crisis deliveries.</div>
              <div class="pipeline-formula">Weight: 60%</div>
            </div>

            <div class="pipeline-node" onclick="switchResearchTab('tech-methodology')">
              <div class="pipeline-step-badge">STAGE 4</div>
              <div class="pipeline-step-name">RESILIENCE</div>
              <div class="pipeline-step-desc">Performance delta between crisis states and baseline, role-standardized.</div>
              <div class="pipeline-formula">Weight: 20%</div>
            </div>

            <div class="pipeline-node" onclick="switchResearchTab('tech-methodology')">
              <div class="pipeline-step-badge">STAGE 5</div>
              <div class="pipeline-step-name">REPEATABILITY</div>
              <div class="pipeline-step-desc">Match-level Median Absolute Deviation (MAD), penalizing volatile single-game wonders.</div>
              <div class="pipeline-formula">Weight: -20% (MAD)</div>
            </div>

            <div class="pipeline-node" onclick="switchResearchTab('tech-experiments')">
              <div class="pipeline-step-badge">STAGE 6</div>
              <div class="pipeline-step-name">CRPI RANKING</div>
              <div class="pipeline-step-desc">Empirical Bayes sample shrinkage (kp = 5.0) calibrated to Mean 50, Std 10.</div>
              <div class="pipeline-formula">Model C (kp=5.0)</div>
            </div>
          </div>
        </div>
      </section>

      <!-- Key Analytical Findings -->
      <section class="section-container">
        <div class="section-header">
          <div>
            <div class="section-heading">Key Analytical Findings</div>
            <div class="section-heading-sub">Core quantitative discoveries establishing objective franchise valuation under match crisis.</div>
          </div>
        </div>

        <div class="findings-grid">
          <div class="finding-card">
            <div class="finding-tag">Pace Resilience</div>
            <div class="finding-title">Death Overs Par Correction</div>
            <div class="finding-body">
              Traditional economy rates severely penalize death pacers. CRPI's role-standardized par reveals Kagiso Rabada (#8, 57.74) and Mohit Sharma (#10, 56.67) as elite run preventers under extreme volatility.
            </div>
          </div>

          <div class="finding-card">
            <div class="finding-tag">Bootstrap Anchors</div>
            <div class="finding-title">Dominant Sample Stability</div>
            <div class="finding-body">
              Across 1,000 resamples, Matthew Wade (76.1% unconditional retention) and Sai Kishore (74.4% unconditional retention, 92.3% conditional) proved overwhelmingly resilient against replicate perturbations.
            </div>
          </div>

          <div class="finding-card">
            <div class="finding-tag">Sample Calibration</div>
            <div class="finding-title">Naman Dhir Sample Integrity</div>
            <div class="finding-body">
              Dhir achieves Rank #3 (59.27) via phenomenal crisis execution (+61.26 impact), but CRPI transparently classifies him as "Moderate Shortlist Evidence" to avoid sample overconfidence on 234 HP balls.
            </div>
          </div>

          <div class="finding-card">
            <div class="finding-tag">Model Architecture</div>
            <div class="finding-title">Prospective Backtesting Parity</div>
            <div class="finding-body">
              Model D's tier multipliers caused overfitting and artificial penalties. Model C (m_tier = 1.00) guarantees mathematical purity, preserving identical scores across domestic and international contexts.
            </div>
          </div>
        </div>
      </section>

      <!-- Project at a Glance -->
      <section class="section-container">
        <div class="section-header">
          <div>
            <div class="section-heading">Project at a Glance</div>
            <div class="section-heading-sub">Inspect technical documentation, mathematical architecture, sensitivity lab, and governance logs.</div>
          </div>
        </div>

        <div class="glance-grid">
          <div class="glance-card" onclick="switchResearchTab('tech-methodology')">
            <div class="glance-info">
              <div class="glance-title">Mathematical Architecture</div>
              <div class="glance-sub">Formulas, Z-scores & Shrinkage</div>
            </div>
            <div class="glance-arrow">→</div>
          </div>

          <div class="glance-card" onclick="switchResearchTab('tech-experiments')">
            <div class="glance-info">
              <div class="glance-title">12 Architectural Decisions</div>
              <div class="glance-sub">Audit trail & Model C lock</div>
            </div>
            <div class="glance-arrow">→</div>
          </div>

          <div class="glance-card" onclick="switchResearchTab('tech-sensitivity')">
            <div class="glance-info">
              <div class="glance-title">Sensitivity Analyses</div>
              <div class="glance-sub">Smoothing, Shrinkage & LOCO tests</div>
            </div>
            <div class="glance-arrow">→</div>
          </div>

          <div class="glance-card" onclick="switchResearchTab('tech-qa')">
            <div class="glance-info">
              <div class="glance-title">Validation & QA Suite</div>
              <div class="glance-sub">136 / 136 tests passed (100%)</div>
            </div>
            <div class="glance-arrow">→</div>
          </div>
        </div>
      </section>

    </div>

    <!-- ====================================================================
         PAGE 2: BATTING INTELLIGENCE
         ==================================================================== -->
    <div id="page-batting" class="page-destination">
      
      <div class="discipline-header">
        <div class="discipline-title-group">
          <h1 class="discipline-h1">Batting Intelligence</h1>
          <div class="discipline-desc">
            Official Model C point-estimate rankings across 129 qualified batters. Stratified by Impact Rate (runs added above situational par), Resilience (strike rate delta above role par), and Match-to-Match Repeatability MAD.
          </div>
        </div>
        <div class="crpi-score-badge">
          <div class="crpi-score-val tabular">129</div>
          <div class="crpi-score-lbl">Qualified Batters</div>
        </div>
      </div>

      <!-- 10 Batters List -->
      <div class="ranked-cards-container" id="battingRankingCards">
        <!-- Rendered dynamically -->
      </div>
    </div>

    <!-- ====================================================================
         PAGE 3: BOWLING INTELLIGENCE
         ==================================================================== -->
    <div id="page-bowling" class="page-destination">
      
      <div class="discipline-header">
        <div class="discipline-title-group">
          <h1 class="discipline-h1">Bowling Intelligence</h1>
          <div class="discipline-desc">
            Official Model C point-estimate rankings across 141 qualified bowlers. Tailored for situational run suppression, phase par baselines, dot ball pressure creation, and death overs volatility damping.
          </div>
        </div>
        <div class="crpi-score-badge" style="background:rgba(14,165,233,0.08); border-color:rgba(14,165,233,0.25);">
          <div class="crpi-score-val tabular">141</div>
          <div class="crpi-score-lbl" style="color:var(--rr-blue-light);">Qualified Bowlers</div>
        </div>
      </div>

      <!-- Bowling Resilience Sign Convention Callout -->
      <div class="info-callout-banner">
        <div class="callout-icon">ℹ️</div>
        <div class="callout-content">
          <div class="callout-title">Prominent Methodology Note: Bowling Resilience Sign Convention</div>
          <div class="callout-text">
            In CRPI v3.8, bowling resilience is defined as <strong>Resilience = base_econ_adj - hp_econ &gt; 0</strong>. When a bowler operates under extreme crisis (Q &gt;= 70.0), raw economy rates escalate naturally due to desperate batting attack. A positive resilience value represents runs prevented per over relative to role expectation. A higher positive number indicates superior crisis run suppression.
          </div>
        </div>
      </div>

      <!-- 10 Bowlers List -->
      <div class="ranked-cards-container" id="bowlingRankingCards">
        <!-- Rendered dynamically -->
      </div>
    </div>

    <!-- ====================================================================
         PAGE 4: PLAYER LAB (ANALYTICAL WORKSPACE)
         ==================================================================== -->
    <div id="page-player-lab" class="page-destination">
      
      <div class="discipline-header">
        <div class="discipline-title-group">
          <h1 class="discipline-h1">Player Lab: Analytical Workspace</h1>
          <div class="discipline-desc">
            Interactive multi-dimensional evaluation environment spanning all 270 qualified player records. Perform deep filtering, sample density scatter analysis, and head-to-head metric comparisons.
          </div>
        </div>
      </div>

      <!-- Filter Controls Panel -->
      <div class="lab-controls-panel">
        <div class="filter-input-group">
          <label class="filter-label">Search Player</label>
          <input type="text" id="labSearchInput" class="search-input" placeholder="Type player name..." oninput="applyLabFilters()"/>
        </div>

        <div class="filter-input-group">
          <label class="filter-label">Discipline</label>
          <div class="discipline-pills">
            <button class="disc-pill active" data-disc="all" onclick="setLabDiscipline('all')">All (270)</button>
            <button class="disc-pill" data-disc="batting" onclick="setLabDiscipline('batting')">Batters (129)</button>
            <button class="disc-pill" data-disc="bowling" onclick="setLabDiscipline('bowling')">Bowlers (141)</button>
          </div>
        </div>

        <div class="filter-input-group">
          <label class="filter-label">Tactical Role</label>
          <select id="labRoleSelect" class="select-input" onchange="applyLabFilters()">
            <option value="all">All Tactical Roles</option>
          </select>
        </div>

        <div class="filter-input-group">
          <label class="filter-label">Reliability Tier</label>
          <select id="labTierSelect" class="select-input" onchange="applyLabFilters()">
            <option value="all">All Reliability Tiers</option>
            <option value="High Reliability">High Reliability</option>
            <option value="Moderate Reliability">Moderate Reliability</option>
            <option value="Moderate Shortlist Evidence">Moderate Shortlist Evidence</option>
            <option value="Sample Sensitive">Sample Sensitive</option>
          </select>
        </div>

        <div class="filter-input-group">
          <label class="filter-label">Sort By</label>
          <select id="labSortSelect" class="select-input" onchange="applyLabFilters()">
            <option value="crpi_score">CRPI Score (High to Low)</option>
            <option value="hp_balls">HP Balls Faced/Bowled</option>
            <option value="resilience">Resilience Delta</option>
            <option value="mad">Repeatability (Lowest MAD)</option>
            <option value="unconditional_retention_prob">Retention Probability</option>
          </select>
        </div>
      </div>

      <!-- Workspace Split: Interactive Scatter Plot + Head-to-Head Comparison -->
      <div class="lab-workspace-grid">
        <!-- Interactive Scatter Plot -->
        <div class="scatter-plot-card">
          <div class="chart-header-row">
            <div class="chart-title">Sample Density vs. CRPI Score Landscape</div>
            <div class="badge-status" style="font-size:11px; color:var(--text-muted);">X: HP Balls • Y: CRPI Score</div>
          </div>
          <canvas id="playerScatterCanvas"></canvas>
          <div style="font-size:11px; color:var(--text-muted); display:flex; justify-content:space-between;">
            <span>Hover on any point to preview player • Click to inspect profile</span>
            <span>Highlighted with Gold Ring = Official Top 10</span>
          </div>
        </div>

        <!-- Head-to-Head Comparison Card -->
        <div class="comparison-card">
          <div class="chart-header-row">
            <div class="chart-title">Head-to-Head Player Comparison</div>
            <div class="badge-status" style="font-size:11px; color:var(--rr-pink-light);">Direct Metric Deltas</div>
          </div>

          <div class="h2h-selectors">
            <select id="h2hPlayerA" class="select-input" onchange="updateH2HComparison()"></select>
            <div class="vs-badge">VS</div>
            <select id="h2hPlayerB" class="select-input" onchange="updateH2HComparison()"></select>
          </div>

          <div class="h2h-metrics-table" id="h2hMetricsContainer">
            <!-- Rendered dynamically -->
          </div>
        </div>
      </div>

      <!-- Full Filterable Data Table -->
      <div class="lab-table-container">
        <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:14px;">
          <div style="font-size:14px; font-weight:700; color:#FFFFFF;" id="labTableCount">Showing 270 Records</div>
          <div style="font-size:11.5px; color:var(--text-muted);">Click any row to open analytical dossier</div>
        </div>
        <table class="crpi-data-table">
          <thead>
            <tr>
              <th onclick="sortTableBy('qualified_rank')">Rank</th>
              <th onclick="sortTableBy('player_name')">Player Name</th>
              <th onclick="sortTableBy('discipline')">Discipline</th>
              <th onclick="sortTableBy('role')">Tactical Role</th>
              <th onclick="sortTableBy('crpi_score')">CRPI Score</th>
              <th onclick="sortTableBy('hp_balls')">HP Sample</th>
              <th onclick="sortTableBy('resilience')">Resilience</th>
              <th onclick="sortTableBy('mad')">Match MAD</th>
              <th onclick="sortTableBy('unconditional_retention_prob')">Retention %</th>
              <th onclick="sortTableBy('reliability_tier')">Reliability Tier</th>
            </tr>
          </thead>
          <tbody id="labTableBody">
            <!-- Rendered dynamically -->
          </tbody>
        </table>
      </div>

    </div>

    <!-- ====================================================================
         PAGE 5: RESEARCH & EVIDENCE (11 TECHNICAL SECTIONS)
         ==================================================================== -->
    <div id="page-research" class="page-destination">
      
      <div class="discipline-header">
        <div class="discipline-title-group">
          <h1 class="discipline-h1">Research & Evidence Repository</h1>
          <div class="discipline-desc">
            Complete architectural documentation, mathematical specifications, sensitivity stress tests, 1,000-replicate bootstrap uncertainty distributions, and verifiable audit records.
          </div>
        </div>
      </div>

      <div class="research-layout">
        <!-- Sidebar Navigation for 11 Sections -->
        <aside class="research-sidebar">
          <div class="research-tab-link active" onclick="switchResearchTab('tech-methodology')">
            <span>1. Methodology & Math</span>
            <span style="font-size:10px;">📐</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-data-eng')">
            <span>2. Data Engineering & State</span>
            <span style="font-size:10px;">⚙️</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-baselines')">
            <span>3. Pressure & Baselines</span>
            <span style="font-size:10px;">🎯</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-experiments')">
            <span>4. Model Decision Register</span>
            <span style="font-size:10px;">📋</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-timeline')">
            <span>5. Phase Timeline (1 to 6.2.3)</span>
            <span style="font-size:10px;">⏳</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-sensitivity')">
            <span>6. Sensitivity Analyses</span>
            <span style="font-size:10px;">🔬</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-bootstrap')">
            <span>7. Bootstrap Uncertainty</span>
            <span style="font-size:10px;">📊</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-qa')">
            <span>8. Validation & QA Suite</span>
            <span style="font-size:10px;">✅</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-governance')">
            <span>9. Governance & Standards</span>
            <span style="font-size:10px;">⚖️</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-limitations')">
            <span>10. Limitations & Boundaries</span>
            <span style="font-size:10px;">⚠️</span>
          </div>
          <div class="research-tab-link" onclick="switchResearchTab('tech-artifacts')">
            <span>11. Project Artifact Library</span>
            <span style="font-size:10px;">📁</span>
          </div>
        </aside>

        <!-- Technical Content Area -->
        <div class="research-content-area">
          
          <!-- Section 1: Methodology -->
          <div id="tech-methodology" class="tech-sub-section active">
            <h2 class="tech-title">1. Methodology & Mathematical Architecture</h2>
            <div class="tech-subtitle">Hierarchical Empirical Bayes Formulation of Cricket Pressure Reliability (CRPI v3.8)</div>

            <p class="prose">
              The CRPI framework resolves traditional statistical distortions by conditioning player performance on the exact leverage state of every delivery. The composite score evaluates three orthogonal dimensions of performance under acute crisis (Q &gt;= 70.0):
            </p>

            <div class="math-formula-box">
Score_raw,i = 50 + 10 × [ 0.60 × Z_impact,i + 0.20 × Z_resilience,i - 0.20 × Z_mad,i ]
            </div>

            <p class="prose">
              <strong>Z-Score Standardization:</strong> Each metric is standardized against the candidate's tactical role peer group (mu_role, sigma_role) rather than a pooled population, ensuring fair par comparisons between powerplay pacers and death spinners, or opening accumulators and death finishers.
            </p>

            <div class="math-formula-box">
Z_k,i = ( X_k,i - mu_role(i),k ) / sigma_role(i),k
            </div>

            <p class="prose">
              <strong>Sample-Size Regularization (Empirical Bayes Shrinkage):</strong> Small samples are regularized toward the role mean (mu_role) with shrinkage parameter kp = 5.0, eliminating small-sample noise while respecting high-volume proof:
            </p>

            <div class="math-formula-box">
w_i = n_i / ( n_i + kp )    where  kp = 5.0
Score_shrunk,i = w_i × Score_raw,i + ( 1 - w_i ) × mu_role,raw
            </div>

            <p class="prose">
              <strong>Primary Model Lock:</strong> Under Model C, the competition tier multiplier is uniform (m_tier = 1.00). This eliminates artificial tier penalties and preserves mathematical parity across international and franchise datasets.
            </p>
          </div>

          <!-- Section 2: Data Engineering -->
          <div id="tech-data-eng" class="tech-sub-section">
            <h2 class="tech-title">2. Data Engineering & Cricket State Reconstruction</h2>
            <div class="tech-subtitle">Ball-by-Ball Match Leverage Reconstruction across 826 Matches</div>

            <p class="prose">
              Operating under strict <strong>Policy A</strong>, the primary training set isolates <strong>826 completed 20-over fixtures (195,210 deliveries)</strong> from 2022 to 2026. Rain-shortened fixtures (41 matches) and Super Overs (38 deliveries) were quarantined into supplementary audit sets to prevent distorted required run rates from contaminating situational baselines.
            </p>

            <div class="math-formula-box">
Primary Population (Policy A):
- 826 Completed Standard 20-over Matches
- 195,210 Regular Legal Deliveries
- 60,219 High-Pressure Deliveries (Q &gt;= 70.0)
- Net Bowling Denominators: N_impact = N_legal - N_byes
            </div>

            <p class="prose">
              Bowling event accounting explicitly protects bowling impact denominators from neutral extras (byes and leg-byes) while attributing wides and no-balls directly to the bowler's debit ledger.
            </p>
          </div>

          <!-- Section 3: Pressure & Baselines -->
          <div id="tech-baselines" class="tech-sub-section">
            <h2 class="tech-title">3. Pressure Identification & Expected Baselines</h2>
            <div class="tech-subtitle">Continuous Match Leverage Index Q and Role-Stratified Crisis Baselines</div>

            <p class="prose">
              Every delivery is indexed with a continuous pressure metric Q in [0, 100], formulated from required run rate steepness, wickets lost in hand, boundary pressure, and innings phase leverage. The crisis threshold is locked at Q &gt;= 70.0, isolating the top 30.8% acute leverage deliveries.
            </p>

            <div class="math-formula-box">
Crisis Partition:
- Low-to-Moderate Pressure: Q &lt; 70.0 (134,991 deliveries, 69.2%)
- High Pressure Crisis State: Q &gt;= 70.0 (60,219 deliveries, 30.8%)
            </div>

            <p class="prose">
              Role baselines are computed hierarchically: Batters are segmented into Top Order, Middle Order, and Finisher; Bowlers into Powerplay Specialist, Middle Specialist, Death Specialist, and Multi-Phase.
            </p>
          </div>

          <!-- Section 4: Model Decision Register -->
          <div id="tech-experiments" class="tech-sub-section">
            <h2 class="tech-title">4. Model Experiments & Decision Register</h2>
            <div class="tech-subtitle">The 12 Authoritative Architectural Decisions Governing CRPI Development</div>

            <div id="decisionRegisterContainer" style="display:flex; flex-direction:column; gap:12px;">
              <!-- Rendered dynamically -->
            </div>
          </div>

          <!-- Section 5: Timeline -->
          <div id="tech-timeline" class="tech-sub-section">
            <h2 class="tech-title">5. Full Project Phase Timeline</h2>
            <div class="tech-subtitle">Chronological Trajectory Across All 14 Project Milestones</div>

            <div id="timelineContainer" style="display:flex; flex-direction:column; gap:14px;">
              <!-- Rendered dynamically -->
            </div>
          </div>

          <!-- Section 6: Sensitivity Analyses -->
          <div id="tech-sensitivity" class="tech-sub-section">
            <h2 class="tech-title">6. Statistical Sensitivity Analyses</h2>
            <div class="tech-subtitle">Parameter Stress-Testing: Smoothing, Shrinkage, Phase Conditioning & LOCO</div>

            <p class="prose">
              To verify structural robustness, Model C was evaluated across four rigorous sensitivity regimes:
            </p>

            <div class="math-formula-box">
1. Shrinkage Parameter Sensitivity (kp in [2.0, 10.0]):
   - Matthew Wade rank remains #1 for kp &lt;= 6.0; transitions to #2 at kp=8.0 and #4 at kp=10.0.
   - Tilak Varma (873 HP balls) demonstrates near-zero sensitivity (rank #4 across all kp).

2. Competition Tier Sensitivity (m_tier in [0.85, 1.00]):
   - Confirms Model D artificially compresses non-IPL performers; Model C restores statistical parity.

3. Wade Leave-One-Competition-Out (LOCO):
   - 100% of Wade's 208 high-pressure balls occurred in bilateral T20Is. Disclosed under Sample-Sensitive classification.
            </div>
          </div>

          <!-- Section 7: Bootstrap Uncertainty -->
          <div id="tech-bootstrap" class="tech-sub-section">
            <h2 class="tech-title">7. Bootstrap Uncertainty & Retention Denominators</h2>
            <div class="tech-subtitle">1,000-Replicate Block Bootstrap and Exact Mathematical Denominator Audit</div>

            <p class="prose">
              CRPI v3.8 implements a 1,000-iteration match-level block bootstrap (Seed 42) to establish 90% and 95% rank confidence intervals and Top-10 retention probabilities.
            </p>

            <div class="math-formula-box">
Retention Probability Definitions:
1. Unconditional Retention:
   P(Top10_unconditional) = top10_appearances / 1,000 Total Replicates
   (Failed replicate qualification treated as non-retention)

2. Conditional Retention:
   P(Top10_conditional) = top10_appearances / eligible_iterations
   (Retention conditioned on satisfying sample gate in drawn replicate)
            </div>

            <p class="prose">
              For example, Sai Kishore achieved 744 Top-10 appearances across 806 eligible replicates, yielding <strong>74.4% unconditional retention</strong> and <strong>92.3% conditional retention</strong>.
            </p>
          </div>

          <!-- Section 8: Validation & QA -->
          <div id="tech-qa" class="tech-sub-section">
            <h2 class="tech-title">8. Validation & Quality Assurance Suite</h2>
            <div class="tech-subtitle">136 Automated Tests Across 11 Modules (100% Pass Rate)</div>

            <div class="math-formula-box">
Automated Test Verification Matrix:
- Unit & Scoring Engine: 92 Tests (PASS)
- Statistical Challenge Parity: 8 Tests (PASS)
- Mathematical Reconciliation: 9 Tests (PASS)
- Numerical Exception Closure: 9 Tests (PASS)
- Bootstrap Scoring Parity & Identity: 8 Tests (PASS)
- Total Suite: 136 Passed, 0 Failed, 0 Skipped (100% Pass Rate)
            </div>

            <p class="prose">
              The no-resampling identity test verified that the bootstrap pipeline executed on unperturbed weights reproduces the primary scorer exactly with maximum floating-point error delta &lt;= 7.11e-15.
            </p>
          </div>

          <!-- Section 9: Governance & Standards -->
          <div id="tech-governance" class="tech-sub-section">
            <h2 class="tech-title">9. Governance, Restrictions & Reproducibility</h2>
            <div class="tech-subtitle">Permanent Locks, Governance Boundaries & Prohibition of Acquisition Terminology</div>

            <p class="prose">
              CRPI v3.8 operates under permanently locked parameters:
            </p>
            <ul style="margin-left:24px; color:var(--text-secondary); line-height:1.7;">
              <li>Primary Model Lock: Model C (kp = 5.0, uniform tier multiplier = 1.00).</li>
              <li>Component Weights: Situational Impact 60%, Role Resilience 20%, Match Repeatability MAD -20%.</li>
              <li>Strict Prohibition of Auction / Acquisition Terminology: The framework evaluates solely player pressure performance and reliability, containing zero recruitment, bidding, purse, or contract language.</li>
              <li>Official Selections Frozen: Exactly 10 batters and 10 bowlers in their locked order.</li>
            </ul>
          </div>

          <!-- Section 10: Limitations -->
          <div id="tech-limitations" class="tech-sub-section">
            <h2 class="tech-title">10. Limitations & Responsible Interpretation</h2>
            <div class="tech-subtitle">Boundary Conditions, Sample Constraints & Responsible Franchise Utilization</div>

            <p class="prose">
              Franchise decision-makers must interpret CRPI outputs alongside qualitative intelligence:
            </p>
            <ul style="margin-left:24px; color:var(--text-secondary); line-height:1.7;">
              <li><strong>Sample Density Boundaries:</strong> Players with modest sample sizes (e.g. Naman Dhir, 234 balls; Sai Kishore, 166 balls) exhibit wider rank dispersion under bootstrap perturbations.</li>
              <li><strong>Opposition Quality:</strong> Bilateral T20I matches against associate opponents are filtered, but subtle strength variations exist.</li>
              <li><strong>Fielding & Captaincy:</strong> CRPI isolates batting and bowling reliability; non-ball actions are excluded from the quantitative composite.</li>
            </ul>
          </div>

          <!-- Section 11: Artifact Library -->
          <div id="tech-artifacts" class="tech-sub-section">
            <h2 class="tech-title">11. Project Artifact Library</h2>
            <div class="tech-subtitle">Catalog of Verifiable Reports, Datasets, Visualizations & Executable Scripts</div>

            <div id="artifactLibraryContainer" style="display:flex; flex-direction:column; gap:8px;">
              <!-- Rendered dynamically -->
            </div>
          </div>

        </div>
      </div>

    </div>

  </main>

  <!-- Player Profile Slide-Over Drawer / Modal -->
  <div class="profile-drawer-overlay" id="profileDrawerOverlay" onclick="closeProfileDrawer(event)">
    <div class="profile-drawer" id="profileDrawer" onclick="event.stopPropagation()">
      <div class="drawer-header">
        <div>
          <div class="drawer-badges-row" id="drawerBadges"></div>
          <h2 class="drawer-player-title" id="drawerPlayerName">Player Name</h2>
          <div style="font-size:12px; color:var(--text-muted);" id="drawerPlayerSub">Role & ID</div>
        </div>
        <button class="drawer-close-btn" onclick="closeProfileDrawer()">&times;</button>
      </div>

      <div id="drawerBody">
        <!-- Dynamically Populated Dossier -->
      </div>
    </div>
  </div>

  <!-- Footer -->
  <footer class="app-footer">
    <div class="footer-tribute">
      made by Ch Ramakrishna with <span class="footer-heart">❤️</span>
    </div>
    <div class="footer-governance">
      CRPI v3.8 — Cricket Pressure Reliability Intelligence • Rajasthan Royals | SupeRR Selector Season 2 (Round 1)<br/>
      Governing Architecture: Model C (kp = 5.0, uniform tier multiplier = 1.00) • Evaluated across 826 matches (195,210 deliveries).<br/>
      Author: Ramakrishna Chitiprolu • Strict Policy A Governance Verified.
    </div>
  </footer>

  <!-- Load Data Object -->
  <script src="dashboard_data.js"></script>
  <script>
    if (typeof CRPI_DATA === 'undefined') {
      console.warn("External dashboard_data.js not detected; falling back to embedded dataset.");
      window.CRPI_DATA = __DATA_JSON_PLACEHOLDER__;
    }
  </script>

  <!-- Application Logic -->
  <script>
    const D = window.CRPI_DATA;
    let currentNav = 'overview';
    let currentMode = 'executive';
    let labDiscipline = 'all';
    let labSortCol = 'crpi_score';
    let labSortAsc = false;
    let overviewBattingExpanded = false;
    let overviewBowlingExpanded = false;

    window.addEventListener('DOMContentLoaded', () => {
      initNavigation();
      initModeToggle();
      renderOverviewPerformers();
      renderBattingCards();
      renderBowlingCards();
      initPlayerLab();
      renderResearchData();
      initCanvases();
      handleHashChange();
    });

    function switchNav(dest) {
      currentNav = dest;
      document.querySelectorAll('.nav-item').forEach(el => {
        el.classList.toggle('active', el.dataset.dest === dest);
      });
      document.querySelectorAll('.page-destination').forEach(el => {
        el.classList.toggle('active', el.id === 'page-' + dest);
      });
      window.location.hash = dest;
      window.scrollTo({ top: 0, behavior: 'smooth' });

      if (dest === 'overview') setTimeout(drawHeroPressureCanvas, 50);
      if (dest === 'player-lab') setTimeout(drawPlayerScatterCanvas, 50);
    }

    function initNavigation() {
      document.querySelectorAll('.nav-item').forEach(el => {
        el.addEventListener('click', (e) => {
          e.preventDefault();
          switchNav(el.dataset.dest);
        });
      });
      window.addEventListener('hashchange', handleHashChange);
    }

    function handleHashChange() {
      const hash = window.location.hash.replace('#', '');
      if (['overview', 'batting', 'bowling', 'player-lab', 'research'].includes(hash)) {
        switchNav(hash);
      }
    }

    function initModeToggle() {
      const btnExec = document.getElementById('btnModeExec');
      const btnAnalyst = document.getElementById('btnModeAnalyst');

      btnExec.addEventListener('click', () => {
        currentMode = 'executive';
        btnExec.classList.add('active');
        btnAnalyst.classList.remove('active', 'analyst-active');
        document.body.classList.remove('analyst-mode');
      });

      btnAnalyst.addEventListener('click', () => {
        currentMode = 'analyst';
        btnAnalyst.classList.add('active', 'analyst-active');
        btnExec.classList.remove('active');
        document.body.classList.add('analyst-mode');
      });
    }

    function renderOverviewPerformers() {
      const bList = document.getElementById('overviewBattingList');
      const wList = document.getElementById('overviewBowlingList');

      const batPlayers = overviewBattingExpanded ? D.top10_batters : D.top10_batters.slice(0, 5);
      const bowlPlayers = overviewBowlingExpanded ? D.top10_bowlers : D.top10_bowlers.slice(0, 5);

      bList.innerHTML = batPlayers.map(p => `
        <div class="performer-row" onclick="openPlayerProfile('${p.player_id}', 'batting')">
          <div class="performer-rank ${p.qualified_rank === 1 ? 'rank-1' : (p.qualified_rank <= 3 ? 'rank-2' : '')}">${p.qualified_rank}</div>
          <div class="performer-identity">
            <div class="performer-name">${p.player_name}</div>
            <div class="performer-role">${p.role}</div>
          </div>
          <div class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier}</div>
          <div class="performer-metric">
            <div class="metric-main tabular">+${p.delta_sr.toFixed(1)} SR</div>
            <div class="metric-sub tabular">${p.hp_balls} balls</div>
          </div>
          <div class="performer-score-badge">
            <div class="score-number tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="score-label">CRPI</div>
          </div>
        </div>
      `).join('');

      wList.innerHTML = bowlPlayers.map(p => `
        <div class="performer-row" onclick="openPlayerProfile('${p.player_id}', 'bowling')">
          <div class="performer-rank ${p.qualified_rank === 1 ? 'rank-1' : (p.qualified_rank <= 3 ? 'rank-2' : '')}">${p.qualified_rank}</div>
          <div class="performer-identity">
            <div class="performer-name">${p.player_name}</div>
            <div class="performer-role">${p.role}</div>
          </div>
          <div class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier}</div>
          <div class="performer-metric">
            <div class="metric-main tabular">+${p.delta_econ.toFixed(2)} RPO</div>
            <div class="metric-sub tabular">${p.hp_balls} balls</div>
          </div>
          <div class="performer-score-badge">
            <div class="score-number tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="score-label">CRPI</div>
          </div>
        </div>
      `).join('');
    }

    function toggleOverviewBatting() {
      overviewBattingExpanded = !overviewBattingExpanded;
      document.getElementById('btnToggleBattingExpand').innerText = overviewBattingExpanded ? 'Show Top 5 Batters ↑' : 'Show Full Top 10 Batters ↓';
      renderOverviewPerformers();
    }

    function toggleOverviewBowling() {
      overviewBowlingExpanded = !overviewBowlingExpanded;
      document.getElementById('btnToggleBowlingExpand').innerText = overviewBowlingExpanded ? 'Show Top 5 Bowlers ↑' : 'Show Full Top 10 Bowlers ↓';
      renderOverviewPerformers();
    }

    function renderBattingCards() {
      const container = document.getElementById('battingRankingCards');
      container.innerHTML = D.top10_batters.map(p => `
        <div class="player-rank-card" onclick="openPlayerProfile('${p.player_id}', 'batting')">
          <div class="rank-box ${p.qualified_rank === 1 ? 'r1' : ''}">#${p.qualified_rank}</div>
          
          <div class="player-main-info">
            <div class="player-name-large">${p.player_name}</div>
            <div class="player-tags">
              <span class="role-badge">${p.role}</span>
              <span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier}</span>
            </div>
          </div>

          <div class="component-decomp-wrap">
            <div class="decomp-labels">
              <span>Impact: <strong>+${p.impact_rate.toFixed(1)}</strong></span>
              <span>Resilience: <strong>+${p.delta_sr.toFixed(1)} SR</strong></span>
              <span>MAD: <strong>${p.mad.toFixed(1)}</strong></span>
            </div>
            <div class="decomp-bar">
              <div class="bar-seg-impact" style="width: 60%;"></div>
              <div class="bar-seg-resilience" style="width: 25%;"></div>
              <div class="bar-seg-repeatability" style="width: 15%;"></div>
            </div>
          </div>

          <div class="player-stat-col">
            <div class="p-stat-val tabular">${p.hp_balls} HP Balls (${p.hp_matches}m)</div>
            <div class="p-stat-lbl">95% CI: [${p.rank_ci_95_low.toFixed(0)}, ${p.rank_ci_95_high.toFixed(0)}] • Ret: ${(p.unconditional_retention_prob * 100).toFixed(1)}%</div>
          </div>

          <div class="crpi-score-badge">
            <div class="crpi-score-val tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="crpi-score-lbl">Model C</div>
          </div>

          <div class="action-arrow">Inspect Dossier →</div>
        </div>
      `).join('');
    }

    function renderBowlingCards() {
      const container = document.getElementById('bowlingRankingCards');
      container.innerHTML = D.top10_bowlers.map(p => `
        <div class="player-rank-card" onclick="openPlayerProfile('${p.player_id}', 'bowling')">
          <div class="rank-box ${p.qualified_rank === 1 ? 'r1' : ''}">#${p.qualified_rank}</div>
          
          <div class="player-main-info">
            <div class="player-name-large">${p.player_name}</div>
            <div class="player-tags">
              <span class="role-badge">${p.role}</span>
              <span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier}</span>
            </div>
          </div>

          <div class="component-decomp-wrap">
            <div class="decomp-labels">
              <span>Impact: <strong>+${p.impact_rate.toFixed(1)}</strong></span>
              <span>Resilience: <strong>+${p.delta_econ.toFixed(2)} RPO</strong></span>
              <span>MAD: <strong>${p.mad.toFixed(1)}</strong></span>
            </div>
            <div class="decomp-bar">
              <div class="bar-seg-impact" style="width: 60%; background:var(--rr-blue-light);"></div>
              <div class="bar-seg-resilience" style="width: 25%; background:var(--tier-high);"></div>
              <div class="bar-seg-repeatability" style="width: 15%; background:var(--gold-rank1);"></div>
            </div>
          </div>

          <div class="player-stat-col">
            <div class="p-stat-val tabular">${p.hp_balls} HP Balls (${p.hp_matches}m)</div>
            <div class="p-stat-lbl">90% CI: [${p.rank_ci_90_low.toFixed(0)}, ${p.rank_ci_90_high.toFixed(0)}] • Ret: ${(p.unconditional_retention_prob * 100).toFixed(1)}%</div>
          </div>

          <div class="crpi-score-badge" style="background:rgba(14,165,233,0.08); border-color:rgba(14,165,233,0.25);">
            <div class="crpi-score-val tabular">${p.crpi_score.toFixed(2)}</div>
            <div class="crpi-score-lbl" style="color:var(--rr-blue-light);">Model C</div>
          </div>

          <div class="action-arrow">Inspect Dossier →</div>
        </div>
      `).join('');
    }

    let filteredPlayers = [];

    function initPlayerLab() {
      populateRoleDropdown();
      populateH2HDropdowns();
      applyLabFilters();
      updateH2HComparison();
    }

    function populateRoleDropdown() {
      const select = document.getElementById('labRoleSelect');
      const roles = new Set();
      D.batters.forEach(p => roles.add(p.role));
      D.bowlers.forEach(p => roles.add(p.role));
      roles.forEach(r => {
        const opt = document.createElement('option');
        opt.value = r;
        opt.innerText = r;
        select.appendChild(opt);
      });
    }

    function setLabDiscipline(disc) {
      labDiscipline = disc;
      document.querySelectorAll('.disc-pill').forEach(el => {
        el.classList.toggle('active', el.dataset.disc === disc);
      });
      applyLabFilters();
    }

    function applyLabFilters() {
      const query = document.getElementById('labSearchInput').value.toLowerCase().trim();
      const roleFilter = document.getElementById('labRoleSelect').value;
      const tierFilter = document.getElementById('labTierSelect').value;
      labSortCol = document.getElementById('labSortSelect').value;

      let list = [];
      if (labDiscipline === 'batting' || labDiscipline === 'all') {
        list = list.concat(D.batters.map(p => ({ ...p, discipline: 'Batting' })));
      }
      if (labDiscipline === 'bowling' || labDiscipline === 'all') {
        list = list.concat(D.bowlers.map(p => ({ ...p, discipline: 'Bowling' })));
      }

      filteredPlayers = list.filter(p => {
        if (query && !p.player_name.toLowerCase().includes(query)) return false;
        if (roleFilter !== 'all' && p.role !== roleFilter) return false;
        if (tierFilter !== 'all' && p.reliability_tier !== tierFilter) return false;
        return true;
      });

      filteredPlayers.sort((a, b) => {
        let va = a[labSortCol];
        let vb = b[labSortCol];
        if (labSortCol === 'mad') return va - vb;
        return vb - va;
      });

      renderLabTable();
      drawPlayerScatterCanvas();
    }

    function renderLabTable() {
      const tbody = document.getElementById('labTableBody');
      const countEl = document.getElementById('labTableCount');
      countEl.innerText = `Showing ${filteredPlayers.length} Records (${labDiscipline.toUpperCase()})`;

      const displayList = filteredPlayers.slice(0, 50);

      tbody.innerHTML = displayList.map(p => `
        <tr onclick="openPlayerProfile('${p.player_id}', '${p.discipline.toLowerCase()}')">
          <td class="tabular"><strong>#${p.qualified_rank}</strong></td>
          <td style="font-weight:700; color:#FFFFFF;">${p.player_name}</td>
          <td><span class="role-badge" style="color:${p.discipline === 'Batting' ? 'var(--rr-pink-light)' : 'var(--rr-blue-light)'};">${p.discipline}</span></td>
          <td>${p.role}</td>
          <td class="tabular" style="font-weight:700; color:#FFFFFF;">${p.crpi_score.toFixed(2)}</td>
          <td class="tabular">${p.hp_balls} b</td>
          <td class="tabular" style="color:${p.delta_sr !== undefined ? (p.delta_sr >= 0 ? 'var(--tier-high)' : 'var(--text-muted)') : (p.delta_econ >= 0 ? 'var(--tier-high)' : 'var(--text-muted)')};">
            ${p.delta_sr !== undefined ? (p.delta_sr >= 0 ? '+' : '') + p.delta_sr.toFixed(1) + ' SR' : (p.delta_econ >= 0 ? '+' : '') + p.delta_econ.toFixed(2) + ' RPO'}
          </td>
          <td class="tabular">${p.mad.toFixed(1)}</td>
          <td class="tabular">${(p.unconditional_retention_prob * 100).toFixed(1)}%</td>
          <td><span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier}</span></td>
        </tr>
      `).join('');
    }

    function sortTableBy(col) {
      if (labSortCol === col) {
        labSortAsc = !labSortAsc;
      } else {
        labSortCol = col;
        labSortAsc = false;
      }
      applyLabFilters();
    }

    function populateH2HDropdowns() {
      const selA = document.getElementById('h2hPlayerA');
      const selB = document.getElementById('h2hPlayerB');
      
      const allP = [...D.batters.map(p => ({ ...p, tag: '[BAT]' })), ...D.bowlers.map(p => ({ ...p, tag: '[BOWL]' }))];
      allP.forEach((p, idx) => {
        const optA = document.createElement('option');
        optA.value = p.player_id + '|' + (p.tag.includes('BAT') ? 'batting' : 'bowling');
        optA.innerText = `${p.tag} #${p.qualified_rank} ${p.player_name} (${p.crpi_score.toFixed(2)})`;
        
        const optB = optA.cloneNode(true);
        selA.appendChild(optA);
        selB.appendChild(optB);
      });

      selA.selectedIndex = 0;
      selB.selectedIndex = 1;
    }

    function updateH2HComparison() {
      const valA = document.getElementById('h2hPlayerA').value.split('|');
      const valB = document.getElementById('h2hPlayerB').value.split('|');

      const pA = (valA[1] === 'batting' ? D.batters : D.bowlers).find(x => x.player_id == valA[0]);
      const pB = (valB[1] === 'batting' ? D.batters : D.bowlers).find(x => x.player_id == valB[0]);

      if (!pA || !pB) return;

      const container = document.getElementById('h2hMetricsContainer');
      const metrics = [
        { label: 'CRPI Score', a: pA.crpi_score.toFixed(2), b: pB.crpi_score.toFixed(2), win: pA.crpi_score > pB.crpi_score ? 'a' : 'b' },
        { label: 'HP Sample (Balls)', a: pA.hp_balls, b: pB.hp_balls, win: pA.hp_balls > pB.hp_balls ? 'a' : 'b' },
        { label: 'Situational Impact', a: pA.impact_rate.toFixed(1), b: pB.impact_rate.toFixed(1), win: pA.impact_rate > pB.impact_rate ? 'a' : 'b' },
        { label: 'Role Resilience', a: (pA.delta_sr || pA.delta_econ).toFixed(2), b: (pB.delta_sr || pB.delta_econ).toFixed(2), win: (pA.delta_sr || pA.delta_econ) > (pB.delta_sr || pB.delta_econ) ? 'a' : 'b' },
        { label: 'Repeatability MAD', a: pA.mad.toFixed(1), b: pB.mad.toFixed(1), win: pA.mad < pB.mad ? 'a' : 'b' },
        { label: 'Retention Prob', a: (pA.unconditional_retention_prob * 100).toFixed(1) + '%', b: (pB.unconditional_retention_prob * 100).toFixed(1) + '%', win: pA.unconditional_retention_prob > pB.unconditional_retention_prob ? 'a' : 'b' }
      ];

      container.innerHTML = metrics.map(m => `
        <div class="h2h-metric-row">
          <div class="h2h-val val-left tabular" style="color:${m.win === 'a' ? 'var(--tier-high)' : 'var(--text-secondary)'};">${m.a}</div>
          <div class="h2h-lbl">${m.label}</div>
          <div class="h2h-val val-right tabular" style="color:${m.win === 'b' ? 'var(--tier-high)' : 'var(--text-secondary)'};">${m.b}</div>
        </div>
      `).join('');
    }

    function switchResearchTab(tabId) {
      switchNav('research');
      document.querySelectorAll('.research-tab-link').forEach(el => {
        el.classList.toggle('active', el.getAttribute('onclick').includes(tabId));
      });
      document.querySelectorAll('.tech-sub-section').forEach(el => {
        el.classList.toggle('active', el.id === tabId);
      });
    }

    function renderResearchData() {
      const decContainer = document.getElementById('decisionRegisterContainer');
      decContainer.innerHTML = D.decision_register.map(d => `
        <div style="background:rgba(22,34,61,0.4); border:1px solid var(--border-subtle); border-radius:8px; padding:14px 18px;">
          <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:6px;">
            <strong style="color:var(--rr-pink-light); font-size:12px;">DECISION #${d.decision_id}: ${d.title}</strong>
            <span style="font-size:10px; color:var(--text-muted);">Phase ${d.phase_governing}</span>
          </div>
          <div style="font-size:12px; color:#FFFFFF; margin-bottom:4px;"><strong>Adopted Choice:</strong> ${d.adopted_choice}</div>
          <div style="font-size:11.5px; color:var(--text-secondary); line-height:1.4;">${d.rationale}</div>
        </div>
      `).join('');

      const timeContainer = document.getElementById('timelineContainer');
      timeContainer.innerHTML = D.project_phases.map(ph => `
        <div style="border-left:3px solid var(--rr-pink); padding-left:14px; margin-bottom:10px;">
          <div style="font-size:11px; font-weight:700; color:var(--rr-pink-light);">${ph.phase_id} • ${ph.phase_name}</div>
          <div style="font-size:12.5px; font-weight:600; color:#FFFFFF; margin:2px 0;">${ph.core_mandate}</div>
          <div style="font-size:11.5px; color:var(--text-secondary);">${ph.key_deliverables}</div>
        </div>
      `).join('');

      const artContainer = document.getElementById('artifactLibraryContainer');
      const artifacts = [
        { name: 'CRPI_V3_8_MASTER_FINAL_REPORT.md', desc: 'Master publication report with native mathematical derivations.' },
        { name: 'CRPI_v3_8_Master_Methodology_Report.pdf', desc: 'Publication PDF with native MathML vector typesetting.' },
        { name: 'corrected_model_c_bootstrap_batters.csv', desc: '1,000-replicate bootstrap distributions for 129 qualified batters.' },
        { name: 'corrected_model_c_bootstrap_bowlers.csv', desc: '1,000-replicate bootstrap distributions for 141 qualified bowlers.' },
        { name: 'reliability_tier_threshold_audit.csv', desc: 'Retention denominator audit and reliability stratification register.' },
        { name: 'primary_ranking_integrity_comparison.csv', desc: '270/270 point estimate verification test against baseline.' }
      ];
      artContainer.innerHTML = artifacts.map(a => `
        <div style="display:flex; justify-content:space-between; align-items:center; padding:10px 14px; background:rgba(22,34,61,0.3); border-radius:6px;">
          <div>
            <strong style="color:#FFFFFF; font-size:12.5px;">${a.name}</strong>
            <div style="font-size:11px; color:var(--text-muted);">${a.desc}</div>
          </div>
          <span style="font-size:11px; color:var(--rr-pink-light); font-weight:600;">Audited</span>
        </div>
      `).join('');
    }

    function openPlayerProfile(playerId, discipline) {
      const pool = discipline === 'batting' ? D.batters : D.bowlers;
      const p = pool.find(x => x.player_id == playerId);
      if (!p) return;

      document.getElementById('drawerBadges').innerHTML = `
        <span class="role-badge" style="background:rgba(233,30,99,0.15); color:var(--rr-pink-light);">${p.role}</span>
        <span class="performer-tier-badge tier-${p.reliability_tier.replace(/ /g, '-')}">${p.reliability_tier}</span>
        <span style="font-size:11px; font-weight:700; color:#FFFFFF;">Rank #${p.qualified_rank}</span>
      `;
      document.getElementById('drawerPlayerName').innerText = p.player_name;
      document.getElementById('drawerPlayerSub').innerText = `${discipline.toUpperCase()} DISCIPLINE • PLAYER ID: ${p.player_id} • HP DELIVERIES: ${p.hp_balls}`;

      const body = document.getElementById('drawerBody');
      body.innerHTML = `
        <div style="background:rgba(22,34,61,0.6); border:1px solid var(--border-medium); border-radius:12px; padding:20px; display:flex; justify-content:space-between; align-items:center;">
          <div>
            <div style="font-size:11px; font-weight:700; color:var(--text-muted); text-transform:uppercase;">Model C CRPI Score</div>
            <div style="font-size:36px; font-weight:800; color:#FFFFFF;" class="tabular">${p.crpi_score.toFixed(2)}</div>
            <div style="font-size:11.5px; color:var(--text-secondary);">Raw: ${p.crpi_raw.toFixed(2)} • Shrunk (kp=5.0): ${p.crpi_shrunk.toFixed(2)}</div>
          </div>
          <div style="text-align:right;">
            <div style="font-size:11px; font-weight:700; color:var(--text-muted); text-transform:uppercase;">Top-10 Retention</div>
            <div style="font-size:24px; font-weight:800; color:var(--tier-high);" class="tabular">${(p.unconditional_retention_prob * 100).toFixed(1)}%</div>
            <div style="font-size:11px; color:var(--text-muted);">Cond: ${(p.conditional_retention_prob * 100).toFixed(1)}% (${p.top10_appearances}/${p.evaluations})</div>
          </div>
        </div>

        <div style="background:rgba(11,17,32,0.8); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
          <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:12px; text-transform:uppercase;">Score Component Decomposition</div>
          <div style="display:grid; grid-template-columns:repeat(3, 1fr); gap:12px; text-align:center;">
            <div style="background:rgba(22,34,61,0.4); padding:10px; border-radius:6px;">
              <div style="font-size:10px; color:var(--text-muted); font-weight:700;">IMPACT (60%)</div>
              <div style="font-size:16px; font-weight:700; color:var(--rr-pink-light);" class="tabular">+${p.impact_rate.toFixed(1)}</div>
              <div style="font-size:10px; color:var(--text-dim);">Z = ${p.z_impact.toFixed(2)}</div>
            </div>
            <div style="background:rgba(22,34,61,0.4); padding:10px; border-radius:6px;">
              <div style="font-size:10px; color:var(--text-muted); font-weight:700;">RESILIENCE (20%)</div>
              <div style="font-size:16px; font-weight:700; color:var(--rr-blue-light);" class="tabular">
                ${p.delta_sr !== undefined ? '+' + p.delta_sr.toFixed(1) + ' SR' : '+' + p.delta_econ.toFixed(2) + ' RPO'}
              </div>
              <div style="font-size:10px; color:var(--text-dim);">Z = ${p.z_resilience.toFixed(2)}</div>
            </div>
            <div style="background:rgba(22,34,61,0.4); padding:10px; border-radius:6px;">
              <div style="font-size:10px; color:var(--text-muted); font-weight:700;">REPEATABILITY (-20%)</div>
              <div style="font-size:16px; font-weight:700; color:var(--tier-high);" class="tabular">${p.mad.toFixed(1)} MAD</div>
              <div style="font-size:10px; color:var(--text-dim);">Z = ${p.z_mad.toFixed(2)}</div>
            </div>
          </div>
        </div>

        <div style="background:rgba(11,17,32,0.8); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
          <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:10px; text-transform:uppercase;">1,000-Replicate Bootstrap Uncertainty</div>
          <div style="display:flex; justify-content:space-between; font-size:12px; margin-bottom:8px;">
            <span>Median Rank: <strong style="color:#FFFFFF;">#${p.median_rank.toFixed(1)}</strong></span>
            <span>90% CI: <strong>[${p.rank_ci_90_low.toFixed(0)}, ${p.rank_ci_90_high.toFixed(0)}]</strong></span>
            <span>95% CI: <strong>[${p.rank_ci_95_low.toFixed(0)}, ${p.rank_ci_95_high.toFixed(0)}]</strong></span>
          </div>
          <div style="font-size:11.5px; color:var(--text-secondary); line-height:1.4;">
            Std Error of Rank: <strong>${p.std_rank.toFixed(1)}</strong> • Std Error of Score: <strong>${p.std_score.toFixed(2)}</strong> • Failed qualification draws: <strong>${p.failed_iterations}</strong>/1,000.
          </div>
        </div>

        <div style="background:rgba(11,17,32,0.8); border:1px solid var(--border-subtle); border-radius:10px; padding:16px;">
          <div style="font-size:12px; font-weight:700; color:#FFFFFF; margin-bottom:10px; text-transform:uppercase;">Situational Sample & Match Leverage</div>
          <div style="display:grid; grid-template-columns:repeat(2, 1fr); gap:10px; font-size:12px;">
            <div>High-Pressure Balls: <strong>${p.hp_balls}</strong></div>
            <div>High-Pressure Matches: <strong>${p.hp_matches}</strong></div>
            <div>${p.delta_sr !== undefined ? 'HP Strike Rate: <strong>' + p.hp_sr.toFixed(1) + '</strong>' : 'HP Economy: <strong>' + p.hp_econ.toFixed(2) + '</strong>'}</div>
            <div>${p.delta_sr !== undefined ? 'Base Expected SR: <strong>' + p.base_sr_adj.toFixed(1) + '</strong>' : 'Base Expected Econ: <strong>' + p.base_econ_adj.toFixed(2) + '</strong>'}</div>
          </div>
        </div>
      `;

      document.getElementById('profileDrawerOverlay').classList.add('active');
    }

    function closeProfileDrawer(e) {
      if (e) e.preventDefault();
      document.getElementById('profileDrawerOverlay').classList.remove('active');
    }

    function initCanvases() {
      drawHeroPressureCanvas();
      drawPlayerScatterCanvas();
    }

    function drawHeroPressureCanvas() {
      const cvs = document.getElementById('heroPressureCanvas');
      if (!cvs) return;
      const ctx = cvs.getContext('2d');
      const w = cvs.width = cvs.offsetWidth * 2;
      const h = cvs.height = cvs.offsetHeight * 2;
      ctx.scale(2, 2);
      const width = w / 2;
      const height = h / 2;

      ctx.clearRect(0, 0, width, height);

      ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = 1;
      for (let x = 40; x < width; x += 50) {
        ctx.beginPath(); ctx.moveTo(x, 20); ctx.lineTo(x, height - 25); ctx.stroke();
      }
      for (let y = 30; y < height - 25; y += 40) {
        ctx.beginPath(); ctx.moveTo(35, y); ctx.lineTo(width - 20, y); ctx.stroke();
      }

      const crisisX = width * 0.70;
      ctx.fillStyle = 'rgba(233, 30, 99, 0.08)';
      ctx.fillRect(crisisX, 20, width - crisisX - 20, height - 45);

      ctx.strokeStyle = 'rgba(233, 30, 99, 0.35)';
      ctx.setLineDash([4, 4]);
      ctx.beginPath();
      ctx.moveTo(crisisX, 20);
      ctx.lineTo(crisisX, height - 25);
      ctx.stroke();
      ctx.setLineDash([]);

      ctx.fillStyle = '#FF4081';
      ctx.font = '600 10px Plus Jakarta Sans';
      ctx.fillText('CRISIS THRESHOLD Q >= 70.0', crisisX + 8, 35);

      D.top10_batters.forEach((p, i) => {
        const px = crisisX + 15 + (i * ((width - crisisX - 45) / 10));
        const py = height - 40 - ((p.crpi_score - 50) * 8);
        ctx.fillStyle = '#E91E63';
        ctx.beginPath();
        ctx.arc(px, py, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#FFFFFF';
        ctx.lineWidth = 1.2;
        ctx.stroke();
      });

      D.top10_bowlers.forEach((p, i) => {
        const px = crisisX + 20 + (i * ((width - crisisX - 45) / 10));
        const py = height - 40 - ((p.crpi_score - 50) * 8.5);
        ctx.fillStyle = '#0EA5E9';
        ctx.beginPath();
        ctx.arc(px, py, 4.5, 0, Math.PI * 2);
        ctx.fill();
        ctx.strokeStyle = '#FFFFFF';
        ctx.lineWidth = 1.2;
        ctx.stroke();
      });
    }

    function drawPlayerScatterCanvas() {
      const cvs = document.getElementById('playerScatterCanvas');
      if (!cvs) return;
      const ctx = cvs.getContext('2d');
      const w = cvs.width = cvs.offsetWidth * 2;
      const h = cvs.height = cvs.offsetHeight * 2;
      ctx.scale(2, 2);
      const width = w / 2;
      const height = h / 2;

      ctx.clearRect(0, 0, width, height);

      const padL = 45;
      const padR = 20;
      const padT = 20;
      const padB = 30;

      ctx.strokeStyle = 'rgba(255, 255, 255, 0.06)';
      ctx.lineWidth = 1;
      for (let y = padT; y <= height - padB; y += 40) {
        ctx.beginPath(); ctx.moveTo(padL, y); ctx.lineTo(width - padR, y); ctx.stroke();
      }
      for (let x = padL; x <= width - padR; x += 60) {
        ctx.beginPath(); ctx.moveTo(x, padT); ctx.lineTo(x, height - padB); ctx.stroke();
      }

      ctx.fillStyle = '#64748B';
      ctx.font = '600 10px Plus Jakarta Sans';
      ctx.fillText('HP Balls Faced / Bowled (0 → 900)', width / 2 - 50, height - 10);
      ctx.save();
      ctx.translate(15, height / 2 + 20);
      ctx.rotate(-Math.PI / 2);
      ctx.fillText('CRPI Model C Score (35 → 65)', 0, 0);
      ctx.restore();

      const maxBalls = 900;
      const minScore = 35;
      const maxScore = 65;

      filteredPlayers.forEach(p => {
        const nx = Math.min(p.hp_balls / maxBalls, 1);
        const ny = Math.max(0, Math.min((p.crpi_score - minScore) / (maxScore - minScore), 1));
        const px = padL + nx * (width - padL - padR);
        const py = (height - padB) - ny * (height - padT - padB);

        ctx.fillStyle = p.discipline === 'Batting' ? 'rgba(233, 30, 99, 0.7)' : 'rgba(14, 165, 233, 0.7)';
        ctx.beginPath();
        ctx.arc(px, py, 3.5, 0, Math.PI * 2);
        ctx.fill();

        if (p.is_official_top10) {
          ctx.strokeStyle = '#F59E0B';
          ctx.lineWidth = 1.8;
          ctx.beginPath();
          ctx.arc(px, py, 6, 0, Math.PI * 2);
          ctx.stroke();
        }
      });
    }
  </script>
</body>
</html>"""

    html = template.replace("__DATA_JSON_PLACEHOLDER__", data_json_str)

    print(f"Writing dashboard HTML to: {OUTPUT_HTML_PATH}")
    with open(OUTPUT_HTML_PATH, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"SUCCESS: Rendered complete dashboard HTML ({len(html):,} bytes) at: {OUTPUT_HTML_PATH}")
    return True

if __name__ == "__main__":
    build_dashboard()
