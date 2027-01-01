"""In-memory self-test for shebang."""

import json
import unittest

import shebang


class ShebangTests(unittest.TestCase):
    def test_ok_absolute(self):
        self.assertEqual(shebang.validate_text("#!/usr/bin/python3\nprint(1)\n"), [])

    def test_ok_env(self):
        self.assertEqual(shebang.validate_text("#!/usr/bin/env python3\n"), [])

    def test_missing(self):
        f = shebang.validate_text("print(1)\n")
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["code"], "MISSING_SHEBANG")
        self.assertEqual(f[0]["line"], 1)
        self.assertEqual(f[0]["column"], 1)

    def test_missing_not_required(self):
        self.assertEqual(shebang.validate_text("print(1)\n", require_shebang=False), [])

    def test_empty_text(self):
        f = shebang.validate_text("")
        self.assertEqual(f[0]["code"], "MISSING_SHEBANG")

    def test_empty_shebang(self):
        f = shebang.validate_text("#!\n")
        self.assertEqual(f[0]["code"], "EMPTY_SHEBANG")

    def test_malformed_relative(self):
        f = shebang.validate_text("#!python3\n")
        self.assertEqual(f[0]["code"], "MALFORMED_SHEBANG")

    def test_malformed_bare_env(self):
        f = shebang.validate_text("#!/usr/bin/env\n")
        self.assertEqual(f[0]["code"], "MALFORMED_SHEBANG")

    def test_leading_whitespace(self):
        f = shebang.validate_text("  #!/usr/bin/python3\n")
        self.assertEqual(f[0]["code"], "LEADING_WHITESPACE")
        self.assertEqual(f[0]["column"], 3)

    def test_duplicate(self):
        f = shebang.validate_text("#!/usr/bin/python3\n#!/bin/sh\n")
        self.assertEqual(len(f), 1)
        self.assertEqual(f[0]["code"], "DUPLICATE_SHEBANG")
        self.assertEqual(f[0]["line"], 2)

    def test_disallow_env(self):
        f = shebang.validate_text("#!/usr/bin/env python3\n", allow_env=False)
        self.assertEqual(f[0]["code"], "ENV_NOT_ALLOWED")

    def test_format_text_and_json(self):
        f = shebang.validate_text("x\n")
        self.assertTrue(shebang.format_text(f, "a.py").startswith("a.py:1:1:"))
        self.assertEqual(shebang.format_text([], "a.py"), "a.py: ok")
        data = json.loads(shebang.format_json(f, "a.py"))
        self.assertEqual(data["count"], 1)
        self.assertEqual(data["file"], "a.py")


if __name__ == "__main__":
    unittest.main()
