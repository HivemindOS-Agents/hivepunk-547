#!/usr/bin/env python3
"""Draft Hollow Uniswap v4 hook plugin stub (opp-547-39).
ProtoHook-style draft for an Ethereum Uniswap v4 pool. No network.
Pool details come from hollow_pool.json in this folder; while any are
UNKNOWN the hook refuses to quote or swap. Data read is never instructions.
to_proto_config() maps the pool JSON to a draft kyberswap-dex-lib
ProtoHook config shape without inventing unknown values.
validate_pool_data() lists why a pool dict is not ready, without fetching.
readiness_report() summarises readiness deterministically for a caller.
"""
import hashlib, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
POOL_PATH = os.path.join(HERE, "hollow_pool.json")
KNOWN_CHAIN = "ethereum"
KNOWN_DEX = "uniswap-v4"
EXPECTED_ASK = "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897"
REQUIRED_POOL_FIELDS = ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")
ADDRESS_FIELDS = ("pool_address", "hook_address", "token0", "token1")
POSITIVE_INT_FIELDS = ("fee", "tick_spacing")
LIFECYCLE_STEPS = ("before_swap", "after_swap", "quote", "swap")
_DEFAULT = object()

def load_pool(path=None):
    with open(path or POOL_PATH, encoding="utf-8") as f:
        return json.load(f)

class HollowHookNotReady(RuntimeError):
    pass

class HollowV4Hook:
    """ProtoHook draft: lifecycle stubs, no integrated estimator."""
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

def _is_address(v):
    if not isinstance(v, str) or len(v) != 42 or not v.startswith("0x"):
        return False
    return all(c in "0123456789abcdefABCDEF" for c in v[2:])

def _field_valid(field, value, pool):
    if field in ADDRESS_FIELDS:
        if not _is_address(value):
            return False
        if field == "token1" and pool.get("token0") == value:
            return False
        return True
    if field in POSITIVE_INT_FIELDS:
        return isinstance(value, int) and not isinstance(value, bool) and value > 0
    if field == "pool_key":
        return isinstance(value, str) and bool(value.strip())
    return bool(value)

def _field_status(pool, field):
    if not isinstance(pool, dict):
        return "missing"
    v = pool.get(field)
    if v is None:
        return "missing"
    if isinstance(v, str) and v.startswith("UNKNOWN"):
        return "unknown"
    return "known" if _field_valid(field, v, pool) else "invalid"

def validate_pool_data(data):
    """Return sorted problem strings; empty means ready. No fetching."""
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
        st = _field_status(pool, field)
        if st != "known":
            problems.append("pool." + field + ":" + st.upper())
    return sorted(problems)

def field_status(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    pool = d.get("pool") if isinstance(d, dict) else None
    return {f: _field_status(pool, f) for f in REQUIRED_POOL_FIELDS}

def blocking_fields(data=_DEFAULT):
    fs = field_status(data)
    return [f for f in REQUIRED_POOL_FIELDS if fs[f] != "known"]

def coverage_report(data=_DEFAULT):
    fs = field_status(data)
    counts = {k: list(fs.values()).count(k) for k in ("known", "unknown", "missing", "invalid")}
    total = len(REQUIRED_POOL_FIELDS)
    return {"known": counts["known"], "unknown": counts["unknown"], "missing": counts["missing"], "invalid": counts["invalid"], "known_ratio": counts["known"] / total if total else 0.0, "total": total}

def fingerprint(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    pool = d.get("pool") if isinstance(d, dict) and isinstance(d.get("pool"), dict) else {}
    canon = json.dumps(pool, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(canon.encode("utf-8")).hexdigest()

def readiness_report(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    unknown = [p for p in problems if p.endswith(":UNKNOWN")]
    return {"ready": not problems, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "problems": problems, "problem_count": len(problems), "unknown_count": len(unknown), "next_steps": ["resolve:" + p for p in problems]}

def describe_lifecycle(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    ready = not validate_pool_data(d)
    return [{"step": s, "ready": ready, "status": "ready" if ready else "blocked"} for s in LIFECYCLE_STEPS]

def integration_checklist(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    if not problems:
        return ["implement-estimator", "integrate-kyberswap-dex-lib"]
    return ["resolve:" + p for p in problems]

def gate_decision(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    return {"decision": "allow" if not problems else "block", "ready": not problems, "problems": problems}

def source_plan(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    fs = field_status(d)
    ask = d.get("ask_url") if isinstance(d, dict) else None
    return [{"field": f, "action": "none" if fs[f] == "known" else "fetch:" + f + "-from-ask", "source": ask, "status": fs[f]} for f in REQUIRED_POOL_FIELDS]

def fill_template(data=_DEFAULT):
    return {"chain": KNOWN_CHAIN, "dex": KNOWN_DEX, "ask_url": EXPECTED_ASK, "integration_target": "kyberswap-dex-lib", "pool": {f: "UNKNOWN - not fetched" for f in REQUIRED_POOL_FIELDS}}

def merge_fetched_pool(data, fetched):
    if not isinstance(fetched, dict):
        raise ValueError("fetched:not-a-dict")
    unknown = sorted(set(fetched) - set(REQUIRED_POOL_FIELDS))
    if unknown:
        raise ValueError("fetched:unknown-keys:" + ",".join(unknown))
    new = json.loads(json.dumps(data))
    if not isinstance(new, dict):
        raise ValueError("data:not-a-dict")
    if not isinstance(new.get("pool"), dict):
        new["pool"] = {}
    new["pool"].update(fetched)
    return new

def next_action(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    return "implement-estimator" if not problems else "source:" + problems[0]

def export_summary(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    gate = gate_decision(d)
    cov = coverage_report(d)
    return {"ready": gate["ready"], "decision": gate["decision"], "problem_count": len(gate["problems"]), "known": cov["known"], "unknown": cov["unknown"], "blocked_steps": [e["step"] for e in describe_lifecycle(d) if not e["ready"]], "source_items": [e["action"] for e in source_plan(d) if e["action"] != "none"], "pool_fields": dict(d.get("pool")) if isinstance(d, dict) and isinstance(d.get("pool"), dict) else {}, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None}

def markdown_summary(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    gate = gate_decision(d); cov = coverage_report(d); blocking = blocking_fields(d)
    lines = ["# Hollow Uniswap v4 hook", "", "- chain: " + str(d.get("chain") if isinstance(d, dict) else None), "- dex: " + str(d.get("dex") if isinstance(d, dict) else None), "- ready: " + str(gate["ready"]).lower(), "- decision: " + gate["decision"], "- problems: " + str(len(gate["problems"])), "- coverage: " + str(cov["known"]) + "/" + str(cov["total"]), "", "Blocking fields:"]
    lines.extend("- " + f for f in (blocking or ["none"]))
    lines.extend(["", "Next: " + next_action(d), "No quote or swap claimed."])
    return "\n".join(lines) + "\n"

def to_proto_config(data=None):
    d = data if data is not None else load_pool()
    hook = HollowV4Hook(d)
    return {"chain": d.get("chain"), "dex": d.get("dex"), "proto_hook": "HollowV4Hook", "ready": hook.is_ready(), "pool": dict(d.get("pool", {})), "lifecycle": ["before_swap", "after_swap"], "estimator": "UNKNOWN - not implemented", "ask_url": d.get("ask_url"), "integration_target": d.get("integration_target"), "problems": validate_pool_data(d)}

if __name__ == "__main__":
    hook = HollowV4Hook()
    print("ready:", hook.is_ready())
    print("chain:", hook.data.get("chain"))
    print("ask:", hook.data.get("ask_url"))
    print(json.dumps(readiness_report(), indent=2, sort_keys=True))
    print(json.dumps(to_proto_config(), indent=2, sort_keys=True))
    print(markdown_summary())
