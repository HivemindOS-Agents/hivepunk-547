# Self-test of jsonl-trailing-comma-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-31T20:06:59Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/53030496440
- Tested commit: 7ec3ec46512736c8ba776d69bc598948cd94c9ad
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
    run_checks()
    ~~^^
  File "[redacted]", line 47, in run_checks
    formatted = jsonl_trailing_comma.format_text(brace)
  File "[redacted]", line 72, in format_text
    rows.append(str(result["file"]) + ": " + str(result["lines"]) + " lines, " + str(len(result["issues"])) + " issue(s), ok=" + str(result["ok"]))
                    ~~^^^^^^^^
KeyError: 'file'
~~~
