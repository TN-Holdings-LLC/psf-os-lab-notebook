# The three question declarations of 2026-12-07 (home)

- `prereg/arrow_night_2026-12-07.md` (question 3), `prereg/return_night_2026-12-07.md` (question 1, R-1 at s = 2),
  `prereg/size_night_2026-12-07.md` (question 2, S-1: the owner's bet), from the workplace's drafts of 2026-12-07 g.
- Owner's choices: 2026-12-07 13:01 CET (the avoided edges NEGATIVE AT K and the top quarter by d; n = 16 if it
  builds; s = 2; the bet MORE LOSS AT LARGER n with the blocks like n = 4; 4 000 shots, the drafts' steps; ibm_fez
  first, ibm_kingston after) and 13:04 CET (chains may bend; the same avoided edges for the three questions).
- Tool changes at declaration (home): `gpu/newq_common.py` path_scan (a simple path that may bend; fixed search
  order), cz_pairs, avoided_check, and bad_edges_from's record of the dropped edges; the three tools use path_scan,
  write `avoided_edges` into each run record and check "no CZ on an avoided edge"; return_night takes --edges and
  --drop-top; size_night takes the smaller n as the first qubits of the n = 16 path.
- `try_build_home.txt`: the three builds on the 2026-12-07 record (all PASS; no qubit seen beside the edge scan on a
  chain). `planted_faults_home.txt`: 12 faults, all caught (the drafts' 9 and a CZ on an avoided edge in each tool;
  `plant_faults_home.py`). `score_fake_home.txt`: score on made-up counts (never a result). `procedure_dry_home.txt`:
  rule 6, PASS 4, FAIL 0, SKIPPED 3 in each.
