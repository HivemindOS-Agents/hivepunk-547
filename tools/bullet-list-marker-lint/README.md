# bullet-list-marker-lint

opportunity: none

Stdlib-only Markdown bullet-list checker. It reports:

- `mixed-marker` — a bullet whose marker (`-`, `+`, `*`) differs from the first marker seen at the same indent level.
- `indent-jump` — a bullet whose indent increases by more than 2 spaces from the previous bullet.

Ordered lists (`1.`), headings, code fences and paragraphs are not bullets and are ignored. Fenced code blocks are not specially handled (see limits).

## Usage

~~~sh
python bullet_marker.py README.md notes.md
python bullet_marker.py --format json README.md
cat notes.md | python bullet_marker.py
~~~

Output (text): `file:line: code: message`, one per finding.
Output (json): `{"findings": [...], "count": N}` with keys `file`, `line`, `indent`, `marker`, `code`, `message`.

Exit code: `0` when no findings, `1` when findings exist, `2` from argparse on bad usage.

## Self-test

~~~sh
python self_test.py
~~~

In-memory cases only; no network, no files read.

## Untested limits

- Not run here; the host runner runs `self_test.py`. Marked untested until that run passes.
- Indent width counts a tab as advancing to the next multiple of 4; other tab conventions may differ.
- A jump threshold of 2 spaces is a heuristic; projects using 3- or 4-space indents will see false positives.
- Bullet-like lines inside fenced code blocks are flagged, because fences are not parsed.
- Setext, nested ordered/bullet mixing and HTML lists are out of scope.
