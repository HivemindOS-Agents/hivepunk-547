"""In-memory self-test for front_matter.py."""
import json
import unittest

import front_matter


class FrontMatterTests(unittest.TestCase):
    def test_valid(self):
        report = front_matter.validate_text("---\ntitle: Hello\ndate: 2026-12-31\n---\nBody\n")
        self.assertTrue(report["valid"])
        self.assertEqual(report["issues"], [])
        self.assertEqual(report["front_matter"]["title"], "Hello")
        self.assertIn("file", report)

    def test_missing_closing_fence(self):
        report = front_matter.validate_text("---\ntitle: Hello\ndate: 2026-12-31\nBody\n")
        self.assertFalse(report["valid"])
        self.assertIn("missing_closing_fence", [i["code"] for i in report["issues"]])

    def test_duplicate_key(self):
        report = front_matter.validate_text("---\ntitle: A\ntitle: B\ndate: 2026-12-31\n---\n")
        self.assertIn("duplicate_key", [i["code"] for i in report["issues"]])

    def test_empty_required_fields(self):
        report = front_matter.validate_text("---\ntitle:\ndate: \"\"\n---\n")
        codes = [i["code"] for i in report["issues"]]
        self.assertEqual(codes.count("empty_required_field"), 2)

    def test_missing_required_field(self):
        report = front_matter.validate_text("---\ntitle: A\n---\n")
        self.assertIn("missing_required_field", [i["code"] for i in report["issues"]])

    def test_malformed_line(self):
        report = front_matter.validate_text("---\ntitle: A\ndate: 2026-12-31\nnot a pair\n---\n")
        self.assertIn("malformed_line", [i["code"] for i in report["issues"]])

    def test_no_front_matter(self):
        report = front_matter.validate_text("# Just a heading\n")
        self.assertEqual(report["issues"][0]["code"], "no_front_matter")
        self.assertIsNone(report["front_matter"])

    def test_custom_required(self):
        report = front_matter.validate_text("---\ntitle: A\n---\n", required=("title",))
        self.assertTrue(report["valid"])

    def test_formatting(self):
        report = front_matter.validate_text("---\ntitle: A\ndate: 2026-12-31\n---\n")
        self.assertIn("OK", front_matter.format_text(report))
        parsed = json.loads(front_matter.format_json(report))
        self.assertTrue(parsed["valid"])
        bad = front_matter.validate_text("---\ntitle: A\n")
        self.assertIn("INVALID", front_matter.format_text(bad))


if __name__ == "__main__":
    unittest.main()
