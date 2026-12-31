"""In-memory self-test for jsonl_trailing_comma."""
import sys
import jsonl_trailing_comma


def kinds(result):
    return [issue["kind"] for issue in result["issues"]]


def run_checks():
    clean = jsonl_trailing_comma.validate_text('{"a": 1}\n[1, 2]\n')
    assert clean["ok"] is True
    assert clean["lines"] == 2
    assert clean["issues"] == []

    brace = jsonl_trailing_comma.validate_text('{"a": 1,}\n')
    assert "trailing_comma" in kinds(brace)
    assert brace["ok"] is False

    bracket = jsonl_trailing_comma.validate_text('[1, 2, ]\n')
    assert "trailing_comma" in kinds(bracket)

    spaced = jsonl_trailing_comma.validate_text('{"a": [1, 2,  ] }\n')
    assert "trailing_comma" in kinds(spaced)

    in_string = jsonl_trailing_comma.validate_text('{"a": "x,}"}\n')
    assert "trailing_comma" not in kinds(in_string)
    assert in_string["ok"] is True

    escaped = jsonl_trailing_comma.validate_text('{"a": "x\\",}"}\n')
    assert "trailing_comma" not in kinds(escaped)

    blank = jsonl_trailing_comma.validate_text('{"a": 1}\n\n{"b": 2}\n')
    assert kinds(blank) == ["blank_line"]
    assert blank["issues"][0]["line"] == 2

    allowed = jsonl_trailing_comma.validate_text('{"a": 1}\n\n{"b": 2}\n', allow_blank=True)
    assert allowed["ok"] is True

    invalid = jsonl_trailing_comma.validate_text('{"a": }\n')
    assert "invalid_json" in kinds(invalid)

    direct = jsonl_trailing_comma.check_line('{"a": 1,}', 7)
    assert direct[0]["line"] == 7
    assert direct[0]["kind"] == "trailing_comma"

    formatted = jsonl_trailing_comma.format_text(brace)
    assert "trailing_comma" in formatted
    assert "1 issue" in formatted

    found = jsonl_trailing_comma.find_trailing_commas('[1,]')
    assert len(found) == 1
    assert found[0]["column"] == 3


if __name__ == "__main__":
    run_checks()
    sys.stdout.write("self_test ok\n")
    sys.exit(0)
