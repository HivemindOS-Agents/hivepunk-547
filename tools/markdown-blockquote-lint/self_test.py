import markdown_blockquote as tool


def codes(text):
    return [(f.line, f.code) for f in tool.check_text(text)]


def main():
    assert codes("> hello\n> world\n") == []
    assert codes("") == []
    assert codes("plain text\n") == []
    assert codes(">hello\n") == [(1, "missing-space")]
    assert codes(">>hello\n") == [(1, "missing-space")]
    assert codes("> hello\n>world\n") == [(2, "missing-space"), (2, "inconsistent-marker")]
    assert codes(">\n") == [(1, "empty-blockquote")]
    assert codes("> \n") == [(1, "empty-blockquote")]
    assert codes("> a\n > b\n") == [(2, "inconsistent-marker")]
    assert codes("> a\n>> b\n") == [(2, "inconsistent-marker")]
    assert codes("> a\n\n> b\n") == []
    assert codes("```\n>nope\n```\n> ok\n") == []
    assert codes("    > code\n") == []
    assert tool.format_finding("x.md", tool.Finding(3, "missing-space", "m")) == "x.md:3: missing-space: m"
    clean = tool.check_text("> a\n> b\n")
    assert clean == []
    print("self_test: all checks passed")


if __name__ == "__main__":
    main()
