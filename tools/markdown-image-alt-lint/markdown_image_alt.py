"""Markdown image alt-text and URL lint (stdlib only).

Reports images with missing/empty alt text or an empty URL.
Covers inline ![alt](url), reference ![alt][ref] / ![alt][],
shortcut ![alt], and HTML <img> tags. Fenced code blocks
and inline code spans are ignored.

CLI: python markdown_image_alt.py FILE [FILE ...]  (use - for stdin)
Exit: 0 clean, 1 findings, 2 unreadable input.
"""
import re
import sys
from argparse import ArgumentParser
from pathlib import Path

# Inline: ![alt](dest) | ref: ![alt][label] | shortcut: ![alt]
_IMAGE_RE = re.compile(r"!\[([^\]]*)\]\(([^)]*)\)|!\[([^\]]*)\]\[([^\]]*)\]|!\[([^\]]*)\]")
_IMG_TAG_RE = re.compile(r"<img\b[^>]*>", re.IGNORECASE)
_ATTR_RE = re.compile(r"(\w[\w-]*)\s*=\s*\"([^\"]*)\"|(\w[\w-]*)\s*=\s*'([^']*)'|(\w[\w-]*)")
_FENCE_RE = re.compile(r"^( {0,3})(`{3,}|~{3,})")
_INLINE_CODE_RE = re.compile(r"``[^`]*``|`[^`]*`")
_REF_DEF_RE = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*(\S.*?)?\s*$")


def _finding(source, line, col, kind, detail):
    return {"source": source, "line": line, "col": col, "kind": kind, "detail": detail}


def _dest_url(raw):
    s = raw.strip()
    if not s:
        return ""
    if s.startswith("<"):
        end = s.find(">")
        return s[1:end] if end != -1 else s[1:]
    return s.split()[0]


def _check_alt(source, lineno, col, alt, findings):
    if alt == "":
        findings.append(_finding(source, lineno, col, "empty-alt", "image has empty alt text"))
    elif alt.strip() == "":
        findings.append(_finding(source, lineno, col, "whitespace-alt", "image alt text is only whitespace"))


def _attrs(tag):
    out = {}
    for m in _ATTR_RE.finditer(tag):
        name = m.group(1) or m.group(3) or m.group(5)
        value = m.group(2) if m.group(2) is not None else (m.group(4) if m.group(4) is not None else "")
        if name:
            out[name.lower()] = value
    return out


def scan_text(text, source="<memory>"):
    findings = []
    lines = text.splitlines()
    refs = {}
    for line in lines:
        m = _REF_DEF_RE.match(line)
        if m:
            label = m.group(1).strip().lower()
            dest = _dest_url(m.group(2) or "")
            refs[label] = dest
    in_fence = False
    fence_char = ""
    fence_len = 0
    for idx, line in enumerate(lines):
        lineno = idx + 1
        fm = _FENCE_RE.match(line)
        if fm:
            marker = fm.group(2)
            if not in_fence:
                in_fence = True
                fence_char = marker[0]
                fence_len = len(marker)
            elif marker[0] == fence_char and len(marker) >= fence_len:
                in_fence = False
            continue
        if in_fence:
            continue
        clean = _INLINE_CODE_RE.sub(lambda m: " " * len(m.group(0)), line)
        for m in _IMAGE_RE.finditer(clean):
            col = m.start() + 1
            if m.group(1) is not None:
                alt = m.group(1)
                url = _dest_url(m.group(2))
                _check_alt(source, lineno, col, alt, findings)
                if url == "":
                    findings.append(_finding(source, lineno, col, "empty-url", "image has empty URL"))
            elif m.group(3) is not None:
                alt = m.group(3)
                label = m.group(4).strip() or alt.strip()
                _check_alt(source, lineno, col, alt, findings)
                if label.lower() in refs:
                    if refs[label.lower()] == "":
                        findings.append(_finding(source, lineno, col, "empty-url", "reference destination is empty"))
                else:
                    findings.append(_finding(source, lineno, col, "unresolved-reference", "no reference definition for image"))
            elif m.group(5) is not None:
                alt = m.group(5)
                _check_alt(source, lineno, col, alt, findings)
                if alt.strip().lower() in refs:
                    if refs[alt.strip().lower()] == "":
                        findings.append(_finding(source, lineno, col, "empty-url", "reference destination is empty"))
                else:
                    findings.append(_finding(source, lineno, col, "unresolved-reference", "no reference definition for image"))
        for m in _IMG_TAG_RE.finditer(clean):
            col = m.start() + 1
            attrs = _attrs(m.group(0))
            if "alt" not in attrs:
                findings.append(_finding(source, lineno, col, "empty-alt", "img tag has no alt attribute"))
            else:
                _check_alt(source, lineno, col, attrs["alt"], findings)
            if "src" not in attrs or attrs.get("src", "").strip() == "":
                findings.append(_finding(source, lineno, col, "empty-url", "img tag has empty src"))
    return findings


def format_findings(findings):
    return "\n".join(
        "{source}:{line}:{col}: {kind}: {detail}".format(**f) for f in findings
    )


def main():
    parser = ArgumentParser(description="Lint Markdown images for missing/empty alt text and empty URLs.")
    parser.add_argument("files", nargs="*", help="Markdown files, or - for stdin")
    args = parser.parse_args(sys.argv[1:])
    if not args.files:
        parser.print_help(sys.stderr)
        return 2
    all_findings = []
    had_error = False
    for name in args.files:
        if name == "-":
            text = sys.stdin.read()
            all_findings.extend(scan_text(text, "<stdin>"))
        else:
            try:
                text = Path(name).read_text(encoding="utf-8")
            except OSError as exc:
                print("error: {}: {}".format(name, exc), file=sys.stderr)
                had_error = True
                continue
            all_findings.extend(scan_text(text, name))
    if all_findings:
        print(format_findings(all_findings))
    if had_error:
        return 2
    return 1 if all_findings else 0


if __name__ == "__main__":
    sys.exit(main())
