"""Priority 3 prototypes (items 11 to 14; conditions in README.md, committed before this was run). psf-os is read, not
changed."""
from __future__ import annotations

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))


# ---- 11: R5's two kinds of stop, told apart by type
class BoundExceeded(ValueError):
    """R5's simulation is over one of its bounds: the circuit is left unparked (the build record says why)."""


class Unsupported(ValueError):
    """R5's simulation cannot take this circuit at all (for example a measurement inside a conditional block)."""


def simulate(qc, stops=()):
    """psf_os.footprint._simulate, with its ValueError raised as BoundExceeded or Unsupported."""
    from psf_os import footprint as F
    try:
        return F._simulate(qc, stops)
    except ValueError as e:
        msg = str(e)
        if "above" in msg:
            raise BoundExceeded(msg) from e
        raise Unsupported(msg) from e


# ---- 12: the edge-layer check with each circuit's own listed edges
def cost_per_circuit(job_dir, runs_dir):
    """psf_os.cost.circuit_row per circuit with avoid = that circuit's own record's 'listed' (empty when none)."""
    from psf_os import cost as C
    circuits, dev, shots = C.load_job(job_dir)
    man = json.load(open(os.path.join(job_dir, "manifest.json")))
    names = [man["cells"][p["cell"]]["name"] for p in man["pubs"]]
    rows = []
    for qc, nm in zip(circuits, names):
        rec = json.load(open(os.path.join(runs_dir, nm + ".json")))
        avoid = [tuple(e) for e in rec.get("listed", [])]
        r = C.circuit_row(qc, dev, avoid=avoid)
        rows.append(dict(name=nm, layers=r["layers"], problems=r["problems"], listed=len(avoid)))
    return rows


# ---- 13: the least CZ of a two-qubit block (KAK, Qiskit's Weyl decomposition), beside the CZ as written
def min_cz(block):
    """block: a two-qubit QuantumCircuit or a 4 x 4 unitary. The least number of CZ any circuit for it needs."""
    from qiskit.circuit.library import CZGate
    from qiskit.quantum_info import Operator
    from qiskit.synthesis import TwoQubitBasisDecomposer
    u = Operator(block).data
    return int(TwoQubitBasisDecomposer(CZGate()).num_basis_gates(u))


# ---- 14: paths as the notebook records them
def where(p, root=ROOT):
    """Notebook-relative inside the notebook, else OUT/<name>; never absolute."""
    ap = os.path.abspath(p if os.path.isabs(p) else os.path.join(root, p))
    return os.path.relpath(ap, root) if ap.startswith(root + os.sep) else "OUT/" + os.path.basename(ap.rstrip(os.sep))


if __name__ == "__main__":
    sys.exit(0)
