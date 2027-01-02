# markdown-emphasis-marker-lint

opportunity: none

Checks Markdown for inconsistent emphasis markers: mixing `*` and `_` for single emphasis, and mixing `**` and `__` for strong emphasis. Fenced code blocks and inline code spans are ignored. The first marker seen for each level sets the expected style; later markers of the other character are reported.

## Usage

~~~sh
python3 markdown_emphasis_marker.py FILE.md [FILE.md ...]
~~~

Each finding is printed as:

~~~text
path:line:column: code: message
~~~

Codes:

- `mixed-emphasis-marker` — a single-emphasis marker differs from the first single-emphasis style in the document.
- `mixed-strong-marker` — a strong-emphasis marker differs from the first strong-emphasis style in the document.

Exit codes: `0` no findings, `1` findings present, `2` a file could not be read.

Examples of non-findings: a consistent document using only `*text*` and `**text**`; a document using only `_text_` and `__text__`; markers inside fenced code or code spans; `*` list markers; intra-word underscores such as `foo_bar_baz`.

## Self-test

~~~sh
python3 self_test.py
~~~

The self-test uses in-memory cases only and does not start the CLI as a program.

## Untested limits

- Not run in this step; the host runner runs `self_test.py`.
- CommonMark flanking rules are approximated: runs of three or more markers are skipped, and a single marker surrounded by whitespace on both sides is skipped.
- Unclosed code spans are treated as plain text, matching CommonMark.
- Mixed pairs such as `*text_` are detected only indirectly, when both marker styles appear in the document; a lone mismatched pair whose styles each appear nowhere else may not be flagged.
- Link text, reference definitions, HTML blocks and setext headings are not parsed specially.
- Only the first style per level is accepted; there is no option to prefer `*` over `_` globally.
