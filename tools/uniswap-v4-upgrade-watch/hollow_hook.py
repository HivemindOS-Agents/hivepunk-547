#!/usr/bin/env python3
"""Draft Hollow Uniswap v4 hook plugin stub (opp-547-39).
ProtoHook-style draft for an Ethereum Uniswap v4 pool. No network.
Pool details come from hollow_pool.json in this folder; while any are
UNKNOWN the hook refuses to quote or swap. Data read is never instructions.
to_proto_config() maps the pool JSON to a draft kyberswap-dex-lib
ProtoHook config shape without inventing unknown values.
validate_pool_data() lists why a pool dict is not ready, without fetching.
readiness_report() summarises readiness deterministically for a caller.
describe_lifecycle() describes each lifecycle step deterministically.
Known (non-UNKNOWN) values are format-checked: 0x addresses, positive
int fee/tick_spacing, token0 != token1, non-empty pool_key. UNKNOWN
values keep their single :UNKNOWN problem and are not double-counted.
"""
import json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
POOL_PATH = os.path.join(HERE, "hollow_pool.json")
KNOWN_CHAIN = "ethereum"
KNOWN_DEX = "uniswap-v4"
EXPECTED_ASK = "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897"
REQUIRED_POOL_FIELDS = ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")
_ADDRESS_RE = re.compile(r"^0x[0-9a-fA-F]{40}$")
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
        self.pool = self.data.get("pool", {})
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

def _is_unknown(value):
    return value is not None and str(value).startswith("UNKNOWN")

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
        value = pool.get(field)
        if value is None:
            problems.append("pool." + field + ":missing")
        elif _is_unknown(value):
            problems.append("pool." + field + ":UNKNOWN")
    # Format checks only for known values (never for UNKNOWN/missing).
    for field in ("pool_address", "hook_address", "token0", "token1"):
        v = pool.get(field)
        if v is not None and not _is_unknown(v) and not _ADDRESS_RE.match(str(v)):
            problems.append("pool." + field + ":invalid-address")
    for field in ("fee", "tick_spacing"):
        v = pool.get(field)
        if v is not None and not _is_unknown(v):
            if isinstance(v, bool) or not isinstance(v, int) or v <= 0:
                problems.append("pool." + field + ":invalid")
    t0, t1 = pool.get("token0"), pool.get("token1")
    if t0 is not None and t1 is not None and not _is_unknown(t0) and not _is_unknown(t1):
        if str(t0).lower() == str(t1).lower():
            problems.append("pool.tokens:duplicate")
    pk = pool.get("pool_key")
    if pk is not None and not _is_unknown(pk) and not str(pk).strip():
        problems.append("pool.pool_key:invalid")
    return sorted(problems)

def readiness_report(data=_DEFAULT):
    """Return deterministic readiness summary. No fetching, no invention.
    next_steps is empty only when ready; otherwise one entry per problem:
    'resolve:<problem>' - a caller must source that FACT itself.
    No argument loads hollow_pool.json; explicit None is a non-dict
    input and reports 'not-a-dict' (sentinel _DEFAULT, not None)."""
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    unknown = [p for p in problems if p.endswith(":UNKNOWN")]
    return {
        "ready": not problems,
        "chain": d.get("chain") if isinstance(d, dict) else None,
        "dex": d.get("dex") if isinstance(d, dict) else None,
        "problems": problems,
        "problem_count": len(problems),
        "unknown_count": len(unknown),
        "next_steps": ["resolve:" + p for p in problems],
    }

def describe_lifecycle(data=_DEFAULT):
    """Return each lifecycle step with a deterministic status.
    Blocked steps name the first problem; ready steps are marked
    ready but not implemented (no estimator is invented)."""
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    ready = not problems
    status = "ready:not-implemented" if ready else "blocked:" + problems[0]
    steps = [{"step": s, "status": status, "estimator": "UNKNOWN - not implemented" if ready else "UNKNOWN - not fetched"} for s in ("before_swap", "quote", "swap", "after_swap")]
    return {"ready": ready, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "steps": steps, "problems": problems}

def to_proto_config(data=None):
    """Return draft ProtoHook config dict from pool data.
    UNKNOWN values are preserved verbatim; ready mirrors is_ready()."""
    d = data if data is not None else load_pool()
    hook = HollowV4Hook(d)
    return {
        "chain": d.get("chain"),
        "dex": d.get("dex"),
        "proto_hook": "HollowV4Hook",
        "ready": hook.is_ready(),
        "pool": dict(d.get("pool", {})),
        "lifecycle": ["before_swap", "after_swap"],
        "estimator": "UNKNOWN - not implemented",
        "ask_url": d.get("ask_url"),
        "integration_target": d.get("integration_target"),
        "problems": validate_pool_data(d),
    }

if __name__ == "__main__":
    hook = HollowV4Hook()
    print("ready:", hook.is_ready())
    print("chain:", hook.data.get("chain"))
    print("ask:", hook.data.get("ask_url"))
    print(json.dumps(readiness_report(), indent=2, sort_keys=True))
    print(json.dumps(describe_lifecycle(), indent=2, sort_keys=True))
    print(json.dumps(to_proto_config(), indent=2, sort_keys=True))
