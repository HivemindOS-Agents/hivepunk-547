# markdown-thematic-break-lint

opportunity: none

A small, dependency-free Python 3 checker for Markdown thematic breaks
(`---`, `***`, `___`, `- - -`, `* * *`, ...).

## What it checks

Only candidate lines are considered: non-blank lines made solely of `-`, `_`, `*`
and whitespace, containing at least one marker. For each such line outside
fenced code blocks it reports:

- `mixed-markers` — more than one marker character on the line, e.g. `-*-`.
- `inconsistent-spacing` — marker gaps are not one uniform single space, e.g. `** *` or `-  -  -`.
- `too-few-markers` — fewer than 3 markers, e.g. `--` or `* *`.

Lines inside fenced code blocks (backtick or tilde fences) are ignored.
Ordinary text, list items like `- item`, and headings are not candidates.

## Usage

~~~sh
python3 markdown_thematic_break.py FILE.md [FILE2.md ...]
~~~

Output lines look like:

~~~text
notes.md:4: too-few-markers: thematic break has fewer than 3 markers (2)
~~~

Exit codes: `0` no issues, `1` issues found, `2` unreadable file / usage error.

## Untested limits

- Untested against the full CommonMark spec: e.g. a `---` directly under a
  paragraph (setext heading) is still reported as a candidate break line.
- Indented code blocks (4+ spaces) are not treated as code; only fenced
  blocks are skipped.
- Thematic breaks inside blockquotes or HTML blocks are not specially handled.
- Only the three rules above are checked; other Markdown style is out of scope.
- The self-test uses in-memory cases only and has not been run in this
  authoring environment; the host runner runs it.
