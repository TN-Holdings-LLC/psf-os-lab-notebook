#!/bin/bash
# Second pod run (after the out-of-memory stop of the first): s12 at tol 1e-9 and 1e-10, chi at most 8192.
cd /workspace/xx
export PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True
for tol in 1e-9 1e-10; do
  echo "=== p2d_N33_th0785_s12 tol $tol chimax 8192 $(date -u +%H:%M:%S)" >> out/run2.log
  python -u mps_gpu.py p2d_N33_th0785_s12.npz $tol 8192 out/p2d_N33_th0785_s12_tol${tol}_chi8192.json >> out/run2.log 2>&1
done
echo "ALL DONE $(date -u +%H:%M:%S)" >> out/run2.log
