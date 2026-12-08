"""VS その31 item 2: the W rule of prereg/drafts-2026-12-08b/avoid_pays.md rebuilt (no avoid_pays.py code), and the
G chains of the tool's placement.json checked, from placement.json and from the job's qpy.
  python vs_avoid_pays.py DEVICE_JSON AVOID_EDGES_JSON REASONS PAYS_OUT_DIR
Device: couplers (undirected), failed_couplers, failed_qubits only. Listed = avoid_edges.json edges with a reason in
REASONS (comma separated). W: every chain s..s+11 whose 11 bonds (i, i+1) are working couplers between working qubits,
ranked by listed bonds (most first, then lowest s); taken in order, skipping a chain that shares a qubit with one
taken, only with at least 2 listed bonds, up to 3."""
import json, os, sys
from qiskit import qpy
dev = json.load(open(sys.argv[1])); av = json.load(open(sys.argv[2])); reasons = set(sys.argv[3].split(",")); out = sys.argv[4]
und = lambda e: tuple(sorted(e))
fq = set(dev["failed_qubits"]); fc = {und(e) for e in dev["failed_couplers"]}
work = {und(e) for e in dev["couplers"]} - fc
work = {e for e in work if e[0] not in fq and e[1] not in fq}
listed = {und(e["qubits"]) for e in av["edges"] if set(e["reasons"]) & reasons}
lowq = set(av.get("low_qubits", []))
print(f"device: {dev['num_qubits']} qubits, {len(dev['couplers'])} couplers listed, failed qubits {sorted(fq)}, failed couplers {sorted(fc)}")
print(f"listed edges with reasons {sorted(reasons)}: {len(listed)}")
cands = []
for s in range(dev["num_qubits"] - 11):
    bonds = [(i, i + 1) for i in range(s, s + 11)]
    if all(b in work for b in bonds):
        cands.append((-sum(b in listed for b in bonds), s, [b for b in bonds if b in listed]))
cands.sort()
print(f"consecutive 12-chains on working couplers: {len(cands)}; top 8 by listed bonds: " +
      ", ".join(f"{s}..{s + 11} ({-n})" for n, s, _ in cands[:8]))
W, used = [], set()
for n, s, lb in cands:
    if -n < 2 or len(W) == 3: break
    q = set(range(s, s + 12))
    if q & used: continue
    W.append((s, -n, lb)); used |= q
print("W (mine): " + "; ".join(f"{s}..{s + 11} ({n} listed: " + ", ".join(f"{a}-{b}" for a, b in lb) + ")" for s, n, lb in W))
pl = json.load(open(os.path.join(out, "placement.json")))["chains"]
tw = [(pl[k]["chain"][0], len(pl[k]["listed_bonds"])) for k in ("W0", "W1", "W2")]
print(f"W (placement.json): " + ", ".join(f"{s}.. ({n})" for s, n in tw) + f"; same as mine: {tw == [(s, n) for s, n, _ in W]}")
print("G (placement.json):")
gq = []
for k in ("G0", "G1", "G2"):
    ch = pl[k]["chain"]; bonds = [und((ch[i], ch[i + 1])) for i in range(len(ch) - 1)]
    print(f"   {k}: {ch[0]}.. {len(ch)} qubits, distinct {len(set(ch)) == len(ch)}; bonds on working couplers "
          f"{sum(b in work for b in bonds)}/11; listed bonds {[b for b in bonds if b in listed] or 'none'}; "
          f"low qubits (reason c) on it {sorted(set(ch) & lowq) or 'none'}")
    gq.append(set(ch))
print(f"   shared qubits between G chains: G0-G1 {sorted(gq[0] & gq[1]) or 'none'}, G0-G2 {sorted(gq[0] & gq[2]) or 'none'}, "
      f"G1-G2 {sorted(gq[1] & gq[2]) or 'none'}")
with open(os.path.join(out, "job", "circuits.qpy"), "rb") as f:
    cs = qpy.load(f)
allp = set()
for qc in cs:
    for ins in qc.data:
        if ins.operation.name == "cz":
            allp.add(und([qc.find_bit(x).index for x in ins.qubits]))
gb = {und((c[i], c[i + 1])) for c in (pl[k]["chain"] for k in ("G0", "G1", "G2")) for i in range(11)}
wb = {(i, i + 1) for s, _, _ in W for i in range(s, s + 11)}
print(f"job qpy: {len(cs)} circuits; CZ pairs {len(allp)}; pairs outside the G and W chains' bonds {sorted(allp - gb - wb) or 'none'}; "
      f"listed pairs among G bonds {sorted(gb & listed) or 'none'}; listed pairs used in all {len(allp & listed)} (all from W: {allp & listed <= wb})")
