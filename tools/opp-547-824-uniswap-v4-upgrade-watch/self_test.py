#!/usr/bin/env python3
"""Self-test for opp-547-38-gfx950-mi355x-summary.
Run alone in this folder: python3 self_test.py (no args, no network).
Asserts on SUMMARY.md in this same folder. Exits 0 only if all checks pass.
"""
import os, re, socket, sys
socket.socket.connect = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("network: blocked"))
HERE = os.path.dirname(os.path.abspath(__file__))
SUMMARY = os.path.join(HERE, "SUMMARY.md")
HEADING_RE = re.compile(r"^#{1,6}[ \t]*Step[ \t]+(\d+)\b[^\n]*$", re.MULTILINE)
LABEL_RE = re.compile(r"\b(FACT|DERIVED|UNKNOWN)\b")
REQUIREMENTS = ("gfx950", "mi355x", "rocm", "vllm")

def declared_labels(heading, body):
    labels = LABEL_RE.findall(heading)
    for line in body.splitlines():
        if line.strip():
            labels += LABEL_RE.findall(line)
            break
    return labels

def main():
    results = []
    def check(name, ok, detail=""):
        print(("PASS: " if ok else "FAIL: ") + name + ((" " + detail) if detail else ""))
        results.append(bool(ok))
        return bool(ok)
    try:
        check("summary-exists", os.path.isfile(SUMMARY), SUMMARY)
        if not os.path.isfile(SUMMARY):
            raise SystemExit(1)
        text = open(SUMMARY, encoding="utf-8").read()
        check("summary-nonempty", bool(text.strip()))
        marks = list(HEADING_RE.finditer(text))
        numbers = [int(m.group(1)) for m in marks]
        check("step-order-1-2-3", numbers == [1, 2, 3], "got=%r" % (numbers,))
        steps = []
        for i, m in enumerate(marks):
            end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
            steps.append((int(m.group(1)), m.group(0), text[m.end():end]))
        all_labels = set()
        for num, heading, body in steps:
            lower = body.lower()
            missing = [r for r in REQUIREMENTS if r not in lower]
            check("step%d-requirements" % num, not missing, "missing=%r" % (missing,))
            labels = declared_labels(heading, body)
            check("step%d-one-declared-label" % num, len(labels) == 1, "labels=%r" % (labels,))
            check("step%d-proposed" % num, "proposed:" in lower)
            all_labels.update(labels)
        check("all-three-labels-present", all_labels == {"FACT", "DERIVED", "UNKNOWN"}, "got=%r" % (sorted(all_labels),))
        check("sources-section", "## Sources" in text)
        check("sources-name-rocm-and-vllm", ("ROCm" in text) and ("vLLM" in text))
        check("sources-have-links", text.count("https://") >= 2)
        check("no-measured-claim", "no throughput measurement was run" in text.lower())
    except Exception as e:
        print("FAIL: exception %r" % (e,))
        results.append(False)
    print("network: blocked (socket.connect raises)")
    print("self-test: all checks passed" if all(results) else "self-test: FAILED")
    return 0 if all(results) else 1

if __name__ == "__main__":
    sys.exit(main())
