"""Mon Petit Placement connector check.

Pure text checker: given the text of a page, report whether it mentions
assurance-vie, PER (Plan d'Epargne Retraite) and partner contracts, and which
connector-relevant fields appear. No file, network or system access.

The embedded SAMPLES are synthetic texts written for testing. They are NOT
copies of real Mon Petit Placement pages.
"""

import json
import re
import sys
import unicodedata

SOURCE = "synthetic samples written by the agent, not fetched pages"

SAMPLES = [
    (
        "av_page",
        "Assurance-vie : contrat partenaire Spirica. Frais de gestion 0,6 % sur "
        "unit\u00e9s de compte. Fonds en euros disponible. Versement minimum 100 \u20ac. "
        "Rendement 2024 indiqu\u00e9.",
    ),
    (
        "per_page",
        "Plan d\u2019\u00e9pargne retraite (PER) : versements d\u00e9ductibles du revenu "
        "imposable. Sortie en rente ou en capital \u00e0 la retraite. Frais sur "
        "versements : 0 %. Assureur : Suravenir.",
    ),
    (
        "blog_page",
        "Blog : nos conseils pour pr\u00e9parer vos imp\u00f4ts et suivre l\u2019actualit\u00e9 "
        "des march\u00e9s.",
    ),
    (
        "partner_page",
        "Nos contrats partenaires en assurance vie : Generali et Suravenir. "
        "Performance, frais de gestion et frais de versement d\u00e9taill\u00e9s. Plan "
        "Epargne Retraite aussi propos\u00e9.",
    ),
]

RE_ASSURANCE_VIE = re.compile(r"assurance[- ]vie")
RE_PER = re.compile(r"\bper\b|plan (?:d')?epargne retraite")
RE_PARTNER = re.compile(r"contrats? partenaires?|partner contracts?|assureurs? partenaires?")

FIELDS = [
    ("frais_gestion", re.compile(r"frais de gestion")),
    ("frais_versement", re.compile(r"frais (?:de|sur) versements?")),
    ("fonds_euros", re.compile(r"fonds? en euros?")),
    ("unites_compte", re.compile(r"unites? de compte|\buc\b")),
    ("versement_minimum", re.compile(r"versements? minimum|minimum de versement|versement initial")),
    ("assureur", re.compile(r"\bassureurs?\b|\bspirica\b|\bsuravenir\b|\bgenerali\b")),
    ("performance", re.compile(r"rendement|performance")),
    ("deductibilite", re.compile(r"deductib|deduction")),
    ("sortie_rente_capital", re.compile(r"sortie en (?:rente|capital)|rente viagere")),
]


def normalize(text):
    """Lowercase, strip accents, straighten apostrophes, collapse spaces."""
    if not isinstance(text, str):
        raise TypeError("text must be a str")
    text = text.replace("\u2019", "'").replace("\u2018", "'")
    decomposed = unicodedata.normalize("NFKD", text.lower())
    stripped = "".join(c for c in decomposed if not unicodedata.combining(c))
    return " ".join(stripped.split())


def check_page(text):
    """Return presence flags and the list of connector fields found."""
    norm = normalize(text)
    present = [name for name, rx in FIELDS if rx.search(norm)]
    return {
        "assurance_vie": bool(RE_ASSURANCE_VIE.search(norm)),
        "per": bool(RE_PER.search(norm)),
        "partner_contract": bool(RE_PARTNER.search(norm)),
        "fields_present": present,
        "field_count": len(present),
    }


def build_findings(samples=None):
    """Run check_page over (id, text) samples; return the findings dict."""
    pages = []
    for page_id, text in (SAMPLES if samples is None else samples):
        row = {"id": page_id}
        row.update(check_page(text))
        pages.append(row)
    return {"source": SOURCE, "pages": pages}


def main():
    """Read a page text from stdin, print the check as JSON."""
    text = sys.stdin.read()
    sys.stdout.write(json.dumps(check_page(text), indent=2) + "\n")


if __name__ == "__main__":
    main()
