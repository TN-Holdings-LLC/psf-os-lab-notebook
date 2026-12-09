"""Edge layers: a circuit written as layers of CZ on physical edges, each after a slice of one-qubit operations
(prototype B; home's instruction 2026-12-09 c).

Workplace Claude, 2026-12-09; author The Architect. A prototype, not adopted; no declared tool changes.

The form ("the instruction set"):
  Layered(n, layers, tail): layers is a list of Layer(oneq, cz); a layer is applied as its one-qubit operations
  (oneq: a list of (name, qubit, params) in order) and then its CZ pairs (cz: a list of (a, b), no qubit twice).
  tail: the one-qubit operations after the last CZ layer. One-qubit operations are any operation on one qubit
  (rz, sx, x, delay, measure, reset, ...); barriers carry no operation and are dropped (counted). Nothing else fits:
  an operation on two or more qubits other than CZ is reported, not converted.

from_circuit puts every operation as early as its qubits allow (ASAP on the CZ layers): a qubit that has passed t CZ
layers puts its next one-qubit operation into slice t, and a CZ on (a, b) goes to layer max(t_a, t_b). The order of
the operations on every qubit is kept, so the rebuilt circuit (to_circuit) has the same operations on every wire in
the same order, which is the same circuit (same_wires checks that, for any size; for small n the state vectors are
compared too, in the tests).

check(layered, dev, avoid) reads the form against the device record: no qubit twice in a CZ layer, every CZ on a
working coupler, no CZ on an avoided edge, no operation on a failed qubit.

  python proto/arm-isa/layers.py CIRCUITS DEV_FOLDER [--avoid AVOID.json]   (CIRCUITS as for cost.py)
"""
import argparse
import json
import os
import sys
from dataclasses import dataclass, field

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


@dataclass
class Layer:
    oneq: list = field(default_factory=list)   # [(name, qubit, params)]
    cz: list = field(default_factory=list)     # [(a, b)]


@dataclass
class Layered:
    n: int
    n_clbits: int
    layers: list
    tail: list
    dropped_barriers: int = 0
    not_fitting: list = field(default_factory=list)   # [(name, qubits)]
    meas_targets: list = field(default_factory=list)  # [(qubit, clbit)] in order, for measure


def from_circuit(qc):
    t = [0] * qc.num_qubits
    layers, tail, misfit, barriers = [], [], [], 0
    meas = []

    def layer(i):
        while len(layers) <= i:
            layers.append(Layer())
        return layers[i]

    pending = {}   # qubit -> list of one-qubit ops waiting for the qubit's next CZ (else the tail)
    for x in qc.data:
        op = x.operation
        qs = [qc.find_bit(q).index for q in x.qubits]
        if op.name == "barrier":
            barriers += 1
            continue
        if getattr(op, "blocks", None) or getattr(x, "condition", None) is not None:
            misfit.append((op.name, tuple(qs)))   # a conditional or a loop: not in the form (reported)
            continue
        if op.name == "cz" and len(qs) == 2:
            a, b = qs
            L = max(t[a], t[b])
            for q in (a, b):
                for item in pending.pop(q, []):
                    layer(t[q]).oneq.append(item)
            layer(L).cz.append((a, b))
            t[a] = t[b] = L + 1
            continue
        if len(qs) == 1:
            cl = [qc.find_bit(c).index for c in x.clbits]
            params = tuple(float(p) for p in op.params) if op.name != "delay" else (op.params[0], op.unit)
            item = (op.name, qs[0], params, tuple(cl))
            pending.setdefault(qs[0], []).append(item)
            continue
        misfit.append((op.name, tuple(qs)))
    # the one-qubit ops after a qubit's last CZ: in slice t[q] if a later layer exists, else in the tail
    for q, items in pending.items():
        for item in items:
            if t[q] < len(layers):
                layer(t[q]).oneq.append(item)
            else:
                tail.append(item)
    return Layered(qc.num_qubits, qc.num_clbits, layers, tail, barriers, misfit, meas)


def _apply(qc, item):
    name, q, params, cl = item
    if name == "measure":
        qc.measure(q, cl[0])
    elif name == "delay":
        qc.delay(params[0], q, unit=params[1])
    elif name == "reset":
        qc.reset(q)
    else:
        from qiskit.circuit.library import get_standard_gate_name_mapping
        g = get_standard_gate_name_mapping()[name]
        if params:
            g = type(g)(*params)
        qc.append(g, [q])


def to_circuit(lay):
    from qiskit import QuantumCircuit
    qc = QuantumCircuit(lay.n, lay.n_clbits)
    for L in lay.layers:
        for item in L.oneq:
            _apply(qc, item)
        for a, b in L.cz:
            qc.cz(a, b)
    for item in lay.tail:
        _apply(qc, item)
    return qc


def wires(qc, drop_barriers=True):
    """Per qubit, the sequence of (name, params, partner or clbits) of the operations on it."""
    out = [[] for _ in range(qc.num_qubits)]
    for x in qc.data:
        op = x.operation
        if drop_barriers and op.name == "barrier":
            continue
        qs = [qc.find_bit(q).index for q in x.qubits]
        cl = tuple(qc.find_bit(c).index for c in x.clbits)
        if op.name == "delay":
            par = (op.params[0], op.unit)
        else:
            par = tuple(round(float(p), 12) if isinstance(p, (int, float)) or hasattr(p, "__float__") else repr(p)
                        for p in op.params)
        for q in qs:
            out[q].append((op.name, par, tuple(sorted(qs)), cl))
    return out


def same_wires(a, b):
    return wires(a) == wires(b)


def check(lay, dev=None, avoid=()):
    """A list of problems (empty: PASS)."""
    probs = []
    for i, L in enumerate(lay.layers):
        seen = set()
        for a, b in L.cz:
            if a in seen or b in seen:
                probs.append(f"layer {i}: a qubit twice ({a}, {b})")
            seen |= {a, b}
    if lay.not_fitting:
        probs.append(f"{len(lay.not_fitting)} operations do not fit (first: {lay.not_fitting[0]})")
    if dev is not None:
        work = {tuple(sorted(e)) for e in dev.working_couplers()}
        failed = set(dev.failed_qubits)
        av = {tuple(sorted(e)) for e in avoid}
        for i, L in enumerate(lay.layers):
            for a, b in L.cz:
                e = tuple(sorted((a, b)))
                if e not in work:
                    probs.append(f"layer {i}: CZ {e} not on a working coupler")
                if e in av:
                    probs.append(f"layer {i}: CZ {e} on an avoided edge")
        used = {q for L in lay.layers for q in [x[1] for x in L.oneq] + [v for e in L.cz for v in e]}
        used |= {x[1] for x in lay.tail}
        bad = sorted(used & failed)
        if bad:
            probs.append(f"operations on failed qubits {bad[:6]}")
    return probs


def summary(lay):
    return {"cz_layers": len(lay.layers), "cz": sum(len(L.cz) for L in lay.layers),
            "oneq": sum(len(L.oneq) for L in lay.layers) + len(lay.tail),
            "barriers_dropped": lay.dropped_barriers, "not_fitting": len(lay.not_fitting)}


def main(argv=None):
    import cost
    import split1014 as S
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("circuits")
    ap.add_argument("dev")
    ap.add_argument("--avoid")
    a = ap.parse_args(argv)
    circs, _ = cost.load_circuits(a.circuits)
    dev = S.load_dev(a.dev)
    avoid = []
    if a.avoid:
        avoid = [e["qubits"] if isinstance(e, dict) else e for e in json.load(open(a.avoid)).get("edges", [])]
    fit = same = passed = 0
    misfits = {}
    layers_max = 0
    for qc in circs:
        lay = from_circuit(qc)
        layers_max = max(layers_max, len(lay.layers))
        if not lay.not_fitting:
            fit += 1
            if same_wires(qc, to_circuit(lay)):
                same += 1
        for name, _ in lay.not_fitting:
            misfits[name] = misfits.get(name, 0) + 1
        if not check(lay, dev, avoid):
            passed += 1
    n = len(circs)
    print(f"layers: {n} circuits; fit the form {fit} of {n}; rebuilt with the same wires {same} of {fit}; "
          f"check PASS {passed} of {n}; CZ layers at most {layers_max}"
          + (f"; not fitting: {misfits}" if misfits else ""))
    return 0 if fit == n == same == passed else 1


if __name__ == "__main__":
    sys.exit(main())
