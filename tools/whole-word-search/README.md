# whole-word-search - offline literal whole-word search

opportunity: none

Offline, stdlib-only search: it reports literal occurrences
of a word in local text files that are bounded by the start or
end of the stripped line or by a non-word character. Word
characters are letters, digits and underscore, so a word inside
cats, scat, my_cat or catcat does not count, while punctuation
boundaries such as (cat) and cat, do. Matching is per line.
Empty word matches nothing. Case-sensitive by default; use the
ignore-case flag for case-insensitive comparison (reported text
keeps its original casing). One sorted row per whole-word
match (file, line, column, text, column at the match in the
stripped line), plus JSON/CSV. Exit 0 on matches, 1 on none.
No network.

## Files

- `whole_word_search.py`: CLI plus `search_text`, `build_index`,
  `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  whole-word positions and counts, inside-word non-matches,
  punctuation boundaries, multiple matches per line, indented
  lines, literal dot, case and ignore-case, empty/missing word,
  sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 whole_word_search.py --root data --word cat
python3 whole_word_search.py --root data --word cat --ignore-case --json
python3 whole_word_search.py --root data --word cat --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The word flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
