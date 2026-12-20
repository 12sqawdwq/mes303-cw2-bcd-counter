#!/usr/bin/env python3
"""Offline verification suite for the MES303 CW2 standalone repository.

Uses only the Python standard library so it runs anywhere without extra installs.
"""

from __future__ import annotations

import csv
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TOLERANCE_PS = 0.15


def run_script(rel_path: str) -> str:
    script = ROOT / rel_path
    result = subprocess.run(
        [sys.executable, str(script)],
        cwd=ROOT / "scripts",
        capture_output=True,
        text=True,
    )
    if result.returncode != 0:
        raise RuntimeError(
            f"{rel_path} failed with exit code {result.returncode}:\n{result.stderr}"
        )
    return result.stdout


def extract_float(pattern: str, text: str, label: str) -> float:
    match = re.search(pattern, text)
    if not match:
        raise ValueError(f"Could not parse {label} from script output.")
    return float(match.group(1))


def check_theory_scripts() -> tuple[bool, str]:
    out1 = run_script("scripts/task1_theory.py")
    out2 = run_script("scripts/task2_theory.py")
    out3 = run_script("scripts/task3_bcd.py")

    computed = {
        "INV tpd": extract_float(r"tpd = ([0-9.]+) ps", out1, "INV tpd"),
        "BUF tpd": extract_float(r"BUF 1x-4\.00x: ([0-9.]+) ps", out1, "BUF tpd"),
        "NAND2 tpd": extract_float(
            r"NAND2 driving 10 fF: ([0-9.]+) ps", out2, "NAND2 tpd"
        ),
        "JKFF tcq": extract_float(
            r"tcq, Q rising \([^)]+\): ([0-9.]+) ps", out2, "JKFF tcq"
        ),
        "BCD period": extract_float(
            r"Minimum period = ([0-9.]+) ps", out3, "BCD period"
        ),
    }

    summary_path = ROOT / "data" / "summary_delay.csv"
    with summary_path.open(newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    expected = {row["Case"]: float(row["Theory"]) for row in rows}

    mismatches = []
    for case, exp_val in expected.items():
        if case not in computed:
            mismatches.append(f"{case}: missing from parsed outputs")
            continue
        diff = abs(computed[case] - exp_val)
        if diff > TOLERANCE_PS:
            mismatches.append(
                f"{case}: computed {computed[case]:.2f} vs CSV {exp_val:.2f} (diff {diff:.2f} ps)"
            )

    if mismatches:
        return False, "Theory mismatch:\n  - " + "\n  - ".join(mismatches)
    return True, f"All 3 theory scripts pass and match data/summary_delay.csv within {TOLERANCE_PS} ps."


def check_csvs() -> tuple[bool, str]:
    csv_files = sorted((ROOT / "data").rglob("*.csv"))
    if not csv_files:
        return False, "No CSV files found under data/."
    bad = []
    for path in csv_files:
        try:
            with path.open(newline="", encoding="utf-8") as f:
                rows = list(csv.reader(f))
            if len(rows) < 2:
                bad.append(f"{path.relative_to(ROOT)}: fewer than 2 rows")
        except Exception as exc:  # pragma: no cover
            bad.append(f"{path.relative_to(ROOT)}: {exc}")
    if bad:
        return False, "Invalid CSVs:\n  - " + "\n  - ".join(bad)
    return True, f"{len(csv_files)} CSV files under data/ are non-empty and valid."


def check_latex_figures() -> tuple[bool, str]:
    tex_path = ROOT / "report" / "report.tex"
    text = tex_path.read_text(encoding="utf-8")
    paths = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", text)
    if not paths:
        return False, "No \\includegraphics references found in report/report.tex."
    missing = [p for p in paths if not (ROOT / p).exists()]
    if missing:
        return False, "Missing figure files:\n  - " + "\n  - ".join(missing)
    return True, f"All {len(paths)} \\includegraphics targets in report/report.tex exist."


def check_markdown_links() -> tuple[bool, str]:
    md_files = [
        ROOT / "README.md",
        ROOT / "docs" / "gpdk045.md",
        ROOT / "docs" / "conventions.md",
        ROOT / "docs" / "reproduction_guide.md",
    ]
    link_re = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
    broken = []
    checked = 0
    for md in md_files:
        content = md.read_text(encoding="utf-8")
        for raw_target in link_re.findall(content):
            target = raw_target.strip()
            if (
                not target
                or target.startswith("#")
                or target.startswith("http://")
                or target.startswith("https://")
                or target.startswith("mailto:")
            ):
                continue
            target_no_anchor = target.split("#", 1)[0]
            if not target_no_anchor:
                continue
            checked += 1
            resolved = (md.parent / target_no_anchor).resolve()
            if not resolved.exists():
                broken.append(f"{md.relative_to(ROOT)} -> {raw_target}")
    if broken:
        return False, "Broken relative Markdown links:\n  - " + "\n  - ".join(broken)
    return True, f"All {checked} relative Markdown links resolve."


def check_page_limit() -> tuple[bool, str]:
    toc_path = ROOT / "report" / "report.toc"
    if not toc_path.exists():
        return True, "Skipped page-limit check (report/report.toc not built yet)."
    toc_text = toc_path.read_text(encoding="utf-8")
    entry = re.search(
        r"\\contentsline \{section\}\{\\numberline \{A\}[^}]*\}\{(\d+)\}", toc_text
    )
    if not entry:
        return False, "Could not locate Appendix A page number in report/report.toc."
    appendix_page = int(entry.group(1))
    main_pages = appendix_page - 1
    if appendix_page > 31:
        return False, f"Main text exceeds 30 pages (Appendix A starts on page {appendix_page})."
    return True, f"Main text ends before page {appendix_page} ({main_pages} pages, limit 30)."


def main() -> int:
    checks = [
        ("Theory scripts & CSV cross-check", check_theory_scripts),
        ("CSV integrity", check_csvs),
        ("LaTeX figure paths", check_latex_figures),
        ("Markdown relative links", check_markdown_links),
        ("Report main-text page limit", check_page_limit),
    ]
    all_ok = True
    for name, fn in checks:
        try:
            ok, msg = fn()
        except Exception as exc:
            ok, msg = False, str(exc)
        status = "PASS" if ok else "FAIL"
        print(f"[{status}] {name}: {msg}")
        if not ok:
            all_ok = False
    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
