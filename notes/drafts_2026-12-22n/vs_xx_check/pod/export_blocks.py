"""Write the compiled blocks (chain positions and 4x4 unitaries) of the three main circuits to npz, for the pod MPS.

Author: The Architect <love.os.architect@proton.me> (home VS, 2026-12-22)
Usage: python export_blocks.py <in folder> <out folder>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import xx_check as X  # noqa: E402

for name in X.MAIN:
    run, ops, meas = X.read(sys.argv[1], name)
    labels, phys = X.chain_order(run)
    pre, blocks, post = X.blocks_of(ops, {q: i for i, q in enumerate(phys)})
    assert not pre and not any(post.values())
    np.savez(os.path.join(sys.argv[2], name + ".npz"), i=np.array([b[0] for b in blocks]),
             u=np.array([X.block_matrix(b[2], phys[b[0]], phys[b[1]]) for b in blocks]), labels=np.array(labels))
    print(name, len(blocks))
