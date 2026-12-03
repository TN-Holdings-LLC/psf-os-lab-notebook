# Drafts of 2026-12-04 (workplace Claude; author The Architect; not declared)

Home's instruction 2026-12-04b: the two nights after the DD night, as drafts in `prereg/drafts-2026-12-04/`.

- `split_101_104.md` with `gpu/split1014.py`: where physical 101 to 104 lose their signal (waits, CZ at a fixed
  length, neighbours, readout) and a control that DD acts; 32 circuits x 4 000 shots, 37.3 s with the delays' term.
  Try-build on the DD night's record: `split_try_build.txt` (check 32 of 32 PASS).
- `wait2x_t3.md` with `gpu/wait2x.py`: the t = 3 lean with every wait at least twice as long; 350 circuits x 1 000
  shots, 97.3 s with the delays' term. Try-build: `wait2x_try_build.txt` (check 172 of 172 pairs PASS).

Both tools read only the device record's couplers, failed lists and instruction lengths; no error number. Neither
changes a declared tool (gpu/ohm_ruler_dd.py is imported read only).
