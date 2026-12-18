# Why home and the workplace build other bytes: the OpenBLAS kernel (workplace, 2026-12-18)

Home's instruction of 2026-12-18, item 3 (the owner's decision of 2026-12-17: find the cause when there is time). The
two known differences (`notes/env_041_home_2026-12-17/`): the run2d sentinel `ksent_n40_D24-fold_rule` gets other
one-qubit angles at home (gate hashes 357632aef4a5, 6f9e55024a89, 76d29180135b, bfe5e34c9a44 against the records'
5c3b37c7ef02, deacfca095b1, 1a64474d20cb, f04c7f418ff8; 320 positions), and the wall's `answers.json` has other bytes
(sha256 4b3bdf1de4232f50 at home, 754ec3432b96480f at the workplace). Same Python packages; the scores are the same
(114 of 114 SAME at both).

## What was found (at the workplace, nothing sent, nothing changed)

- numpy 2.5.5 here ships OpenBLAS (scipy-openblas), which picks its kernel from the CPU at run time. The workplace's
  CPU has AVX-512 and OpenBLAS runs its **SkylakeX** kernel (`corename.py`).
- **With `OPENBLAS_CORETYPE=Haswell` (the AVX2 kernel) the workplace gives home's values exactly:** the wall answers'
  sha256 4b3bdf1de4232f50 on both the 2026-12-14 and the 2026-12-17 fez records, and `reproduce.py --gate-hash` on the
  four run2d results gives home's four gate hashes above (GATES DIFFERENT against the records, as at home).
- Turning off only numpy's own AVX-512 paths (`NPY_DISABLE_CPU_FEATURES`) changes nothing; the OpenBLAS kernel alone
  does it (the split test in this folder's run, `desk_2026-12-18.txt`).
- In `diag.py`'s terms: the kernel change moves 63 of the 78 floats of the wall's answers in their last bits (at most
  1.0e-15), and in the sentinel 320 of 4 000 one-qubit stretches become another 2 x 2 operation beyond 1e-9 (the
  same 320 as home's count), the two-qubit gates unchanged.

So the difference is a machine-level numerical one, as home's note guessed: the matrix products of the statevector and
of the one-qubit synthesis round differently in the two OpenBLAS kernels. Which kernel the home PC uses is **guess, not
measured** (Haswell, from the values above); `python notes/home_desk_diff_2026-12-18/corename.py` at home prints it.

## For the owner (nothing changed; a choice only)

- (i) Keep as is: each machine writes its own answers' sha256 before a night (as `before_declaring_at_home.md` says).
- (ii) Set `OPENBLAS_CORETYPE=Haswell` in both environments (and in the run scripts) so that home and the workplace
  build the same bytes. That changes the workplace's builds (not home's, if home is Haswell), and the records built at
  the workplace before stay as they are; `reproduce.py`'s scores do not depend on it.

## Files

| file | what |
|---|---|
| `diag.py` | `dump` (environment, the wall's answers exactly, the sentinel's gates and one-qubit stretches) and `compare` |
| `corename.py` | the OpenBLAS kernel numpy uses on this machine |
| `desk_2026-12-18.txt` | the workplace's kernel, and the two compares (the same run twice; the Haswell kernel) |

At home, to confirm: `python notes/home_desk_diff_2026-12-18/corename.py`, and `diag.py dump home.json`; then
`diag.py compare` against a workplace dump (the workplace can make one again on request; it is 2 MB, so it is not
committed).
