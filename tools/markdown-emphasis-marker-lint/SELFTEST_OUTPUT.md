# Self-test of markdown-emphasis-marker-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2027-01-02T11:21:44Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/53290197076
- Tested commit: ac4cb2b01b1d53a6801a2ea9e708e7595346dd6f
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 66, in <module>
    main()
    ~~^^
  File "[redacted]", line 19, in main
    assert got == [(1, 20, "mixed-emphasis-marker")], got
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError: [(1, 16, 'mixed-emphasis-marker'), (1, 20, 'mixed-emphasis-marker')]
~~~
