"""Print the OpenBLAS kernel numpy uses on this machine (OpenBLAS picks it at run time from the CPU; OPENBLAS_CORETYPE
overrides it). Author The Architect (workplace, 2026-12-18). Usage: python notes/home_desk_diff_2026-12-18/corename.py"""
import ctypes
import glob
import os

import numpy

found = False
for lib in glob.glob(os.path.join(os.path.dirname(numpy.__file__), "..", "numpy.libs", "*openblas*")):
    L = ctypes.CDLL(lib)
    for fn in ("scipy_openblas_get_corename64_", "scipy_openblas_get_corename", "openblas_get_corename"):
        if hasattr(L, fn):
            f = getattr(L, fn)
            f.restype = ctypes.c_char_p
            print(f"numpy {numpy.__version__}: OpenBLAS kernel {f().decode()} (OPENBLAS_CORETYPE="
                  f"{os.environ.get('OPENBLAS_CORETYPE', '')!r})")
            found = True
            break
if not found:
    print("no bundled OpenBLAS found beside numpy")
