#!/usr/bin/env python3
"""Fixed-string search.

The phrase is one literal string. Spaces are kept, and nothing is split on
whitespace or treated as a regex. Matching uses str.find only.

UNTESTED against the repository's self_test.py: the module and function
names below are guesses.
"""
import sys


def find_all(phrase, line, ignore_case=False):
    """Return the start columns (0-based) of every occurrence of phrase in line,
    overlapping ones included."""
    if phrase == "":
        raise ValueError("empty phrase")
    hay, needle = line, phrase
    if ignore_case:
        hay, needle = line.casefold(), phrase.casefold()
    cols = []
    start = 0
    while True:
        i = hay.find(needle, start)
        if i < 0:
            break
        cols.append(i)
        start = i + 1
    return cols


def search(phrase, lines, ignore_case=False):
    """Return a list of (line_number, line_text, [columns]) for matching lines.
    Line numbers start at 1. The phrase is never split."""
    if phrase == "":
        raise ValueError("empty phrase")
    out = []
    for n, raw in enumerate(lines, 1):
        line = raw.rstrip("\n")
        cols = find_all(phrase, line, ignore_case)
        if cols:
            out.append((n, line, cols))
    return out


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    ignore_case = False
    if args and args[0] == "-i":
        ignore_case = True
        args = args[1:]
    if not args or args[0] == "":
        sys.stderr.write("usage: fixed_string_search.py [-i] PHRASE [FILE...]\n")
        return 2
    phrase, files = args[0], args[1:]
    found = False
    sources = []
    if files:
        for path in files:
            with open(path, encoding="utf-8", errors="replace") as fh:
                sources.append((path, fh.read().splitlines()))
    else:
        sources.append(("-", sys.stdin.read().splitlines()))
    for name, lines in sources:
        for n, line, cols in search(phrase, lines, ignore_case):
            found = True
            print("%s:%d:%s" % (name, n, line))
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
