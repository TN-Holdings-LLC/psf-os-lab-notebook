"""VS その30 item 2: read the rebuilt placements from qpy, no tool code. For every circuit of OUT/job/circuits.qpy
(walking into if_else blocks): the qubit pairs every two-qubit gate acts on, the qubits touched and measured; then
whether any pair is on my avoid list (my_avoid_edges.json from vs_avoid_edges.py).
  python vs_placement_read.py MY_AVOID_JSON OUT_DIR [OUT_DIR ...]"""
import json, os, sys
from collections import Counter
from qiskit import qpy
mine = {tuple(sorted(e)) for e in json.load(open(sys.argv[1]))["union"]}
print(f"my avoid list: {len(mine)} edges")
for out in sys.argv[2:]:
    with open(os.path.join(out, "job", "circuits.qpy"), "rb") as f:
        cs = qpy.load(f)
    allpairs = Counter(); touched = set(); measured = set(); kinds = Counter()
    for qc in cs:
        pairs = Counter()
        def walk(data, qmap):
            for ins in data:
                o = ins.operation
                qs = [qmap[ins.qubits.index(x)] if False else qmap(x) for x in ins.qubits]
                if o.name == "barrier":
                    continue
                if getattr(o, "blocks", None):
                    for b in o.blocks:
                        if b is None:
                            continue
                        outer = list(ins.qubits)
                        walk(b.data, lambda x, b=b, outer=outer: qc.find_bit(outer[b.find_bit(x).index]).index)
                    continue
                touched.update(qs)
                if o.name == "measure":
                    measured.update(qs)
                if len(qs) == 2:
                    kinds[o.name] += 1
                    pairs[tuple(sorted(qs))] += 1
        walk(qc.data, lambda x: qc.find_bit(x).index)
        allpairs.update(pairs)
        print(f"  {qc.name}: two-qubit gates {sum(pairs.values())} on pairs " +
              ", ".join(f"{a}-{b} x{n}" for (a, b), n in sorted(pairs.items())))
    hit = sorted(set(allpairs) & mine)
    print(f"== {os.path.basename(out)}: {len(cs)} circuits; two-qubit gate kinds {dict(kinds)}; pairs used " +
          ", ".join(f"{a}-{b}" for a, b in sorted(allpairs)))
    print(f"   qubits touched {sorted(touched)}; measured {sorted(measured)}")
    print(f"   pairs on my avoid list: {hit if hit else 'none'}")
