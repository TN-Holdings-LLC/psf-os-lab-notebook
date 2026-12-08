"""VS その29 item 3: open the F and B circuits from qpy and count gates by kind (walking into control flow), plus
the qubits, measures and the CZ pairs. No arrow_night.py code.
  python vs_arrow_count.py RUNS_DIR NAME [NAME ...]"""
import os, sys
from collections import Counter
from qiskit import qpy
for nm in sys.argv[2:]:
    with open(os.path.join(sys.argv[1], nm + ".qpy"), "rb") as f:
        qc = qpy.load(f)[0]
    kinds = Counter(); pairs = Counter(); qubits = set()
    def walk(data):
        for ins in data:
            o = ins.operation
            if getattr(o, "blocks", None):
                for b in o.blocks:
                    if b is not None: walk(b.data)
                continue
            kinds[o.name] += 1
            qs = [qc.find_bit(x).index for x in ins.qubits]
            if o.name != "barrier": qubits.update(qs)
            if o.name == "cz": pairs[tuple(sorted(qs))] += 1
    walk(qc.data)
    print(f"{nm}: " + ", ".join(f"{k} {v}" for k, v in sorted(kinds.items())) +
          f"; qubits {sorted(qubits)}; cz pairs " + ", ".join(f"{a}-{b} x{n}" for (a, b), n in sorted(pairs.items())))
