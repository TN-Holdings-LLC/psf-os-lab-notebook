# Home VS check of the XX chain's exact answers (N = 33, theta = pi/4, steps 4, 8, 12), 2026-12-22

Before declaring the verdict-accuracy test (`prereg/drafts-2026-12-22l/verdict_accuracy.md`). Input: the third job's
try-build on the 2026-12-21 record made in the cloud (answers sha256 aba52adf..., the same as the workplace's dry run).
The home VS used its own code, never `gpu/ffxx91.py` or `gpu/hub_check.py`, and opened the build's answers last.

- Method 1 (free fermions, Jordan-Wigner, built from the QPY gates): the build's answers for steps 4, 8 and 12 agree
  within 2.1e-14. Method 1 itself checked against a state vector on windows of 18 to 20 qubits of the same circuits.
- Method 2 (MPS, home GPU and a RunPod H100 for about 1.2 USD): steps 4 and 8 agree within 5.4e-11 and 7.1e-7; step 12
  stopped at chi = 8 192 with a discarded weight of 4.7e-4 (difference 2.9e-4, the truncation's size), not pushed further.
- `report_ja.md` is the VS's report (Japanese).
