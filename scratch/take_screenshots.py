import os
import subprocess
from pathlib import Path
import time

CHROME_PATHS = [
    Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
    Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
]

browser_bin = None
for p in CHROME_PATHS:
    if p.exists():
        browser_bin = p
        break

if not browser_bin:
    print("No browser binary found!")
    exit(1)

print(f"Using browser: {browser_bin}")

shots_dir = Path("crpi_v38/outputs/final_submission/dashboard/screenshots")
shots_dir.mkdir(parents=True, exist_ok=True)

html_path = Path("crpi_v38/outputs/final_submission/dashboard/index.html").resolve()

pages = [
    ("page1_overview.png", f"file:///{html_path.as_posix()}#overview"),
    ("page2_batting.png", f"file:///{html_path.as_posix()}#batting"),
    ("page3_bowling.png", f"file:///{html_path.as_posix()}#bowling"),
    ("page4_player_lab.png", f"file:///{html_path.as_posix()}#player-lab"),
    ("page5_research.png", f"file:///{html_path.as_posix()}#research"),
]

for filename, url in pages:
    out_file = shots_dir / filename
    print(f"Capturing: {filename} from {url}...")
    cmd = [
        str(browser_bin),
        "--headless=new",
        "--disable-gpu",
        "--no-sandbox",
        "--hide-scrollbars",
        "--window-size=1920,1200",
        f"--screenshot={out_file.resolve()}",
        url
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if out_file.exists() and out_file.stat().st_size > 1000:
        print(f"SUCCESS: {filename} ({out_file.stat().st_size:,} bytes)")
    else:
        print(f"FAILED: {filename}, returncode={res.returncode}, stderr={res.stderr}")

print("Done taking screenshots!")
