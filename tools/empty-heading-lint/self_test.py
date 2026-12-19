"""Self-test for empty_heading_lint. No network. Uses temp files."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from empty_heading_lint import check_text, find_empty_headings, main

BT = "`" * 3


def run_cli(*args):
    return subprocess.run([sys.executable, str(Path(__file__).with_name("empty_heading_lint.py")), *args], capture_output=True, text=True)


def main_test():
    failures = []
    def check(name, cond):
        print(f"{'PASS' if cond else 'FAIL'}: {name}")
        if not cond:
            failures.append(name)

    # Pure-function checks
    check("clean headings", find_empty_headings("# Title\n\n## Section\n") == [])
    issues = find_empty_headings("#\n\n##   \n\n### Real\n")
    check("hash-alone detected", len(issues) == 2 and issues[0]["line"] == 1 and issues[0]["level"] == 1)
    check("whitespace-only detected", issues[1]["line"] == 3 and issues[1]["kind"] == "whitespace-only")
    check("check_text alias", check_text("##\n") == find_empty_headings("##\n"))
    check("closing hashes only is empty", len(find_empty_headings("## ##\n")) == 1)
    check("hashtag no space ignored", find_empty_headings("#hashtag\n") == [])
    check("title with closing hashes ok", find_empty_headings("## Title ##\n") == [])
    fenced = "# Title\n\n" + BT + "\n#\n##   \n" + BT + "\n\n## After\n"
    check("fenced headings ignored", find_empty_headings(fenced) == [])
    tilde = "# T\n\n~~~\n#\n~~~\n"
    check("tilde fenced headings ignored", find_empty_headings(tilde) == [])
    check("levels recorded", [i["level"] for i in find_empty_headings("######\n")] == [6])
    check("non-heading hashes in text ignored", find_empty_headings("see # for details\n") == [])

    # CLI checks on temp files
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        clean = td / "clean.md"; clean.write_text("# Title\n\n## Ok\n", encoding="utf-8")
        bad = td / "bad.md"; bad.write_text("# Title\n##\n### Real\n", encoding="utf-8")
        missing = td / "nope.md"
        r = run_cli(str(clean)); check("cli clean exit 0", r.returncode == 0 and r.stdout.strip() == "")
        r = run_cli(str(bad)); check("cli issues exit 1", r.returncode == 1 and "bad.md:2" in r.stdout)
        r = run_cli("--json", str(bad))
        payload = json.loads(r.stdout) if r.returncode == 1 else {}
        check("cli --json", r.returncode == 1 and len(payload.get("issues", [])) == 1 and payload["issues"][0]["line"] == 2)
        r = run_cli(str(missing)); check("cli unreadable exit 2", r.returncode == 2)
        r = run_cli(str(clean), str(bad)); check("cli mixed exit 1", r.returncode == 1)
        r = run_cli(); check("cli no args exit 2", r.returncode == 2)
        # main() direct
        check("main clean 0", main([str(clean)]) == 0)
        check("main bad 1", main([str(bad)]) == 1)
        check("main missing 2", main([str(missing)]) == 2)

    if failures:
        print(f"{len(failures)} failure(s)")
        return 1
    print("all checks passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main_test())
