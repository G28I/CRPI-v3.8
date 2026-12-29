"""
validate_phase7_dashboard.py
Headless Playwright validation & multi-viewport visual capture for the Phase 7 Upgraded Dashboard.
Verifies offline reliability, zero JS/console errors, schema completeness, dynamic scatter coordinates,
all 5 primary destinations, all 11 research tabs, 8 responsive viewports, and cross-source JSON parity.
"""

import json
import re
from pathlib import Path

try:
    from playwright.sync_api import sync_playwright
except ImportError as exc:
    raise SystemExit(
        "Playwright is not installed. Install optional browser dependencies with:\n"
        '  python -m pip install "playwright>=1.50.0"\n'
        "  python -m playwright install chromium\n"
        "(On Linux, run: python -m playwright install-deps chromium)"
    ) from exc

ROOT = Path(__file__).resolve().parents[4]
DASH_DIR = ROOT / "crpi_v38" / "outputs" / "phase_7" / "professional_release" / "dashboard"
SHOTS = DASH_DIR / "screenshots"
SHOTS.mkdir(parents=True, exist_ok=True)
INDEX_URI = (DASH_DIR / "index.html").resolve().as_uri()


def _check_clean_text(txt: str, context: str) -> None:
    for bad in ("undefined", "[object Object]", "Infinity", "+-", "--"):
        assert bad not in txt, f"Found unintended '{bad}' in {context}"
    assert re.search(r"\bNaN\b", txt) is None, f"Found unintended 'NaN' in {context}"


def main():
    # 1. Strict JSON & cross-source parity verification (dashboard_data.json vs dashboard_data.js)
    raw_json = (DASH_DIR / "dashboard_data.json").read_text(encoding="utf-8")
    data_json = json.loads(
        raw_json,
        parse_constant=lambda c: (_ for _ in ()).throw(ValueError(f"Invalid JSON literal '{c}' in dashboard_data.json")),
    )
    raw_js = (DASH_DIR / "dashboard_data.js").read_text(encoding="utf-8")
    assert raw_js.startswith("window.CRPI_DATA = ")
    data_js = json.loads(
        raw_js[len("window.CRPI_DATA = "):].rstrip(";\n "),
        parse_constant=lambda c: (_ for _ in ()).throw(ValueError(f"Invalid JSON literal '{c}' in dashboard_data.js")),
    )
    assert data_json == data_js, "dashboard_data.json and dashboard_data.js disagree"
    assert len(data_json["batters"]) == 129 and len(data_json["bowlers"]) == 141
    sl = data_json["phase7"]["tactical_shortlist"]
    assert len(sl) == 30
    assert sum(1 for r in sl if r["discipline"] == "Batting") == 15
    assert sum(1 for r in sl if r["discipline"] == "Bowling") == 15

    console_errs = []
    page_errs = []
    net_errs = []
    external_reqs = []

    with sync_playwright() as p:
        try:
            browser = p.chromium.launch(headless=True)
        except Exception as exc:
            raise RuntimeError(
                "Failed to launch Playwright Chromium browser. Install Chromium with:\n"
                "  python -m playwright install chromium\n"
                "(On Linux, also install OS libraries: python -m playwright install-deps chromium)\n"
                f"Original error: {exc}"
            ) from exc

        context = browser.new_context(viewport={"width": 1440, "height": 900}, offline=True)
        page = context.new_page()
        page.on("console", lambda msg: console_errs.append(msg.text) if msg.type == "error" else None)
        page.on("pageerror", lambda err: page_errs.append(str(err)))
        page.on("requestfailed", lambda req: net_errs.append(f"{req.url}: {req.failure}"))
        page.on("request", lambda req: external_reqs.append(req.url) if not req.url.startswith(("file://", "data:")) else None)

        page.goto(INDEX_URI, wait_until="load")
        page.wait_for_timeout(450)

        footer_txt = " ".join(page.locator(".footer-tribute").inner_text().split())
        assert "made by Ch Ramakrishna with Love" in footer_txt, f"Unexpected footer: {footer_txt}"

        # Embedded payload parity
        emb_shortlist_n = page.evaluate("() => (window.CRPI_P7 && window.CRPI_P7.tactical_shortlist ? window.CRPI_P7.tactical_shortlist.length : 0)")
        assert emb_shortlist_n == 30, f"Embedded shortlist length {emb_shortlist_n} != 30"

        # 2. Hero scatter coordinate verification (C4-03)
        hero_pts = page.evaluate("() => window._heroScatterPts || []")
        assert len(hero_pts) == 270, f"Expected 270 hero scatter points, got {len(hero_pts)}"
        by_name = {pt["player_name"]: pt for pt in hero_pts}
        for nm in ("Rashid Khan", "Arshdeep Singh", "Ravi Bishnoi"):
            assert nm in by_name, f"Missing {nm} in hero scatter"
        assert len({round(by_name[nm]["x"], 2) for nm in ("Rashid Khan", "Arshdeep Singh", "Ravi Bishnoi")}) == 3, (
            "Rashid Khan (985b), Arshdeep Singh (965b), and Ravi Bishnoi (905b) must have distinct X coordinates"
        )
        rect = page.evaluate("() => window._heroScatterPlotRect")
        for pt in hero_pts:
            assert rect["padL"] - 1 <= pt["x"] <= rect["width"] - rect["padR"] + 1
            assert rect["padT"] - 1 <= pt["y"] <= rect["height"] - rect["padB"] + 1

        # Screenshot: Desktop Overview
        page.screenshot(path=str(SHOTS / "p7_overview_desktop.png"), full_page=False)

        # 3. Batting & Bowling Intelligence
        page.click('a.nav-item[data-dest="batting"]')
        page.wait_for_timeout(250)
        _check_clean_text(page.locator("#page-batting").inner_text(), "Batting Intelligence")
        page.screenshot(path=str(SHOTS / "p7_batting_desktop.png"), full_page=False)

        page.click('a.nav-item[data-dest="bowling"]')
        page.wait_for_timeout(250)
        _check_clean_text(page.locator("#page-bowling").inner_text(), "Bowling Intelligence")
        page.screenshot(path=str(SHOTS / "p7_bowling_desktop.png"), full_page=False)

        # 4. Player Lab: Search, Filters, Hover Tooltip, Profile Drawer
        page.click('a.nav-item[data-dest="player-lab"]')
        page.wait_for_timeout(350)
        lab_pts = page.evaluate("() => window._labScatterPts || []")
        assert len(lab_pts) == 270, f"Expected 270 lab scatter points, got {len(lab_pts)}"

        # Hover over Rashid Khan point on Player Lab canvas to verify tooltip
        rk = next(pt for pt in lab_pts if pt["player_name"] == "Rashid Khan")
        cvs_box = page.locator("#playerScatterCanvas").bounding_box()
        page.mouse.move(cvs_box["x"] + rk["x"], cvs_box["y"] + rk["y"])
        page.wait_for_timeout(150)
        tip_txt = page.locator("#scatterTooltip").inner_text()
        assert "Rashid Khan" in tip_txt, f"Tooltip mismatch: {tip_txt}"

        # C4-R06: Unfiltered and filtered Player Lab table record count parity
        assert page.locator("#labTableBody tr").count() == 270, "Unfiltered Player Lab must render all 270 rows"
        assert "Showing 270 Records" in page.locator("#labTableCount").inner_text()
        page.click('.disc-pill[data-disc="batting"]')
        page.wait_for_timeout(120)
        assert page.locator("#labTableBody tr").count() == 129
        page.click('.disc-pill[data-disc="bowling"]')
        page.wait_for_timeout(120)
        assert page.locator("#labTableBody tr").count() == 141
        page.click('.disc-pill[data-disc="all"]')
        page.wait_for_timeout(120)
        assert page.locator("#labTableBody tr").count() == 270

        # C4-R07: Verify ALL 10 sortable columns via actual browser clicks (asc & desc), row order, and visible labels
        sort_cols = [
            ("qualified_rank", "Rank", "Qualified Rank"),
            ("player_name", "Player Name", "Player Name"),
            ("discipline", "Discipline", "Discipline"),
            ("role", "Tactical Role", "Tactical Role"),
            ("crpi_score", "CRPI Score", "CRPI Score"),
            ("hp_balls", "HP Sample", "HP Balls Faced/Bowled"),
            ("resilience", "Resilience", "Resilience Delta"),
            ("mad", "Match MAD", "Repeatability (MAD)"),
            ("unconditional_retention_prob", "DR-BA Ret % (P7.3)", "Phase 7.3 DR-BA Retention %"),
            ("reliability_tier", "Reliability Tier", "Reliability Tier"),
        ]
        for col, col_label, opt_label in sort_cols:
            for pass_idx in range(2):
                page.click(f'.crpi-data-table thead th[onclick*="\'{col}\'"]')
                dom_ids = page.evaluate("""() => Array.from(document.querySelectorAll('#labTableBody tr')).map(tr => {
                    const oc = tr.getAttribute('onclick') || '';
                    const m = oc.match(/openPlayerProfile\\('([^']+)',\\s*'([^']+)'\\)/);
                    return m ? m[2] + '|' + m[1] : '';
                })""")
                is_asc = page.evaluate("() => labSortAsc")
                sel_val = page.locator("#labSortSelect").input_value()
                assert sel_val == col, f"Dropdown #labSortSelect={sel_val} != {col}"
                sel_text = page.evaluate("() => { const s = document.getElementById('labSortSelect'); return s.selectedOptions[0] ? s.selectedOptions[0].textContent.trim() : ''; }")
                assert sel_text == opt_label, f"Visible dropdown text '{sel_text}' != '{opt_label}'"
                exp_dir = "Asc ↑" if is_asc else "Desc ↓"
                count_txt = page.locator("#labTableCount").inner_text()
                assert f"Sorted by {col_label} ({exp_dir})" in count_txt, f"Missing sort label in '{count_txt}'"
                active_th_txt = page.locator(f'.crpi-data-table thead th[onclick*="\'{col}\'"]').inner_text()
                expected_arrow = "↑" if is_asc else "↓"
                assert active_th_txt.endswith(expected_arrow), f"Header '{active_th_txt}' missing '{expected_arrow}'"
                assert page.locator('.crpi-data-table thead th[aria-sort]').count() == 1
                exp_ids = page.evaluate(f"""([col, asc]) => {{
                    const isTxt = ['player_name','discipline','role','reliability_tier'].includes(col);
                    const all = [
                        ...window.CRPI_DATA.batters.map(p => ({{...p, discipline: 'Batting'}})),
                        ...window.CRPI_DATA.bowlers.map(p => ({{...p, discipline: 'Bowling'}})),
                    ];
                    const getV = (p) => {{
                        if (col === 'unconditional_retention_prob') return getPrimaryDrRet(p, p.discipline);
                        if (col === 'resilience') return p.delta_sr !== undefined ? p.delta_sr : p.delta_econ;
                        return p[col];
                    }};
                    all.sort((a, b) => {{
                        const va = getV(a), vb = getV(b);
                        const am = (va === null || va === undefined || (!isTxt && !Number.isFinite(Number(va))));
                        const bm = (vb === null || vb === undefined || (!isTxt && !Number.isFinite(Number(vb))));
                        if (am && bm) return 0;
                        if (am) return 1;
                        if (bm) return -1;
                        const c = isTxt ? String(va).localeCompare(String(vb)) : (Number(va) - Number(vb));
                        if (c === 0) return Number(a.qualified_rank) - Number(b.qualified_rank);
                        return asc ? c : -c;
                    }});
                    return all.map(p => p.discipline.toLowerCase() + '|' + p.player_id);
                }}""", [col, is_asc])
                assert dom_ids == exp_ids, f"Sort mismatch on {col} (asc={is_asc})"
        # Reset default sort via dropdown
        page.select_option("#labSortSelect", "crpi_score")
        page.wait_for_timeout(120)
        assert "Sorted by CRPI Score (Desc ↓)" in page.locator("#labTableCount").inner_text()

        # C4-R08: Test missing, undefined, null, NaN, +Infinity, and -Infinity through the actual rendered player profile
        rendered_na_checks = page.evaluate("""() => {
            const orig = Object.assign({}, window.CRPI_P7.player_extra['Bowling|3628']);
            const cases = [
                ['missing', () => { delete window.CRPI_P7.player_extra['Bowling|3628'].dr_ba_uncond_top10_pct; }],
                ['undefined', () => { window.CRPI_P7.player_extra['Bowling|3628'].dr_ba_uncond_top10_pct = undefined; }],
                ['null', () => { window.CRPI_P7.player_extra['Bowling|3628'].dr_ba_uncond_top10_pct = null; }],
                ['NaN', () => { window.CRPI_P7.player_extra['Bowling|3628'].dr_ba_uncond_top10_pct = Number.NaN; }],
                ['+Infinity', () => { window.CRPI_P7.player_extra['Bowling|3628'].dr_ba_uncond_top10_pct = Number.POSITIVE_INFINITY; }],
                ['-Infinity', () => { window.CRPI_P7.player_extra['Bowling|3628'].dr_ba_uncond_top10_pct = Number.NEGATIVE_INFINITY; }],
            ];
            const out = [];
            for (const [label, mut] of cases) {
                window.CRPI_P7.player_extra['Bowling|3628'] = Object.assign({}, orig);
                mut();
                openPlayerProfile('3628', 'bowling');
                const txt = document.getElementById('drawerBody').textContent || '';
                out.push({
                    label,
                    hasNA: txt.includes('N/A'),
                    hasNAPct: txt.includes('N/A%'),
                    hasDashPct: txt.includes('—%'),
                    hasHist: txt.includes('Hist. P6.2.3: 23.2%'),
                });
            }
            window.CRPI_P7.player_extra['Bowling|3628'] = orig;
            closeProfileDrawer();
            return out;
        }""")
        for rc in rendered_na_checks:
            assert rc["hasNA"], f"Missing N/A in rendered profile for {rc['label']}"
            assert not rc["hasNAPct"], f"Found trailing % on N/A% for {rc['label']}"
            assert not rc["hasDashPct"], f"Found trailing % on —% for {rc['label']}"
            assert rc["hasHist"], f"Historical retention missing for {rc['label']}"

        page.fill("#labSearchInput", "Rabada")
        page.wait_for_timeout(250)
        assert page.locator("#labTableBody tr").count() == 2, "Filtered Rabada search across ALL disciplines must render 2 rows (Batting + Bowling)"
        assert "Showing 2 Records" in page.locator("#labTableCount").inner_text()
        page.screenshot(path=str(SHOTS / "p7_player_lab_filter.png"), full_page=False)
        page.click('#labTableBody tr:has-text("Bowling")')
        page.wait_for_timeout(350)
        drawer_txt = page.locator("#drawerBody").inner_text()
        assert "55.9%" in drawer_txt and "phase 7.7 observable matchup" in drawer_txt.lower()
        _check_clean_text(drawer_txt, "Profile Drawer")
        page.screenshot(path=str(SHOTS / "p7_drawer_rabada.png"), full_page=False)
        page.click(".drawer-close-btn")
        page.fill("#labSearchInput", "")

        # 5. Research & Evidence: All 11 subsections, Decision Register, Timeline, Charts, Artifacts
        page.click('a.nav-item[data-dest="research"]')
        page.wait_for_timeout(300)
        tabs = [
            "tech-methodology", "tech-data-eng", "tech-baselines", "tech-experiments",
            "tech-timeline", "tech-sensitivity", "tech-bootstrap", "tech-qa",
            "tech-governance", "tech-limitations", "tech-artifacts",
        ]
        for tid in tabs:
            page.click(f'.research-tab-link[onclick*="{tid}"]')
            page.wait_for_timeout(200)
            if tid == "tech-experiments":
                dec_txt = page.locator("#decisionRegisterContainer").inner_text()
                _check_clean_text(dec_txt, "Decision Register")
                assert "DECISION #DEC-01" in dec_txt and "DECISION #P7-4" in dec_txt
                page.screenshot(path=str(SHOTS / "p7_decision_register.png"), full_page=False)
            elif tid == "tech-timeline":
                time_txt = page.locator("#timelineContainer").inner_text()
                _check_clean_text(time_txt, "Historical Timeline")
                assert "Phase 1" in time_txt and "Phase 7.10.11" in time_txt
                page.screenshot(path=str(SHOTS / "p7_timeline.png"), full_page=False)
            elif tid == "tech-bootstrap":
                page.screenshot(path=str(SHOTS / "p7_research_bootstrap_tab.png"), full_page=False)
            elif tid == "tech-qa":
                page.screenshot(path=str(SHOTS / "p7_research_forecast_tab.png"), full_page=False)

        img_stats = page.evaluate("""() => Array.from(document.querySelectorAll('.p7-chart-box img')).map(i => ({src: i.getAttribute('src'), complete: i.complete, w: i.naturalWidth}))""")
        assert len(img_stats) == 5, f"Expected 5 embedded charts, found {len(img_stats)}"
        for im in img_stats:
            assert im["complete"] and im["w"] > 100, f"Chart failed to load offline: {im}"

        # Verify all 270 player profiles programmatically (C4-R02, C4-R03)
        profile_audit = page.evaluate("""() => {
            const bad = [];
            let rabadaTxt = '';
            const all = [
                ...window.CRPI_DATA.batters.map(p => ({d: 'batting', id: p.player_id, n: p.player_name})),
                ...window.CRPI_DATA.bowlers.map(p => ({d: 'bowling', id: p.player_id, n: p.player_name})),
            ];
            for (const item of all) {
                openPlayerProfile(String(item.id), item.d);
                const txt = (document.getElementById('drawerBody').textContent || '') + ' ' + (document.getElementById('drawerBadges').textContent || '');
                for (const tok of ['+-', '--', 'undefined', 'NaN', 'Infinity', '[object Object]']) {
                    if (txt.includes(tok)) bad.push({name: item.n, disc: item.d, token: tok});
                }
                if (Number(item.id) === 3628 && item.d === 'bowling') rabadaTxt = txt;
            }
            closeProfileDrawer();
            return {count: all.length, bad, rabadaTxt};
        }""")
        assert profile_audit["count"] == 270, f"Expected 270 profiles, checked {profile_audit['count']}"
        assert len(profile_audit["bad"]) == 0, f"Malformed tokens in player profiles: {profile_audit['bad'][:5]}"
        assert "5.5%" in profile_audit["rabadaTxt"] and "23.2%" in profile_audit["rabadaTxt"], "Rabada must distinguish DR-BA 5.5% from Hist. P6.2.3 23.2%"
        assert "Hist. P6.2.3" in profile_audit["rabadaTxt"], "Historical reliability tier label missing"

        # 6. Responsive Viewports: EVERY destination (5) + EVERY research tab (11) at EVERY viewport (8)
        viewports = [
            (360, 800), (390, 844), (412, 915), (768, 1024),
            (1024, 768), (1366, 768), (1440, 900), (1920, 1080),
        ]
        destinations = ["overview", "batting", "bowling", "player-lab", "research"]
        overflow_results = {}
        overflow_failures = []
        for vw, vh in viewports:
            page.set_viewport_size({"width": vw, "height": vh})
            vp_key = f"{vw}x{vh}"
            overflow_results[vp_key] = {}
            for dest in destinations:
                page.click(f'a.nav-item[data-dest="{dest}"]')
                page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                page.wait_for_timeout(120)
                if dest != "research":
                    sw = page.evaluate("() => document.documentElement.scrollWidth")
                    iw = page.evaluate("() => window.innerWidth")
                    overflow_results[vp_key][dest] = (sw, iw)
                    if sw > iw:
                        overflow_failures.append(f"{vp_key} {dest}: {sw} > {iw}")
                else:
                    for tid in tabs:
                        page.click(f'.research-tab-link[onclick*="{tid}"]')
                        page.evaluate("() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))")
                        page.wait_for_timeout(80)
                        sw = page.evaluate("() => document.documentElement.scrollWidth")
                        iw = page.evaluate("() => window.innerWidth")
                        overflow_results[vp_key][tid] = (sw, iw)
                        if sw > iw:
                            overflow_failures.append(f"{vp_key} {tid}: {sw} > {iw}")
                        if vw == 390 and tid == "tech-artifacts":
                            page.screenshot(path=str(SHOTS / "p7_artifact_library_mobile.png"), full_page=False)
        assert not overflow_failures, "Document horizontal overflow detected:\n" + "\n".join(overflow_failures)

        page.set_viewport_size({"width": 390, "height": 844})
        page.click('a.nav-item[data-dest="overview"]')
        page.wait_for_timeout(250)
        page.screenshot(path=str(SHOTS / "p7_overview_mobile.png"), full_page=False)

        assert len(external_reqs) == 0, f"Unexpected external network requests in offline mode: {external_reqs}"
        assert len(net_errs) == 0, f"Network/resource failures: {net_errs}"
        assert len(page_errs) == 0, f"Uncaught JS page errors: {page_errs}"
        assert len(console_errs) == 0, f"Console errors: {console_errs}"

        # 7. Historical final_submission/dashboard/index.html read-only sanity
        fin_uri = (ROOT / "crpi_v38" / "outputs" / "final_submission" / "dashboard" / "index.html").resolve().as_uri()
        page.set_viewport_size({"width": 1440, "height": 900})
        page.goto(fin_uri, wait_until="load")
        page.wait_for_timeout(250)
        assert not page.evaluate("() => Boolean(window.CRPI_P7)"), "Historical dashboard must remain pristine"

        browser.close()

    report = [
        "# DASHBOARD_VALIDATION_REPORT.md — Phase 7 Dashboard Playwright Verification",
        "",
        "- **Professional Release Target:** `crpi_v38/outputs/phase_7/professional_release/dashboard/index.html`",
        "- **Offline Execution:** `True` (`0` external requests, `0` network failures)",
        "- **Uncaught Page Errors:** `0`",
        "- **Console Errors:** `0`",
        "- **Decision Register & Timeline `undefined` Count:** `0`",
        "- **Loaded Phase 7 Embedded Charts:** `5/5` (`naturalWidth > 100`)",
        "- **Shortlist Export:** `{}` records (`15` Batting, `15` Bowling)".format(len(sl)),
        "- **All 270 Player Profiles Audited:** `270/270` clean (`0` `+-`, `--`, `undefined`, `NaN`, `Infinity`)",
        "- **Viewport x Destination Matrix (`scrollWidth <= innerWidth`):** " + ", ".join(
            f"{vp} ({len(res)}/{len(res)} max {max(sw for sw, _ in res.values())}/{next(iw for _, iw in res.values())})"
            for vp, res in overflow_results.items()
        ),
    ]
    (DASH_DIR / "DASHBOARD_VALIDATION_REPORT.md").write_text("\n".join(report), encoding="utf-8")
    print("Dashboard Playwright validation PASSED: 0 errors, 0 overflows across all 8 viewports x 15 views, 270/270 profiles clean, 5/5 charts offline.")


if __name__ == "__main__":
    main()
