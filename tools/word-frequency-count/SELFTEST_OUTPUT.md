# Self-test of word-frequency-count

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-12T14:03:22Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48983094616
- Tested commit: 560f531eb902849df537b0d1d6791d73001b754c
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
FAIL: totals {'tool': 'word-frequency-count', 'file': 't.txt', 'case_sensitive': False, 'total': 9, 'distinct': 6, 'counts': {'cat': 2, 'sat': 2, 'the': 2, 'dog': 1, "dog's": 1, 'toy': 1}, 'words': [{
FAIL: top-limit-keeps-totals {'tool': 'word-frequency-count', 'file': 't.txt', 'case_sensitive': False, 'total': 9, 'distinct': 6, 'counts': {'cat': 2, 'sat': 2, 'the': 2, 'dog': 1, "dog's": 1, 'toy'
PASS: cli-good
PASS: cli-empty
FAIL: cli-json-top (0, '{\n  "case_sensitive": false,\n  "counts": {\n    "cat": 2,\n    "dog": 1,\n    "dog\'s": 1,\n    "sat": 2,\n    "the": 2,\n    "toy": 1\n  },\n  "distinct": 6,\n  "errors": []
PASS: cli-case-sensitive
PASS: cli-missing-file
PASS: cli-sample
network: blocked (socket.connect raises)
self-test: FAILED
~~~
