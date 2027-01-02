# markdown-image-alt-lint

opportunity: none

Stdlib-only CLI checker for Markdown images with missing or empty alt text and empty URLs.

## Usage

~~~sh
python markdown_image_alt.py README.md docs/guide.md
python markdown_image_alt.py - < input.md
~~~

Output, one finding per line:

~~~text
README.md:12:3: empty-alt: image has empty alt text
README.md:14:1: empty-url: image has empty URL
~~~

Kinds: `empty-alt`, `whitespace-alt`, `empty-url`, `unresolved-reference` (reference-style image with no definition in the same file).

Exit codes: `0` clean, `1` findings, `2` unreadable input or no files given.

Self-test (in-memory only):

~~~sh
python self_test.py
~~~

## What it checks

- Inline images `![alt](url)`, reference images `![alt][ref]` / `![alt][]`, shortcut images `![alt]`, and HTML `<img>` tags.
- Empty or whitespace-only alt text; empty inline URL or empty reference destination; missing/empty `alt` or `src` on `<img>`.
- Images inside fenced code blocks (backtick or tilde fences) and inline code spans are ignored.

## Untested limits

- Untested: nested brackets in alt text, multi-line image syntax, title parsing edge cases, and reference definitions split across lines.
- Link reference definitions are only collected from the same file; external or footnote-style references are reported as `unresolved-reference`.
- HTML handling is a small attribute scan, not a full HTML parser; malformed tags may be missed.
- Does not check that image files exist or that alt text is meaningful, only that it is present and non-whitespace.
- Not run against a real corpus here; the self-test uses in-memory cases only and the host runner runs it.
