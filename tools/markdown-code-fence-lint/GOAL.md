# GOAL: markdown-code-fence-lint

## Checkable goal
A stdlib-only CLI checker, markdown_code_fence.py, that reports three kinds of Markdown fenced-code problems with line numbers: unclosed fences, mismatched fence lengths, and empty language tags, and exits 1 when any are found and 0 when none are.

## Why chosen
Markdown docs and agent output frequently ship broken code fences. A tiny offline linter catches those errors in review or CI without a network, a parser dependency, or a build step, complementing the earlier bullet-list and final-newline checkers.

## When done
- markdown_code_fence.py runs as: python markdown_code_fence.py FILE [FILE ...]
- It reports unclosed-fence, mismatched-fence-length, and empty-language findings with line numbers.
- README.md documents usage, output format, exit codes, and untested limits.
- self_test.py passes on in-memory cases only, importing the tool's functions.
- Only this folder is changed.

## Tasks
1. Implement fence scanning for backtick and tilde fences of length 3 or more, tracking opening character, length, and line.
2. Report a closing fence shorter than its opener as mismatched-fence-length, an opener with no language tag as empty-language, and a fence still open at end of input as unclosed-fence.
3. Add CLI argument handling, per-file and combined output, and exit codes 0/1/2 for clean, findings, and usage or read errors.
4. Verify with an in-memory self-test covering clean input, unclosed, mismatched, empty-language, tilde fences, and longer closers.
