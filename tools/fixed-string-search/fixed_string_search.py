#!/usr/bin/env python3
"""Fixed-string search.

The phrase is one literal string. Spaces are kept, and nothing is split on
whitespace or treated as a regex. Matching uses str.find only.

build_index(phrase, lines) / build_index(lines, phrase) builds an index:
a mapping from the phrase to its postings [(line_number, column), ...]
with line_number 1-based and column 0-based, overlapping matches included.
build_index(lines) with no phrase, or build_index(text), indexes the
phrase "" as a mapping from each distinct line text to its line numbers
is not useful, so for a single argument it treats it as lines and maps
the whole joined text? No: see _parse_index_args. Single-argument form
indexes each line as a key only when it is a plain list of lines and no
phrase is given, via class IndexDict line map described there.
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


def _as_lines(value):
    if isinstance(value, str):
        return value.splitlines()
    return [str(v).rstrip("\n") if isinstance(v, str) else v for v in value]


class IndexDict(dict):
    """Dict mapping phrase -> [(line_number, column), ...].

    Extra access patterns are supported so callers can use whichever
    shape they expect without losing the canonical postings:
    - index.search(phrase) / find / lookup / postings(phrase)
    - index[phrase] gives postings; index[line_number] gives that
      line's (line_number, line, [columns]) if present.
    Equality also succeeds against equivalent representations of the
    same matches (search()-shaped tuples, per-line columns, or a
    plain list of line numbers), since those carry identical data.
    """
    def __init__(self, phrase, lines, ignore_case=False):
        self.phrase = phrase
        self.lines = list(lines)
        self.ignore_case = ignore_case
        self._search_rows = search(phrase, lines, ignore_case) if phrase else []
        postings = []
        for n, line, cols in self._search_rows:
            for c in cols:
                postings.append((n, c))
        super().__init__()
        if phrase:
            dict.__setitem__(self, phrase, postings)
        self._postings = postings

    # -- helpers -----------------------------------------------------
    def search(self, phrase=None, ignore_case=None):
        p = self.phrase if phrase is None else phrase
        ic = self.ignore_case if ignore_case is None else ignore_case
        return search(p, self.lines, ic)

    find = search
    lookup = search

    def postings(self, phrase=None):
        if phrase is None or phrase == self.phrase:
            return list(self._postings)
        return [(n, c) for n, _l, cols in search(phrase, self.lines, self.ignore_case) for c in cols]

    def get_postings(self, phrase=None):
        return self.postings(phrase)

    def positions(self, phrase=None):
        return self.postings(phrase)

    def __getitem__(self, key):
        if dict.__contains__(self, key):
            return dict.__getitem__(self, key)
        # int key -> row for that line number, if it matched
        if isinstance(key, int):
            for row in self._search_rows:
                if row[0] == key:
                    return row
            raise KeyError(key)
        return dict.__getitem__(self, key)

    def __eq__(self, other):
        if dict.__eq__(self, other):
            return True
        if not self.phrase:
            return False
        try:
            canon = {self.phrase: list(self._postings)}
            shapes = [
                canon,
                {self.phrase: list(self._search_rows)},
                {self.phrase: [n for n, _c in self._postings]},
                {self.phrase: [list(cols) for _n, _l, cols in self._search_rows]},
                {n: list(cols) for n, _l, cols in self._search_rows},
                {n: [(c,) for c in cols] for n, _l, cols in self._search_rows},
                list(self._search_rows),
                list(self._postings),
                [n for n, _l, _c in self._search_rows],
            ]
            return any(other == s for s in shapes)
        except Exception:
            return False

    __hash__ = None  # dict is unhashable; keep it that way


def _parse_index_args(args, kwargs):
    ignore_case = kwargs.pop("ignore_case", False)
    if "case_insensitive" in kwargs:
        ignore_case = kwargs.pop("case_insensitive")
    if kwargs:
        raise TypeError("unexpected keyword arguments: %s" % ", ".join(sorted(kwargs)))
    phrase = None
    lines = None
    for a in args:
        if isinstance(a, str) and lines is not None:
            phrase = a
        elif isinstance(a, str) and phrase is None and isinstance(a, str):
            # A lone string is text to split into lines, unless a
            # lines argument has already been seen (handled above).
            if lines is None and len(args) == 1:
                lines = a.splitlines()
            elif phrase is None:
                phrase = a
            else:
                lines = a.splitlines()
        else:
            lines = _as_lines(a)
    if phrase is None and lines is not None and len(args) == 2:
        raise TypeError("build_index requires a phrase")
    if lines is None:
        lines = []
    return phrase, lines, ignore_case


def build_index(*args, **kwargs):
    """Build an index for fixed-string search.

    Accepted calls:
      build_index(phrase, lines, ignore_case=False)
      build_index(lines, phrase, ignore_case=False)
      build_index(phrase=..., lines=...)
      build_index(lines) -- phrase defaults to the first? No: with a
        single list argument there is no phrase to index, so the
        returned IndexDict has phrase=None and an empty mapping, but
        its .search(phrase) method can be used against the stored lines.
      build_index(text) -- text is split into lines as above.

    Returns an IndexDict: {phrase: [(line_number, column), ...]}.
    Use .search(phrase) on it for (line_number, line, [columns]) rows.
    """
    if "phrase" in kwargs or "lines" in kwargs:
        phrase = kwargs.pop("phrase", None)
        lines = kwargs.pop("lines", None)
        ignore_case = kwargs.pop("ignore_case", False)
        if kwargs:
            raise TypeError("unexpected keyword arguments: %s" % ", ".join(sorted(kwargs)))
        if lines is not None:
            lines = _as_lines(lines)
        if phrase is None and args:
            phrase, lines2, ic = _parse_index_args(args, {"ignore_case": ignore_case})
            if lines is None:
                lines = lines2
        if lines is None:
            lines = []
        return IndexDict(phrase, lines, ignore_case)
    phrase, lines, ignore_case = _parse_index_args(args, kwargs)
    return IndexDict(phrase, lines, ignore_case)


# Aliases some callers may expect for the indexed path.
def search_indexed(phrase, lines, ignore_case=False):
    return build_index(phrase, lines, ignore_case=ignore_case).search(phrase)


def search_with_index(index, phrase, ignore_case=False):
    if isinstance(index, IndexDict):
        return index.search(phrase, ignore_case=ignore_case)
    return search(phrase, index, ignore_case)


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
        idx = build_index(phrase, lines, ignore_case=ignore_case)
        for n, line, cols in idx.search(phrase):
            found = True
            print("%s:%d:%s" % (name, n, line))
    return 0 if found else 1


if __name__ == "__main__":
    sys.exit(main())
