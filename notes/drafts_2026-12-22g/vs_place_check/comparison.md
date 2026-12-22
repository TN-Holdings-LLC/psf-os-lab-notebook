# The placement rule, a second hand (workplace VS, 2026-12-22h): comparison

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22h, item 2; the owner's decision of
the same morning (a check before the declaration). The workplace VS read only `in/` (the rule's text cut from the
draft, without the answers below it; the 2026-12-21 device record; that night's readout job; the 2026-12-12 and
2026-12-18 avoid lists; the chain 84..95 given) and wrote `out/` with its own code (standard library only).
`VSクロードへの指示_置き直しの確かめ.md` is the instruction it was given.

## Main reading against 22g

| | 22g (`gpu/demon_place.py`) | the VS's code |
|---|---|---|
| triples listed | 472 | 472 |
| after the readout step | 414 | 414 |
| after the avoid lists | 226 | 226 |
| after the qubit-90 chain | 190 | 190 |
| first (B, A, C) | 2, 3, 4 | 2, 3, 4 |
| next three | (2, 3, 16), (3, 4, 5), (3, 16, 23) | the same |
| avoid edges together | 59 | 59 |

All the same. The VS's code, run again here (`python3 -I out/place_check.py` on a copy, with the four input files copied into `in/` as `in/README.md` says), wrote `place_check.json` and
`place_check.txt` byte for byte the same as the VS's.

## Where the text can be read two ways (the VS's 13 variants)

- Only one reading moves the first triple: ordering the numbers as text, which gives (10, 9, 8); the rule says "as
  numbers", so that reading is outside it.
- Readings that change the counts and keep (2, 3, 4) first: failed couplers left in (192 after the chain; the failed
  coupler 32-33 touches no failed qubit); couplers only in the direction written in the record (72); the 2026-12-12
  list alone (236 after the avoid step; it lies inside the 2026-12-18 list); reasons a and b only (204); the chain's
  coupled neighbours avoided too (178); (B, A, C) and (C, A, B) counted as one (95, half). Ordering by A first keeps
  the first triple and changes the next ones.
- Readings that change nothing: failed couplers compared as unordered pairs; the low list from `low_qubits` or from
  the shares (below 0.90, or at or below); the 2026-12-18 list alone. The qubit not measured by the readout job is 72
  alone, already dropped as a failed qubit.

On this record the first triple is the same under every reading inside the rule's text; only the counts written in
the draft depend on the readings taken (undirected couplers, the record's failed couplers removed, both lists, every
reason, ordered triples, chain qubits only).
