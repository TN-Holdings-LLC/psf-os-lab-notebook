# Form B for the echo draft: the procedure lines only (beside; whether form B is used is the owner's)

Not a declaration and not part of `prereg/drafts-2026-12-07/echo_night.md`. The lines of that draft's device procedure
with the small readout job first, as in the twirl and G and Q drafts of 2026-12-17: the readout job is built and
checked on the first fetch, sent and scored; a second fetch reads the queue again before the main job; the main job is
built on the first fetch's device record. The readout job's shares stand beside the night; the main job's placement
and score lines are unchanged (the draft's score has no readout input).

## Device procedure

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python gpu/daily_fetch.py OUT/fetch_in_main
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_main/queue.json $DEV --max-pending 3
python gpu/echo_night.py build OUT/fetch_in/$DEV/dev OUT/echo --avoid results/edge-scan-2026-12-07/avoid_edges.json --start-at 84
python gpu/echo_night.py check OUT/echo OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/echo/job ; python -m psf_os collect --job OUT/echo/job --wait-min 20
python gpu/echo_night.py score OUT/echo
```
