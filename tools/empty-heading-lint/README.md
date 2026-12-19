# empty-heading-lint

opportunity: none

Offline linter that flags Markdown headings with empty text — a `#` alone on a line, or a heading containing only whitespace — while ignoring headings inside fenced code blocks.

## Usage

~~~sh
python3 empty_heading_lint.py FILE [FILE ...]
python3 empty_heading_lint.py --json FILE [FILE ...]
~~~

Exit codes:

- `0` — clean, no empty headings found
- `1` — one or more empty / whitespace-only headings found
- `2` — a file was unreadable (or usage error)

Examples of flagged lines:

~~~markdown
#
##    
~~~

Headings inside fenced code blocks (backtick or tilde fences) are ignored, so sample Markdown shown in code will not be flagged. Heading text followed by a closing `#` sequence (for example `## Title ##`) is treated as having text. ATX headings only; setext underline-style headings are not checked. A `#` immediately followed by non-space text (like `#hashtag`) is not treated as a heading.

With `--json`, output is an object with `issues` (each with `source`, `line`, `level`, `kind`) and `errors` lists.

Run the self-test (no network, uses temporary files):

~~~sh
python3 self_test.py
~~~

## Untested

- Not tested against real-world Markdown files from the internet; only the small fixtures in `self_test.py`.
- Not tested with every Markdown dialect (for example, headings inside block quotes or lists, which this tool does not treat as ATX headings, and setext headings, which are intentionally out of scope).
- Not tested with every fence style beyond backtick and tilde fences of length 3+, and not with unclosed fences beyond the current toggle behaviour.
- Not tested on very large files or files with unusual encodings beyond UTF-8 (non-UTF-8 files are reported as unreadable, exit 2).
- The host runner runs `python3 self_test.py`; results recorded there are authoritative, not anything written here.
