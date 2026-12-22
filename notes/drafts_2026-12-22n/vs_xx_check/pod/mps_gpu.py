"""MPS of the compiled blocks on a GPU (torch, complex128); the per-qubit <Z>. No fermion assumption.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-22)
Truncation: after each block, keep the smallest number of singular values whose left-out weight is <= tol (and at
most chimax). The singular values come from the eigen-decomposition of theta theta^dagger (or theta^dagger theta).
Usage: python mps_gpu.py <blocks.npz> <tol> <chimax> <out.json>
"""
import json
import sys
import time

import numpy as np
import torch

dev = torch.device("cuda")
dt = torch.complex128
d = np.load(sys.argv[1])
tol, chimax = float(sys.argv[2]), int(sys.argv[3])
pos, us = d["i"], d["u"]
n = int(pos.max()) + 2
A = [torch.tensor([1, 0], dtype=dt, device=dev).reshape(1, 2, 1) for _ in range(n)]
c, chi, disc, t0 = 0, 1, 0.0, time.time()


def move(c, t):
    while c < t:
        l, p, r = A[c].shape
        q, rm = torch.linalg.qr(A[c].reshape(l * p, r))
        A[c] = q.reshape(l, p, -1)
        A[c + 1] = torch.tensordot(rm, A[c + 1], dims=1)
        c += 1
    while c > t:
        l, p, r = A[c].shape
        q, rm = torch.linalg.qr(A[c].reshape(l, p * r).mT)
        A[c] = q.mT.reshape(-1, p, r)
        A[c - 1] = torch.tensordot(A[c - 1], rm.mT, dims=1)
        c -= 1
    return c


for k, (i, u) in enumerate(zip(pos, us)):
    i = int(i)
    if k % 16 == 0:
        print(f"block {k}/{len(pos)} chi {chi} disc {disc:.2e} {time.time() - t0:.0f} s", flush=True)
    c = move(c, i)
    g = torch.tensor(u, dtype=dt, device=dev).reshape(2, 2, 2, 2)
    th = torch.tensordot(A[i], A[i + 1], dims=1)                 # l, s, t, r
    A[i] = A[i + 1] = None
    th = torch.einsum("abst,lstr->labr", g, th)
    l, _, _, r = th.shape
    m = th.reshape(l * 2, 2 * r)
    if m.shape[0] <= m.shape[1]:
        w, v = torch.linalg.eigh(m @ m.mH)
        w, v = w.flip(0).clamp(min=0), v.flip(1)
        tot = w.sum()
        tail = (tot - torch.cumsum(w, 0)) / tot          # weight left out when keeping k + 1
        keep = int(min(chimax, int((tail > tol).sum()) + 1))
        disc += float(tail[keep - 1])
        left = v[:, :keep]
        right = left.mH @ m                            # = S V^dagger
    else:
        w, v = torch.linalg.eigh(m.mH @ m)
        w, v = w.flip(0).clamp(min=0), v.flip(1)
        tot = w.sum()
        tail = (tot - torch.cumsum(w, 0)) / tot
        keep = int(min(chimax, int((tail > tol).sum()) + 1))
        disc += float(tail[keep - 1])
        rv = v[:, :keep]
        left = m @ rv                                  # = U S, then orthonormalise
        q, rr = torch.linalg.qr(left)
        left, right = q, rr @ rv.mH
    right = right / torch.linalg.norm(right)
    del m, w, v, tail, th
    A[i] = left.reshape(l, 2, keep)
    A[i + 1] = right.reshape(keep, 2, r)
    c, chi = i + 1, max(chi, keep)
    torch.cuda.empty_cache()

z = []
c = move(c, 0)
for k in range(n):
    c = move(c, k)
    p = (A[k].abs() ** 2).sum(dim=(0, 2))
    z.append(float((p[0] - p[1]) / p.sum()))
out = dict(blocks=sys.argv[1], tol=tol, chimax=chimax, chi_max=chi, discarded=disc, seconds=time.time() - t0,
           labels=d["labels"].tolist(), z=z, gpu=torch.cuda.get_device_name(0), torch=torch.__version__)
json.dump(out, open(sys.argv[4], "w"), indent=1)
print(f"done chi {chi} disc {disc:.2e} {out['seconds']:.0f} s", flush=True)
