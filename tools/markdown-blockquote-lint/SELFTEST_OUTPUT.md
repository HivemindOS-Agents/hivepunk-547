# Self-test of markdown-blockquote-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2027-01-02T08:41:27Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/53273594698
- Tested commit: 45e2f0e3fe75a678edaff613e587237e51f18b68
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
Traceback (most recent call last):
  File "[redacted]", line 29, in <module>
    main()
    ~~^^
  File "[redacted]", line 18, in main
    assert codes("> a\n>> b\n") == [(2, "inconsistent-marker")]
           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AssertionError
~~~
