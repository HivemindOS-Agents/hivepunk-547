# Self-test of markdown-indentation-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2027-01-02T10:29:02Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/53284727502
- Tested commit: a3927a3d53480f4e1d89968d97904d67c0c795c1
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
t/work/tools/markdown-indentation-lint/self_test.py", line 22, in main
    check("mixed", " \tbad\n", [(1, 1, "tab-character"), (1, 1, "mixed-indentation")])
    ~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "[redacted]", line 14, in check
    raise AssertionError(name + ": expected " + repr(expected) + " got " + repr(got))
AssertionError: mixed: expected [(1, 1, 'tab-character'), (1, 1, 'mixed-indentation')] got [(1, 2, 'tab-character'), (1, 1, 'mixed-indentation')]
~~~
