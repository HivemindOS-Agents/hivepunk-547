# Goal: markdown-emphasis-marker-lint

## Checkable goal
A stdlib-only Python CLI that checks Markdown text for inconsistent emphasis markers: mixing `*` and `_` for single emphasis and mixing `**` and `__` for strong emphasis. It ignores fenced code blocks and inline code spans, ignores `*` list markers, and does not treat intra-word underscores (for example `foo_bar_baz`) as emphasis.

## Why
Authors often mix `*text*` with `_text_` or `**text**` with `__text__` in one document, which makes style inconsistent and, in the underscore case, can change rendering inside words. A small checker flags the later, differing style so a document can be normalised to one marker per emphasis level.

## When done
- `markdown_emphasis_marker.py` provides `check_text(text, source)` and a CLI: `python3 markdown_emphasis_marker.py FILE.md [FILE.md ...]` prints `path:line:column: code: message` per finding, exits 0 when clean, 1 when findings exist, 2 on unreadable files.
- Findings use codes `mixed-emphasis-marker` and `mixed-strong-marker`; the first marker seen for each level sets the expected style for that document.
- Fenced code and inline code spans are ignored; `*` list markers and intra-word `_` are not reported.
- `README.md` documents usage and untested limits.
- `self_test.py` passes in-memory cases only, with no network and no fixtures.

## Tasks
1. Implement the fence-aware and code-span-aware marker scanner in `markdown_emphasis_marker.py`.
2. Add the `mixed-emphasis-marker` and `mixed-strong-marker` rules with deterministic first-style-wins behaviour.
3. Write `README.md` with usage, exit codes and untested limits.
4. Write `self_test.py` covering consistent `*`, consistent `_`, mixed single, mixed strong, fenced code, code spans, list markers and intra-word underscores.
5. Verify behaviour by running `self_test.py` (run by the host runner).
