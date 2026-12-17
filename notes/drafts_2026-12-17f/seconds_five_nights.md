# The five nights' seconds (workplace, 2026-12-17 f; made by `seconds_five_nights.py`)

Each night is two jobs on ibm_fez: the small readout job (2 circuits x 4 000 shots, max_seconds 30), then the main job. Formula: 2.6 + 2.69e-4 x circuits x shots (no night holds a delay). Limit as psf-os 0.4.2 tests it: formula + 2 s (ibm_fez's margin), at or under max_seconds. The demon's formula leaves out the time of its mid-circuit measurement and conditional (guess, not measured: small next to 4 000 shots).

| night (order) | main job: circuits x shots | readout job: formula (+ 2 s) | main job: formula (+ 2 s) | max_seconds (readout, main) | the night: formula |
|---|---|---|---|---|---|
| wall (form B) | 6 x 4 000 | 4.8 (6.8) | 9.1 (11.1) | 30, 120 | 13.8 |
| twirl (form B) | 128 x 500 | 4.8 (6.8) | 19.8 (21.8) | 30, 120 | 24.6 |
| G and Q (form B) | 18 x 4 000 | 4.8 (6.8) | 22.0 (24.0) | 30, 120 | 26.7 |
| echo (form B) | 50 x 2 000 | 4.8 (6.8) | 29.5 (31.5) | 30, 120 | 34.3 |
| demon (form B) | 8 x 4 000 | 4.8 (6.8) | 11.2 (13.2) | 30, 120 | 16.0 |

The five nights together by the formula: 115.3 s (ten jobs).
