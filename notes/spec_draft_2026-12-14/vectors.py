"""Small hand-made inputs and their answers, checked against the reference implementation (spec draft of 2026-12-14).

Each case states an input small enough to work by hand, the answer the draft specification (spec.md) gives, and the
answer of the reference implementation (psf-os 0.4.1 and the notebook's tools). A case passes when the two agree. No
device, no counts from a device: the counts below are made up so that the arithmetic is exact (never a result).

usage (from the notebook's root, with psf-os 0.4.1 and qiskit on the path):
    python notes/spec_draft_2026-12-14/vectors.py [DEVICE_RECORD]
DEVICE_RECORD defaults to results/edge-repeat-F-2026-12-12/fetch_in/ibm_fez/dev (only its couplers, failed marks and
instruction lengths are read). Author: The Architect (workplace, 2026-12-14; home's instruction of 2026-12-14 b).
"""
import json
import math
import os
import shutil
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, "gpu"))
sys.path.insert(0, os.path.join(ROOT, "tools"))

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister  # noqa: E402

import split1014 as S  # noqa: E402  (read only)

RESULTS = []


def case(rule, name, want, got):
    ok = want == got if not isinstance(want, float) else abs(want - got) < 1e-12
    RESULTS.append((rule, name, ok))
    print(f"{'PASS' if ok else 'FAIL'}  {rule:3s} {name}: spec {want!r}, reference {got!r}")


def refused(fn):
    try:
        fn()
    except (ValueError, RuntimeError) as e:
        return type(e).__name__
    return "not refused"


# ------------------------------------------------------------------------------------------------ fake job folders
def job_folder(base, name_counts, records):
    """A folder with job/manifest.json, job/raw_counts.json and runs/<name>.json, the shape the readers expect."""
    os.makedirs(os.path.join(base, "job"))
    os.makedirs(os.path.join(base, "runs"))
    names = sorted(name_counts)
    man = dict(cells=[dict(cell=i, name=n) for i, n in enumerate(names)],
               pubs=[dict(cell=i, point=0) for i in range(len(names))])
    json.dump(man, open(os.path.join(base, "job", "manifest.json"), "w"))
    json.dump(dict(rows=[dict(pub=i, counts=name_counts[n]) for i, n in enumerate(names)]),
              open(os.path.join(base, "job", "raw_counts.json"), "w"))
    for n in names:
        json.dump(records[n], open(os.path.join(base, "runs", n + ".json"), "w"))


def counts_with_ones(measured, ones, shots):
    """Counts whose marginal on measured[j] has exactly ones[j] shots reading 1 (shot s reads 1 on qubit j when
    s < ones[j]); rightmost character = classical bit 0."""
    c = {}
    for s in range(shots):
        key = "".join("1" if s < ones[j] else "0" for j in reversed(range(len(measured))))
        c[key] = c.get(key, 0) + 1
    return c


def main(dev_path):
    from psf_os import cost as C
    from psf_os import footprint as F
    from psf_os import job as J
    from psf_os import layers as Ly

    dev = S.load_dev(dev_path)
    tmp = tempfile.mkdtemp(prefix="spec_vectors_")
    try:
        # R1 time grid ---------------------------------------------------------------------------------------------
        dt = 4e-9
        qc = QuantumCircuit(1)
        qc.delay(1, 0, unit="us")
        out = J.delays_to_dt([qc], dt)[0]
        case("R1", "1 us at dt 4e-9 s becomes 250 dt", (250, "dt"),
             (int(out.data[0].operation.duration), out.data[0].operation.unit))
        qc = QuantumCircuit(1)
        qc.delay(1.001, 0, unit="ns")
        case("R1", "1.001 ns is not a whole number of dt: refused", "ValueError",
             refused(lambda: J.delays_to_dt([qc], dt)))
        qc = QuantumCircuit(1)
        qc.delay(1, 0, unit="us")
        case("R1", "a delay in a unit of time without dt: refused", "ValueError",
             refused(lambda: J.delays_to_dt([qc], None)))
        con = dict(constraints=dict(granularity=16, pulse_alignment=1, min_length=64))
        cs = []
        for d in (32, 72, 128, 0):
            c = QuantumCircuit(1)
            c.delay(d, 0, unit="dt")
            cs.append(c)
        case("R1", "granularity 16, min 64: 32 (below min) and 72 (not a multiple) off the grid, 128 and 0 on it",
             [0, 1], [p["pub"] for p in J.delay_grid_problems(cs, con)])
        case("R1", "no constraints in the record: nothing checked", [], J.delay_grid_problems(cs, None))
        c = QuantumCircuit(2)
        c.delay(10000, 0, unit="dt")
        c.delay(15001, 0, unit="dt")
        c.delay(20000, 1, unit="dt")
        rec = J.delay_record([c], dt)[0]
        case("R1", "a circuit's delay is the longest sum on one qubit: 25001 dt = 100.004 us",
             (25001, 100.004), (rec["dt"], rec["us"]))
        case("R1", "100.004 us is over the 100 us limit", True, rec["us"] > J.DELAY_LIMIT_US)

        # R2 CZ count and cost -------------------------------------------------------------------------------------
        c = QuantumCircuit(3, name="two_cz")
        c.cz(0, 1)
        c.cz(1, 2)
        row = C.circuit_row(c, dev, r=(0.99, 0.999))
        case("R2", "CZ on (0,1) and (1,2): 2 CZ, 2 edges, most on one qubit 2 (qubit 1)", (2, [(0, 1), (1, 2)], 2),
             (row["cz"], row["edges"], row["cz_one_qubit"]))
        case("R2", "whole circuit retention at r = 0.99 is 0.99^4", 0.99 ** 4, row["whole"][0])
        case("R2", "one qubit's retention at r = 0.99 is 0.99^2", 0.99 ** 2, row["one_qubit"][0])
        case("R2", "seconds for 2 circuits x 1000 shots: 2.6 + 2.69e-4 x 2000 = 3.138", 2.6 + 2.69e-4 * 2000,
             C.seconds_formula(2, 1000))
        case("R2", "with 1e-5 s of delays per shot: + 1000 x 1e-5", 2.6 + 2.69e-4 * 2000 + 1000 * 1e-5,
             C.seconds_formula(2, 1000, 1e-5))
        qr, cr = QuantumRegister(2), ClassicalRegister(1)
        c = QuantumCircuit(qr, cr, name="branch")
        c.measure(0, 0)
        with c.if_test((cr, 1)) as else_:
            c.cz(0, 1)
        with else_:
            c.cz(0, 1)
            c.cz(0, 1)
        row = C.circuit_row(c, dev)
        case("R2", "CZ in both branches counted as if both ran: 3, marked an upper bound", (3, True),
             (row["cz"], row["cz_upper_bound"]))

        # R3 edge layers -------------------------------------------------------------------------------------------
        c = QuantumCircuit(3)
        c.sx(0)
        c.cz(0, 1)
        c.x(2)
        c.cz(1, 2)
        c.measure_all()
        lay = Ly.from_circuit(c)
        case("R3", "sx0 cz01 x2 cz12, then measure all: layer 0 = [sx 0, x 2] then cz(0,1); layer 1 = [measure 0] "
             "then cz(1,2) (qubit 0 is free after layer 0); tail = measure 1, measure 2; the barrier dropped",
             (((["sx", "x"], [(0, 1)]), (["measure"], [(1, 2)])), [("measure", 1), ("measure", 2)], 1),
             (tuple(([it[0] for it in L.oneq], L.cz) for L in lay.layers),
              [(it[0], it[1]) for it in lay.tail], lay.dropped_barriers))
        case("R3", "the layers give back the same wires", True, Ly.same_wires(c, Ly.to_circuit(lay)))
        case("R3", "on the device record: PASS", "PASS", Ly.check(lay, dev)["result"])
        case("R3", "with (0,1) avoided: FAIL", "FAIL", Ly.check(lay, dev, [(0, 1)])["result"])
        c = QuantumCircuit(3)
        c.cz(0, 2)
        case("R3", "CZ on (0,2), not a coupler: FAIL", "FAIL", Ly.check(Ly.from_circuit(c), dev)["result"])
        f = sorted(dev.failed_qubits)[0]
        c = QuantumCircuit(dev.num_qubits)
        c.x(f)
        case("R3", f"an x on the failed qubit {f}: FAIL", "FAIL", Ly.check(Ly.from_circuit(c), dev)["result"])
        c = QuantumCircuit(3)
        c.cx(0, 1)
        case("R3", "a two-qubit gate other than CZ does not fit: FAIL", "FAIL",
             Ly.check(Ly.from_circuit(c), dev)["result"])
        qr, cr = QuantumRegister(2), ClassicalRegister(1)
        c = QuantumCircuit(qr, cr)
        c.measure(0, 0)
        with c.if_test((cr, 1)):
            c.x(1)
        case("R3", "a conditional: outside the form (not a failure)", Ly.OUTSIDE,
             Ly.check(Ly.from_circuit(c), dev)["result"])

        # R4 edge words, avoid rules (a)(b)(c) ---------------------------------------------------------------------
        import edge_scan as E
        import avoid_edges as A
        import avoid_edges_v2 as V2
        meas, shots = [0, 1, 3, 4], 1000
        recs = {"g_k00": dict(k=0, edges=[[0, 1], [3, 4]], measured=meas),
                "g_k16": dict(k=16, edges=[[0, 1], [3, 4]], measured=meas)}
        cnts = {"g_k00": counts_with_ones(meas, [0, 0, 0, 0], shots),
                "g_k16": counts_with_ones(meas, [100, 100, 750, 750], shots)}
        scan = os.path.join(tmp, "scan")
        job_folder(scan, cnts, recs)

        class NS:
            out = scan
        E.cmd_score(NS)
        sc = json.load(open(os.path.join(scan, "score.json")))
        rw = {r["edge"]: r for r in sc["rows"]}
        se01 = math.sqrt(2 * (1 - 0.64) / shots) / 2
        se34 = math.sqrt(2 * (1 - 0.25) / shots) / 2
        case("R4", "edge 0-1: <Z> 1 at k = 0 and 0.8 at K on both ends: d 0.2, SE as spec, FALLS WITH CZ",
             (0.2, round(se01, 4), "FALLS WITH CZ", False),
             (rw["0-1"]["d"], rw["0-1"]["se"], rw["0-1"]["word"], rw["0-1"]["negative_at_kmax"]))
        case("R4", "edge 3-4: <Z> -0.5 at K: d 1.5, FALLS WITH CZ and NEGATIVE AT K",
             (1.5, round(se34, 4), "FALLS WITH CZ", True),
             (rw["3-4"]["d"], rw["3-4"]["se"], rw["3-4"]["word"], rw["3-4"]["negative_at_kmax"]))
        out = os.path.join(tmp, "avoid.json")
        A.main(scan, out, 0.5, 0.5)
        d = json.load(open(out))
        case("R4", "share 0.5 of 2 edges: (b) takes round(1.0) = 1, the larger d (3-4); (a) 3-4; no (c)",
             [("3-4", ["a", "b"])], [(i["edge"], i["reasons"]) for i in d["edges"]])
        A.main(scan, out, 0.25, 0.5)
        d = json.load(open(out))
        case("R4", "share 0.25 of 2 edges: round(0.5) = 0 (half to even), so (b) takes none", 0, d["counts"]["b"])
        A.main(scan, out, 0.5, 1.01)
        d = json.load(open(out))
        case("R4", "z0 below 1.01: every qubit low, so every scored edge gets (c)", ["0-1", "3-4"],
             [i["edge"] for i in d["edges"] if "c" in i["reasons"]])

        # R4 readout rule (e) --------------------------------------------------------------------------------------
        ro = os.path.join(tmp, "ro")
        m2 = [5, 6]
        job_folder(ro, {"r0": counts_with_ones(m2, [50, 200], 1000), "r1": counts_with_ones(m2, [970, 990], 1000)},
                   {"r0": dict(role="readout0", measured=m2), "r1": dict(role="readout1", measured=m2)})
        sh = V2.readout_shares([ro])
        case("R4", "readout shares: q5 P(0|0) 0.95, P(1|1) 0.97; q6 0.80, 0.99", (0.95, 0.97, 0.8, 0.99),
             (sh[5]["p0_given_0"], sh[5]["p1_given_1"], sh[6]["p0_given_0"], sh[6]["p1_given_1"]))
        low = sorted(q for q, v in sh.items() if min(x for x in (v["p0_given_0"], v["p1_given_1"]) if x is not None) < 0.90)
        case("R4", "(e) at 0.90: the smaller share of q6 is 0.80, so q6 is low; q5 is not", [6], low)

        # R5 waiting in |0> ----------------------------------------------------------------------------------------
        qr, cr = QuantumRegister(3), ClassicalRegister(3)
        c = QuantumCircuit(qr, cr)
        c.x(0)
        c.h(1)
        c.measure(1, 1)
        with c.if_test((cr[1], 1)):
            c.x(2)
        c.measure(0, 0)
        c.measure(2, 2)
        _, info = F.park_waits(c)
        case("R5", "q0 in |1> in every branch while q1 is read: parked (X before the wait, X after)",
             [[0]], [p["qubits"] for p in info["parked"]])
        qr, cr = QuantumRegister(3), ClassicalRegister(3)
        c = QuantumCircuit(qr, cr)
        c.ry(2 * math.asin(math.sqrt(0.7)), 0)
        c.h(1)
        c.measure(1, 1)
        with c.if_test((cr[1], 1)):
            c.x(2)
        c.measure(0, 0)
        c.measure(2, 2)
        case("R5", "q0 with P(|1>) 0.7: not parked by the |1>-in-every-branch rule", [],
             [p["qubits"] for p in F.park_waits(c)[1]["parked"]])
        case("R5", "q0 with P(|1>) 0.7: parked by the likely-value rule (threshold 0.5)", [[0]],
             [p["qubits"] for p in F.park_likely(c)[1]["parked"]])
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    n_ok = sum(ok for _, _, ok in RESULTS)
    print(f"vectors: {n_ok} of {len(RESULTS)} agree")
    return 0 if n_ok == len(RESULTS) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1] if len(sys.argv) > 1 else
                  os.path.join(ROOT, "results/edge-repeat-F-2026-12-12/fetch_in/ibm_fez/dev")))
