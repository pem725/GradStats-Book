#!/usr/bin/env python3
"""Check the rendered book before it is published.

Runs in CI between `quarto render` and the deploy. If it fails, the deploy
does not happen and readers keep the last good version of the site.

Why it exists: in September 2026 the SPSS tab in chapter 9 published 2,000
t-test tables full of NaN and Infinity (4.3 MB of a 4.5 MB page). PSPP ran
without error, so every other safeguard passed. This checks the thing readers
actually receive - the rendered pages - rather than whether the tools ran.

Two rules, each with a threshold well above anything the book legitimately
produces today (largest page 257 KB, most NaN/Infinity on one page: 6):

  1. No page over --max-kb (default 1024 KB).
  2. No page with more than --max-nan NaN/Infinity values in code output
     (default 25). A few are normal: statsmodels prints NaN for F and p on an
     ANOVA residual row. Thousands mean a tab produced garbage.

Every NaN/Infinity found is also reported as a warning, even when the page
passes, so small ones stay visible in the build log.

Usage:  python3 review/check_pages.py [_book] [--max-kb N] [--max-nan N]
Exit status 1 if any page fails.
"""

import argparse
import html
import os
import re
import sys
from pathlib import Path

# Quarto wraps every chunk's printed output in a div with this class.
OUTPUT_BLOCK = re.compile(r'<div class="cell-output[^"]*">(.*?)</div>', re.S)
TAG = re.compile(r"<[^>]+>")
# NaN in R/PSPP/Julia spelling, nan in Python's, and the infinities.
BAD_VALUE = re.compile(r"\bNaN\b|\bnan\b|[+-]?\bInfinity\b|[+-]?\bInf\b|[+-]?\binf\b")

IN_CI = os.environ.get("GITHUB_ACTIONS") == "true"


def annotate(level, path, message):
    """Print a GitHub annotation in CI, a plain line elsewhere."""
    if IN_CI:
        print(f"::{level} file={path}::{message}")
    else:
        print(f"  {level.upper():7} {path}: {message}")


def bad_values(page_html):
    """Return (count, examples) of NaN/Infinity in the page's code output."""
    count, examples = 0, []
    for block in OUTPUT_BLOCK.findall(page_html):
        text = html.unescape(TAG.sub("", block))
        for m in BAD_VALUE.finditer(text):
            count += 1
            if len(examples) < 3:
                line_start = text.rfind("\n", 0, m.start()) + 1
                line_end = text.find("\n", m.end())
                examples.append(text[line_start:line_end if line_end != -1 else None].strip()[:90])
    return count, examples


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("book_dir", nargs="?", default="_book")
    ap.add_argument("--max-kb", type=int, default=1024)
    ap.add_argument("--max-nan", type=int, default=25)
    args = ap.parse_args()

    pages = sorted(Path(args.book_dir).glob("*.html"))
    if not pages:
        print(f"No HTML pages found in {args.book_dir}/ - did the render run?")
        return 1

    failures = 0
    for page in pages:
        kb = page.stat().st_size / 1024
        count, examples = bad_values(page.read_text(encoding="utf-8", errors="replace"))

        if kb > args.max_kb:
            failures += 1
            annotate("error", page, f"{kb:,.0f} KB is over the {args.max_kb:,} KB limit. "
                     "Look for a chunk printing far more output than it should.")
        if count > args.max_nan:
            failures += 1
            annotate("error", page, f"{count:,} NaN/Infinity values in code output "
                     f"(limit {args.max_nan}). First: {examples[0]!r}")
        elif count:
            annotate("warning", page, f"{count} NaN/Infinity in code output, e.g. {examples[0]!r}")

    largest = max(pages, key=lambda p: p.stat().st_size)
    print(f"\nChecked {len(pages)} pages. Largest: {largest.name} "
          f"({largest.stat().st_size / 1024:,.0f} KB).")
    if failures:
        print(f"FAILED: {failures} problem(s). Not publishing.")
        return 1
    print("OK: no page too large, no page full of NaN.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
