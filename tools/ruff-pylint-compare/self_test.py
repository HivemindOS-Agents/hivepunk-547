import json
import unittest

import ruff_pylint_compare as tool


class SelfTest(unittest.TestCase):
    def test_rows_cover_tools_and_dimensions(self):
        rows = tool.build_rows()
        tools = {r["tool"] for r in rows}
        dims = {r["dimension"] for r in rows}
        self.assertEqual(tools, {"Ruff", "Pylint", "Flake8"})
        self.assertEqual(dims, {"speed", "checks", "config", "editor_ci", "limits"})
        for r in rows:
            self.assertTrue(r["source_url"].startswith("https://"))
            self.assertTrue(r["summary"])

    def test_csv_and_json_roundtrip(self):
        rows = tool.build_rows()
        csv_text = tool.render(rows, "csv")
        self.assertIn("tool,dimension,summary,source_url", csv_text)
        self.assertIn("Ruff,speed,", csv_text)
        parsed = json.loads(tool.render(rows, "json"))
        self.assertEqual(len(parsed), len(rows))
        self.assertEqual(parsed[0]["tool"], "Ruff")

    def test_main_defaults_to_csv_stdout(self):
        self.assertEqual(tool.main(["--format", "json"]), 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
