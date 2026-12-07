"""Workplace VS (sono24): where psf_verify.build.checks spends its time on the bound n = 24 ring classifier
(vs_iteration_time.py's circuit and calls). cProfile, 10 calls per kind; prints the top functions by cumulative time.

  python vs_checks_profile.py PSF_ZERO_DIR KIT_DIR
"""
import cProfile
import io
import os
import pstats
import re
import sys

psf, kit = sys.argv[1:3]
sys.path[:0] = [psf, kit]
os.chdir(psf)
import vs_iteration_time as V  # noqa: E402
import psf_compile as PC  # noqa: E402
from psf_verify import build  # noqa: E402

be = V.backend_of("fake_fez")
n = 24
qc0 = V.classifier(n, 16, 1)
tpl = PC.compile_template(qc0, be.target)
bound = tpl.bind(V.classifier(n, 16, 2))
for kind in ("mirror", "twin"):
    build.checks({"c": bound}, kinds=(kind,))
    pr = cProfile.Profile()
    pr.enable()
    for _ in range(10):
        build.checks({"c": bound}, kinds=(kind,))
    pr.disable()
    st = pstats.Stats(pr)
    rows = sorted(st.stats.items(), key=lambda kv: -kv[1][3])[:22]
    print(f"===== {kind} (10 calls)")
    for (f, line, fn), (cc, nc, tt, ct, _) in rows:
        parts = re.split(r"[\/]", f)
        short = "/".join(parts[-2:]) if "site-packages" in f or "psf_verify" in f else parts[-1]
        print(f"  cum {ct:6.3f}  self {tt:6.3f}  calls {nc:8d}  {short}:{line}({fn})")
