#!/bin/bash
# Pod run: s04 (quick check) then s08 tol 1e-11, s12 tol 1e-9, s12 tol 1e-10. Logs and json in /workspace/xx/out.
cd /workspace/xx
mkdir -p out
for job in "p2d_N33_th0785_s04 1e-12" "p2d_N33_th0785_s08 1e-11" "p2d_N33_th0785_s12 1e-9" "p2d_N33_th0785_s12 1e-10"; do
  set -- $job
  echo "=== $1 tol $2 $(date -u +%H:%M:%S)" >> out/run.log
  python -u mps_gpu.py $1.npz $2 16384 out/$1_tol$2.json >> out/run.log 2>&1
done
echo "ALL DONE $(date -u +%H:%M:%S)" >> out/run.log
