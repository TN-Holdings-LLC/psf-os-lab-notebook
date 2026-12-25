"""Keep the logical circuits (before compilation) beside a build's compiled ones (2026-12-25, fix 4 of 4 after the demon
night; notes/drafts_2026-12-24/tool_fixes_after_demon.md, item 4).

write(out, items): items [(name, circuit)]; writes OUT/logical/<name>.qpy and OUT/logical/SHA256SUMS (one line per
file, "sha256  name.qpy", sorted by name). Never in OUT/runs/: psf-os's job.assemble and reproduce.py's gate check read
runs/*.qpy, and nothing there changes. Read by no scorer.
Author: The Architect (workplace, 2026-12-25).
"""
import hashlib
import os


def write(out, items):
    from qiskit import qpy
    if not items:
        return []
    d = os.path.join(out, "logical")
    os.makedirs(d, exist_ok=True)
    lines = []
    for name, qc in sorted(items, key=lambda x: x[0]):
        f = os.path.join(d, name + ".qpy")
        with open(f, "wb") as fh:
            qpy.dump([qc], fh)
        lines.append(f"{hashlib.sha256(open(f, 'rb').read()).hexdigest()}  {name}.qpy")
    with open(os.path.join(d, "SHA256SUMS"), "w", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return [x[0] for x in items]
