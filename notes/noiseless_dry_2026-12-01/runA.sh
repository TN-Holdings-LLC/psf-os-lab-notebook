#!/bin/bash
# Pod run (workplace VS, 2026-12-01, home's item A): the seventh night's sent circuits (or7, 175) without noise,
# 20 shot seeds in parallel, scored by score5. qiskit-aer 0.18.0: with 0.17.2 a mid-circuit-measured circuit
# took 113 s on the statevector (the heaviest, 1000 shots) and the first run did not end in 6 min. The heaviest circuit is timed first (in progress.txt).
log=/root/progress.txt; say() { echo "$(date -u +%FT%TZ) $*" >> $log; }
say setup start
mkdir -p /root/psfos /root/nb /root/w /root/work /root/out/raw
tar xzf /root/psfos.tgz --no-same-owner -C /root/psfos && tar xzf /root/nbslim7.tgz --no-same-owner -C /root/nb && tar xzf /root/wA.tgz --no-same-owner -C /root/w
say untar rc=$?
python3 -m pip install -q --break-system-packages "qiskit==2.5.2" "qiskit-aer==0.18.0" "numpy==2.4.6" "scipy==1.17.1" > /root/pip.txt 2>&1
say pip rc=$? aer $(python3 -c "import qiskit_aer; print(qiskit_aer.__version__)")
export PYTHONPATH=/root/psfos OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
cd /root/w && python3 - >> $log 2>&1 <<'PY'
import json, time, sys
sys.path.insert(0, "/root/w")
import vs_dry5_twirl as V
from qiskit import qpy
from qiskit_aer import AerSimulator
circs = qpy.load(open("built/job/circuits.qpy", "rb")); man = json.load(open("built/job/manifest.json"))
w = sorted(((len(V.touched(c)), c.size(), k) for k, c in enumerate(circs) if len(V.touched(c)) <= 28), reverse=True)
k = w[0][2]; cc, _ = V.put_on_touched(circs[k]); t0 = time.time()
AerSimulator(method="matrix_product_state").run(cc, shots=man["shots"], seed_simulator=1).result()
print(f"heaviest circuit (pub {k}, {w[0][0]} qubits): {time.time() - t0:.2f} s; upper bound per run {len(circs) * (time.time() - t0):.0f} s")
PY
CPUS=$(nproc --all); say cpus $CPUS   # plain nproc follows OMP_NUM_THREADS (1 above); --all gave the host's 128, so all 20 ran together on the pod's 16 vCPU
ANS=/root/nb/results/ohm-ruler7-night-2026-11-30/answers/ohm_ruler7_answers_by_label.json
one() { local s=$1 d=/root/work/nf_q0.0_s$1; cd /root/nb
  python3 /root/w/vs_dry5_twirl.py /root/w/built /root/work nf --seed $s --flips 0 > /root/out/sim_$s.txt 2>&1
  gzip -c $d/job/raw_counts.json > /root/out/raw/raw_counts_s$s.json.gz
  python3 gpu/ohm_ruler_night5.py score5 $d $ANS --tau 0.3 > /root/out/score5_$s.txt 2>&1
  cp $d/scores3.json /root/out/scores3_s$s.json; cp $d/scores5.json /root/out/scores5_s$s.json
  rm -rf $d; echo x >> /root/done.txt; }
export -f one; export ANS
( for i in $(seq 1 20); do echo $((20261201 + 1000 * i)); done | xargs -P $CPUS -I{} bash -c 'one {}'; say tasks done ) &
t0=$(date +%s)
while [ $(jobs -r | wc -l) -gt 0 ]; do sleep 20; say "elapsed $(( $(date +%s) - t0 ))s done $(cat /root/done.txt 2>/dev/null | wc -l) of 20"; done
cd /root && tar czf /root/outA.tgz out; say "packed $(ls /root/out/scores5_*.json | wc -l) scores5"; say all done
