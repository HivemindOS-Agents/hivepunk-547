# Goal: markdown-image-alt-lint

## Checkable goal

A Markdown file can be checked offline and every image with missing or empty alt text, or an empty URL, is reported as `path:line:col: kind: detail`, exiting non-zero, while clean images produce no findings.

## Why

Images without alt text are inaccessible to screen readers and search tools, and an empty URL renders as a broken image. A small offline lint that runs in CI catches both before publishing, complementing the other Markdown lints in this repository.

## When done

- `markdown_image_alt.py` runs as a stdlib-only CLI on one or more Markdown files (or stdin with `-`).
- It reports `empty-alt` / `whitespace-alt` / `empty-url` for inline, reference, and shortcut Markdown images and for HTML `<img>` tags.
- It ignores images inside fenced code blocks and inline code spans.
- `self_test.py` passes with in-memory cases only, and `README.md` states usage and untested limits.

## Tasks

1. Implement the scanner and CLI in `markdown_image_alt.py`.
2. Add in-memory self-tests in `self_test.py` covering clean, empty-alt, whitespace-alt, empty-url, reference-style, HTML, and fenced-code cases.
3. Document usage, output format, and untested limits in `README.md`.
4. Verify the self-test passes and the CLI exit codes are 0 (clean), 1 (findings), and 2 (unreadable file).
