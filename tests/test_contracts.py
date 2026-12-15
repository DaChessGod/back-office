"""Checks the client contracts data in desks.json: every contract names a real line or rule, every line has
enough tasks to sign it, and the month-end contract has rush tasks to work with."""
import json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(os.path.join(root, "desks.json")))
D = {d["id"]: d for d in G["desks"]}
fails = []
rush = next(e["desks"] for e in G["events"] if e["id"] == "rush")
for c in G["contracts"]:
    if c["rule"] in ("line_all", "line_eff"):
        n = sum(1 for d in D.values() if d.get("line") == c["line"])
        if c["line"] not in G["lines"] or n < c.get("min_tasks", 0):
            fails.append(f"{c['id']}: line {c['line']} has {n} tasks")
    elif c["rule"] == "monthend":
        if sum(1 for d in rush if d in D and D[d]["stage"] < c["opens"]) < c.get("min_tasks", 0):
            fails.append(f"{c['id']}: not enough rush tasks open by stage {c['opens']}")
    elif c["rule"] not in ("nojam", "large"):
        fails.append(f"{c['id']}: unknown rule {c['rule']}")
    if c["opens"] < 2 or c["opens"] > len(G["stages"]):
        fails.append(f"{c['id']}: opens at stage {c['opens']}")
for d in D.values():
    if "line" in d and d["line"] not in G["lines"]:
        fails.append(f"{d['id']}: unknown line {d['line']}")
print("\n".join(fails) or "contracts ok")
sys.exit(1 if fails else 0)
