"""VS 12-07c: how two classical registers line up in a counts key.
Circuit: register 'm' (1 bit, added first) gets 1, register 'c' (2 bits, added second) gets c[0]=1, c[1]=0.
Device path of psf-os (ibm.py): SamplerPubResult.join_data().get_counts(); here StatevectorSampler gives the same
SamplerPubResult type. Local path of psf-os (feedforward.run_local): Aer get_counts(0) then key.replace(' ', '')."""
from qiskit import QuantumCircuit, ClassicalRegister, QuantumRegister
from qiskit.primitives import StatevectorSampler
q = QuantumRegister(3); m = ClassicalRegister(1, "m"); c = ClassicalRegister(2, "c")
qc = QuantumCircuit(q, m, c)
qc.x(0); qc.x(1)
qc.measure(0, m[0]); qc.measure(1, c[0]); qc.measure(2, c[1])
print("cregs in order:", [(r.name, r.size) for r in qc.cregs], " m=1, c[1]c[0]=01")
r = StatevectorSampler().run([qc], shots=10).result()[0]
print("join_data().get_counts():", dict(r.join_data().get_counts()))
print("per register: m", dict(r.data.m.get_counts()), " c", dict(r.data.c.get_counts()))
try:
    from qiskit_aer import AerSimulator
    raw = AerSimulator().run(qc, shots=10).result().get_counts(0)
    print("Aer get_counts(0):", dict(raw), " after replace(' ', ''):", {k.replace(" ", ""): v for k, v in raw.items()})
except Exception as e:
    print("Aer: not run:", type(e).__name__)
