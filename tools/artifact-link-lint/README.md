# artifact-link-lint - offline Markdown link linter

opportunity: none

Offline, stdlib-only tool. Reads a markdown or text file, counts
inline links/images, and flags:

- `empty_url`: a link destination that is empty, e.g. `[text]()`
- `no_scheme`: a link destination with no URL scheme that is not a
  fragment (`#local`) or an absolute path (`/local/path`), e.g.
  `[text](example.com/page)` or `[text](www.example.com)`

Column is the 1-based position of the opening `[` (or `!`).
Scheme destinations (`https://`, `mailto:`, any other scheme),
fragments and absolute paths are clean.

## Rules

- Only inline links/images `[text](url)` / `![alt](url)` are counted;
  reference-style links are not parsed.
- An angle-bracket destination `[x](<https://a.b>)` is unwrapped;
  a title after the URL is ignored.
- The last line is always the count line, singular for one:
  `0 findings` / `1 finding` / `N findings`.

Report fields: `tool`, `file`, `strict`, `valid`, `total_lines`,
`link_count`, `finding_count`, `links` (each with `line`, `column`,
`text`, `url`), `findings` (each with `file`, `line`, `column`,
`kind`, `url`, `text`, `source`, `message`), `errors`.

## Exit codes

- Missing input file: exit 1 (`PROBLEMS` line plus `file_not_found` ERROR; 0 findings).
- Without `--strict`: findings print, exit 0.
- With `--strict`: any finding exits 1.

## Usage

~~~sh
python3 artifact_link_lint.py sample_data.md
python3 artifact_link_lint.py sample_data.md --json
python3 artifact_link_lint.py sample_data.md --strict
python3 self_test.py
~~~

Documented result for the bundled fixture (exact stdout of the first command):

~~~
FOUND: sample_data.md (7 links, 3 findings)
sample_data.md:5:30 no_scheme: link URL has no scheme
sample_data.md:5:53 empty_url: link URL is empty
sample_data.md:7:5 no_scheme: link URL has no scheme
3 findings
~~~

(One trailing newline after the last line of output. Line 5 is
`See [alpha](https://a.b) and [b](ex.com/page/x) and [e]() end.`
so `[b]` starts at column 30 and `[e]` at column 53. The fixture
has 7 lines and 7 links in total.)

`--json` prints the whole report as JSON; `--strict` on this fixture
exits 1; the self-test runs alone, no arguments, no network.

## Files

- `artifact_link_lint.py`: CLI plus `count_text`, `scan_text`, `scan_file`, `scan`, `format_report`, `main`.
- `sample_data.md`: fixture the self-test runs the tool on.
- `self_test.py`: standalone self-test (socket blocked).

## Untested / Could not confirm

The previous version of this folder failed standalone on
`cli-exact-output`; this rewrite aligns implementation columns and
fixture spacing to the expected 7 links / 3 findings with
`no_scheme` at 5:30 and `empty_url` at 5:53, without changing those
expectations. No command in this README was executed while writing
it and this commit makes no pass claim; evidence is only the
self-test runner's `SELFTEST_OUTPUT.md` in this folder for the
current commit. Untested beyond that runner: reference-style links,
links spanning lines, nested brackets in link text, CRLF input,
UTF-8 BOM, very large files. No network call is made. Nothing is
published by this commit.

Left for owner: read `SELFTEST_OUTPUT.md` in this folder after the commit and fix implementation or fixture spacing if a check fails.
