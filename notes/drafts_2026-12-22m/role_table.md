# The role table (2026-12-22m)

Workplace Claude, 2026-12-22; author The Architect. Written from the build tools' code: each run record carries the
fields `psfos_role`, `psfos_job.kind` and `kind`, written at build:
- psf-os builds (`psf_os/user2d.py` `_record`, and the same pattern in `mirror2d.py`, `sentinel.py`, `kim.py`,
  `ising2d.py`, `repair2d.py`, `dual.py`, `crosstalk2d.py`): `kind="psfos"`, `psfos_role` = user / floor / mirror /
  twin / readout / sentinel / off, `psfos_job.kind` = the builder (user2d, user2d_floor, ...).
- The notebook's own night tools (`gpu/hyp_common.py` `write_records`, `gpu/split1014.py`): `psfos_role="user"` for
  every circuit and `kind` = the tool's name (echo_night, edge_scan, demon_night, ...). Those nights hold no user
  circuit in the sense of this count; their circuits are all the device's own tests.

Classes (`role_table.json`): **user circuit**; **check** (floor, mirror, twin, readout circuits inside the user's job,
sentinel, off); **readout job** (gpu/readout_pre.py, counted whole); **device learning** (the notebook's night tools:
no user job, seconds beside only); **planted arm** (the detection night's arm P, beside only); **out of scope** (the
October templates without psf-os fields). Four combinations are left to the owner (`unresolved`).

A tally of these fields over the notebook's run records (field names only; skipping unsent, stopped, dry-run and
try-build folders) found 36 combinations: the table classes 34 of them; 2 are left to the owner (`full_floor`, 8
records; `repair2d`, 2 records). `demon_night` and `q90_rz` are in the table for the coming nights (no record yet).
The October roles seen only in manifests (off, tw, raw, ...) are also left to the owner. Folder names were not used to
class circuits.
