import sys, importlib.util
from qiskit import QuantumCircuit
def load(g):
    sys.path.insert(0, g)
    spec = importlib.util.spec_from_file_location("hc_" + g[-3:], g + "/hyp_common.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    sys.path.pop(0); return m
o, n = load(sys.argv[1]), load(sys.argv[2])
dev = o.S.load_dev(sys.argv[3])
qc = QuantumCircuit(dev.num_qubits); qc.cz(32, 33)
for name, m in (("unpatched", o), ("patched", n)):
    print(name, m.common_checks(qc, dev, [32, 33], 1)["qubits"])
