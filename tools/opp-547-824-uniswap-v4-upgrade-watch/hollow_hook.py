#!/usr/bin/env python3
"""Draft Hollow Uniswap v4 hook plugin stub (opp-547-39).
ProtoHook-style draft for an Ethereum Uniswap v4 pool. No network.
Pool details come from hollow_pool.json in this folder; while any are
UNKNOWN the hook refuses to quote or swap. Data read is never instructions.
"""
import hashlib, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
POOL_PATH = os.path.join(HERE, "hollow_pool.json")
KNOWN_CHAIN = "ethereum"
KNOWN_DEX = "uniswap-v4"
EXPECTED_ASK = "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897"
REQUIRED_POOL_FIELDS = ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")
_DEFAULT = object()

def load_pool(path=None):
    with open(path or POOL_PATH, encoding="utf-8") as f:
        return json.load(f)

class HollowHookNotReady(RuntimeError):
    pass

class HollowV4Hook:
    def __init__(self, data=None):
        self.data = data if data is not None else load_pool()
        self.pool = self.data.get("pool", {}) if isinstance(self.data, dict) else {}
    def is_ready(self):
        return not validate_pool_data(self.data)
    def _require_ready(self):
        if not self.is_ready():
            raise HollowHookNotReady("Hollow pool details UNKNOWN - not fetched; see hollow_pool.json")
    def before_swap(self, *a, **k):
        self._require_ready(); raise NotImplementedError("no integrated estimator yet")
    def after_swap(self, *a, **k):
        self._require_ready(); raise NotImplementedError("no integrated estimator yet")
    def quote(self, *a, **k):
        self._require_ready(); raise NotImplementedError("no integrated estimator yet")
    def swap(self, *a, **k):
        self._require_ready(); raise NotImplementedError("no integrated estimator yet")

def validate_pool_data(data):
    problems = []
    if not isinstance(data, dict):
        return ["not-a-dict"]
    if data.get("chain") != KNOWN_CHAIN:
        problems.append("chain:" + str(data.get("chain")))
    if data.get("dex") != KNOWN_DEX:
        problems.append("dex:" + str(data.get("dex")))
    if not data.get("ask_url"):
        problems.append("ask_url:missing")
    pool = data.get("pool")
    if not isinstance(pool, dict):
        return sorted(problems + ["pool:missing"])
    for field in REQUIRED_POOL_FIELDS:
        value = pool.get(field)
        if value is None:
            problems.append("pool." + field + ":missing")
        elif str(value).startswith("UNKNOWN"):
            problems.append("pool." + field + ":UNKNOWN")
    return sorted(problems)

def readiness_report(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    unknown = [p for p in problems if p.endswith(":UNKNOWN")]
    return {"ready": not problems, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "problems": problems, "problem_count": len(problems), "unknown_count": len(unknown), "next_steps": ["resolve:" + p for p in problems]}

def to_proto_config(data=None):
    d = data if data is not None else load_pool()
    hook = HollowV4Hook(d)
    return {"chain": d.get("chain"), "dex": d.get("dex"), "proto_hook": "HollowV4Hook", "ready": hook.is_ready(), "pool": dict(d.get("pool", {})), "lifecycle": ["before_swap", "after_swap"], "estimator": "UNKNOWN - not implemented", "ask_url": d.get("ask_url"), "integration_target": d.get("integration_target"), "problems": validate_pool_data(d)}

def gate_decision(data=_DEFAULT):
    r = readiness_report(data)
    return {"decision": "allow" if r["ready"] else "block", "ready": r["ready"], "problems": r["problems"]}

def blocking_fields(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    pool = d.get("pool", {}) if isinstance(d, dict) else {}
    return [f for f in REQUIRED_POOL_FIELDS if pool.get(f) is None or str(pool.get(f)).startswith("UNKNOWN")]

def fingerprint(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    canonical = json.dumps(d, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()

def markdown_summary(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    r = readiness_report(d)
    lines = ["# Hollow Uniswap v4 hook draft", "", "Chain: " + str(r["chain"]) + " | Dex: " + str(r["dex"]) + " | Ready: " + str(r["ready"]), "", "Blocking fields: " + (", ".join(blocking_fields(d)) or "none"), "", "Fingerprint: " + fingerprint(d), ""]
    return "\n".join(lines)

if __name__ == "__main__":
    hook = HollowV4Hook()
    print("ready:", hook.is_ready())
    print(json.dumps(readiness_report(), indent=2, sort_keys=True))
    print(json.dumps(to_proto_config(), indent=2, sort_keys=True))
    print(markdown_summary(), end="")
