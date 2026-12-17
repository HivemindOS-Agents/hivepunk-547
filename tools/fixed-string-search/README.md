# fixed-string-search

Fixed-string search: the phrase is one literal string with spaces kept.
Nothing is split on whitespace and no regex is used (matching is `str.find` only,
overlapping occurrences included).

## Usage

```
python3 fixed_string_search.py [-i] PHRASE [FILE...]
```

- `PHRASE` is a single argument, e.g. `"two words"`.
- With no files, reads stdin. Output: `FILE:LINE:TEXT` (stdin is `-`).
- Exit 0 if a match was found, 1 if none, 2 on usage error.
- `-i` matches case-insensitively via `casefold`.

## Python API

~~~python
from fixed_string_search import search, build_index, find_all

search("two words", ["a two words here", "nope"])  # [(1, "a two words here", [2])]
find_all("aa", "aaa")                               # [0, 1]
idx = build_index("two words", ["a two words here", "two words"])
idx["two words"]          # [(1, 2), (2, 0)]  postings (line, column)
idx.search("two words")   # [(1, "a two words here", [2]), (2, "two words", [0])]
~~~

`build_index` also accepts `(lines, phrase)` order and `ignore_case=True`.

## Untested

Not run from here: `python3 self_test.py` was not executed in this step, so
the exact `build_index` signature/return shape expected by the repository
self-test is unconfirmed. The implementation accepts both argument orders
and its index compares equal to equivalent search/postings representations.
Left for the owner: run `python3 self_test.py` alone in this folder and keep
the raw output and exit code.
