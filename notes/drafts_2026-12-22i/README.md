# Drafts 2026-12-22i: the demon placement rule's wording made exact

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22i, on the owner's decision 1 of
the same morning: four phrases added to the rule's text in `prereg/drafts-2026-12-22g/demon_q90_night.md`, the content
unchanged; nothing else in the draft changed. (Decision 2: the local paths inside earlier records, such as the avoid
lists' "source", stay as they are; records are not changed.)

## The four phrases

1. A coupler is one undirected edge: written [a, b] or [b, a] in the record, it is the same single coupler.
2. The working couplers are the record's couplers less those on its `failed_couplers` list.
3. Every edge of both avoid lists (2026-12-12 and 2026-12-18), whatever its reasons.
4. The triples left ordered by (B, A, C) as integers, B first, then A, then C; the first is taken.

## One answer

With these phrases the rule has one reading on the 2026-12-21 record: 472 triples listed, 414, 226, 190 left; first
(2, 3, 4); next (2, 3, 16), (3, 4, 5), (3, 16, 23) (the workplace VS's main reading, `notes/drafts_2026-12-22g/
vs_place_check/`, and `gpu/demon_place.py`, run again after this change: the same). Two readings remain open in the
text and give the same numbers on this record, so they were left: the low list taken from the `low_qubits` field or
computed from the shares, and "below 0.90" against "at or below".

## The VS's 13 readings against the exact text

| reading (the VS's variant) | counts after the chain; first | with the exact text |
|---|---|---|
| failed couplers compared as unordered pairs | 190; (2, 3, 4) | the reading the text now states (phrases 1, 2) |
| failed couplers not removed | 192; (2, 3, 4) | outside (phrase 2) |
| only the direction written in the record | 72; (2, 3, 4) | outside (phrase 1) |
| low list from `low_qubits` | 190; (2, 3, 4) | inside (same numbers) |
| low list "at or below 0.90" | 190; (2, 3, 4) | outside ("below"), same numbers |
| the 2026-12-12 list only | 190 (236 after the avoid step); (2, 3, 4) | outside (phrase 3) |
| the 2026-12-18 list only | 190; (2, 3, 4) | outside (phrase 3), same numbers |
| reasons a or b only | 204; (2, 3, 4) | outside (phrase 3) |
| ordered as text | 190; (10, 9, 8) | outside (phrase 4) |
| ordered by A first | 190; (2, 3, 4), other next ones | outside (phrase 4) |
| (B, A, C) and (C, A, B) as one | 95; (2, 3, 4) | outside ("ordered triple", already in the text) |
| the chain step left out | 226; (2, 3, 4) | outside (step 2, already in the text) |
| the chain's coupled neighbours avoided too | 178; (2, 3, 4) | outside ("a qubit of the qubit-90 part", already) |

## Checks

- Rule 6 on the changed draft with `results/echo-night-2026-12-21/fetch_in`: 17 lines, PASS 10, FAIL 0, SKIPPED 7
  (`procedure_dry_demon_q90.txt`; its summary lines the same as 22g's). The build's `placement.json` and
  `answers.json` are byte for byte the same as 22g's.
- `gpu/demon_place.py`: its docstring now says the four phrases; a comment says why psf-os's working couplers are the
  undirected reading on its records (psf-os's fetch writes `couplers` and `failed_couplers` as sorted pairs,
  `device.failed_elements`; the comparison in `Device.working_couplers` is as written). Code and printed words
  otherwise unchanged; the counts and the triple the same.
