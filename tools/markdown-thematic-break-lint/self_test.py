"""In-memory self-test for markdown_thematic_break. Run: python3 self_test.py"""
import sys

import markdown_thematic_break as tool


def codes(text):
    return [(issue.line, issue.code) for issue in tool.lint_text(text)]


def check(name, text, expected):
    actual = codes(text)
    if actual != expected:
        print("FAIL " + name + ": expected " + repr(expected) + " got " + repr(actual))
        return False
    print("ok " + name)
    return True


def main():
    fence = "`" * 3
    results = []
    results.append(check("valid breaks", "---\n***\n___\n- - -\n* * *\n", []))
    results.append(check("mixed markers", "-*-\n", [(1, "mixed-markers")]))
    results.append(check("under three", "--\n", [(1, "too-few-markers")]))
    results.append(check("under three spaced", "* *\n", [(1, "too-few-markers")]))
    results.append(check("inconsistent spacing", "*** *\n", [(1, "inconsistent-spacing")]))
    results.append(check("wide spacing", "-  -  -\n", [(1, "inconsistent-spacing")]))
    results.append(check("mixed and short", "-_\n", [(1, "mixed-markers"), (1, "too-few-markers")]))
    results.append(check("non candidates", "# Title\n\n- item\n\ntext here\n", []))
    fenced = fence + "markdown\n--\n*** *\n" + fence + "\n---\n"
    results.append(check("fenced ignored", fenced, []))
    tilde = "~~~\n-_\n~~~\n\n__\n"
    results.append(check("tilde fence then short", tilde, [(5, "too-few-markers")]))
    results.append(check("multiple lines", "ok\n\n--\n\n-*-\n", [(3, "too-few-markers"), (5, "mixed-markers")]))
    if all(results):
        print("all tests passed")
        return 0
    print(str(results.count(False)) + " test(s) failed")
    return 1


if __name__ == "__main__":
    sys.exit(main())
