# Twins on coming nights: a proposal (2026-12-22m; not declared; the demon draft is not changed)

Workplace Claude, 2026-12-22; author The Architect. Home's instruction of 2026-12-22m, item 1; the owner's decision (c):
twins added to coming nights, and the verdict-accuracy count declared before them.

## What to add

A small psf-os user2d batch whose user circuits have exact answers at any size, each with its floor, its mirror and
its Clifford twin, built by an existing tool unchanged:

```
python gpu/ffxx91.py OUT/fetch_in/$DEV/dev OUT/vt OUT/vt_answers.json --n 33 --thetas 0.7853981633974483 --steps 4,8,12 --twin --sentinel-fallback same_qubits
```

- 3 user circuits (XX chain, free fermions, N = 33, theta = pi/4, 4 / 8 / 12 steps; CZ 256 / 512 / 768), each with
  floor, mirror and twin, and one ring sentinel: 16 circuits in the job (the sentinel carries 4 points), 4 000 shots.
- The same configuration family ran on 2026-11-14 (`prereg/xxsize_2026-11-14.md`, without twins); the twin option is
  the one of 2026-11-13 (`prereg/twin_2026-11-13.md`).
- Try-build on the 2026-12-21 fez record (2026-12-22, workplace; nothing sent): 16 circuits, psf-os model 20.9 s,
  formula 2.6 + 0.000269 x 16 x 4 000 = 19.8 s; answers sha256 aba52adf..., twin answers 027c6a99....

## Can it ride the demon night's joined job?

**Not with the tools unchanged.** On the 2026-12-21 record the XX chain lands on qubits 80..116 (by psf-os rule C,
shape S1, copy drow 4), which holds all of the qubit-90 part's chain 84..95, and its ring sentinel (40 qubits from 3)
holds the demon's qubits 3 and 4. `gpu/ffxx91.py` takes no list of qubits to leave out, and `q90_rz.py ride` joins two
builds, not three.

Ways, for the owner:
1. **A third job on the same night** (proposed): built on the first fetch's record like the others, sent after the
   joined job, under the same queue rule (at most 3 pending). Adds about 20 s by the formula (20.9 s by psf-os's model)
   and fez's 2 s margin: about 63 s for the night instead of 41 s. No tool changes. The jobs share the device-day,
   not the qubits within one job.
2. Ride in the joined job after a change: an option to leave qubits out of the chain and sentinel placement (a tool
   change, then a declared try-build), and a three-part ride. More work before the night.
3. Leave the demon night as it is and add the batch to a later night.

## How many

3 user circuits per night. The verdict-accuracy count gives no word on fewer than [OWNER: N, for example 30 circuits]
pooled over nights; at 3 a night that is about 10 nights. Both verdicts (twin and mirror) are counted on the same
circuits.
