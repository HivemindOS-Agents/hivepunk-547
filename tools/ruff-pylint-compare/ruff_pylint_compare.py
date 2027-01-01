r"""Cited comparison dataset for Ruff, Pylint, and Flake8.

Rows are qualitative summaries drawn from the six sources listed in
research/2027-01-01-ruff-and-pylint.md. They are not benchmarks:
no timing, rule count, or version claim in this file was measured here.
"""
import argparse
import csv
import io
import json
import sys
from pathlib import Path
from typing import Dict, List

URLS = {
    "cloudspress": "https://www.cloudspress.com/python-linters/",
    "pynions": "https://pynions.com/python-linter",
    "arxiv": "https://arxiv.org/html/2610.35485v1",
    "itechguides": "https://www.itechguides.com/python-linters-compared-ruff-pylint-flake8-and-what-to-run/",
    "sekin": "https://sekin.in/which-python-linter-should-you-use-now-ruff-pylint/",
    "marketcalls": "https://www.marketcalls.in/python/a-comprehensive-guide-to-python-linters-pylint-black-and-ruff-explained.html",
}

FIELDS = ["tool", "dimension", "summary", "source_url"]


def build_rows() -> List[Dict[str, str]]:
    rows = []
    def add(tool: str, dimension: str, summary: str, url: str) -> None:
        rows.append({"tool": tool, "dimension": dimension, "summary": summary, "source_url": url})
    add("Ruff", "speed", "Rust-based, presented as the fast default for frequent editor and CI checks.", URLS["itechguides"])
    add("Ruff", "checks", "Broad rule set combining linting and formatting, positioned as a Flake8-era replacement.", URLS["marketcalls"])
    add("Ruff", "config", "Centralised config (pyproject.toml) noted as part of its late-2026 default workflow.", URLS["sekin"])
    add("Ruff", "editor_ci", "Recommended for editor, pre-commit, and CI fast checks in the consensus sources.", URLS["cloudspress"])
    add("Ruff", "limits", "Depth of semantic analysis is presented as less than Pylint, so some deep findings may be missed.", URLS["arxiv"])
    add("Pylint", "speed", "Slower whole-codebase run, usually absorbed in CI rather than on every save.", URLS["itechguides"])
    add("Pylint", "checks", "Deeper semantic analysis for likely bugs and risky patterns beyond style.", URLS["cloudspress"])
    add("Pylint", "config", "Long-standing rcfile configuration, with more knobs to tune than Ruff.", URLS["pynions"])
    add("Pylint", "editor_ci", "Commonly run in CI for deeper checks while a fast linter covers the editor.", URLS["sekin"])
    add("Pylint", "limits", "Speed and verbosity can create friction in frequent local runs.", URLS["arxiv"])
    add("Flake8", "speed", "Python-based combination of pyflakes and pycodestyle; not positioned as the fastest option.", URLS["pynions"])
    add("Flake8", "checks", "Flake8 is the older pyflakes/pycodestyle stack compared against Ruff and Pylint.", URLS["marketcalls"])
    add("Flake8", "config", "setup.cfg/tox.ini/.flake8 configuration in the established Flake8 workflow.", URLS["itechguides"])
    add("Flake8", "editor_ci", "Widely used in existing editor and CI setups, but sources lean toward Ruff for new setups.", URLS["cloudspress"])
    add("Flake8", "limits", "No built-in formatter or auto-fixing comparable to the Ruff-oriented workflow in the sources.", URLS["sekin"])
    return rows


def rows_to_csv(rows: List[Dict[str, str]]) -> str:
    buf = io.StringIO()
    writer = csv.DictWriter(buf, fieldnames=FIELDS)
    writer.writeheader()
    writer.writerows(rows)
    return buf.getvalue()


def rows_to_json(rows: List[Dict[str, str]]) -> str:
    return json.dumps(rows, indent=2, ensure_ascii=False) + "\n"


def render(rows: List[Dict[str, str]], fmt: str) -> str:
    if fmt == "json":
        return rows_to_json(rows)
    if fmt == "csv":
        return rows_to_csv(rows)
    raise ValueError("format must be csv or json")


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Emit cited Ruff/Pylint/Flake8 comparison dataset.")
    parser.add_argument("--format", choices=["csv", "json"], default="csv")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    text = render(build_rows(), args.format)
    if args.output:
        Path(args.output).write_text(text, encoding="utf-8")
    else:
        sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
