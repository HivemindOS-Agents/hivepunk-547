import contextlib
import io
import json
import os.path
import sys
import tempfile

import empty_line_run


def run_main(argv):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        code = empty_line_run.main(argv)
    return code, buffer.getvalue()


def check_scan_text():
    assert empty_line_run.scan_text("a\nb\n") == []
    assert empty_line_run.scan_text("a\n\n\nb\n") == []
    assert empty_line_run.scan_text("a\n\n\n\nb\n") == [{"line": 2, "length": 3, "kind": "empty_line_run"}]
    assert empty_line_run.scan_text("a\n   \n\t\n \nb\n") == [{"line": 2, "length": 3, "kind": "empty_line_run"}]
    assert empty_line_run.scan_text("a\n\n\n\n") == [{"line": 2, "length": 3, "kind": "empty_line_run"}]
    assert empty_line_run.scan_text("a\n\n\n\n\nb\n\n\n\n\nc\n") == [{"line": 2, "length": 4, "kind": "empty_line_run"}, {"line": 7, "length": 4, "kind": "empty_line_run"}]
    assert empty_line_run.scan_text("") == []


def check_main_and_fixture():
    sample = os.path.join(os.path.join(os.path.dirname(__file__), "fixtures"), "sample.txt")
    code, out = run_main([sample])
    assert code == 1, (code, out)
    assert "empty_line_run length=3" in out, out
    assert ":3: empty_line_run" in out, out
    code, out = run_main(["--format", "json", sample])
    assert code == 1, (code, out)
    payload = json.loads(out)
    assert payload["ok"] == 0, payload
    assert payload["total_findings"] == 1, payload
    assert payload["files"][0]["findings"] == [{"line": 3, "length": 3, "kind": "empty_line_run"}], payload


def check_clean_file():
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "clean.txt")
        handle = open(path, "w", encoding="utf-8")
        try:
            handle.write("a\n\n\nb\n")
        finally:
            handle.close()
        code, out = run_main([path])
        assert code == 0, (code, out)
        assert out == "OK 1\n", out
        code, out = run_main(["--format", "json", path])
        assert code == 0, (code, out)
        payload = json.loads(out)
        assert payload == {"files": [{"path": path, "findings": []}], "ok": 1, "total_findings": 0}, payload


def main():
    check_scan_text()
    check_main_and_fixture()
    check_clean_file()
    sys.stdout.write("self_test passed\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
