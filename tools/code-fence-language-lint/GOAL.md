# GOAL — code-fence-language-lint

Flag opening code fences with no language identifier, so readers/tools know
the language of a code block.

Scope (only this folder):
- code_fence_language.py — linter + CLI (exit 0 clean, 1 issues, 2 unreadable)
- self_test.py — imports functions and runs CLI on temp files (host runner runs it alone-in-folder)
- README.md — ## Usage and ## Untested

Out of scope: fixing/formatting files, other Markdown rules, any network or
outside system. Left for host runner: the alone-in-folder self-test run and
RUN_LOG.md / SELFTEST_OUTPUT.md.
