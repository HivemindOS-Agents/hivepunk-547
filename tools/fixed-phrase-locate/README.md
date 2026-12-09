# fixed-phrase-locate - offline fixed-phrase search

opportunity: none

Offline, stdlib-only search: it reports lines whose stripped
text contains a literal phrase in local .md/.txt text files,
one row per matching line. The phrase is literal, not a
regular expression. Leading/trailing whitespace is stripped
before searching (internal spacing is preserved). Empty phrase
matches nothing. Case-sensitive by default; the ignore-case
flag folds case (reported text keeps its original casing).
One sorted row per matching line (file, line, column, text;
column is the 1-based start of the first occurrence in the
stripped line), plus JSON/CSV. Exit 0 on matches, 1 on none.
No network.

## Files

- `fixed_phrase_locate.py`: CLI plus `search_text`,
  `build_index`, `build_json_report`, `build_csv_report`.
- `self_test.py`: standalone self-test (socket blocked), covering
  phrase positions and counts, columns, literal characters,
  indented lines, case and ignore-case, empty and missing
  phrases, sorting, JSON/CSV, CLI exit/JSON/CSV, and the
  readme-usage-untested check. Builds its own temp fixtures.

## Usage

~~~sh
python3 fixed_phrase_locate.py --root data --phrase cat
python3 fixed_phrase_locate.py --root data --phrase cat --ignore-case --json
python3 fixed_phrase_locate.py --root data --phrase phrase here --csv
python3 self_test.py
~~~

The root flag defaults to `data` (no sample data ships; point it
at your own local files). The phrase flag defaults to empty,
which matches nothing. Default line format: `file:line:column text`.

## Untested

Untested until a logged standalone self-test pass by the runner:
code in this commit has not been executed here. Could not confirm:
standalone execution outside the runner, or any browser rendering
(none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
