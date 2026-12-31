"""Self-test for mixed_line_endings using in-memory cases only."""

import mixed_line_endings


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def run_tests():
    ok_lf = mixed_line_endings.validate_text("a\nb\nc\n")
    check(ok_lf["ok"], "pure LF should be ok")
    check(ok_lf["counts"] == {"crlf": 0, "lf": 3, "cr": 0}, "LF counts")
    check(ok_lf["file"] == "<memory>", "in-memory file key")

    mixed = mixed_line_endings.validate_text("a\r\nb\nc\r\n")
    check(not mixed["ok"], "mixed should fail")
    check(mixed["counts"] == {"crlf": 2, "lf": 1, "cr": 0}, "mixed counts")
    check(len(mixed["issues"]) == 1, "one mixed issue")
    check(mixed["issues"][0]["line"] == 2, "mixed issue line")
    check(mixed["issues"][0]["kind"] == "mixed-ending", "mixed kind")

    allowed = mixed_line_endings.validate_text("a\nb\n", allowed="crlf")
    check(not allowed["ok"], "wrong ending should fail")
    check(allowed["issues"][0]["kind"] == "wrong-ending", "wrong kind")
    check(allowed["allowed"] == "crlf", "allowed recorded")

    cr_only = mixed_line_endings.validate_text("a\rb\r", allowed="cr")
    check(cr_only["ok"], "pure CR with allowed cr should be ok")
    check(cr_only["counts"]["cr"] == 2, "CR counts")

    strict_missing = mixed_line_endings.validate_text("a\nb", strict=True)
    check(not strict_missing["ok"], "strict missing final should fail")
    check(strict_missing["issues"][0]["kind"] == "missing-final-ending", "strict kind")
    check(strict_missing["issues"][0]["line"] == 2, "strict line")

    lax_missing = mixed_line_endings.validate_text("a\nb")
    check(lax_missing["ok"], "non-strict missing final should be ok")

    empty = mixed_line_endings.validate_text("", strict=True)
    check(empty["ok"], "empty text should be ok")
    check(empty["total_endings"] == 0, "empty total")

    no_endings = mixed_line_endings.validate_text("hello")
    check(no_endings["ok"], "no endings non-strict should be ok")
    check(no_endings["total_endings"] == 0, "no endings total")

    text = mixed_line_endings.format_text(mixed)
    check("mixed-ending" in text, "format_text mentions kind")
    check("<memory>:2" in text, "format_text mentions line")

    check(mixed_line_endings.normalize_allowed("CRLF") == "crlf", "normalize CRLF")
    check(mixed_line_endings.normalize_allowed(None) is None, "normalize None")
    scanned = mixed_line_endings.scan_endings("a\r\nb\nc\r")
    check(scanned == [(1, "crlf"), (2, "lf"), (3, "cr")], "scan endings")


if __name__ == "__main__":
    run_tests()
    print("self_test ok")
