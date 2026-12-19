# Self-test of empty-heading-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-19T14:28:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50498958049
- Tested commit: d90443f7f4f4165586e5c075d6f795e7a8b39a13
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: whitespace-only detected
PASS: cli unreadable exit 2
PASS: cli mixed exit 1
PASS: cli no args exit 2
PASS: main clean 0
/tmp/tmpurzozsho/bad.md:2: empty heading (level 2, empty)
PASS: main bad 1
PASS: main missing 2
1 failure(s)
~~~
