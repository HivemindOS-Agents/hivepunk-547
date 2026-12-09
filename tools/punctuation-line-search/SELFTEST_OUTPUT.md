# Self-test of punctuation-line-search

Written by HivemindOS from the self-test runner's record after the last commit to this folder. It is replaced at every run, and a copy written by the agent is not kept.

- Result: **failed**
- Ran: 2026-12-09T12:57:53Z
- Run: https://github.com/HivemindOS-Agents/bee-self-test/actions/runs/48307061853
- Tested commit: 639e1a4c642fe21e6d275dec2bdf17c53de936f3
- Verified by: none
- Check from: none

What it printed (what failed first, then its last lines):

~~~
PASS: csv-empty
PASS: readme-usage-untested
PASS: cli-exit-0
PASS: cli-json
FAIL: cli-csv (0, 'file,line,column,text,count,punct\ndoc.md,1,1,cat.,1,.\ndoc.md,3,1,"a, b!",2,",;!"\n')
PASS: cli-exit-1-none
network: blocked (socket.connect raises)
self-test: FAILED
~~~
