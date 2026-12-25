# mon-petit-placement-connector-check

opportunity: opp-547-1336

Small pure-Python checker. Given the text of a page, `check_page(text)` says
whether it mentions:

- assurance-vie
- PER (Plan d'Epargne Retraite)
- partner contracts (contrats partenaires)

and which of nine connector-relevant fields appear: `frais_gestion`,
`frais_versement`, `fonds_euros`, `unites_compte`, `versement_minimum`,
`assureur`, `performance`, `deductibilite`, `sortie_rente_capital`.

The module has no file, network or system access. It works on text you pass in.

## Use

~~~
from connector_check import check_page, build_findings
print(check_page("Assurance-vie : frais de gestion 0,6 %"))
~~~

From a shell: `python connector_check.py < page.txt` prints the result as JSON.

Text is lowercased, accents are stripped and curly apostrophes straightened
before matching, so `Plan d’épargne retraite` matches.

## Data

`data/findings.json` is the result of `build_findings()` on the four embedded
samples. **The samples are synthetic texts I wrote; they are not copies of real
Mon Petit Placement pages.** The file therefore shows the tool works, not what
the real site contains.

## Test

`python self_test.py` (no arguments, no network). It asserts the results on the
samples, a few edge cases, and that `data/findings.json` equals the module's
output.

## Untested / limits

- Never run against real page text. Real wording may differ from the French
  phrases in the regexes, so false negatives are likely.
- Pattern matching only: a mention (for example "PER" in a menu) counts as
  presence. It does not check that a value or figure is given.
- French phrases only, plus "partner contract".
- Fetching pages is out of scope: paste or save the text yourself.
- The self-test had not been run by me when this was written; the runner's
  result is in SELFTEST_OUTPUT.md once it has run.
- The ARTIFACTS.md entry at the repository root is not part of this folder.
