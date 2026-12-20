"""Shared parts of home VS's second hand for the nights (2026-12-17).

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-17)

What lives here (the same for every night): taking bundles into the private notebook clone, comparing the PC's night
folder with the notebook's results folder (.qpy.gz opened), reading a job (manifest, raw_counts, the sent circuits)
with the bit order checked against the runs' `measured`, the small readout job's shares, and the last comparison
(largest differences and words). What stays in each night's file: the exact answers and the word rules.

It never imports the record's tools (gpu/ scoring tools, psf-os, psf-verify); qiskit is used only to read QPY files.
"""
import filecmp
import gzip
import json
import os
import shutil
import subprocess
import tempfile


def load(path):
    with open(path) as f:
        return json.load(f)


def bit(bits, clbit):
    """The value of one classical bit; the rightmost character of a count key is clbit 0."""
    return int(bits[len(bits) - 1 - clbit])


# ---------- bundles and the folder comparison ----------

def take_bundles(nb, bundles, target):
    """Fetch each bundle's main into its own ref of the private clone `nb`, then check out `target`.
    Returns the short commit checked out. Never touches any other clone."""
    for i, b in enumerate(bundles):
        subprocess.run(["git", "-C", nb, "bundle", "verify", "-q", b], check=True, capture_output=True)
        subprocess.run(["git", "-C", nb, "fetch", "-q", b, f"+refs/heads/main:refs/remotes/sh_{i}/main"], check=True)
    subprocess.run(["git", "-C", nb, "checkout", "-q", target], check=True)
    return subprocess.run(["git", "-C", nb, "rev-parse", "--short=8", "HEAD"], check=True, capture_output=True,
                          text=True).stdout.strip()


def _files(root):
    return sorted(os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/")
                  for d, _, fs in os.walk(root) for f in fs)


def compare_folders(pc_dir, nb_dir, expected_only_nb):
    """The PC's night folder against the notebook's results folder; the notebook's .qpy.gz are opened first."""
    with tempfile.TemporaryDirectory() as t:
        nb = os.path.join(t, "nb")
        shutil.copytree(nb_dir, nb)
        for f in _files(nb):
            if f.endswith(".qpy.gz"):
                src = os.path.join(nb, f)
                with gzip.open(src, "rb") as a, open(src[:-3], "wb") as b:
                    shutil.copyfileobj(a, b)
                os.remove(src)
        pc, nbf = set(_files(pc_dir)), set(_files(nb))
        common = sorted(pc & nbf)
        differing = [f for f in common if not filecmp.cmp(os.path.join(pc_dir, f), os.path.join(nb, f), shallow=False)]
    only_nb, only_pc = sorted(nbf - pc), sorted(pc - nbf)
    # a second hand already committed beside the record (second_hand/) is listed apart, not counted as a difference
    second = [f for f in only_nb if f.startswith("second_hand/")]
    only_nb = [f for f in only_nb if not f.startswith("second_hand/")]
    return dict(common=len(common), differing=differing, only_notebook=only_nb, only_pc=only_pc,
                notebook_second_hand=second,
                as_expected=not differing and not only_pc and only_nb == sorted(expected_only_nb))


# ---------- a job: manifest, raw_counts, circuits, bit order ----------

def measure_order(qc):
    """The physical qubit measured into each classical bit, in bit order."""
    meas = {qc.find_bit(i.clbits[0]).index: qc.find_bit(i.qubits[0]).index
            for i in qc.data if i.operation.name == "measure"}
    return [meas[c] for c in sorted(meas)]


def read_job(night, sub):
    """The sent job of `night/sub`, in pub order: dicts with pub, name, run (the runs/ record), counts and qc.
    Each item's `bit_order_ok` says whether the circuit's measurements follow the run's `measured`."""
    from qiskit import qpy
    man = load(os.path.join(night, sub, "job", "manifest.json"))
    raw = load(os.path.join(night, sub, "job", "raw_counts.json"))
    cells = {c["cell"]: c["name"] for c in man["cells"]}
    rows = {r["pub"]: r["counts"] for r in raw["rows"]}
    with open(os.path.join(night, sub, "job", "circuits.qpy"), "rb") as f:
        circs = qpy.load(f)
    items = []
    for pub, pc in enumerate(man["pubs"]):
        name = cells[pc["cell"]]
        run = load(os.path.join(night, sub, "runs", f"{name}.json"))
        qc = circs[pub]
        items.append(dict(pub=pub, name=name, run=run, counts=rows[pub], qc=qc,
                          bit_order_ok=measure_order(qc) == run["measured"]))
    return man, items


# ---------- the small readout job ----------

def readout_shares(night):
    """{qubit (str): {"p0_given_0": ..., "p1_given_1": ...}} from pre/job and pre/runs."""
    import numpy as np
    pman = load(os.path.join(night, "pre", "job", "manifest.json"))
    praw = load(os.path.join(night, "pre", "job", "raw_counts.json"))
    pcells = {c["cell"]: c["name"] for c in pman["cells"]}
    prow = {r["pub"]: r["counts"] for r in praw["rows"]}
    share = {}
    for pub, pc in enumerate(pman["pubs"]):
        run = load(os.path.join(night, "pre", "runs", f"{pcells[pc['cell']]}.json"))
        want = 0 if run["role"] == "readout0" else 1
        meas = run["measured"]
        tot = sum(prow[pub].values())
        hit = np.zeros(len(meas))
        for bits, n in prow[pub].items():
            L = len(bits)
            hit += n * np.array([int(bits[L - 1 - j]) == want for j in range(len(meas))])
        for j, q in enumerate(meas):
            share.setdefault(str(q), {})[f"p{want}_given_{want}"] = float(hit[j] / tot)
    return share


def below(share, line=0.9):
    """Qubits whose smaller share (P(0|0) or P(1|1)) is below `line`, as sorted ints; other keys (se) are ignored."""
    return sorted(int(q) for q, v in share.items() if min(v["p0_given_0"], v["p1_given_1"]) < line)


# ---------- the last comparison ----------

class Compare:
    """Largest absolute differences by key, and words side by side."""

    def __init__(self):
        self.diff, self.words = {}, []

    def note(self, key, a, b):
        self.diff[key] = max(self.diff.get(key, 0.0), abs(float(a) - float(b)))

    def word(self, item, mine, record, same=None):
        self.words.append(dict(item=item, mine=mine, record=record, same=(mine == record) if same is None else same))

    def lines(self, w_item, w_word):
        L = ["largest difference, mine vs record:"] + [f"  {k:34s} {v:.2e}" for k, v in self.diff.items()]
        L += ["words:"] + [f"  {w['item']:{w_item}s} mine {w['mine']:{w_word}s} record {w['record']:{w_word}s} "
                           f"{'same' if w['same'] else 'DIFFERENT'}" for w in self.words]
        return L


def write_out(out_dir, stem, obj, lines):
    """stem.json and stem.txt (or stem_out.txt when given as such) in out_dir; returns the text."""
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, stem[0]), "w") as f:
        json.dump(obj, f, indent=1)
    txt = "\n".join(lines)
    with open(os.path.join(out_dir, stem[1]), "w") as f:
        f.write(txt + "\n")
    return txt
