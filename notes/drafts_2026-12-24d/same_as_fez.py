"""K2 (workplace, 2026-12-24d): the kingston draft holds the fez declaration's sections and batch paragraph byte for
byte. Usage: python same_as_fez.py FEZ_DECLARATION KINGSTON_DRAFT"""
import sys
fez, kin = (open(a, encoding="utf-8").read() for a in sys.argv[1:3])
def sec(t):
    i = fez.index("## " + t); return fez[i:fez.index("\n## ", i + 3)].rstrip("\n")
parts = {t: sec(t) for t in ("The measure", "Verdict 1", "Verdict 2")}
b = [l for l in fez.splitlines() if l.startswith("The batch: ")][0]
parts["the batch paragraph"] = fez[fez.index(b):].split("\n\n")[0]
bad = 0
for k, v in parts.items():
    ok = v in kin; bad += not ok
    print(f"{'SAME' if ok else 'DIFFERENT':10s} {k} ({len(v)} bytes)")
print("same_as_fez ALL SAME" if not bad else f"same_as_fez {bad} DIFFERENT"); sys.exit(bool(bad))
