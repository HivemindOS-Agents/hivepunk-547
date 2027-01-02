# Goal: bullet-list-marker-lint

## Checkable goal
Provide a stdlib-only Python CLI that checks Markdown bullet lists for (a) mixed/inconsistent bullet markers at the same indent level and (b) indent jumps, reporting each finding with file, line number, indent, marker, code and message.

## Why chosen
Markdown lists are easy to edit inconsistently when several people or tools touch a file. A tiny checker makes that visible in review or CI without a Markdown parser dependency, and it is a natural follow-on to the earlier linter-comparison work.

## When done
- `bullet_marker.py` runs as `python bullet_marker.py FILE...` or reads stdin, emits text or JSON findings, and exits 1 when findings exist, 0 when clean.
- `self_test.py` imports the tool and passes in-memory cases only (no files, no network).
- `README.md` documents usage, rules, exit codes and untested limits.
- Only this folder is changed.

## Tasks
1. Implement bullet detection and indent handling in `bullet_marker.py`.
2. Implement mixed-marker and indent-jump rules with stable codes.
3. Add CLI (files or stdin, `--format text|json`).
4. Add `self_test.py` covering clean, mixed, indent-jump, ordered-list-ignored and JSON-shape cases.
5. Write README with usage and untested limits; run self-test via host runner.
