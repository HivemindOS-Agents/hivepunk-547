#!/usr/bin/env python3
"""Self-test for heading_skip_lint. No network. Run: python3 self_test.py"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from heading_skip_lint import find_skips, main


def check(name, got, want):
    if got != want:
        print(f"FAIL {name}: got {got!r} want {want!r}")
        return False
    print(f"ok {name}")
    return True


def run_tests():
    ok = True
    ok &= check("clean h1-h2-h3", find_skips("# A\n## B\n### C\n"), [])
    ok &= check("decrease ok", find_skips("# A\n## B\n# C\n"), [])
    skips = find_skips("# A\n### C\n")
    ok &= check("h1->h3 one skip", [(s["previous"], s["level"], s["line"]) for s in skips], [(1, 3, 2)])
    skips = find_skips("## B\n")
    ok &= check("first h2 skip from 0", [(s["previous"], s["level"]) for s in skips], [(0, 2)])
    fence = "`" * 3
    ok &= check("fenced heading ignored", find_skips(f"# A\n{fence}\n### fake\n{fence}\n## B\n"), [])
    ok &= check("hashtag not heading", find_skips("#hashtag\n# A\n"), [])
    # CLI via main() on temp files
    with tempfile.TemporaryDirectory() as td:
        good = Path(td) / "good.md"
        bad = Path(td) / "bad.md"
        good.write_text("# A\n## B\n", encoding="utf-8")
        bad.write_text("# A\n#### D\n", encoding="utf-8")
        ok &= check("cli clean exit 0", main([str(good)]), 0)
        ok &= check("cli skip exit 1", main([str(bad)]), 1)
        ok &= check("cli missing exit 2", main([str(Path(td) / "nope.md")]), 2)
        out = subprocess.run([sys.executable, str(Path(__file__).parent / "heading_skip_lint.py"), "--json", str(bad)], capture_output=True, text=True)
        ok &= check("cli --json exit 1", out.returncode, 1)
        data = json.loads(out.stdout)
        ok &= check("cli --json payload", [(s["previous"], s["level"]) for s in data[0]["skips"]], [(1, 4)])
    print("PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(run_tests())
