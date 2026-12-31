"""Validate indentation: mixed tabs/spaces, inconsistent widths, trailing whitespace."""
import argparse
import json
import sys
from pathlib import Path


def _issues(text, name, width):
    results = []
    lines = text.split("\n")
    for index, line in enumerate(lines):
        number = index + 1
        stripped = line.lstrip(" \t")
        indent = line[: len(line) - len(stripped)]
        if indent and "\t" in indent and " " in indent:
            results.append({"file": name, "line": number, "code": "mixed-tabs-spaces", "message": "leading whitespace mixes tabs and spaces"})
        if indent and "\t" not in indent and stripped:
            if width > 0 and len(indent) % width != 0:
                results.append({"file": name, "line": number, "code": "inconsistent-indent", "message": "space indent " + str(len(indent)) + " is not a multiple of " + str(width)})
        if indent and stripped and line != line.rstrip(" \t"):
            results.append({"file": name, "line": number, "code": "trailing-whitespace-indented", "message": "indented line has trailing whitespace"})
    return results


def validate_text(text, path="<memory>", width=4):
    """Return a list of issue dicts for in-memory text."""
    return _issues(text, path, width)


def validate_file(path, width=4):
    """Read a file as UTF-8 text and return its issue dicts."""
    text = Path(path).read_text(encoding="utf-8")
    return _issues(text, str(path), width)


def format_text(results):
    """Format issue dicts as one text line per issue."""
    lines = []
    for item in results:
        lines.append(str(item["file"]) + ":" + str(item["line"]) + ": " + str(item["code"]) + " " + str(item["message"]))
    return "\n".join(lines)


def format_json(results):
    """Format issue dicts as JSON text."""
    return json.dumps(results, indent=2)


def main(argv):
    parser = argparse.ArgumentParser(description="Check indentation for mixed tabs/spaces, inconsistent widths and trailing whitespace on indented lines.")
    parser.add_argument("files", nargs="+", help="text files to check")
    parser.add_argument("--format", choices=["text", "json"], default="text")
    parser.add_argument("--width", type=int, default=4, help="expected space indent width (default 4)")
    args = parser.parse_args(argv)
    all_results = []
    for name in args.files:
        all_results.extend(validate_file(name, width=args.width))
    if args.format == "json":
        print(format_json(all_results))
    else:
        output = format_text(all_results)
        if output:
            print(output)
    return 1 if all_results else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
