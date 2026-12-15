"""Measures ticks for the loop and fast answers at several book sizes; writes tools/ticks.json."""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
sys.path[:0] = [root, os.path.join(root, "tests")]
import engine
from solutions import LOOP, FAST
out = {}
for d in engine.DESKS:
    out[d] = {}
    for n in (300, 1000, 3000, 10000, 30000):
        row = {}
        for kind, src in (("loop", LOOP), ("fast", FAST)):
            if d not in src: continue
            r = json.loads(engine.run_day(d, 3, n, src[d], "numpy,toolkit,pandas,matplotlib,pytest", False))
            row[kind] = r["ticks"] if r["correct"] else None
            row["rows"] = r["rows"]
        out[d][n] = row
json.dump(out, open(os.path.join(here, "ticks.json"), "w"), indent=0)
print("ok")
