# Self-test of code-fence-language-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-20T02:45:37Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50571944563
- Tested commit: e3c978c1ac26b51652eb1bef17b0dcc226afde61
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok - CLI missing file exits 2
ok - CLI non-UTF-8 exits 2
ok - CLI directory exits 2
ok - CLI unreadable takes priority over issues (2)
ok - main() clean returns 0
/tmp/tmpkzx58jby/dirty.md:2:1: opening fence with no language identifier
ok - main() dirty returns 1
all checks passed
~~~
