# artifact-link-lint demo page — app/

Static demo wrapping artifact-link-lint (opp-547-2002). No network, no build step, no publishing.

## How to use

Open index.html in a browser, paste Markdown, optionally tick:

- --include-placeholders — opt-in placeholder-url findings for Markdown link targets whose host is example.com (or a subdomain), localhost, or 127.0.0.1, with or without a port. Default output unchanged without it.
- --json — print a JSON list of problem strings, same shape with or without --include-placeholders.

Example buttons load a good example, a placeholder-url example, and a bad-links example. Example checks shown on the page: invalid-url, insecure-scheme, trailing-punct, duplicate-url, empty-link-text, placeholder-host, placeholder-url (opt-in), and missing-label (Untested / Could not confirm).

CLI equivalent (from the tool folder):

~~~sh
python3 ../artifact_link_lint.py --json --include-placeholders README.md ARTIFACTS.md
python3 self_test.py
~~~

## Untested

Untested: this demo page until the runner self-test passes for this commit.

Could not confirm: a fresh runner run of app/self_test.py in this writing step, browser behaviour, and live Hugging Face dataset existence for hivepunk-547-db38b7a4/opp-547-2002-artifact-link-lint-v1 (planned, not confirmed live).

Do not touch agent-memory-lint-fixtures. The linter code and root self_test.py are untouched by this demo.
