"""Validate text for mixed CRLF/LF/CR line endings."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

_ENDING_NAMES = {"crlf": "crlf", "lf": "lf", "cr": "cr"}


def normalize_allowed(value):
    """Normalize an allowed ending name, or return None."""
    if value is None:
        return None
    text = str(value).strip().lower()
    if text in ("\\r\\n", "crlf", "windows", "win"):
        return "crlf"
    if text in ("\\n", "lf", "unix", "posix"):
        return "lf"
    if text in ("\\r", "cr", "classic-mac", "mac"):
        return "cr"
    raise ValueError("allowed ending must be one of: crlf, lf, cr")


def scan_endings(text):
    """Return list of (line_number, ending_name) for each ending in text."""
    endings = []
    line = 1
    index = 0
    while index < len(text):
        char = text[index]
        if char == "\r":
            if index + 1 < len(text) and text[index + 1] == "\n":
                endings.append((line, "crlf"))
                index += 2
            else:
                endings.append((line, "cr"))
                index += 1
            line += 1
        elif char == "\n":
            endings.append((line, "lf"))
            index += 1
            line += 1
        else:
            index += 1
    return endings


def validate_text(text, allowed=None, strict=False, file="<memory>"):
    """Validate line endings in text and return a result dict."""
    allowed_name = normalize_allowed(allowed)
    endings = scan_endings(text)
    counts = Counter(name for _line, name in endings)
    issues = []
    if endings:
        expected = allowed_name if allowed_name else endings[0][1]
        for line_number, name in endings:
            if name != expected:
                if allowed_name:
                    kind = "wrong-ending"
                    detail = "expected " + expected + " but found " + name
                else:
                    kind = "mixed-ending"
                    detail = "expected " + expected + " but found " + name
                issues.append({"file": file, "line": line_number, "kind": kind, "detail": detail})
    if strict and text and not (text.endswith("\n") or text.endswith("\r")):
        line_number = 1 + len(endings)
        issues.append({"file": file, "line": line_number, "kind": "missing-final-ending", "detail": "final line has no line ending"})
    return {
        "file": file,
        "ok": not issues,
        "allowed": allowed_name,
        "strict": bool(strict),
        "counts": {"crlf": counts.get("crlf", 0), "lf": counts.get("lf", 0), "cr": counts.get("cr", 0)},
        "total_endings": len(endings),
        "issues": issues,
    }


def validate_file(path, allowed=None, strict=False):
    """Validate a file, preserving its raw line endings."""
    data = Path(path).read_bytes()
    text = data.decode("utf-8")
    result = validate_text(text, allowed=allowed, strict=strict, file=str(path))
    return result


def format_text(result):
    """Format one result dict as text."""
    lines = []
    counts = result["counts"]
    lines.append(
        result["file"] + ": " + ("ok" if result["ok"] else "issues")
        + " crlf=" + str(counts["crlf"]) + " lf=" + str(counts["lf"]) + " cr=" + str(counts["cr"])
    )
    for issue in result["issues"]:
        lines.append(
            str(issue["file"]) + ":" + str(issue["line"]) + ": " + issue["kind"] + ": " + issue["detail"]
        )
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Validate text for mixed line endings.")
    parser.add_argument("files", nargs="+", help="files to validate")
    parser.add_argument("--allowed", choices=["crlf", "lf", "cr"], default=None, help="the only allowed ending")
    parser.add_argument("--strict", action="store_true", help="require a final line ending")
    parser.add_argument("--json", dest="json_output", action="store_true", help="print JSON output")
    args = parser.parse_args(argv)
    results = [validate_file(name, allowed=args.allowed, strict=args.strict) for name in args.files]
    if args.json_output:
        sys.stdout.write(json.dumps(results, indent=2) + "\n")
    else:
        sys.stdout.write("\n".join(format_text(item) for item in results) + "\n")
    return 0 if all(item["ok"] for item in results) else 1


if __name__ == "__main__":
    sys.exit(main())
