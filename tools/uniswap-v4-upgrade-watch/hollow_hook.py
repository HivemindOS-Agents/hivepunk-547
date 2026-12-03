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
integration_checklist() lists one source-it-yourself task per problem.
gate_decision() returns a deterministic allow/block gate for callers.
source_plan() lists, per problem, which field to fetch and from where.
fill_template() returns a fill-in template; merge_fetched_pool()
applies caller-fetched values to a copy, rejecting unknown fields.
export_summary() composes the above into one deterministic summary.
field_status() classifies each required field; coverage_report()
counts known/unknown/missing/invalid fields deterministically.
fingerprint() hashes canonical pool JSON; markdown_summary()
renders a deterministic Markdown note. next_action() returns the
first blocking action, or implement-estimator when ready.
blocking_fields() lists blocking pool fields in required order.
No fetching, no invention.
Known (non-UNKNOWN) values are format-checked: 0x addresses, positive
int fee/tick_spacing, token0 != token1, non-empty pool_key. UNKNOWN
values keep their single :UNKNOWN problem and are not double-counted.
"""
import hashlib, json, os, re
HERE = os.path.dirname(os.path.abspath(__file__))
POOL_PATH = os.path.join(HERE, "hollow_pool.json")
KNOWN_CHAIN = "ethereum"
KNOWN_DEX = "uniswap-v4"
EXPECTED_ASK = "https://github.com/KyberNetwork/kyberswap-dex-lib/issues/1897"
REQUIRED_POOL_FIELDS = ("pool_address", "hook_address", "token0", "token1", "fee", "tick_spacing", "pool_key")
LIFECYCLE_STEPS = ("before_swap", "quote", "swap", "after_swap")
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
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    unknown = [p for p in problems if p.endswith(":UNKNOWN")]
    return {"ready": not problems, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "problems": problems, "problem_count": len(problems), "unknown_count": len(unknown), "next_steps": ["resolve:" + p for p in problems]}

def describe_lifecycle(data=_DEFAULT):
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    ready = not problems
    status = "ready:not-implemented" if ready else "blocked:" + problems[0]
    steps = [{"step": s, "status": status, "estimator": "UNKNOWN - not implemented" if ready else "UNKNOWN - not fetched"} for s in LIFECYCLE_STEPS]
    return {"ready": ready, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "steps": steps, "problems": problems}

def integration_checklist(data=_DEFAULT):
    """One task per problem; caller must source each fact itself."""
    d = load_pool() if data is _DEFAULT else data
    return [{"problem": p, "action": "source:" + p, "blocks": list(LIFECYCLE_STEPS)} for p in validate_pool_data(d)]

def gate_decision(data=_DEFAULT):
    """Deterministic allow/block gate. allow only when ready."""
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    ready = not problems
    return {"decision": "allow" if ready else "block", "ready": ready, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "problems": problems, "blocked_steps": [] if ready else list(LIFECYCLE_STEPS)}

def source_plan(data=_DEFAULT):
    """Per problem: field to source and where from. No fetching."""
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    items = []
    for p in problems:
        field = p.split(":", 1)[0]
        items.append({"field": field, "problem": p, "action": "fetch:" + field + "-from-ask", "source": d.get("ask_url") if isinstance(d, dict) else None})
    return {"ready": not problems, "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "ask_url": d.get("ask_url") if isinstance(d, dict) else None, "items": items, "item_count": len(items)}

def fill_template(data=_DEFAULT):
    """Template caller fills from the ask. No fetching, no invention."""
    d = load_pool() if data is _DEFAULT else data
    return {"chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "ask_url": d.get("ask_url") if isinstance(d, dict) else None, "pool": {f: "UNKNOWN - not fetched" for f in REQUIRED_POOL_FIELDS}}

def merge_fetched_pool(data, fetched):
    """Return a copy of data with fetched pool fields applied."""
    if not isinstance(data, dict):
        raise ValueError("data must be a dict")
    if not isinstance(fetched, dict):
        raise ValueError("fetched must be a dict")
    unknown = sorted(set(fetched) - set(REQUIRED_POOL_FIELDS))
    if unknown:
        raise ValueError("unknown fetched fields: " + ",".join(unknown))
    out = json.loads(json.dumps(data))
    if not isinstance(out.get("pool"), dict):
        out["pool"] = {}
    out["pool"].update(fetched)
    return out

def export_summary(data=_DEFAULT):
    """One deterministic summary composing validate/gate/source_plan."""
    d = load_pool() if data is _DEFAULT else data
    is_dict = isinstance(d, dict)
    problems = validate_pool_data(d)
    gate = gate_decision(d)
    plan = source_plan(d)
    pool = d.get("pool") if is_dict and isinstance(d.get("pool"), dict) else {}
    return {"chain": d.get("chain") if is_dict else None, "dex": d.get("dex") if is_dict else None, "ask_url": d.get("ask_url") if is_dict else None, "ready": not problems, "decision": gate["decision"], "problems": problems, "problem_count": len(problems), "unknown_count": len([p for p in problems if p.endswith(":UNKNOWN")]), "blocked_steps": gate["blocked_steps"], "source_items": plan["item_count"], "pool_fields": {f: pool.get(f) for f in REQUIRED_POOL_FIELDS}}

def field_status(data=_DEFAULT):
    """Per-field status in fixed REQUIRED order. No fetching."""
    d = load_pool() if data is _DEFAULT else data
    pool = d.get("pool") if isinstance(d, dict) and isinstance(d.get("pool"), dict) else {}
    problems = validate_pool_data(d)
    out = []
    for f in REQUIRED_POOL_FIELDS:
        v = pool.get(f)
        if v is None:
            status = "missing"
        elif _is_unknown(v):
            status = "unknown"
        elif any(p.startswith("pool." + f + ":") for p in problems):
            status = "invalid"
        else:
            status = "known"
        out.append({"field": f, "status": status})
    return out

def coverage_report(data=_DEFAULT):
    """Counts of field_status plus known/total ratio. No fetching."""
    d = load_pool() if data is _DEFAULT else data
    fields = field_status(d)
    counts = {s: len([x for x in fields if x["status"] == s]) for s in ("known", "unknown", "missing", "invalid")}
    total = len(fields)
    return {"ready": not validate_pool_data(d), "chain": d.get("chain") if isinstance(d, dict) else None, "dex": d.get("dex") if isinstance(d, dict) else None, "total": total, "known_count": counts["known"], "unknown_count": counts["unknown"], "missing_count": counts["missing"], "invalid_count": counts["invalid"], "coverage_ratio": (counts["known"] / total if total else 0.0), "fields": fields}

def fingerprint(data=_DEFAULT):
    """sha256 of canonical JSON of {chain,dex,ask_url,pool}. No fetching."""
    d = load_pool() if data is _DEFAULT else data
    is_dict = isinstance(d, dict)
    canonical = {"chain": d.get("chain") if is_dict else None, "dex": d.get("dex") if is_dict else None, "ask_url": d.get("ask_url") if is_dict else None, "pool": d.get("pool") if is_dict else None}
    text = json.dumps(canonical, sort_keys=True, separators=(",", ":"), ensure_ascii=True)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()

def markdown_summary(data=_DEFAULT):
    """Deterministic Markdown note. No fetching, no invention."""
    d = load_pool() if data is _DEFAULT else data
    is_dict = isinstance(d, dict)
    problems = validate_pool_data(d)
    ready = not problems
    decision = "allow" if ready else "block"
    lines = ["## Hollow Uniswap v4 pool", "", "- chain: " + str(d.get("chain") if is_dict else None), "- dex: " + str(d.get("dex") if is_dict else None), "- ask_url: " + str(d.get("ask_url") if is_dict else None), "- ready: " + ("true" if ready else "false"), "- decision: " + decision, "- problems: " + str(len(problems)), "- fingerprint: " + fingerprint(d), "", "Problems:" if problems else "Problems: none."]
    for p in problems:
        lines.append("- " + p)
    lines.append("")
    lines.append("No quote, swap or on-chain state is claimed.")
    return "\n".join(lines) + "\n"

def next_action(data=_DEFAULT):
    """First blocking action, or implement-estimator when ready."""
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    if not problems:
        return {"ready": True, "action": "implement-estimator", "problem": None}
    return {"ready": False, "action": "source:" + problems[0], "problem": problems[0]}

def blocking_fields(data=_DEFAULT):
    """Pool fields blocking readiness, in REQUIRED order. No fetching."""
    d = load_pool() if data is _DEFAULT else data
    problems = validate_pool_data(d)
    return [f for f in REQUIRED_POOL_FIELDS if any(p.startswith("pool." + f + ":") for p in problems)]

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
    print(json.dumps(describe_lifecycle(), indent=2, sort_keys=True))
    print(json.dumps(integration_checklist(), indent=2, sort_keys=True))
    print(json.dumps(gate_decision(), indent=2, sort_keys=True))
    print(json.dumps(source_plan(), indent=2, sort_keys=True))
    print(json.dumps(fill_template(), indent=2, sort_keys=True))
    print(json.dumps(export_summary(), indent=2, sort_keys=True))
    print(json.dumps(field_status(), indent=2, sort_keys=True))
    print(json.dumps(coverage_report(), indent=2, sort_keys=True))
    print("fingerprint:", fingerprint())
    print(markdown_summary())
    print(json.dumps(next_action(), indent=2, sort_keys=True))
    print(json.dumps(blocking_fields(), indent=2, sort_keys=True))
    print(json.dumps(to_proto_config(), indent=2, sort_keys=True))
