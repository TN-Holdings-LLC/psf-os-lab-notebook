# Workplace drafts, 2026-12-14: avoid-pays in declaration form

Home's instruction of 2026-12-14, item 1. Draft: `prereg/drafts-2026-12-14/avoid_pays.md` (not declared; [DATE] and
[COMMIT] blank). No declared prereg file, no `results/` record and no declared tool is changed.

## What is new

- `gpu/readout_pre.py`: the small readout job (|0...0> and |1...1> on every working qubit, 2 circuits x 4 000 shots,
  4.8 s by the formula); build, check, score, fake.
- `tools/avoid_edges_v2.py`: the home VS's draft of 2026-12-12, copied unchanged (sha256 the same as the VS's
  SHA256SUMS). Its `readout_shares` is the definition of rule (e).
- `tools/avoid_edges_e.py score`: a scan's list (a, b, c) plus rule (e) from a readout job, one combined list.
- `gpu/avoid_pays.py`: --w-reasons, --scan, a STOP when reason e is asked for and the list has no readout rule, the
  readout-rule qubits beside each chain, AV-1 in score, and no machine folder in the placement record. With no new
  option its gate lists are the 2026-12-08 ones (18 of 18 the same).

## Rule (e) on the size night's readout pairs

At 0.90 on `results/size-night-2026-12-11/size` (32 qubits judged, the ones that night measured), only qubit 90 is
low: P(0 | |0>) 0.529, P(1 | |1>) 0.91; it adds edges 89-90 and 90-91 to the 51 of 2026-12-12 (53 in all). At 0.85
and 0.80 the same; at 0.95 five qubits (53, 55, 90, 113, 131). This agrees with the home VS's report.

## For the owner: reason e for W

| choice | G avoids | W's listed bonds counted by | what it means |
|---|---|---|---|
| 1 (home's recommendation; in the draft) | a, b, c, e | a, b, c | W is placed by edges only, as decided on 2026-12-08; a W chain may still hold a readout-low qubit by chance, and that is shown beside (low (e)) |
| 2 | a, b, c, e | a, b, c, e | W's ranking also counts the readout edges, so W is drawn towards readout-low qubits; D then mixes edge loss and readout loss more |

On the 2026-12-12 record both choices give the same chains (with only qubit 90 low, and with made-up qubits 13 and 90
low). They can differ on a night when a readout-low qubit sits on a consecutive chain with few listed bonds (guess,
not measured). Choice 2 changes the draft's procedure line by dropping `--w-reasons a,b,c`.

Reason e does change G: without it, G1 would be 64-65-77-85-86-87-88-89-90-91-98-111 (through qubit 90); with it,
G1 is 91-98-111-110-109-108-107-106-105-117-125-124.

## Files

- `try_build.txt`: rule (e) at four thresholds; the small readout job on the 2026-12-12 ibm_fez record (2 of 2 PASS);
  the STOP; the main job by both choices (18 of 18 PASS, model D +0.083); a, b, c only; the 2026-12-08 build again;
  qiskit 2.5.2.
- `planted_faults.txt`, `plant14.py`: six faults in the small readout job and three in the main job, each FAIL.
- `fake_scores.txt`: made-up counts (never a result): NO DIFFERENCE SEEN / AV-1 DOES NOT HOLD; G KEEPS MORE / AV-1
  HOLDS; the small readout job with no low qubit and with qubits 13 and 90 low.
- `procedure_dry_workplace.txt`: rule 6. As written the tool stops at the second queue line, because it puts the
  recorded folder at OUT/fetch_in only; with OUT/fetch_in_main and the list put in place, PASS 7, FAIL 0. Whether
  `tools/procedure_dry.py` should learn a second fetch is home's call (it is not changed here).

## Limits

- The stand-in readout (the size night's pairs) judged 32 qubits; the small readout job judges every working qubit
  (155 on the 2026-12-12 record), so the night's (e) list may hold more qubits.
- The main job is built on the first fetch's device record; the second fetch is read for the queue only.
