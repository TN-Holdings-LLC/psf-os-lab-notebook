"""Beside, no word: the detection night's plan and circuits against the lists written into its declaration.
Author The Architect (workplace, 2026-12-22b; home's instruction of 2026-12-22b, the owner's decision 1). Undeclared,
reads only. A difference does not stop anything: the night's own draw holds, and this line goes into the record.

  python tools/compare_detect_plan.py OUT/detect prereg/drafts-2026-12-22/detect_night_expected.json
"""
import json
import os
import sys


def main(out, expected):
    e = json.load(open(expected))
    plan = json.load(open(os.path.join(out, "plan.json")))
    runs = os.path.join(out, "runs")
    sha = {f[:-5]: json.load(open(os.path.join(runs, f)))["export"]["sha256"]
           for f in sorted(os.listdir(runs)) if f.endswith(".json")}
    lines = [f"beside, no word: the night's plan and circuits against {expected}"]
    same = True
    for k in ("seed", "edges", "rotation", "delay", "r", "theta", "delay_dt", "k", "shots"):
        if plan.get(k) == e.get(k):
            lines.append(f"  {k}: same")
        else:
            same = False
            lines.append(f"  {k}: DIFFERENT: the night {plan.get(k)}, the declaration's list {e.get(k)}")
    want = e["circuits_sha256"]
    diff = sorted(n for n in set(sha) | set(want) if sha.get(n) != want.get(n))
    lines.append(f"  circuits: {len(sha) - len([n for n in diff if n in sha])} of {len(want)} sha256 the same"
                 + (f"; different or missing: {diff}" if diff else ""))
    same = same and not diff
    lines.append("  SAME AS THE DECLARATION'S LISTS" if same else
                 "  DIFFERENT FROM THE DECLARATION'S LISTS: the night's draw holds (declaration, section 3b)")
    print("\n".join(lines))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], sys.argv[2]))
