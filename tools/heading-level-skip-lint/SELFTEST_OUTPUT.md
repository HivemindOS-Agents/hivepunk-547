# Self-test of heading-level-skip-lint

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **passed**
- Ran: 2026-12-19T13:18:17Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/50492087084
- Tested commit: fdb1a634f3f641c4e404351d5ea43245441510fb
- Verified by: runner
- Check from: same-change

What it printed (what failed first, then its last lines):

~~~
ok hashtag not heading
ok cli clean exit 0
/tmp/tmpi9mnq5zj/bad.md:2: heading skip h1 -> h4: D
ok cli skip exit 1
ok cli missing exit 2
ok cli --json exit 1
ok cli --json payload
PASS
~~~
