# markdown-link-lint - offline Markdown link checker

opportunity: none

Offline, stdlib-only checker: extracts inline links and
images of the form [text](target) from a Markdown file and
reports file, line, 1-based column, label and target. Empty
targets are errors. Local targets are checked for existence
relative to the Markdown file (fragment and query stripped).
External and anchor targets are classified only; nothing is
fetched. Reference-style links are not parsed. No network.

Exit behaviour: a missing input file exits 1. With the strict
flag, link problems also exit 1; without it, problems are
printed but the exit code stays 0.

## Files

- `markdown_link_lint.py`: CLI plus `scan_text`, `scan_file`,
  `format_report`, `classify`. JSON report fields: tool, file,
  strict, valid, link_count, links (each: file, line, column,
  label, target, kind, image, exists), errors (each: file,
  line, type, message, target).
- `sample_data.md`: passing example with external, local,
  anchor and mailto links.
- `self_test.py`: standalone self-test (socket blocked),
  covering passing links, missing local targets, empty
  targets, external/anchor classification, image links,
  format output, JSON mode, CLI exits, the sample file,
  and the readme usage check.

## Usage

~~~sh
python3 markdown_link_lint.py sample_data.md
python3 markdown_link_lint.py sample_data.md --strict
python3 markdown_link_lint.py sample_data.md --json
python3 self_test.py
~~~

Default text output starts with OK or PROBLEMS, then one
line per link, then one ERROR line per problem.

## Untested / Could not confirm

Untested until a logged standalone self-test pass by the
runner: code in this commit has not been executed here.
Could not confirm: reference-style links, autolinks, links
inside fenced code blocks (they are still matched), targets
with nested parentheses, titles after whitespace handled
only for quoted titles, encodings other than UTF-8, very
large files, verifying that external URLs resolve (offline
by design), or any browser rendering (none ships).
Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
