"""In-memory self-test for markdown_indentation. Run: python3 self_test.py"""
import sys

from markdown_indentation import format_issue, lint_text


def codes(text):
    return [(i.line, i.column, i.code) for i in lint_text(text)]


def check(name, text, expected):
    got = codes(text)
    if got != expected:
        raise AssertionError(name + ": expected " + repr(expected) + " got " + repr(got))


def main():
    check("clean", "# Title\n\npara\n\n    code indent\n        deeper\n", [])
    check("flat", "no indent\n", [])
    check("tab", "\tbad\n", [(1, 1, "tab-character")])
    check("tab-mid-line", "a\tb\n", [(1, 2, "tab-character")])
    check("mixed", " \tbad\n", [(1, 1, "tab-character"), (1, 1, "mixed-indentation")])
    check("width-2", "  bad\n", [(1, 1, "indentation-width")])
    check("width-6", "      bad\n", [(1, 1, "indentation-width")])
    check("width-4-ok", "    ok\n", [])
    check("width-8-ok", "        ok\n", [])
    check("blank-line", "  \n", [])
    check("fenced-skipped", "```\n\t  bad\n```\n", [])
    check("tilde-fenced-skipped", "~~~py\n  bad\n~~~\n", [])
    check("after-fence", "```\n\tx\n```\n\ty\n", [(4, 1, "tab-character")])
    check("unclosed-fence", "```\n\tx\n", [])
    check("multi-line", "ok\n  bad\n\tbad\n", [(2, 1, "indentation-width"), (3, 1, "tab-character")])
    check("different-fence-char", "```\n~~~\n  bad\n```\n", [])
    check("format", "ok\n", [])
    issues = lint_text("  bad\n")
    line = format_issue("a.md", issues[0])
    if not line.startswith("a.md:1:1: indentation-width "):
        raise AssertionError("format: " + line)
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
