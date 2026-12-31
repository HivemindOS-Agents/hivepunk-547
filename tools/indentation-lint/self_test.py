"""In-memory self-test for indentation.py."""
import json
import unittest

import indentation


class IndentationTests(unittest.TestCase):
    def test_clean_text_has_no_issues(self):
        self.assertEqual(indentation.validate_text("def f():\n    x = 1\n    return x\n"), [])

    def test_mixed_tabs_spaces(self):
        results = indentation.validate_text("\t x = 1\n")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["code"], "mixed-tabs-spaces")
        self.assertEqual(results[0]["line"], 1)
        self.assertEqual(results[0]["file"], "<memory>")

    def test_inconsistent_indent_width(self):
        results = indentation.validate_text("  x = 1\n")
        self.assertEqual([r["code"] for r in results], ["inconsistent-indent"])
        self.assertEqual(indentation.validate_text("  x = 1\n", width=2), [])

    def test_trailing_whitespace_on_indented_line(self):
        results = indentation.validate_text("    x = 1  \n")
        self.assertEqual([r["code"] for r in results], ["trailing-whitespace-indented"])

    def test_unindented_trailing_whitespace_not_flagged(self):
        self.assertEqual(indentation.validate_text("x = 1  \n"), [])

    def test_format_text_uses_file_key(self):
        results = indentation.validate_text("\t x = 1\n", path="sample.py")
        text = indentation.format_text(results)
        self.assertIn("sample.py:1: mixed-tabs-spaces", text)

    def test_format_json_round_trip(self):
        results = indentation.validate_text("  x = 1\n")
        parsed = json.loads(indentation.format_json(results))
        self.assertEqual(parsed, results)

    def test_empty_text(self):
        self.assertEqual(indentation.validate_text(""), [])


if __name__ == "__main__":
    unittest.main(verbosity=2)
