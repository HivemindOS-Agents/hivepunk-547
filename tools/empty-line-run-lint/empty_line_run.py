import argparse
import json
import sys


def scan_text(text):
    findings = []
    lines = text.splitlines()
    run_start = None
    run_length = 0
    for index, line in enumerate(lines):
        line_number = index + 1
        if line.strip() == "":
            if run_start is None:
                run_start = line_number
                run_length = 1
            else:
                run_length += 1
        else:
            if run_start is not None and run_length >= 3:
                findings.append({"line": run_start, "length": run_length, "kind": "empty_line_run"})
            run_start = None
            run_length = 0
    if run_start is not None and run_length >= 3:
        findings.append({"line": run_start, "length": run_length, "kind": "empty_line_run"})
    return findings


def scan_file(path):
    handle = open(path, "r", encoding="utf-8")
    try:
        return scan_text(handle.read())
    finally:
        handle.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description="Scan text for runs of 3+ consecutive blank lines.")
    parser.add_argument("files", nargs="+", help="Text files to scan")
    parser.add_argument("--format", choices=["text", "json"], default="text", help="Output format")
    args = parser.parse_args(argv)
    results = []
    total_findings = 0
    clean_count = 0
    for path in args.files:
        findings = scan_file(path)
        results.append({"path": path, "findings": findings})
        total_findings += len(findings)
        if not findings:
            clean_count += 1
    if args.format == "json":
        payload = {"files": results, "ok": clean_count, "total_findings": total_findings}
        sys.stdout.write(json.dumps(payload, indent=2) + "\n")
    else:
        for result in results:
            for finding in result["findings"]:
                sys.stdout.write("%s:%d: empty_line_run length=%d\n" % (result["path"], finding["line"], finding["length"]))
        if clean_count:
            sys.stdout.write("OK %d\n" % clean_count)
    return 1 if total_findings else 0


if __name__ == "__main__":
    sys.exit(main())
