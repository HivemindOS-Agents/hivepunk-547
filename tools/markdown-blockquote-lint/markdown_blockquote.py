"""Lint Markdown blockquotes: spacing, marker consistency, empty lines."""
import argparse
import sys
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Finding:
    line: int
    code: str
    message: str


def _parse_blockquote(line):
    indent = 0
    while indent < len(line) and line[indent] == " ":
        indent += 1
    if indent > 3:
        return None
    pos = indent
    depth = 0
    spacing = []
    while pos < len(line) and line[pos] == ">":
        depth += 1
        pos += 1
        if pos < len(line) and line[pos] == " ":
            spacing.append(True)
            pos += 1
        elif pos >= len(line):
            spacing.append(True)
        elif line[pos] == ">":
            spacing.append(True)
        else:
            spacing.append(False)
    if depth == 0:
        return None
    content = line[pos:]
    signature = (indent, depth, tuple(spacing))
    return {
        "signature": signature,
        "spacing": spacing,
        "content": content,
        "empty": content.strip() == "",
    }


def _is_fence(line):
    stripped = line.lstrip()
    return stripped.startswith("```") or stripped.startswith("~~~")


def check_text(text):
    findings = []
    in_fence = False
    block_signature = None
    lines = text.splitlines()
    for index in range(len(lines)):
        line = lines[index]
        lineno = index + 1
        if _is_fence(line):
            in_fence = not in_fence
            block_signature = None
            continue
        if in_fence:
            continue
        parsed = _parse_blockquote(line)
        if parsed is None:
            block_signature = None
            continue
        if parsed["empty"]:
            findings.append(Finding(lineno, "empty-blockquote", "empty blockquote line with no content"))
        for i in range(len(parsed["spacing"])):
            if not parsed["spacing"][i]:
                findings.append(Finding(lineno, "missing-space", "missing space after > marker"))
                break
        if block_signature is None:
            block_signature = parsed["signature"]
        elif parsed["signature"] != block_signature:
            findings.append(Finding(lineno, "inconsistent-marker", "blockquote marker differs from first marker in this block"))
    return findings


def format_finding(path, finding):
    return "{}:{}: {}: {}".format(path, finding.line, finding.code, finding.message)


def main(argv=None):
    parser = argparse.ArgumentParser(description="Lint Markdown blockquotes.")
    parser.add_argument("file", help="Markdown file to check")
    args = parser.parse_args(argv)
    text = Path(args.file).read_text(encoding="utf-8")
    findings = check_text(text)
    for finding in findings:
        sys.stdout.write(format_finding(args.file, finding) + "\n")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
