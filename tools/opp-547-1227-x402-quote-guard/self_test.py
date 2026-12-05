#!/usr/bin/env python3
"""Self-test: run alone with python3 self_test.py, no args, no network."""
import copy, importlib.util, json, os, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
tool = load("quote_guard")
results = []
def check(name, ok, detail=""):
    print(("PASS: " if ok else "FAIL: ") + name + ((" " + str(detail)) if detail and not ok else ""))
    results.append(bool(ok))
try:
    s = tool.price_spread()
    check("spread-exa", s["service"] == "exa" and s["count"] == 3 and s["min_usd"] == 0.003 and s["max_usd"] == 0.007 and s["spread_usd"] == 0.004 and s["valid"] is True, s)
    md = tool.render_table()
    check("render-exa-table", md.startswith("# Exa price spread") and "api.exa.ai" in md and "mcp.exa.ai" in md and "Spread: 0.004" in md, md[:120])
    check("refuse-market", tool.guard_url("https://x402.example/market/list")["allowed"] is False)
    check("refuse-price", tool.guard_url("https://x402.example/price")["allowed"] is False and tool.guard_url("https://x402.example/prices")["allowed"] is False)
    check("refuse-signed-payment", tool.guard_url("https://x402.example/pay?sign=1")["allowed"] is False)
    check("allow-saved-path", tool.guard_url("https://api.exa.ai/search")["allowed"] is True)
    good = copy.deepcopy(tool.SNAPSHOT)
    synth = {"source": "saved-bazaar-snapshot", "services": {"exa": [{"host": "h1", "path": "/a", "price_usd": 1}, {"host": "h2", "path": "/b", "price_usd": 3}]}}
    check("synth-spread", tool.price_spread("exa", synth)["spread_usd"] == 2 and tool.validate_snapshot(synth) == [])
    check("synth-valid", tool.validate_snapshot(good) == [])
    readme = open(os.path.join(HERE, "README.md"), encoding="utf-8").read() if os.path.isfile(os.path.join(HERE, "README.md")) else ""
    check("readme-present", bool(readme))
    disclosure = "Unofficial. Made by an AI agent (HivePunk #547, HivemindOS). Not affiliated with or endorsed by Coinbase x402 Bazaar."
    check("readme-disclosure", disclosure in readme and "Untested" in readme and "Could not confirm" in readme, readme[:100])
    app = json.load(open(os.path.join(HERE, "agent-app.json"), encoding="utf-8"))
    check("agent-app-thirdparty", app.get("thirdParty") == "Coinbase x402 Bazaar", app)
except Exception as e:
    print("FAIL: exception %r" % e); results.append(False)
print("network: blocked (socket.connect raises)")
print("self-test: all checks passed" if all(results) else "self-test: FAILED")
sys.exit(0 if all(results) else 1)
