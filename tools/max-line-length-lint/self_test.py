"""Self-test for max_line_length_lint: functions + CLI on temp files."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import max_line_length_lint as lint


def check(cond, msg):
    if not cond:
        raise AssertionError(msg)


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(HERE / "max_line_length_lint.py"), *args],
        capture_output=True, text=True, cwd=str(HERE))


def main():
    # Basic function behaviour
    check(lint.find_long_lines("short\n", 80) == [], "short line clean")
    check(lint.find_long_lines("x" * 80 + "\n", 80) == [], "exactly 80 clean")
    f = lint.find_long_lines("ok\n" + "y" * 81 + "\n", 80, filename="a.md")
    check(len(f) == 1 and f[0]["line"] == 2 and f[0]["length"] == 81
          and f[0]["column"] == 81 and f[0]["limit"] == 80
          and f[0]["file"] == "a.md" and f[0]["kind"] == "long_line", f"finding fields: {f}")
    # Configurable limit
    check(len(lint.find_long_lines("123456\n", max_len=5)) == 1, "custom limit flags")
    check(lint.find_long_lines("12345\n", max_len=5) == [], "custom limit clean at limit")
    # Fenced code blocks ignored (backtick and tilde)
    fence = "`" * 3
    tilde = "~" * 3
    text = ("intro\n" + fence + "\n" + "z" * 200 + "\n" + fence + "\n"
            + tilde + "python\n" + "z" * 200 + "\n" + tilde + "\n")
    check(lint.find_long_lines(text, 80) == [], "fenced content ignored")
    # Long line after a closed fence is still flagged; unclosed fence hides rest
    text2 = fence + "\n" + "z" * 200 + "\n" + fence + "\n" + "q" * 90 + "\n"
    f2 = lint.find_long_lines(text2, 80)
    check(len(f2) == 1 and f2[0]["line"] == 4, f"after fence flagged: {f2}")
    check(lint.find_long_lines(fence + "\n" + "z" * 200 + "\n", 80) == [], "unclosed fence ignored")
    # Empty / no trailing newline / CRLF
    check(lint.find_long_lines("", 80) == [], "empty clean")
    check(len(lint.find_long_lines("a" * 81, 80)) == 1, "no trailing newline flagged")
    check(len(lint.find_long_lines("a" * 81 + "\r\n", 80)) == 1, "CRLF counted without CR")
    # format_report
    check("a.md:2:81:" in lint.format_report(f), "format_report contains location")
    check(lint.format_report([]) == "", "empty report")
    try:
        lint.find_long_lines("x", max_len=0)
        raise SystemExit("max_len=0 should raise")
    except ValueError:
        pass

    with tempfile.TemporaryDirectory() as tmp:
        clean = Path(tmp) / "clean.md"
        clean.write_text("short\nlines\n", encoding="utf-8")
        dirty = Path(tmp) / "dirty.md"
        dirty.write_text("ok\n" + "d" * 100 + "\n", encoding="utf-8")
        fenced = Path(tmp) / "fenced.md"
        fenced.write_text(fence + "\n" + "d" * 100 + "\n" + fence + "\n", encoding="utf-8")
        missing = Path(tmp) / "missing.md"

        r = run_cli(str(clean))
        check(r.returncode == 0, f"clean exit 0 got {r.returncode}: {r.stderr}")
        r = run_cli(str(fenced))
        check(r.returncode == 0, f"fenced exit 0 got {r.returncode}")
        r = run_cli(str(dirty))
        check(r.returncode == 1, f"dirty exit 1 got {r.returncode}")
        check("dirty.md:2" in r.stdout, f"dirty report: {r.stdout}")
        r = run_cli("--max-len", "200", str(dirty))
        check(r.returncode == 0, f"--max-len 200 exit 0 got {r.returncode}")
        r = run_cli(str(missing))
        check(r.returncode == 2, f"missing exit 2 got {r.returncode}")
        r = run_cli(str(clean), str(missing))
        check(r.returncode == 2, "unreadable takes precedence over clean")
        r = run_cli(str(dirty), str(missing))
        check(r.returncode == 2, "unreadable takes precedence over issues")
        # JSON mode
        r = run_cli("--json", str(dirty))
        check(r.returncode == 1, "json dirty exit 1")
        data = json.loads(r.stdout)
        check(data["ok"] is False and len(data["issues"]) == 1
              and data["issues"][0]["line"] == 2 and data["limit"] == 80
              and data["errors"] == [], f"json dirty: {data}")
        r = run_cli("--json", str(clean))
        check(r.returncode == 0 and json.loads(r.stdout)["ok"] is True, "json clean")
        r = run_cli("--json", str(missing))
        check(r.returncode == 2 and json.loads(r.stdout)["errors"], "json unreadable")
        # no files
        r = run_cli()
        check(r.returncode == 2, "no files exit 2")

    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
