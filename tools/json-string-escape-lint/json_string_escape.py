r"""Validate JSON string escapes in text (stdlib only).

Reports raw control characters, invalid escapes, invalid \u escapes,
lone surrogates and unterminated strings inside JSON string values.
Outside string values, text is ignored except that a double quote
starts a string.
"""
import argparse
import json
import sys
from pathlib import Path

_VALID_ESCAPES = set('"\\/bfnrtu')
_HEX = set('0123456789abcdefABCDEF')


def _char_repr(ch):
    code = ord(ch)
    if code < 0x20 or 0xD800 <= code <= 0xDFFF:
        return '\\u%04X' % code
    if ch == '\\':
        return '\\\\'
    if ch == '"':
        return '\\"'
    return ch


def _issue(line, column, code, message):
    return {'line': line, 'column': column, 'code': code, 'message': message}


def _parse_hex4(text, start):
    digits = text[start:start + 4]
    if len(digits) < 4:
        return None
    for ch in digits:
        if ch not in _HEX:
            return None
    return int(digits, 16)


def validate_text(text):
    issues = []
    in_string = False
    string_line = 1
    string_column = 1
    line = 1
    column = 1
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if not in_string:
            if ch == '"':
                in_string = True
                string_line = line
                string_column = column
            if ch == '\n':
                line += 1
                column = 1
            else:
                column += 1
            i += 1
            continue
        # Inside a JSON string value.
        if ch == '"':
            in_string = False
            column += 1
            i += 1
            continue
        if ch == '\n' or ch == '\r':
            issues.append(_issue(line, column, 'raw-control-character', 'raw control character %s in JSON string; escape it as \\n or \\r' % _char_repr(ch)))
            if ch == '\n':
                line += 1
                column = 1
            else:
                column += 1
            i += 1
            continue
        if ord(ch) < 0x20:
            issues.append(_issue(line, column, 'raw-control-character', 'raw control character %s in JSON string; escape it (for example \\t for tab)' % _char_repr(ch)))
            column += 1
            i += 1
            continue
        if 0xD800 <= ord(ch) <= 0xDFFF:
            issues.append(_issue(line, column, 'lone-surrogate', 'lone surrogate character %s in JSON string' % _char_repr(ch)))
            column += 1
            i += 1
            continue
        if ch != '\\':
            column += 1
            i += 1
            continue
        # Backslash escape inside a string.
        esc_line = line
        esc_column = column
        if i + 1 >= n:
            issues.append(_issue(esc_line, esc_column, 'invalid-escape', 'backslash at end of input in JSON string'))
            i += 1
            column += 1
            continue
        nxt = text[i + 1]
        if nxt not in _VALID_ESCAPES:
            issues.append(_issue(esc_line, esc_column, 'invalid-escape', 'invalid escape \\%s in JSON string; backslash must be escaped as \\\\ or start a valid escape' % _char_repr(nxt)))
            i += 2
            column += 2
            continue
        if nxt != 'u':
            i += 2
            column += 2
            continue
        value = _parse_hex4(text, i + 2)
        if value is None:
            issues.append(_issue(esc_line, esc_column, 'invalid-unicode-escape', 'invalid \\u escape in JSON string; expected 4 hexadecimal digits'))
            i += 2
            column += 2
            continue
        if 0xD800 <= value <= 0xDBFF:
            low = None
            if text[i + 6:i + 8] == '\\u':
                low = _parse_hex4(text, i + 8)
            if low is not None and 0xDC00 <= low <= 0xDFFF:
                i += 12
                column += 12
                continue
            issues.append(_issue(esc_line, esc_column, 'lone-surrogate', 'lone high surrogate \\u%04X in JSON string; expected a following \\uDC00-\\uDFFF escape' % value))
            i += 6
            column += 6
            continue
        if 0xDC00 <= value <= 0xDFFF:
            issues.append(_issue(esc_line, esc_column, 'lone-surrogate', 'lone low surrogate \\u%04X in JSON string' % value))
            i += 6
            column += 6
            continue
        i += 6
        column += 6
    if in_string:
        issues.append(_issue(string_line, string_column, 'unterminated-string', 'unterminated JSON string'))
    return issues


def format_text(issues, path=''):
    lines = []
    prefix = (path + ':') if path else ''
    if not issues:
        return '%s no JSON string escape issues found' % (prefix or 'input:')
    for issue in issues:
        lines.append('%s%d:%d: %s: %s' % (prefix, issue['line'], issue['column'], issue['code'], issue['message']))
    return '\n'.join(lines)


def main(argv):
    parser = argparse.ArgumentParser(description='Validate JSON string escapes in a file.')
    parser.add_argument('file', help='file to validate')
    parser.add_argument('--format', choices=['text', 'json'], default='text')
    args = parser.parse_args(argv)
    text = Path(args.file).read_text(encoding='utf-8', errors='surrogatepass')
    issues = validate_text(text)
    if args.format == 'json':
        payload = {'file': args.file, 'ok': not issues, 'issues': issues}
        sys.stdout.write(json.dumps(payload, ensure_ascii=True) + '\n')
    else:
        sys.stdout.write(format_text(issues, args.file) + '\n')
    return 1 if issues else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
