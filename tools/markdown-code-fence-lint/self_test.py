import sys

import markdown_code_fence as tool

BT = chr(96) * 3
BT4 = chr(96) * 4
TILDE = "~" * 3


def codes(text):
    return [item["code"] for item in tool.check_text(text)]


def main():
    clean = "# T\n\n" + BT + "python\nprint(1)\n" + BT + "\n"
    assert tool.check_text(clean) == [], tool.check_text(clean)
    assert codes(clean) == []

    unclosed = BT + "python\nprint(1)\n"
    assert codes(unclosed) == ["unclosed-fence"], codes(unclosed)
    assert tool.check_text(unclosed)[0]["line"] == 1

    empty = BT + "\nprint(1)\n" + BT + "\n"
    assert codes(empty) == ["empty-language"], codes(empty)

    mismatched = BT4 + "python\nprint(1)\n" + BT + "\n" + BT4 + "\n"
    assert codes(mismatched) == ["mismatched-fence-length"], codes(mismatched)

    longer_close = BT + "python\nprint(1)\n" + BT4 + "\n"
    assert tool.check_text(longer_close) == [], tool.check_text(longer_close)

    tilde = TILDE + "python\nprint(1)\n" + TILDE + "\n"
    assert tool.check_text(tilde) == [], tool.check_text(tilde)

    tilde_unclosed = TILDE + "python\nprint(1)\n"
    assert codes(tilde_unclosed) == ["unclosed-fence"], codes(tilde_unclosed)

    no_fence = "# Title\n\nsome text\n"
    assert tool.check_text(no_fence) == []

    closing_with_info = BT + "python\nprint(1)\n" + BT + "python\n" + BT + "\n"
    assert "mismatched-fence-length" in codes(closing_with_info), codes(closing_with_info)

    rows = tool.format_findings("a.md", tool.check_text(empty))
    assert rows == ["a.md:1: empty-language: opening fence has no language tag"], rows

    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
