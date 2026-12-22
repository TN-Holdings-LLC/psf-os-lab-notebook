# DRAFT 2026-12-22n (workplace Claude; author The Architect): the third job of a night, for the verdict-accuracy count
# (prereg/drafts-2026-12-22l/verdict_accuracy.md, decision 2 of 2026-12-22n). To be pasted into a night's run script
# after that night's own jobs are collected and scored (not into the 2026-12-22 detection night's script). It uses the
# script's own OUT, DEV, MAX_PENDING, CONFIRM, DRY_FETCH_IN and stop(); the night's first fetch is OUT/fetch_in.
# A stop here never undoes the night's own jobs: it only leaves the third job unsent, as declared.
third_job() {
  if [ -n "$DRY_FETCH_IN" ]; then cp -r "$DRY_FETCH_IN" "$OUT/fetch_in_vt" && echo "DRY RUN: the recorded fetch_in copied as fetch_in_vt"
  else python gpu/daily_fetch.py "$OUT/fetch_in_vt"; fi
  if ! python gpu/ohm_ruler_dd.py queue "$OUT/fetch_in_vt/queue.json" $DEV --max-pending $MAX_PENDING 2>&1 | tee "$OUT/queue_vt.txt"; then
    echo "STOP (third job only): 4 or more pending jobs on $DEV: the third job not sent (as declared)"; return 0; fi
  if ! python gpu/ffxx91.py "$OUT/fetch_in/$DEV/dev" "$OUT/vt" "$OUT/vt_answers.json" --n 33 --thetas 0.7853981633974483 \
       --steps 4,8,12 --twin --sentinel-fallback same_qubits 2>&1 | tee "$OUT/build_vt.txt"; then
    echo "STOP (third job only): its build stopped: not sent"; return 0; fi
  python gpu/twin_check.py "$OUT/vt" "$OUT/vt_answers_twin.json" 2>&1 | tee "$OUT/twin_check_vt.txt" || true
  python gpu/hub_check.py "$OUT/vt" "$OUT/vt_answers.json" --mps-steps 4 2>&1 | tee "$OUT/hub_check_vt.txt" || true
  if ! tail -n 1 "$OUT/twin_check_vt.txt" | grep -q "ALL PASS$" || ! tail -n 1 "$OUT/hub_check_vt.txt" | grep -q "ALL PASS$"; then
    echo "STOP (third job only): a check did not pass: not sent"; return 0; fi
  sha256sum "$OUT/vt_answers.json" "$OUT/vt_answers_twin.json" | sed "s#$OUT/##" | tee "$OUT/vt_answers.sha256"
  if [ -n "$DRY_FETCH_IN" ]; then echo "DRY RUN: the third job built and checked in $OUT/vt; stopped before sending"; return 0; fi
  if [ "$CONFIRM" = "1" ]; then read -r -p "Read the third job's build line above. Enter sends it; Ctrl-C stops: " _; fi
  python -m psf_os submit --job "$OUT/vt/job"
  python -m psf_os collect --job "$OUT/vt/job" --wait-min 20
  python gpu/verdict_night.py score "$OUT/vt" "$OUT/vt_answers.json" "$OUT/vt_answers_twin.json" 2>&1 | tee "$OUT/score_vt.txt"
}
