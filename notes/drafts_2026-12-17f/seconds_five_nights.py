"""The five nights' seconds on one page: the charge formula (2.6 + 2.69e-4 x circuits x shots; no night holds a delay)
and the limit as psf-os 0.4.2 will test it, formula + ibm_fez's margin (2 s), beside each builder's max_seconds.
Circuits x shots are the try-builds' on the 2026-12-14 fez record (psf-os 0.4.1): the wall
`notes/drafts_2026-12-16/try_build_AB.txt`, twirl `notes/drafts_2026-12-17/try_build.txt`, G and Q
`notes/drafts_2026-12-17/try_build_qubit_first.txt`, echo and demon and the readout job
`notes/drafts_2026-12-17f/try_build_2026-12-17f.txt`. Author The Architect (workplace, 2026-12-17 f, item 3).

    python notes/drafts_2026-12-17f/seconds_five_nights.py > notes/drafts_2026-12-17f/seconds_five_nights.md
"""
A, B, MARGIN = 2.6, 2.69e-4, 2   # psf_os.cost.SECONDS; ibm_fez's margin (the owner, 2026-12-16)
READOUT = ("readout job", 2, 4000, 30)
NIGHTS = [("wall (form B)", 6, 4000, 120), ("twirl (form B)", 128, 500, 120), ("G and Q (form B)", 18, 4000, 120),
          ("echo (form B)", 50, 2000, 120), ("demon (form B)", 8, 4000, 120)]


def f(n, shots):
    return A + B * n * shots


def main():
    r = f(READOUT[1], READOUT[2])
    print("# The five nights' seconds (workplace, 2026-12-17 f; made by `seconds_five_nights.py`)\n")
    print("Each night is two jobs on ibm_fez: the small readout job (2 circuits x 4 000 shots, max_seconds 30), then the "
          "main job. Formula: 2.6 + 2.69e-4 x circuits x shots (no night holds a delay). Limit as psf-os 0.4.2 tests it: "
          "formula + 2 s (ibm_fez's margin), at or under max_seconds. The demon's formula leaves out the time of its "
          "mid-circuit measurement and conditional (guess, not measured: small next to 4 000 shots).\n")
    print("| night (order) | main job: circuits x shots | readout job: formula (+ 2 s) | main job: formula (+ 2 s) | "
          "max_seconds (readout, main) | the night: formula |")
    print("|---|---|---|---|---|---|")
    tot = 0.0
    for name, n, shots, mx in NIGHTS:
        m = f(n, shots)
        ok = r + MARGIN <= READOUT[3] and m + MARGIN <= mx
        tot += r + m
        print(f"| {name} | {n} x {shots:,}".replace(",", " ") + f" | {r:.1f} ({r + MARGIN:.1f}) | {m:.1f} ({m + MARGIN:.1f}) | "
              f"{READOUT[3]}, {mx}{'' if ok else ' (OVER)'} | {r + m:.1f} |")
    print(f"\nThe five nights together by the formula: {tot:.1f} s (ten jobs).")


if __name__ == "__main__":
    main()
