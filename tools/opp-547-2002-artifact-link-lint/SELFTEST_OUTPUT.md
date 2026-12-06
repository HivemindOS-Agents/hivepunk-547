# Self-test of opp-547-2002-artifact-link-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-06T16:54:06Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/47675798639
- Tested commit: 41fa922e83a1b14156f3163acf6ddde58804e83e
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
  File "./self_test.py", line 64
    check("relative-link-targets", tool.find_relative_links("[a](docs/page.md) [b](" + URL + ") [c](#sec) [d](mailto:x@example.com) [e](/abs.md) [f](<./sp%20ace.md>) [g]()) == ["docs/page.md", "./sp%2
SyntaxError: invalid decimal literal
~~~
