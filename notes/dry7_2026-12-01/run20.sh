#!/bin/bash
# The seventh night's job without noise, 20 shot seeds (workplace Claude, 2026-12-01; author The Architect).
# Run from the notebook's root with psf-os 0.3.3 on PYTHONPATH:
#   bash notes/dry7_2026-12-01/run20.sh OUT SEALED_ANSWERS_9_PAIRS
# build5 on the 11-30 ibm_kingston record (175 circuits; the 171 user and readout circuits equal the sent ones gate by
# gate, the four sentinel pubs differ and are not sampled), then per seed: dry3.py --seed s (Aer statevector, no
# noise), score5 --tau 0.3. Resumable: a seed with OUT/runs/s<seed>/done is skipped. Each run folder is about 96 MB.
set -u
OUT=$1; ANS=$2
python gpu/ohm_ruler_night5.py build5 results/ohm-ruler7-night-2026-11-30/fetch_in/ibm_kingston/dev $OUT/base "$ANS" \
  $OUT/base_answers --pairs-t 1:7 3:7 4:9
python gpu/ohm_ruler_night5.py check5 $OUT/base $OUT/base_answers
for s in $(seq 1 20); do
  R=$OUT/runs/s$s
  [ -f $R/done ] && continue
  rm -rf $R; mkdir -p $R; cp -r $OUT/base/. $R/
  t0=$(date +%s)
  python notes/ohm_ruler3_2026-11-25/dry3.py $R --seed $s > $R/dry.txt 2>&1 || continue
  python gpu/ohm_ruler_night5.py score5 $R $OUT/base_answers --tau 0.3 > $R/score.txt 2>&1 || continue
  echo "$s $(( $(date +%s) - t0 )) s" >> $OUT/runs/times.txt
  touch $R/done
done
python notes/dry7_2026-12-01/dry7_noise_free.py $OUT/runs . --json $OUT/dry7.json
