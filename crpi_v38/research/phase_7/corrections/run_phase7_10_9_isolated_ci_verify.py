"""
run_phase7_10_9_isolated_ci_verify.py
Phase 7.10.9 (P7-R09): Execute clean-workspace isolated data-free CI verification and
write reproducible evidence to DATA_FREE_CI_VERIFICATION.md.
"""

import importlib.metadata as md
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
OUT_MD = ROOT / "crpi_v38" / "outputs" / "phase_7" / "corrections" / "phase_7_10" / "DATA_FREE_CI_VERIFICATION.md"
OUT_MD.parent.mkdir(parents=True, exist_ok=True)


def main():
    # Remove any legacy empty probe artifact directory if lingering
    legacy_probe = ROOT / "crpi_v38" / "outputs" / "phase_7" / "testing" / "_empty_ci_probe"
    if legacy_probe.exists():
        shutil.rmtree(legacy_probe)

    lock_lines = []
    mismatches = []
    for raw_line in (ROOT / "requirements-lock.txt").read_text(encoding="utf-8").splitlines():
        s = raw_line.strip()
        if not s or s.startswith("#"):
            continue
        pkg, req_ver = s.split("==", 1)
        inst_ver = md.version(pkg)
        req_py = md.metadata(pkg).get("Requires-Python", "")
        lock_lines.append((pkg, req_ver, inst_ver, req_py, inst_ver == req_ver))
        if inst_ver != req_ver:
            mismatches.append((pkg, req_ver, inst_ver))
    assert not mismatches, f"Lock version mismatches: {mismatches}"

    with tempfile.TemporaryDirectory(prefix="crpi_7_10_ci_iso_") as tmp_dir:
        tp = Path(tmp_dir)
        ws = tp / "ws"
        empty_data = tp / "empty_data"
        empty_data.mkdir(parents=True, exist_ok=True)

        copy_files = [
            "pyproject.toml",
            "requirements.txt",
            "requirements-lock.txt",
            "crpi_v38/research/phase_7/mathematical_audit/independent_reference.py",
            "crpi_v38/research/phase_7/forecasting/chronological_forecasting.py",
            "crpi_v38/research/phase_7/tactical_intelligence/run_phase7_7_tactical_intelligence.py",
            "crpi_v38/research/phase_7/uncertainty/benchmark_phase7_3_bootstrap.py",
            "crpi_v38/tests/test_cricket_arithmetic.py",
            "crpi_v38/tests/test_phase7_synthetic_ci.py",
            "crpi_v38/tests/test_phase7_10_11_residual_integrity.py",
            "crpi_v38/tests/test_phase7_research_verification.py",
            "crpi_v38/tests/test_stage1_closure_regression.py",
            "crpi_v38/tests/test_stage2_temporal_forecasting.py",
            "crpi_v38/tests/test_stage3_isolation_integrity_packaging.py",
        ]
        for rel in copy_files:
            dst = ws / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / rel, dst)
        shutil.copytree(ROOT / "crpi_v38" / "src", ws / "crpi_v38" / "src", ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

        # Confirm complete absence of proprietary raw data, processed parquets, or precomputed outputs
        assert not (ws / "Data").exists()
        assert not (ws / "crpi_v38" / "data").exists()
        assert not (ws / "crpi_v38" / "outputs").exists()

        env = os.environ.copy()
        env["CRPI_DATA_DIR"] = str(empty_data)
        env["CRPI_STRICT_DATA_DIR"] = "1"
        env["PYTHONPATH"] = str(ws)

        probe_code = "from crpi_v38.src.config import find_data_file\nfind_data_file('matches.csv')\n"
        chk = subprocess.run([sys.executable, "-c", probe_code], cwd=str(ws), env=env, capture_output=True, text=True)
        assert chk.returncode != 0 and "FileNotFoundError" in chk.stderr, f"Strict data isolation check failed: {chk.stdout}\n{chk.stderr}"
        iso_err = chk.stderr.strip().splitlines()[-1]

        comp = subprocess.run([sys.executable, "-m", "compileall", "-q", "crpi_v38/src", "crpi_v38/tests"], cwd=str(ws), env=env, capture_output=True, text=True)
        assert comp.returncode == 0, f"compileall failed: {comp.stderr}"

        pt = subprocess.run(
            [
                sys.executable,
                "-m",
                "pytest",
                "crpi_v38/tests/test_cricket_arithmetic.py",
                "crpi_v38/tests/test_phase7_synthetic_ci.py",
                "crpi_v38/tests/test_phase7_10_11_residual_integrity.py",
                "crpi_v38/tests/test_stage1_closure_regression.py",
                "crpi_v38/tests/test_stage2_temporal_forecasting.py",
                "crpi_v38/tests/test_stage3_isolation_integrity_packaging.py",
                "-m",
                "synthetic_ci",
                "-v",
                "--tb=short",
            ],
            cwd=str(ws),
            env=env,
            capture_output=True,
            text=True,
        )
        print(pt.stdout, flush=True)
        if pt.stderr:
            print(pt.stderr, flush=True)
        assert pt.returncode == 0, f"Isolated synthetic CI pytest exited {pt.returncode}"

    py_ver = sys.version.split()[0]
    md_lines = [
        "# DATA_FREE_CI_VERIFICATION.md — Phase 7.10.9 Locked Dependencies & Isolated CI Proof",
        "",
        "**Finding Addressed:** `P7-R09` (Unpinned CI Packages & Silent Fallback to Local `Data/`)  ",
        "**Python Verified Locally:** `" + py_ver + "`  ",
        "**Workflow Updated:** [.github/workflows/ci.yml](../../../../.github/workflows/ci.yml) (`python-version: [\"3.12\", \"3.13\"]`)  ",
        "**Package Lock File:** [requirements-lock.txt](../../../../requirements-lock.txt)",
        "",
        "---",
        "",
        "## 1. Lock-File Verification (`requirements-lock.txt` & `pyproject.toml` >= 3.12)",
        "",
        "Because `numpy==2.5.3` and `scipy==1.18.1` declare `Requires-Python: >=3.12`, `pyproject.toml` and `.github/workflows/ci.yml` were aligned to `>=3.12` (`[\"3.12\", \"3.13\"]`), and `.github/workflows/ci.yml` now installs exclusively via `pip install -r requirements-lock.txt` with programmatic lock checking:",
        "",
        "| Package | Locked Version | Installed Local Version | Requires-Python | Exact Match |",
        "|---|---|---|---|---:|",
    ]
    for pkg, rq, ins, rqp, ok in lock_lines:
        md_lines.append(f"| `{pkg}` | `{rq}` | `{ins}` | `{rqp}` | **{'PASS' if ok else 'FAIL'}** |")

    md_lines.extend([
        "",
        "---",
        "",
        "## 2. True Data-Free Workspace Isolation Verification",
        "",
        "- **Workspace Constructed:** Clean temporary copy (`crpi_7_10_ci_iso_*`) containing **only** `crpi_v38/src/`, standalone reference/chronological/bootstrap modules, and `test_cricket_arithmetic.py` + `test_phase7_synthetic_ci.py` (`Data/`, `crpi_v38/data/`, and `crpi_v38/outputs/` strictly absent).",
        "- **Strict Resolution Guard (`CRPI_STRICT_DATA_DIR=1`):** Executing `find_data_file('matches.csv')` with `CRPI_DATA_DIR` set to an empty directory cleanly refused fallback to workspace `Data/` and terminated with:",
        f"  - `{iso_err}`",
        "- **Source Bytecode Check:** `python -m compileall -q crpi_v38/src crpi_v38/tests` exited `0`.",
        "",
        "### Isolated Synthetic CI Pytest Output",
        "```text",
        pt.stdout.strip(),
        "```",
        "",
        "**Boundary Statement (`P7-R09`):** Passing isolated synthetic CI proves pure cricket arithmetic, Model C formula alignment, zero-variance/empty-slice edge guards, nested chronological perturbation invariance (`Tests A–E`), and small-sample synthetic bootstrap parity without proprietary data. It does **not** substitute for full-dataset (`826`-match Policy A) verification run locally under `@pytest.mark.requires_data`.",
    ])
    OUT_MD.write_text("\n".join(md_lines) + "\n", encoding="utf-8")
    print(f"Wrote verified data-free CI report to {OUT_MD}")


if __name__ == "__main__":
    main()
