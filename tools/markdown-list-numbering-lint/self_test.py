"""In-memory tests for markdown_list_numbering; no files are read."""
import sys

import markdown_list_numbering as m


def codes(text):
    return [(i.line, i.code) for i in m.check_text(text)]


def main():
    # Clean sequential list.
    assert codes("1. a\n2. b\n3. c\n") == [], codes("1. a\n2. b\n3. c\n")
    # Jump.
    got = codes("1. a\n2. b\n4. c\n")
    assert got == [(3, "jump")], got
    # Duplicate.
    got = codes("1. a\n2. b\n2. c\n")
    assert got == [(3, "duplicate")], got
    # Reset.
    got = codes("1. a\n2. b\n1. c\n")
    assert got == [(3, "reset")], got
    # Non-1 start is allowed.
    assert codes("3. a\n4. b\n") == []
    # Nested list tracked independently.
    text = "1. a\n   1. x\n   2. y\n2. b\n3. c\n"
    assert codes(text) == [], codes(text)
    got = codes("1. a\n   1. x\n   3. y\n")
    assert got == [(3, "jump")], got
    # Blank lines do not end a list.
    got = codes("1. a\n\n3. b\n")
    assert got == [(3, "jump")], got
    # Heading or plain text ends the list: restart at 1 is fine.
    assert codes("1. a\n2. b\n\n# Next\n\n1. c\n2. d\n") == []
    assert codes("1. a\n2. b\nsome text\n1. c\n") == []
    # Bullet at same indent ends the ordered list.
    assert codes("1. a\n2. b\n- x\n1. c\n") == []
    # Delimiter change starts a fresh list.
    assert codes("1. a\n2. b\n1) c\n2) d\n") == []
    # Closing-paren lists are checked too.
    got = codes("1) a\n3) b\n")
    assert got == [(2, "jump")], got
    # Fenced code is ignored.
    text = "1. a\n\n```\n9. fake\n9. fake\n```\n\n2. b\n"
    assert codes(text) == [], codes(text)
    # Shallower item ends deeper list, deeper restart is fresh.
    assert codes("1. a\n   1. x\n2. b\n   1. y\n   2. z\n") == []
    # Issue rendering format.
    issue = m.check_text("1. a\n3. b\n", source="f.md")[0]
    assert issue.render() == "f.md:2: jump: expected 2, found 3", issue.render()
    # main() on stdin-free clean text returns 0 via check_text path:
    # (exercise main with an empty file list is stdin-based, so skip it here.)
    print("self_test: all checks passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
