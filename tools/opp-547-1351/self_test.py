"""Self-test for x402_listings. Run: python3 self_test.py"""
import hashlib
import json
import re
import sys
from pathlib import Path

import x402_listings


def check(condition, message):
    if not condition:
        raise AssertionError(message)


def main():
    sample = [
        {"id": "a1", "resource": "https://example.com/a", "amount": "0.01", "asset": "USDC", "network": "base", "payTo": "0xabc", "expiry": "2030-01-01", "source": "https://example.com/a"},
        {"id": "a2", "resource": "https://example.com/b", "amount": 1, "source_url": "https://example.com/b"},
        {"id": "a1", "resource": "https://example.com/a", "amount": "0.01", "source": "https://example.com/a"},
        {"id": "bad", "amount": -5},
    ]
    check(x402_listings.is_http_url("https://example.com/x"), "http url")
    check(not x402_listings.is_http_url("ftp://example.com"), "ftp rejected")
    check(x402_listings.validate_row(sample[0]) == [], "good row valid")
    summary = x402_listings.summarize(sample)
    check(summary["rows"] == 4, "sample row count")
    check(summary["distinct"] == 3, "sample distinct")
    check(summary["with_source"] == 3, "sample with_source")
    check(summary["invalid_rows"] == 1, "sample invalid")
    check(x402_listings.row_source(sample[1]) == "https://example.com/b", "source_url alias")

    folder = Path(__file__).resolve().parent
    data = folder / "data.jsonl"
    check(data.is_file(), "data.jsonl must be supplied by host")
    rows, errors = x402_listings.load_rows(str(data))
    check(errors == [], "data.jsonl parse errors: " + json.dumps(errors))
    check(len(rows) >= 10, "need at least 10 rows")
    full = x402_listings.summarize(rows)
    check(full["distinct"] >= 10, "need at least 10 distinct rows")
    check(full["with_source"] >= 10, "need at least 10 rows with sources")
    check(full["distinct_sources"] >= 1, "need sources")
    for row in rows:
        check(isinstance(row, dict), "each row is an object")
        check(x402_listings.is_http_url(x402_listings.row_source(row)), "each row has http source")

    readme = (folder / "README.md").read_text(encoding="utf-8")
    match = re.search(r"data\.jsonl SHA-256: 0x([0-9a-fA-F]{64})", readme)
    check(match is not None, "README hash line format")
    actual = hashlib.sha256(data.read_bytes()).hexdigest()
    listed = match.group(1).lower()
    if listed != "0" * 64:
        check(actual == listed, "data.jsonl bytes do not match README hash")
    check(x402_listings.sha256_file(str(data)) == actual, "sha256 helper")
    check(x402_listings.main([str(data), "--json"]) == 0, "main json run")
    print("self_test ok: rows=%d distinct=%d with_source=%d" % (full["rows"], full["distinct"], full["with_source"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
