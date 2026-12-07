"""VS その26 item 2 (parts 1, 2): read the demon circuits from qpy, no demon_night.py code used.
  python vs_demon_read.py DEMON_BUILD_DIR
For each circuit of job/circuits.qpy and runs/*.qpy: classical registers, every measure (physical qubit -> clbit),
every if_else (which clbit, which value, what it does), and which qubit plays B / A / C by the gates around it:
A gets rx and is the control of cx and cry; B is cx's target and measured mid-circuit; C is cry's target."""
import json, os, sys
from qiskit import qpy
base = sys.argv[1]

def read(qc):
    regs = [(r.name, r.size) for r in qc.cregs]
    ev, roles = [], {}
    def walk(data, inside=False):
        for ins in data:
            o = ins.operation
            q = [qc.find_bit(x).index for x in ins.qubits] if not inside else None
            if o.name == "rx": roles["A"] = q[0]; ev.append(f"rx(q{q[0]})")
            elif o.name == "cx": roles.setdefault("B", q[1]); ev.append(f"cx(q{q[0]}->q{q[1]})")
            elif o.name == "cry": roles["C"] = q[1]; ev.append(f"cry(q{q[0]}->q{q[1]})")
            elif o.name == "measure":
                ev.append(f"measure q{q[0]}->c[{qc.find_bit(ins.clbits[0]).index}]")
            elif o.name == "if_else":
                bit, val = o.condition
                body = [(i.operation.name, [o.blocks[0].find_bit(x).index for x in i.qubits]) for i in o.blocks[0].data]
                bq = [qc.find_bit(x).index for x in ins.qubits]
                body = [(n, [bq[i] for i in idx]) for n, idx in body]
                ev.append(f"if c[{qc.find_bit(bit).index}]=={int(val)}: " + ", ".join(f"{n}(q{','.join(map(str, qs))})" for n, qs in body))
                ev.append("  else-block: " + ("none" if len(o.blocks) < 2 or o.blocks[1] is None else str(len(o.blocks[1].data)) + " ops"))
            elif o.name not in ("barrier",):
                ev.append(f"{o.name}(q{','.join(map(str, q))})")
    walk(qc.data)
    return regs, ev, roles

with open(os.path.join(base, "job", "circuits.qpy"), "rb") as f:
    job = qpy.load(f)
man = json.load(open(os.path.join(base, "job", "manifest.json")))
print("job/circuits.qpy:", len(job), "circuits; manifest keys", list(man)[:8])
for qc in job:
    regs, ev, roles = read(qc)
    print(f"\n== {qc.name}  width {qc.num_qubits}  cregs {regs}  roles B=q{roles.get('B')} A=q{roles.get('A')} C=q{roles.get('C')}")
    print("   " + " | ".join(ev))
runs = os.path.join(base, "runs")
print("\nruns/*.qpy against job (same instructions?):")
for nm in sorted(f for f in os.listdir(runs) if f.endswith(".qpy")):
    with open(os.path.join(runs, nm), "rb") as f:
        r = qpy.load(f)[0]
    js = json.load(open(os.path.join(runs, nm[:-4] + ".json")))
    same = [j.name for j in job if j == r]
    print(f"   {nm}: theta/pi {js.get('theta_over_pi')} phi/pi {js.get('phi_over_pi')} ff {js.get('ff')}  equal to job circuit: {same}")
