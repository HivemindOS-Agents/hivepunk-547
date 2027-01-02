"""In-memory self-test for bullet_marker."""
import json
import sys

import bullet_marker


def codes(findings):
    return [item["code"] for item in findings]


def main():
    clean = bullet_marker.check_text("- one\n- two\n  - nested\n  - nested two\n- three\n")
    assert clean == [], clean

    mixed = bullet_marker.check_text("- one\n* two\n+ three\n", filename="a.md")
    assert codes(mixed) == ["mixed-marker", "mixed-marker"], mixed
    assert mixed[0]["line"] == 2 and mixed[0]["file"] == "a.md", mixed
    assert mixed[0]["marker"] == "*" and mixed[0]["indent"] == 0, mixed

    jump = bullet_marker.check_text("- one\n    - deep\n")
    assert codes(jump) == ["indent-jump"], jump
    assert jump[0]["line"] == 2, jump

    ordered = bullet_marker.check_text("1. one\n2. two\n")
    assert ordered == [], ordered

    same_indent_nested = bullet_marker.check_text("  - a\n  * b\n")
    assert codes(same_indent_nested) == ["mixed-marker"], same_indent_nested

    dec = json.dumps({"findings": mixed, "count": len(mixed)})
    loaded = json.loads(dec)
    assert loaded["count"] == 2 and loaded["findings"][0]["code"] == "mixed-marker", loaded

    sys.stdout.write("self_test ok\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
