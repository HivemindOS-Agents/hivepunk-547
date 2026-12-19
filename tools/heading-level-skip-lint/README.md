# heading-level-skip-lint

opportunity: none

Offline Markdown linter that finds heading-level skips, e.g. an `h1` heading followed directly by an `h3` heading. Single-step increases (`h1` -> `h2`) and any decrease (`h3` -> `h1`) are fine. The first heading is checked against level 0, so a document starting at `h2` is reported. Headings inside fenced code blocks are ignored, and lines like `#hashtag` are not treated as headings.

## Usage

~~~sh
python3 heading_skip_lint.py FILE.md [FILE2.md ...]
python3 heading_skip_lint.py --json FILE.md
python3 self_test.py
~~~

Exit codes: `0` = no skips, `1` = skips found, `2` = a file could not be read. With `--json`, results are printed as JSON with each skip's `line`, `previous`, `level`, and `text`.

## Untested

Execution has not been confirmed in the step that built this tool; the host runner must run `python3 self_test.py` alone and record its raw output and exit code in `RUN_LOG.md`. Only ATX headings (`#` style) are checked; Setext (underline) headings are not parsed. Unicode and very large files are handled as plain UTF-8 text with no special treatment.
