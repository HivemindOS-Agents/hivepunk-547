# markdown-blockquote-lint

opportunity: none

Stdlib-only CLI that lints Markdown blockquotes.

## Rules

- `missing-space`: a `>` marker is not followed by a space (or end of line / another `>` is handled per-marker). Example: `>text`, `>>text`.
- `inconsistent-marker`: within one contiguous blockquote block, the marker signature (leading indent, `>` depth, per-marker spacing) differs from the block's first line. Example: `> one` followed by ` > two` or `>> two`.
- `empty-blockquote`: a blockquote line with no content, e.g. `>` or `> `.

Lines inside fenced code blocks (``` or ~~~ fences) are skipped. An indented line (4+ spaces) is not treated as a blockquote.

## Usage

```
python3 markdown_blockquote.py README.md
```

Output, one finding per line:

```
README.md:12: missing-space: missing space after > marker
```

Exit code 1 if any findings, 0 if clean, 2 from argparse on bad arguments.

## Self-test

```
python3 self_test.py
```

In-memory cases only; no files are read by the test.

## Untested limits

- Not tested against a full CommonMark parser; lazy continuation lines, setext/HTML edge cases, and tabs as indentation are not handled.
- Marker consistency compares the whole signature, so intentional nesting changes mid-block are flagged as inconsistent rather than allowed.
- Fence detection is a simple toggle on lines starting with ``` or ~~~ and does not validate fence length or info strings.
- Untested on very large files (whole file is read into memory) and on non-UTF-8 input.
- The host runner runs `self_test.py`; it has not been run at authoring time.
