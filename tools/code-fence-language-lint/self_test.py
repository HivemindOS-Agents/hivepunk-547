"""Self-test: imports code_fence_language functions and runs its CLI on
temp files. Run alone in this folder: python3 self_test.py
Exits 0 only when every check passes. No network."""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from code_fence_language import check_file, find_no_language_fences, main  # noqa: E402

BT = chr(96)
F3 = BT * 3
T3 = "~" * 3

failures = []


def check(name, cond):
    if cond:
        print(f"ok - {name}")
    else:
        failures.append(name)
        print(f"FAIL - {name}")


def run_cli(*args):
    return subprocess.run(
        [sys.executable, str(HERE / "code_fence_language.py"), *args],
        capture_output=True, text=True)


# --- function-level checks ---
check("bare backtick fence flagged",
      find_no_language_fences(f"text\n{F3}\ncode\n{F3}\n")
      == [{"line": 2, "column": 1, "marker": BT, "fence_length": 3}])
check("backtick fence with language clean",
      find_no_language_fences(f"{F3}python\nx=1\n{F3}\n") == [])
check("bare tilde fence flagged",
      len(find_no_language_fences(f"{T3}\ncode\n{T3}\n")) == 1)
check("tilde fence with language clean",
      find_no_language_fences(f"{T3}sh\necho hi\n{T3}\n") == [])
check("indented two spaces column 3",
      find_no_language_fences(f"  {F3}\ncode\n  {F3}\n")
      == [{"line": 1, "column": 3, "marker": BT, "fence_length": 3}])
check("four-space indent ignored",
      find_no_language_fences(f"    {F3}\ncode\n") == [])
check("longer fence tracked to matching close",
      find_no_language_fences(f"{BT*4}\n{F3}\n{BT*4}\n")
      == [{"line": 1, "column": 1, "marker": BT, "fence_length": 4}])
check("two fences, one bare",
      len(find_no_language_fences(
          f"{F3}python\nx\n{F3}\n{F3}\ny\n{F3}\n")) == 1)
check("no fences clean",
      find_no_language_fences("plain text\nmore\n") == [])
check("unclosed bare fence flagged once",
      len(find_no_language_fences(f"{F3}\ncode\n")) == 1)
check("check_file on missing returns error",
      check_file(str(HERE / "does-not-exist-xyz.md"))[1] is not None)

# --- CLI checks on temp files ---
with tempfile.TemporaryDirectory() as td:
    td = Path(td)
    dirty = td / "dirty.md"
    dirty.write_text(f"intro\n{F3}\ncode\n{F3}\n", encoding="utf-8")
    clean = td / "clean.md"
    clean.write_text(f"{F3}python\nx=1\n{F3}\n", encoding="utf-8")
    bad = td / "bad.md"
    bad.write_bytes(b"\xff\xfe not utf-8")

    r = run_cli(str(dirty))
    check("CLI dirty exits 1", r.returncode == 1)
    check("CLI dirty reports file:line:column",
          f"{dirty}:2:1:" in r.stdout)

    r = run_cli(str(clean))
    check("CLI clean exits 0", r.returncode == 0 and r.stdout == "")

    r = run_cli(str(dirty), "--allow-no-language")
    check("CLI --allow-no-language exits 0", r.returncode == 0)

    r = run_cli(str(dirty), "--json")
    data = json.loads(r.stdout) if r.stdout.strip() else None
    check("CLI --json exits 1 with one issue",
          r.returncode == 1 and isinstance(data, list) and len(data) == 1
          and data[0]["line"] == 2 and data[0]["column"] == 1
          and data[0]["path"] == str(dirty))

    r = run_cli(str(clean), "--json")
    check("CLI --json clean exits 0 empty list",
          r.returncode == 0 and json.loads(r.stdout) == [])

    r = run_cli(str(td / "missing.md"))
    check("CLI missing file exits 2", r.returncode == 2)

    r = run_cli(str(bad))
    check("CLI non-UTF-8 exits 2", r.returncode == 2)

    r = run_cli(str(td))
    check("CLI directory exits 2", r.returncode == 2)

    r = run_cli(str(dirty), str(td / "missing.md"))
    check("CLI unreadable takes priority over issues (2)",
          r.returncode == 2)

    check("main() clean returns 0", main([str(clean)]) == 0)
    check("main() dirty returns 1", main([str(dirty)]) == 1)

if failures:
    print(f"{len(failures)} check(s) failed")
    sys.exit(1)
print("all checks passed")
