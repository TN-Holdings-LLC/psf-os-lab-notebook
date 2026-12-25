# DRAFT (not declared): addendum to the verdict-accuracy declaration (fez): nights of the readout job and the batch

Workplace Claude, 2026-12-25; author The Architect. The owner's decision of 2026-12-25 (morning), home's instruction of
2026-12-25b, item 2. **Not declared.** It adds one kind of night to `prereg/verdict_accuracy_2026-12-24.md`; that
declaration's text is not changed, and everything it fixes stays as it is.

## What is added

The declaration counts batches carried "as **a third job of the night** (after the night's own jobs ...)". This
addendum adds: **a night on ibm_fez that runs only the small readout job and then the batch** (the batch being that
night's second job) also carries a batch, and its user circuits are counted **in the same 30**, in the order of the
nights, together with the batches carried as a third job.

Unchanged: the batch (`gpu/ffxx91.py ... --n 33 --thetas 0.7853981633974483 --steps 4,8,12 --twin
--sentinel-fallback same_qubits`, 16 circuits, 4 000 shots), measure A, the twin line, the mirror line, the answers
written at build with their sha256 printed before sending, N = 30, words only at 30, no early stop on the data, the
stops for other reasons, no extension, the four cells and the rates.

On such a night the readout job is read **beside only** (no word, no placement), and the batch does not depend on it:
a readout job not sent (its queue check) or not collected does not stop the batch. The batch is built on the night's
first fetch's record; a fetch of its own reads the queue again before it (at most 3 pending, or no batch).

## When and why it was decided (written as decided)

- **After batch 1's numbers were seen.** Batch 1 (the 2026-12-24 demon night) was counted without words: A READS at
  4 and 8 steps and DOES NOT READ at 12 steps; the twin line said READS for all three; the mirror line agreed with A
  for all three.
- **The reason:** apart from the second detection night, no fez night with jobs of its own is planned, so under the
  declaration's words alone the count could not reach 30 in reasonable time (`notes/drafts_2026-12-25/verdict_nights/`).
- **The decision does not depend on batch 1's numbers:** it changes only which nights may carry a batch; it changes no
  rule, line, N or batch, and batch 1 stays counted as it was. The night's kind is fixed before the night.

## Device procedure (rule 6, `notes/drafts_2026-12-25b/`)

```
python gpu/daily_fetch.py OUT/fetch_in
DEV=ibm_fez
python gpu/ohm_ruler_dd.py queue OUT/fetch_in/queue.json $DEV --max-pending 3
python gpu/readout_pre.py build OUT/fetch_in/$DEV/dev OUT/pre
python gpu/readout_pre.py check OUT/pre OUT/fetch_in/$DEV/dev
python -m psf_os submit --job OUT/pre/job ; python -m psf_os collect --job OUT/pre/job --wait-min 20
python gpu/readout_pre.py score OUT/pre
python gpu/daily_fetch.py OUT/fetch_in_vt
python gpu/ohm_ruler_dd.py queue OUT/fetch_in_vt/queue.json $DEV --max-pending 3
python gpu/ffxx91.py OUT/fetch_in/$DEV/dev OUT/vt OUT/vt_answers.json --n 33 --thetas 0.7853981633974483 --steps 4,8,12 --twin --sentinel-fallback same_qubits
python gpu/twin_check.py OUT/vt OUT/vt_answers_twin.json
python gpu/hub_check.py OUT/vt OUT/vt_answers.json --mps-steps 4
python -m psf_os submit --job OUT/vt/job ; python -m psf_os collect --job OUT/vt/job --wait-min 20
python gpu/verdict_night.py score OUT/vt OUT/vt_answers.json OUT/vt_answers_twin.json
```

Run script: `notes/drafts_2026-12-25b/run_vt_fez.sh`. Note (2026-12-25): the batch's build now also writes the
logical circuits into `OUT/vt/logical/` (the tool fix of 2026-12-25); nothing under `runs/` or `job/` changes.

## Predictions

None.
