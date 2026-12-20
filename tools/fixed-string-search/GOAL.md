# fixed-string-search - GOAL

Repair this folder only (273h failure).

Goal: fixed_string_search.py provides build_index so the
existing self_test.py can import and exercise it when run
alone in this folder with no arguments and no network.

Scope for this step:
- Update this GOAL.md first.
- Add/confirm the missing build_index function in
  fixed_string_search.py.
- Do not edit self_test.py or fixtures.
- Offline, stdlib only. Literal string search over local
  .md/.txt files, overlapping occurrences counted (scan
  advances by one character), stripped lines, sorted
  {file, line, column, text} rows, JSON/CSV reports,
  CLI exit 0 on matches and 1 on none.

Not claimed by this step: a passing self-test run. That
output is written by the host runner into
SELFTEST_OUTPUT.md after commit; check it there.
