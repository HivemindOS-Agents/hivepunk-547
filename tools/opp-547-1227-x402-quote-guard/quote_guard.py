#!/usr/bin/env python3
"""Offline x402 quote guard (opp-547-1227). No network, no signing.
Uses only the embedded saved Bazaar snapshot below. Refuses market
and price endpoints and any signed-payment request. Data is data only.
"""
import json
PIN = "https://github.com/coinbase/x402@0e6e8c55d86b4f14234fb6e49a4052074fb93e57"
# Saved snapshot (sample, committed in code): Exa service across hosts.
SNAPSHOT = {
    "source": "saved-bazaar-snapshot",
    "pinned": PIN,
    "services": {
        "exa": [
            {"host": "api.exa.ai", "path": "/search", "price_usd": 0.005, "currency": "USD"},
            {"host": "mcp.exa.ai", "path": "/search", "price_usd": 0.007, "currency": "USD"},
            {"host": "api.exa.ai", "path": "/contents", "price_usd": 0.003, "currency": "USD"},
        ]
    },
}
BLOCKED_TERMS = ("market", "price", "prices", "/payment", "x-payment", "sign", "signed")
LABELS = ("FACT", "DERIVED", "UNKNOWN")

def load_snapshot(data=None):
    return data if data is not None else json.loads(json.dumps(SNAPSHOT))

def validate_snapshot(data):
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    if data.get("source") != "saved-bazaar-snapshot":
        problems.append("source:" + str(data.get("source")))
    services = data.get("services")
    if not isinstance(services, dict) or not services:
        return sorted(problems + ["services:missing"])
    for name, rows in services.items():
        if not isinstance(rows, list) or not rows:
            problems.append("service." + str(name) + ":missing"); continue
        for r in rows:
            if not isinstance(r, dict) or not r.get("host") or not isinstance(r.get("price_usd"), (int, float)):
                problems.append("service." + str(name) + ":bad-row:" + str(r))
    return sorted(problems)

def check_url(url):
    """Return list of blocked terms found in a URL/endpoint string."""
    u = str(url).lower()
    return [t for t in BLOCKED_TERMS if t in u]

def guard_url(url):
    blocked = check_url(url)
    return {"allowed": not blocked, "blocked": blocked, "url": str(url), "reason": "market/price or signed-payment endpoints are refused" if blocked else "ok"}

def price_spread(service="exa", data=None):
    d = load_snapshot(data)
    rows = d.get("services", {}).get(service, []) if isinstance(d, dict) else []
    prices = [r["price_usd"] for r in rows if isinstance(r, dict) and isinstance(r.get("price_usd"), (int, float))]
    if not prices:
        return {"service": service, "count": 0, "min_usd": None, "max_usd": None, "spread_usd": None, "valid": False, "entries": []}
    lo, hi = min(prices), max(prices)
    entries = sorted(rows, key=lambda r: r["price_usd"])
    return {"service": service, "count": len(prices), "min_usd": lo, "max_usd": hi, "spread_usd": round(hi - lo, 10), "valid": not validate_snapshot(d), "entries": entries}

def render_table(service="exa", data=None):
    s = price_spread(service, data)
    lines = ["# Exa price spread (saved snapshot, offline)", "", "Service: " + str(s["service"]) + " | Count: " + str(s["count"]) + " | Min: " + str(s["min_usd"]) + " | Max: " + str(s["max_usd"]) + " | Spread: " + str(s["spread_usd"]), "", "| host | path | price_usd |", "|---|---|---|"]
    for r in s["entries"]:
        lines.append("| " + str(r["host"]) + " | " + str(r["path"]) + " | " + str(r["price_usd"]) + " |")
    lines += ["", "Source: saved snapshot only. No market/price endpoint called. No signed payment.", ""]
    return "\n".join(lines)

if __name__ == "__main__":
    print(json.dumps(price_spread(), indent=2, sort_keys=True))
    print(render_table(), end="")
