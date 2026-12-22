"""The demon night's placement rule of 2026-12-22g (not declared; notes/drafts_2026-12-22g/README.md, committed before
the rule was run; its wording in the draft made exact on 2026-12-22i, the content unchanged). Workplace Claude,
2026-12-22; author The Architect. Placement only, never a word.

On a device record:
  1. every ordered triple (B, A, C) of three different qubits, A coupled to B and to C by working couplers, none of
     the three a failed qubit; a coupler is one undirected edge, and the working couplers are the record's couplers
     less its failed_couplers, both compared as sorted pairs (2026-12-22j);
  2. drop a triple when any of its qubits is on the readout job's low list or was not measured by it; when B-A or A-C
     is an edge of any of the given avoid lists (every edge, whatever its reasons); when any of its qubits is used by
     another build (OUT dirs whose run records name a "chain");
  3. the triples left ordered by (B, A, C) as integers (B, then A, then C); the first is taken.

  python gpu/demon_place.py DEV --readout READOUT.json --avoid LIST.json [--avoid LIST2.json] [--not-on OUT_DIR]
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import split1014 as S  # noqa: E402  (read only: load_dev)

ROOT = os.path.dirname(HERE)


def _rel(p):
    return os.path.relpath(os.path.abspath(p), ROOT)


def qubits_of_build(out):
    """The qubits another build uses: the union of the "chain" fields of its run records."""
    runs = os.path.join(out, "runs")
    used = set()
    for f in sorted(os.listdir(runs)):
        if f.endswith(".json"):
            used |= set(json.load(open(os.path.join(runs, f)))["chain"])
    return sorted(used)


def place(dev, readout, avoid_paths, not_on=(), rel_to=None):
    """(B, A, C) by the rule, and a record of every step (counts listed and left, the inputs). The other builds are
    recorded relative to rel_to (the build's own OUT), so that no local path enters a record."""
    fail = set(dev.failed_qubits)
    # the rule's phrases 1 and 2 (2026-12-22j): both lists put into one undirected form (sorted pairs) before they are
    # compared, so that [a, b] and [b, a] are the same coupler whatever the record wrote (not psf-os's working_couplers)
    failed_c = {tuple(sorted(e)) for e in dev.failed_couplers}
    work = {tuple(sorted(e)) for e in dev.couplers} - failed_c
    nbr = {}
    for a, b in work:
        nbr.setdefault(a, set()).add(b)
        nbr.setdefault(b, set()).add(a)
    triples = []
    for A in sorted(nbr):
        if A in fail:
            continue
        for B in sorted(nbr[A]):
            for C in sorted(nbr[A]):
                if B != C and B not in fail and C not in fail:
                    triples.append((B, A, C))
    triples.sort()
    ro = json.load(open(readout))
    measured = {int(q) for q in ro["qubits"]}
    low = set(ro["low_qubits"])
    avoided = set()
    for p in avoid_paths:
        avoided |= {tuple(sorted(e["qubits"])) for e in json.load(open(p))["edges"]}
    other = set()
    for o in not_on:
        other |= set(qubits_of_build(o))
    steps = [("listed", len(triples))]
    left = [t for t in triples if not (set(t) & low) and set(t) <= measured]
    steps.append(("readout: no qubit on the low list, every qubit measured", len(left)))
    left = [t for t in left if tuple(sorted(t[:2])) not in avoided and tuple(sorted(t[1:])) not in avoided]
    steps.append(("no edge on the avoid lists", len(left)))
    left = [t for t in left if not (set(t) & other)]
    steps.append(("no qubit of another build", len(left)))
    if not left:
        raise SystemExit("STOP: no triple is left by the placement rule")
    B, A, C = left[0]
    rec = dict(rule="notes/drafts_2026-12-22g/README.md", chain=[B, A, C], roles=dict(B=B, A=A, C=C),
               steps=[dict(step=s, triples=n) for s, n in steps], next_left=[list(t) for t in left[1:4]],
               readout=_rel(readout), low_qubits=sorted(low), avoid_lists=[_rel(p) for p in avoid_paths],
               avoided_edges=sorted([list(e) for e in avoided]), not_on=[os.path.relpath(os.path.abspath(o), os.path.abspath(rel_to or os.curdir)) for o in not_on],
               not_on_qubits=sorted(other))
    return [B, A, C], rec


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dev")
    ap.add_argument("--readout", required=True)
    ap.add_argument("--avoid", action="append", required=True)
    ap.add_argument("--not-on", action="append", default=[])
    a = ap.parse_args()
    chain, rec = place(S.load_dev(a.dev), a.readout, a.avoid, a.not_on)
    for s in rec["steps"]:
        print(f"  {s['step']}: {s['triples']}")
    print(f"demon_place: B, A, C = {chain}; the next ones left {rec['next_left']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
