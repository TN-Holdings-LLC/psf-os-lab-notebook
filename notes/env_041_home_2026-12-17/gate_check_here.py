# Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17). Usage: python gate_check_here.py <notebook checkout> [run name]; PYTHONPATH must hold psf-os and the notebook.
# Run reproduce.gate_check for the four run2d results in the current interpreter (writes only to a temp dir).
import importlib.util, sys, qiskit, numpy
nb = sys.argv[1]
spec = importlib.util.spec_from_file_location("reproduce", f"{nb}/reproduce.py")
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)
print("qiskit", qiskit.__version__, "numpy", numpy.__version__)
for name in R.REBUILD:
    print(name, R.gate_check(name)[1])
