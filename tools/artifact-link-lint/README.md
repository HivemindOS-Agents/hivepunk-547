# artifact-link-lint - offline artifact link linter

opportunity: none

Offline, stdlib-only tool. Reads a markdown or text file,
lists every http(s) link it can see, and flags three things:

- `empty_url`: the link's URL text is empty, `[x]()`
- `no_scheme`: the URL text has no scheme, `[x](example.com)`
- `duplicate`: the same URL appears again (2nd and later
  occurrence)

## What counts as a link

- Inline links `[text](url)` and images `![alt](url)`.
- Bare URLs in angle brackets, `<https://example.com>` - these are
  links, not findings; the brackets are not part of the URL.
- Link-looking text inside inline code spans (backticks) or fenced
  code blocks (backtick or tilde fences) is skipped.

Report fields: `tool`, `file`, `strict`, `valid`, `total_lines`,
`link_count`, `finding_count`, `links`, `findings` (each with
`file`, `line`, `column`, `kind`, `url`, `source`, `message`),
`errors`.

## Output

The last line is always the count line, with the singular for one:
`0 findings` / `1 finding` / `N findings`.

## Exit codes

- Missing input file: exit 1 (`PROBLEMS` line plus a
  `file_not_found` ERROR line; 0 findings reported).
- Without `--strict`: findings print, exit 0.
- With `--strict`: any finding exits 1.

## Usage

~~~sh
python3 artifact_link_lint.py sample_data.md
python3 artifact_link_lint.py sample_data.md --json
python3 artifact_link_lint.py sample_data.md --strict
python3 self_test.py
~~~

Documented result for the bundled fixture (this is the exact
stdout of the first command; the fixture is the file
`sample_data.md` in this folder, read with the path as given):

~~~
FOUND: sample_data.md (7 links, 3 findings)
sample_data.md:5:30 no_scheme: link URL has no scheme: example.com/api
sample_data.md:5:52 empty_url: link has an empty URL
sample_data.md:7:5 duplicate: link URL already seen: https://example.com/a
3 findings
~~~

(One trailing newline after the last line. The angle-bracket link on
line 4 and the first `https://example.com/a` on line 6 are links but
not findings; the repeat on line 7 is the duplicate.)

`--json` prints the whole report as JSON; `--strict` on this fixture
exits 1; the self-test runs alone, with no arguments and no network.

## Files

- `artifact_link_lint.py`: CLI plus `count_text`, `scan_text`,
  `scan_file`, `scan`, `format_report`, `main`.
- `sample_data.md`: the fixture the self-test runs the tool on.
- `self_test.py`: standalone self-test (socket blocked).

## Untested / Could not confirm

No command in this README was executed while writing it; this commit
makes no pass claim. Test evidence is only the self-test runner's
`SELFTEST_OUTPUT.md` in this folder for the current commit. Untested
on a live interpreter: the exact CLI stdout against the fixture path
spelled absolutely (`main()` rewrites `file` to the path as given on
the command line); CRLF input; a UTF-8 BOM; very large files (read
whole into memory); reference-style link definitions `[text][ref]`
pointed at by an empty `[ref]:` beyond the simple empty-link forms the
fixture covers; non-ASCII URLs. No network call is made by the tool or
the test. Nothing is published by this commit.

Left for owner: read `SELFTEST_OUTPUT.md` in this folder after the
commit; if the runner shows a failing check, fix `artifact_link_lint.py`
or this README (not `self_test.py` or its fixture).
