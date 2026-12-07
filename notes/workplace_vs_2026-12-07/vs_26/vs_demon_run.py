"""VS その26 item 2 (part 3): the theta = pi/2 pair, noise-free, through join_data().get_counts() (psf-os's collect
path). qiskit-aer SamplerV2 (runs if_else; returns the same SamplerPubResult type as the device), method
matrix_product_state for the 156-qubit width, 4000 shots, seed 20261207. Prints every raw line; no demon_night.py code.
  python vs_demon_run.py DEMON_BUILD_DIR"""
import os, sys
from qiskit import qpy
from qiskit_aer.primitives import SamplerV2
runs = os.path.join(sys.argv[1], "runs")
s = SamplerV2(default_shots=4000, seed=20261207, options={"backend_options": {"method": "matrix_product_state"}})
for nm in ("demon_th1o2_ff", "demon_th1o2_rec"):
    with open(os.path.join(runs, nm + ".qpy"), "rb") as f:
        qc = qpy.load(f)[0]
    r = s.run([qc]).result()[0]
    cnt = dict(r.join_data().get_counts())
    print(f"== {nm}: data fields {list(r.data.keys())}, shots {sum(cnt.values())}, keys with a space {sum(' ' in k for k in cnt)}")
    for k, v in sorted(cnt.items(), key=lambda kv: -kv[1]):
        print(f"   {k}  {v}")
