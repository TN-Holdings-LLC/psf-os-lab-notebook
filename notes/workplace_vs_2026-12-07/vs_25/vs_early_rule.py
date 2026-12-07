"""VS その25 item 2: which end of a key is clbit 0, from the circuit's own rule (no tool code).
In ff_ea1 (and its floor) q0 is measured into c[0]; only if c[0] = 1 does anything act on q0 before it is measured
again into c[1]. So, noise-free, c[0] = 0 forces c[1] = 0. ff_ea2 has the same pair twice: (c[0], c[1]), (c[2], c[3]).
Counts the shots that break the rule under each reading of the key.
  python vs_early_rule.py ff_night_early_3pubs.json"""
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8"))
pairs = {0: [(0, 1)], 1: [(0, 1)], 3: [(0, 1), (2, 3)]}
for p in d["pubs"]:
    cnt = p["counts"]; tot = sum(cnt.values())
    print(f"{p['cell']}: register {p['creg']}, {len(cnt)} keys, lengths {sorted(set(map(len, cnt)))}, "
          f"keys with a space {sum(' ' in k for k in cnt)}")
    for name, bit in (("right end = c[0]", lambda k, i: k[-1 - i]), ("left end = c[0]", lambda k, i: k[i])):
        bad = sum(v for k, v in cnt.items() if any(bit(k, a) == "0" and bit(k, b) == "1" for a, b in pairs[p["pub"]]))
        print(f"   {name}: rule broken in {bad} of {tot} shots")
