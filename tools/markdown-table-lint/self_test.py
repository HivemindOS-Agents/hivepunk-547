import json
import unittest
import markdown_table


class LintTests(unittest.TestCase):
    def test_clean(self):
        text = "| a | b |\n|---|---|\n| 1 | 2 |\n"
        self.assertEqual(markdown_table.lint_text(text), [])

    def test_ragged(self):
        text = "| a | b |\n|---|---|\n| 1 |\n"
        issues = markdown_table.lint_text(text)
        self.assertEqual(len(issues), 1)
        self.assertEqual(issues[0]["line"], 3)
        self.assertEqual(issues[0]["code"], "ragged-row")
        self.assertEqual(issues[0]["expected"], 2)
        self.assertEqual(issues[0]["actual"], 1)

    def test_separator_count(self):
        text = "| a | b |\n|---|---|---|\n| 1 | 2 |\n"
        issues = markdown_table.lint_text(text)
        codes = [x["code"] for x in issues]
        self.assertIn("separator-count", codes)

    def test_missing_separator(self):
        text = "| a | b |\n| 1 | 2 |\n"
        issues = markdown_table.lint_text(text)
        self.assertEqual(issues[0]["code"], "missing-separator")

    def test_invalid_separator(self):
        text = "| a | b |\n| - | - |\n| 1 | 2 |\n"
        # single dash is valid per regex; use malformed separator instead
        text2 = "| a | b |\n| --x | --- |\n| 1 | 2 |\n"
        issues = markdown_table.lint_text(text2)
        codes = [x["code"] for x in issues]
        self.assertTrue("missing-separator" in codes or "invalid-separator" in codes or "ragged-row" in codes)
        self.assertEqual(markdown_table.lint_text(text), [])

    def test_looks_like_separator_malformed(self):
        text = "| a | b |\n| : | --- |\n| 1 | 2 |\n"
        issues = markdown_table.lint_text(text)
        codes = [x["code"] for x in issues]
        self.assertIn("invalid-separator", codes)

    def test_escaped_pipe(self):
        cells = markdown_table.split_row("| a \\| b | c |")
        self.assertEqual(len(cells), 2)
        text = "| a \\| b | c |\n|---|---|\n| 1 | 2 |\n"
        self.assertEqual(markdown_table.lint_text(text), [])

    def test_code_span_pipe(self):
        cells = markdown_table.split_row("| `x|y` | z |")
        self.assertEqual(len(cells), 2)

    def test_json_shape(self):
        issues = markdown_table.lint_text("| a |\n|---|\n| 1 | 2 |\n")
        payload = {"source": "-", "ok": not issues, "issues": issues}
        data = json.loads(json.dumps(payload))
        self.assertFalse(data["ok"])
        self.assertEqual(data["issues"][0]["code"], "ragged-row")

    def test_no_table(self):
        self.assertEqual(markdown_table.lint_text("hello\nno pipes here\n"), [])

    def test_split_row(self):
        self.assertEqual(markdown_table.split_row("| a | b |"), ["a", "b"])
        self.assertTrue(markdown_table.is_separator_cells(["---", ":-:", "---:"]))
        self.assertFalse(markdown_table.is_separator_cells(["---", "x"]))


if __name__ == "__main__":
    unittest.main()
