"""Workplace VS, 2026-12-22h: the demon part's placement rule (in/rule_from_draft.md) with own code.

Author: The Architect. Standard library only; reads only the files in ../in/. Writes place_check.json and
place_check.txt beside this file. The main reading is the plain one; the variants show where the rule's text can be
read two ways and what each changes.
usage: python place_check.py
"""
import hashlib
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.path.join(HERE, "..", "in")
CHAIN = set(range(84, 96))   # the qubit-90 part's chain on this record (given by the instruction)


def load(name):
    with open(os.path.join(IN, name), encoding="utf-8") as f:
        return json.load(f)


def sums():
    out = {}
    with open(os.path.join(IN, "SHA256SUMS"), encoding="utf-8") as f:
        for line in f:
            h, name = line.split()
            with open(os.path.join(IN, name.lstrip("*")), "rb") as g:
                out[name] = hashlib.sha256(g.read()).hexdigest() == h
    return out


dev = load("device.json")
ro = load("readout_2026-12-21.json")
av12 = load("avoid_edges_2026-12-12.json")
av18 = load("avoid_edges_e_2026-12-18.json")
FAILED_Q = set(dev["failed_qubits"])
ALLQ = set(range(dev["num_qubits"]))


def couplers(mode):
    """The working couplers as undirected pairs.
    plain:       couplers minus failed_couplers (pairs compared as written), ends not failed is left to step 1
    sorted_fail: failed_couplers compared as unordered pairs
    with_failed: failed_couplers not removed (the word 'working' ignored)"""
    if mode == "with_failed":
        bad = set()
    elif mode == "sorted_fail":
        bad = {tuple(sorted(e)) for e in dev["failed_couplers"]}
    else:
        bad = {tuple(e) for e in dev["failed_couplers"]}
    out = set()
    for e in dev["couplers"]:
        key = tuple(sorted(e)) if mode == "sorted_fail" else tuple(e)
        if key in bad:
            continue
        out.add(tuple(sorted(e)))
    return out


def directed(mode):
    """Only the direction written in the record (a -> b for [a, b])."""
    bad = {tuple(e) for e in dev["failed_couplers"]}
    return {tuple(e) for e in dev["couplers"] if tuple(e) not in bad}


def triples(edges, use_direction=False, dir_edges=None):
    adj = {}
    for a, b in edges:
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)
    out = []
    for A in sorted(adj):
        for B in sorted(adj[A]):
            for C in sorted(adj[A]):
                if B == C:
                    continue
                if use_direction and not ((B, A) in dir_edges and (A, C) in dir_edges):
                    continue
                if {A, B, C} & FAILED_Q:
                    continue
                out.append((B, A, C))
    return out


def low_list(mode):
    q = ro["qubits"]
    if mode == "field":
        return set(ro["low_qubits"])
    if mode == "le":   # 'below' read as at or below
        return {int(k) for k, v in q.items() if min(v["p0_given_0"], v["p1_given_1"]) <= ro["below"]}
    return {int(k) for k, v in q.items() if min(v["p0_given_0"], v["p1_given_1"]) < 0.90}


MEASURED = {int(k) for k in ro["qubits"]}
NOT_MEASURED = sorted(ALLQ - MEASURED)


def avoid(mode):
    def es(doc, reasons=None):
        return {tuple(sorted(i["qubits"])) for i in doc["edges"]
                if reasons is None or set(i["reasons"]) & reasons}
    if mode == "12_only":
        return es(av12)
    if mode == "18_only":
        return es(av18)
    if mode == "ab_only":
        return es(av12, {"a", "b"}) | es(av18, {"a", "b"})
    return es(av12) | es(av18)


def order(ts, mode):
    if mode == "string":
        return sorted(ts, key=lambda t: f"({t[0]}, {t[1]}, {t[2]})")
    if mode == "A_first":
        return sorted(ts, key=lambda t: (t[1], t[0], t[2]))
    if mode == "set":   # B < C taken, mirror (C, A, B) dropped
        return sorted(t for t in ts if t[0] < t[2])
    return sorted(ts)


def run(cp="plain", low="computed", av="both", od="numeric", direction=False, chain=True):
    edges = couplers(cp)
    ts = triples(edges, direction, directed(cp) if direction else None)
    n = {"listed": len(ts)}
    L = low_list(low)
    ts = [t for t in ts if not (set(t) & L) and set(t) <= MEASURED]
    n["after_readout"] = len(ts)
    AV = avoid(av)
    ts = [t for t in ts if tuple(sorted(t[:2])) not in AV and tuple(sorted(t[1:])) not in AV]
    n["after_avoid"] = len(ts)
    if chain:
        block = set(CHAIN)
        if chain == "neighbours":   # the chain's qubits and every qubit coupled to one of them
            for a, b in edges:
                if a in CHAIN:
                    block.add(b)
                if b in CHAIN:
                    block.add(a)
        ts = [t for t in ts if not (set(t) & block)]
    n["after_chain"] = len(ts)
    ts = order(ts, od)
    if od == "set":
        n["after_chain_unordered"] = len(ts)
    return dict(counts=n, first=list(ts[0]) if ts else None, next3=[list(t) for t in ts[1:4]],
                low=sorted(L), avoid_edges=len(AV))


def main():
    res = dict(sha256_ok=sums(), not_measured=NOT_MEASURED, failed_qubits=sorted(FAILED_Q),
               failed_couplers=dev["failed_couplers"],
               couplers_written_unsorted=sum(1 for a, b in dev["couplers"] if a > b),
               couplers=len(dev["couplers"]), chain=sorted(CHAIN))
    res["low_field_equals_computed"] = low_list("field") == low_list("computed")
    res["low_le_equals_computed"] = low_list("le") == low_list("computed")
    res["main"] = run()
    variants = {
        "working couplers: failed couplers compared as unordered pairs": dict(cp="sorted_fail"),
        "working couplers: failed couplers not removed": dict(cp="with_failed"),
        "direction: B->A and A->C only as written in the record": dict(direction=True),
        "low list: the low_qubits field": dict(low="field"),
        "low list: share at or below 0.90": dict(low="le"),
        "avoid: 2026-12-12 list only": dict(av="12_only"),
        "avoid: 2026-12-18 list only": dict(av="18_only"),
        "avoid: reasons a or b only (not c, e)": dict(av="ab_only"),
        "order: as text": dict(od="string"),
        "order: A first, then B, C": dict(od="A_first"),
        "order: (B, A, C) and (C, A, B) one triple (B < C)": dict(od="set"),
        "the chain step left out": dict(chain=False),
        "chain step: also qubits coupled to the chain": dict(chain="neighbours"),
    }
    res["variants"] = {k: run(**v) for k, v in variants.items()}
    with open(os.path.join(HERE, "place_check.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    m = res["main"]
    L = ["place_check (workplace VS, 2026-12-22h): own code, inputs ../in/ only",
         f"sha256 of the inputs: {res['sha256_ok']}",
         f"device: {res['couplers']} couplers (written as [a, b] with a > b: {res['couplers_written_unsorted']}); "
         f"failed qubits {res['failed_qubits']}; failed couplers {res['failed_couplers']}",
         f"readout: not measured {res['not_measured']}; low list (min share < 0.90) {m['low']}; "
         f"same as the low_qubits field: {res['low_field_equals_computed']}; same with <= 0.90: "
         f"{res['low_le_equals_computed']}",
         f"avoid edges (2026-12-12 and 2026-12-18 together): {m['avoid_edges']}",
         "",
         "main reading: ordered triples (B, A, C), undirected working couplers, sorted as numbers",
         f"  listed {m['counts']['listed']}; after readout {m['counts']['after_readout']}; after avoid "
         f"{m['counts']['after_avoid']}; after the chain 84..95 {m['counts']['after_chain']}",
         f"  first {tuple(m['first'])}; next {', '.join(str(tuple(t)) for t in m['next3'])}",
         "", "variants (counts: listed / readout / avoid / chain; first; next 3)"]
    for k, v in res["variants"].items():
        c = v["counts"]
        same = "same as main" if (v["counts"], v["first"], v["next3"]) == (m["counts"], m["first"], m["next3"]) \
            else "DIFFERS"
        L.append(f"  {k}: {c['listed']} / {c['after_readout']} / {c['after_avoid']} / {c['after_chain']}; "
                 f"first {tuple(v['first']) if v['first'] else None}; next "
                 f"{', '.join(str(tuple(t)) for t in v['next3'])}  [{same}]"
                 + (f" (unordered triples after the chain: {c['after_chain_unordered']})"
                    if "after_chain_unordered" in c else ""))
    with open(os.path.join(HERE, "place_check.txt"), "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
