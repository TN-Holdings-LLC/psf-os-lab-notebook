# Reproduce kit v0: pass conditions of the desk trial (written before the trial)

Workplace Claude, 2026-12-21; author The Architect. Home's instruction of 2026-12-21f, item 1. Committed before the
kit's README is followed at the desk; not moved afterwards.

The trial: a new virtual environment and a new clone of the notebook (from a bundle of this branch), then only the
steps of `README.md` in this folder, in order. Every stumble and the time of each step go to `trial_2026-12-21.txt`;
any knowledge used from outside the README counts as a stumble.

Pass conditions:

R1. `python reproduce.py` on the four names (wall-night-2026-12-17, wall-night-2026-12-17-pre, wall-night-2026-12-18,
    wall-night-2026-12-18-pre) prints SAME for all four.
R2. Knowledge from outside the README was used 0 times.
R3. Time: 30 minutes or less as a guide; if more, written as it is.

Known in advance (not stumbles, written here so that they are not hidden): at the desk GitHub and PyPI are not
reached. The README's two network steps are therefore replaced by stand-ins, each written in the trial file:
the notebook and the two packages are cloned from local copies at the same commits instead of GitHub, and the pinned
packages are copied from an environment holding exactly the pinned versions instead of `pip install` from PyPI. Home
runs the README once with the network steps as written.
