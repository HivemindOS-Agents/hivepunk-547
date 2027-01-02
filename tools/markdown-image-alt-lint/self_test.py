"""In-memory self-test for markdown_image_alt. No files, no network."""
import markdown_image_alt as tool


def kinds(findings):
    return sorted(f["kind"] for f in findings)


def run():
    # Clean inline image
    assert tool.scan_text("![a cat](cat.png)\n") == []
    # Empty alt
    f = tool.scan_text("![](cat.png)\n")
    assert kinds(f) == ["empty-alt"], f
    assert f[0]["line"] == 1 and f[0]["col"] == 1
    # Whitespace alt
    assert kinds(tool.scan_text("![   ](cat.png)\n")) == ["whitespace-alt"]
    # Empty URL, both forms
    assert kinds(tool.scan_text("![cat]()\n")) == ["empty-url"]
    assert kinds(tool.scan_text("![cat](<>)\n")) == ["empty-url"]
    # Alt + empty URL together, order-independent via kinds
    assert kinds(tool.scan_text("![]()\n")) == ["empty-alt", "empty-url"]
    # Title after URL is not the URL
    assert tool.scan_text('![cat](cat.png "a cat")\n') == []
    # Reference style: defined with URL is clean
    assert tool.scan_text("![cat][c]\n\n[c]: cat.png\n") == []
    # Reference style: undefined
    assert kinds(tool.scan_text("![cat][missing]\n")) == ["unresolved-reference"]
    # Reference style: empty destination
    assert kinds(tool.scan_text("![cat][c]\n\n[c]:\n")) == ["empty-url"]
    # Collapsed reference with empty alt
    assert kinds(tool.scan_text("![ ][c]\n\n[c]: cat.png\n")) == ["whitespace-alt"]
    # Shortcut reference
    assert tool.scan_text("![cat]\n\n[cat]: cat.png\n") == []
    # Fenced code ignored (backtick and tilde)
    fence = "`" * 3
    assert tool.scan_text(fence + "\n![](x.png)\n" + fence + "\n") == []
    assert tool.scan_text("~~~\n![](x.png)\n~~~\n") == []
    # Inline code ignored
    assert tool.scan_text("`![](x.png)`\n") == []
    # HTML img
    assert tool.scan_text('<img src="x.png" alt="cat">\n') == []
    assert kinds(tool.scan_text('<img src="x.png">\n')) == ["empty-alt"]
    assert kinds(tool.scan_text('<img src="" alt="cat">\n')) == ["empty-url"]
    assert kinds(tool.scan_text('<img src="x.png" alt="">\n')) == ["empty-alt"]
    # Line numbers and multiple findings on later lines
    f = tool.scan_text("text\n\n![cat]()\n![](y.png)\n")
    assert [x["line"] for x in f] == [3, 4], f
    # Formatting
    out = tool.format_findings(tool.scan_text("![](x.png)\n", "doc.md"))
    assert out == "doc.md:1:1: empty-alt: image has empty alt text", out
    print("self_test: all checks passed")


if __name__ == "__main__":
    run()
