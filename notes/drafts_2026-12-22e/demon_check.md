# The demon draft against the current record and rules (2026-12-22e)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22e, item 3. The draft
(`prereg/drafts-2026-12-07/demon_night.md`), its tool and its run script (`notes/drafts_2026-12-17f/run_demon.sh`) are
not changed.

## Run on the echo night's record (`results/echo-night-2026-12-21/fetch_in`)

- Rule 6: 13 lines, PASS 7, FAIL 0, SKIPPED 6, NOT REACHED 0 (`procedure_dry_demon.txt`).
- Try-build: B, A, C = 1, 2, 3 (the owner's decision of 2026-12-08); 8 circuits x 4 000 shots; check ALL PASS; 11.2 s by
  the formula (psf-os model 11.9 s).
- The run script's dry run: kernel Haswell; readout job and main job checks ALL PASS; stopped before sending; the
  notebook back on its branch.

## Points that do not fit what changed since 2026-12-07 [OWNER]

1. **Open marks.** The draft still has [OWNER] on the steps (theta = pi/4, pi/2, 3 pi/4, pi; phi = pi), on the shots
   (4 000) and on the predictions (none until the feed-forward nights are read for this form).
2. **Qubit B reads poorly now.** On the echo night's readout job (2026-12-21), qubit 1, which is B and is measured in
   the middle of the circuit, read P(1 | |1>) 0.680 (P(0 | |0>) 0.993), below 0.90 and on that night's low list
   (1, 65, 83, 102, 113, 148). B's record drives the feed-forward, so a 1 read as 0 leaves A uncorrected in the FF arm
   and also lowers the record-only arm's ceiling estimate (P(B = 1) is read from B). The edge 1-2 is also on the
   2026-12-12 and 2026-12-18 avoid lists (reason b). The placement is the owner's of 2026-12-08 (stay on 1, 2, 3).
   Keep it, or re-place (a choice after these readings, for placement only, never a word)?
3. **The limit of the words.** After 2026-12-20, the echo draft says its words hold for its chain on that night only.
   The demon draft's limits say "three qubits, one device, one night" but not that the words hold for 1, 2, 3 only.
   Add the same sentence?
4. **Beside.** The draft says the readout shares of the night's own qubits are set beside, but names no tool and its
   run script has no beside step. `tools/beside_shares.py` now reads the demon's manifest (B, A, C; 2026-12-22e):
   add `python tools/beside_shares.py OUT/pre/readout.json OUT/demon/job/manifest.json` after the score, as in the echo
   and detection scripts?
5. **The kernel line.** The run script exports Haswell and checks the kernel (since 2026-12-18 c); the draft's text
   does not say so (the echo draft got one line, the owner's decision 13 of 2026-12-21).
6. **Seconds.** The formula holds no time for the mid-circuit measurement and the conditional (the draft says so); if
   form 2 of the qubit-90 test rides this night, the job grows from 11.2 s to 31.7 s by the formula.
7. **The queue rule and form B** are already in (at most 3 pending, the readout job first, a second fetch): nothing to
   change.
8. **The draft's tool records** name `prereg/drafts-2026-12-07/demon_night.md` as their draft; when declared under
   another name, the records keep the draft's name (as the echo night's did). No change needed; written so that it is
   not a surprise.
