import unittest

import json_string_escape


def codes(text):
    return [issue['code'] for issue in json_string_escape.validate_text(text)]


class TestJsonStringEscape(unittest.TestCase):
    def test_valid_strings(self):
        self.assertEqual(codes('{"a": "hello\\nWorld\\u0041"}'), [])
        self.assertEqual(codes('{"a": "a\\\\b \\\" c"}'), [])
        self.assertEqual(codes('{"a": "\\uD83D\\uDE00"}'), [])
        self.assertEqual(codes('no strings here'), [])

    def test_raw_control_characters(self):
        self.assertEqual(codes('{"a": "line1\nline2"}'), ['raw-control-character'])
        self.assertEqual(codes('{"a": "a\tb"}'), ['raw-control-character'])
        issue = json_string_escape.validate_text('{"a": "a\tb"}')[0]
        self.assertEqual(issue['line'], 1)
        self.assertEqual(issue['column'], 9)

    def test_invalid_unicode_escapes(self):
        self.assertEqual(codes('{"a": "\\u00G1"}'), ['invalid-unicode-escape'])
        self.assertEqual(codes('{"a": "\\u12"}'), ['invalid-unicode-escape'])

    def test_lone_surrogates(self):
        self.assertEqual(codes('{"a": "\\uD800x"}'), ['lone-surrogate'])
        self.assertEqual(codes('{"a": "\\uDC00"}'), ['lone-surrogate'])
        self.assertEqual(codes('{"a": "\\uD800\\u0041"}'), ['lone-surrogate'])
        self.assertEqual(codes('{"a": "\ud800"}'), ['lone-surrogate'])

    def test_invalid_escape_and_unterminated(self):
        self.assertEqual(codes('{"a": "\\x"}'), ['invalid-escape'])
        self.assertEqual(codes('{"a": "abc'), ['unterminated-string'])

    def test_format_text(self):
        self.assertIn('no JSON string escape issues', json_string_escape.format_text([]))
        text = json_string_escape.format_text(json_string_escape.validate_text('{"a": "\\uDC00"}'))
        self.assertIn('lone-surrogate', text)
        self.assertIn('1:', text)


if __name__ == '__main__':
    unittest.main()
