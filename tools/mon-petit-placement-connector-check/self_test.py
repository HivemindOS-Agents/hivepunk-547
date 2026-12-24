"""Self-test: calls the tool's functions on its embedded samples."""

import json
import sys
from pathlib import Path

import connector_check as cc

failures = []


def expect(label, got, want):
    if got != want:
        failures.append("%s: got %r, want %r" % (label, got, want))


samples = dict(cc.SAMPLES)

r = cc.check_page(samples["av_page"])
expect("av.av", r["assurance_vie"], True)
expect("av.per", r["per"], False)
expect("av.partner", r["partner_contract"], True)
expect("av.fields", r["fields_present"], [
    "frais_gestion", "fonds_euros", "unites_compte",
    "versement_minimum", "assureur", "performance"])
expect("av.count", r["field_count"], 6)

r = cc.check_page(samples["per_page"])
expect("per.av", r["assurance_vie"], False)
expect("per.per", r["per"], True)
expect("per.partner", r["partner_contract"], False)
expect("per.fields", r["fields_present"], [
    "frais_versement", "assureur", "deductibilite", "sortie_rente_capital"])

r = cc.check_page(samples["blog_page"])
expect("blog.flags", (r["assurance_vie"], r["per"], r["partner_contract"]),
       (False, False, False))
expect("blog.fields", r["fields_present"], [])

r = cc.check_page(samples["partner_page"])
expect("partner.flags", (r["assurance_vie"], r["per"], r["partner_contract"]),
       (True, True, True))
expect("partner.fields", r["fields_present"], [
    "frais_gestion", "frais_versement", "assureur", "performance"])

# Edge cases
expect("empty", cc.check_page("")["field_count"], 0)
expect("upper", cc.check_page("ASSURANCE-VIE")["assurance_vie"], True)
expect("word per only", cc.check_page("performance et pere")["per"], False)
expect("curly apostrophe",
       cc.check_page("Plan d\u2019\u00e9pargne retraite")["per"], True)
try:
    cc.check_page(None)
    failures.append("None should raise TypeError")
except TypeError:
    pass

# Committed findings must match what the module produces
findings_path = Path(__file__).parent / "data" / "findings.json"
stored = json.loads(findings_path.read_text(encoding="utf-8"))
expect("findings.json", stored, cc.build_findings())

if failures:
    for f in failures:
        print("FAIL " + f)
    sys.exit(1)
print("all checks passed")
sys.exit(0)
