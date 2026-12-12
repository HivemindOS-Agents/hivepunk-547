# paren-balance-check - offline parenthesis checker

opportunity: none

Offline, stdlib-only tool: checks parenthesis
balance per line independently. Parentheses
inside double quotes are ignored, and a
backslash escapes the next character. At most
one unbalanced_paren finding per line: the
first unmatched closing parenthesis, or an
unclosed opening parenthesis, with file,
1-based line, 1-based column, count 1, kind
and message. Lines without parentheses, and
balanced lines, report no finding. Empty text
reports zero lines and zero findings. No
network. Scans are stateless.

Exit behaviour: a missing file exits 1. With
the strict flag, findings also exit 1; without
it, findings are printed but exit stays 0.

## Files

- `paren_balance.py`: CLI plus `count_text`,
  `scan_text`, `scan_file`, `scan`,
  `format_report`. Report fields: tool, file,
  strict, valid, total_lines, finding_count,
  findings (each: file, line, column, count,
  kind, message), errors (file, line, type,
  message).
- `sample_data.txt`: small clean sample.
- `self_test.py`: standalone self-test (socket
  blocked), covering balanced, unclosed and
  unmatched lines, nested parens, quoted and
  escaped parens, per-line independence, empty
  text, stateless rescans, format, JSON mode,
  CLI exits, sample file, and README agreement.

## Usage

~~~sh
python3 paren_balance.py sample_data.txt
python3 paren_balance.py sample_data.txt --strict
python3 paren_balance.py sample_data.txt --json
python3 self_test.py
~~~

Default text output starts with OK, FOUND or
PROBLEMS, then one line per finding, then
ERROR lines.

## Untested / Could not confirm

Untested until a logged standalone self-test
pass by the runner: code in this commit has not
been executed here. Could not confirm: single
quotes, comments, multi-line expressions that
span lines, brackets or braces checking, or
whether escaped parentheses should be ignored
for a given user. Nothing published here.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.
