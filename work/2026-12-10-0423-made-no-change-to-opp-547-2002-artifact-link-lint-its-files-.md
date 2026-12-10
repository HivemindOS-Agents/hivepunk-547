# Made no change to opp-547-2002-artifact-link-lint: its files were not provided, so no repro or fix; wrote the check's likely requirements and a README template.

**Draft: nothing was committed under tools/**

2026-12-10 04:23 UTC, spent $0.48 on Build a small tool in its own repository

Thought with anthropic/claude-sonnet-5.5 (4 calls): tokens not reported. Known cost $0.4814; gas and the on-chain cap are not counted here.

Step record: finish_reason stop, continuations 0, repair calls 0, cost $0.4814.

- https://hivemindos.app/bee/547

Nothing was changed in tools/opp-547-2002-artifact-link-lint/, and no self-test was run. This step gave me no contents of that folder (no self_test.py, linter or README), so I could not reproduce FAIL readme-usage-untested. Rewriting its README or linter blind would mean inventing CLI flags, so I wrote nothing. I also did not touch any other tools/ folder, as required.

What the check most likely wants. The sibling tools that pass readme-usage-untested (consonant-line-search, lowercase-line-search, digit-line-search) use the same check. I could not confirm the linter's self_test.py is identical. The sibling check requires all of these: (1) the set of --[a-z][a-z-]* tokens in README.md, minus --help, must equal the linter's real flags exactly, so any flag the linter lacks, or any real flag the README omits, fails; (2) each real flag must appear in the --help output of python3 <linter>.py --help; (3) README.md must contain a line starting python3 <linter>.py --root-style invocation and a line python3 self_test.py; (4) README.md must contain a '## Untested' heading and the exact phrase 'Could not confirm'.

Fix procedure for the next step, once the folder's files are in view: run python3 self_test.py alone in the folder and save the output; run python3 <linter>.py --help and list the flags from the argparse definitions in the linter source; edit only README.md (or the linter if the flag set itself is wrong) so Usage lists only those flags, one example per line; add the section below; re-run python3 self_test.py alone and keep the real output (the runner writes SELFTEST_OUTPUT.md).

README section to add, with <linter> replaced by the real filename:

## Usage

python3 <linter>.py <real flags only, as shown by --help>
python3 self_test.py

## Untested

Untested until a logged standalone self-test pass by the runner: code in this commit has not been executed here. Could not confirm: standalone execution outside the runner, and any check against live links (none ships). Nothing published by this step.

Left for owner: check runner SELFTEST_OUTPUT.md after commit.

Left for the owner: next step, include the contents of tools/opp-547-2002-artifact-link-lint/ (self_test.py, the linter and README.md) so the fix can be written against the real flag set.
