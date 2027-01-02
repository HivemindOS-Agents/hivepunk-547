"""In-memory self-test for markdown_blank_lines. Run: python3 self_test.py"""

import sys

import markdown_blank_lines as m


def rules(findings):
    return [f["rule"] for f in findings]


def run_tests():
    # Clean: single blank line between paragraphs, single trailing newline.
    assert m.check_text("# Title\n\nText\n") == []
    assert m.check_text("Text\n") == []
    assert m.check_text("") == []
    assert m.check_text("no newline at end") == []

    # Multiple consecutive blank lines.
    findings = m.check_text("a\n\n\nb\n")
    assert rules(findings) == [m.RULE_CONSECUTIVE], findings
    assert findings[0]["line"] == 2, findings

    # A longer run reports once, at the run start.
    findings = m.check_text("a\n\n\n\nb\n")
    assert rules(findings) == [m.RULE_CONSECUTIVE], findings
    assert findings[0]["line"] == 2, findings

    # Trailing blank lines at EOF.
    findings = m.check_text("a\n\n")
    assert rules(findings) == [m.RULE_TRAILING], findings
    assert findings[0]["line"] == 2, findings

    findings = m.check_text("a\n\n\n")
    assert m.RULE_TRAILING in rules(findings), findings
    assert m.RULE_CONSECUTIVE in rules(findings), findings
    assert findings[-1]["line"] == 2, findings

    # Blank lines inside fenced code are ignored.
    fenced = "a\n\n```\n\n\ncode\n```\n\nb\n"
    assert m.check_text(fenced) == []

    fence = "`" * 3
    fenced2 = "a\n" + fence + "\n\n\n" + fence + "\n"
    assert m.check_text(fenced2) == []

    # max_consecutive=2 allows a run of 2 but not 3.
    assert m.check_text("a\n\n\nb\n", max_consecutive=2) == []
    findings = m.check_text("a\n\n\n\nb\n", max_consecutive=2)
    assert rules(findings) == [m.RULE_CONSECUTIVE], findings
    assert findings[0]["line"] == 2, findings

    # Blank line with spaces counts as blank.
    findings = m.check_text("a\n   \n   \nb\n")
    assert rules(findings) == [m.RULE_CONSECUTIVE], findings

    # Findings have the expected keys/types.
    findings = m.check_text("a\n\n\nb\n\n")
    for finding in findings:
        assert set(finding.keys()) == {"line", "rule", "message"}, finding
        assert type(finding["line"]) is int, finding
        assert type(finding["rule"]) is str and finding["rule"], finding
        assert type(finding["message"]) is str and finding["message"], finding

    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(run_tests())
