"""In-memory self-test for markdown_emphasis_marker. Run with no arguments."""
import markdown_emphasis_marker as tool


def codes(text):
    return [(f.line, f.column, f.code) for f in tool.check_text(text)]


def main():
    bt = "`" * 3
    # Clean: consistent asterisk style
    assert codes("This is *emphasis* and **strong**.\n") == []
    # Clean: consistent underscore style
    assert codes("This is _emphasis_ and __strong__.\n") == []
    # Clean: no emphasis at all
    assert codes("Plain text only.\n") == []
    # Mixed single emphasis: first style (*) wins, _ is flagged.
    got = codes("Use *one* then _two_ and *three*.\n")
    assert got == [(1, 20, "mixed-emphasis-marker")], got
    # Mixed single emphasis, underscore first.
    got = codes("Use _one_ then *two*.\n")
    assert got == [(1, 19, "mixed-emphasis-marker")], got
    # Mixed strong: first style (**) wins, __ is flagged.
    got = codes("Use **one** then __two__.\n")
    assert got == [(1, 18, "mixed-strong-marker")], got
    # Single and strong levels are tracked independently.
    got = codes("*em* and __strong__ and **more**.\n")
    assert got == [(1, 27, "mixed-strong-marker")], got
    # Multi-line positions.
    got = codes("*a*\n\n_b_ c _d_\n")
    assert got == [(3, 1, "mixed-emphasis-marker"), (3, 6, "mixed-emphasis-marker")], got
    # Fenced code is ignored.
    text = bt + "\n*one* _two_ **three** __four__\n" + bt + "\n*real* only.\n"
    assert codes(text) == [], codes(text)
    # Fenced code with tildes is ignored.
    tilde = "~" * 3
    text = tilde + "\n*one* _two_\n" + tilde + "\n_clean_ x\n"
    assert codes(text) == [], codes(text)
    # Inline code spans are ignored, columns preserved after the span.
    text = "`*x* _y_` then *real* and _other_.\n"
    got = codes(text)
    assert got == [(1, 28, "mixed-emphasis-marker")], got
    # Double-backtick code span is ignored.
    text = "``*x* _y_`` then _real_.\n"
    assert codes(text) == [], codes(text)
    # List markers are not emphasis.
    assert codes("* item one\n* item two\n") == []
    # Intra-word underscores are not emphasis.
    assert codes("foo_bar_baz and snake_case_name\n") == []
    # Escaped markers are not emphasis.
    assert codes("Escaped \\*star\\* and \\_under\\_ here.\n") == []
    # Triple markers are skipped.
    assert codes("***both*** text\n") == []
    # Finding fields and source propagation.
    found = tool.check_text("*a* _b_\n", source="doc.md")
    assert len(found) == 1
    assert found[0].source == "doc.md"
    assert found[0].line == 1 and found[0].column == 5
    assert "_" in found[0].message and "*" in found[0].message
    # Default source.
    assert tool.check_text("*a* _b_\n")[0].source == "<text>"
    print("all self-test checks passed")


if __name__ == "__main__":
    main()
