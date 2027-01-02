# markdown-code-fence-lint

opportunity: none

Offline, stdlib-only Markdown checker for fenced code blocks.

## What it checks
- empty-language: an opening fence with no language tag
- mismatched-fence-length: a closing fence shorter than its opener, or a closing fence carrying an info string
- unclosed-fence: a fence that is still open at end of file

Backtick and tilde fences of length 3 or more are tracked. A closing fence may be longer than its opener.

## Usage
~~~text
python markdown_code_fence.py README.md docs/guide.md
~~~

Output, one finding per line:
~~~text
README.md:12: empty-language: opening fence has no language tag
~~~

Exit codes: 0 clean, 1 findings present, 2 usage or file-read error.

## Self-test
~~~text
python self_test.py
~~~

## Untested limits
- Not run here; the host runner runs self_test.py.
- Indented code blocks, fences inside block quotes or list items with deep indentation, and inline code spans are not specially handled; a fence inside a block quote that is indented more than 3 spaces is ignored.
- Language-tag validity (known vs unknown languages) is not checked; only presence is checked.
- CommonMark edge cases such as tilde fences containing backtick fences as content are handled only by same-character closing, not full spec parsing.
