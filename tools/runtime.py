"""Measures how long each task's loop and fast answers take to run one shift day in CPython,
at each book size; writes tools/runtime.json (seconds). The browser's Python is slower, about 2x.
The shift runs every task on the floor each day, so this sets how long a day really takes."""
import json, os, sys, time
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
            engine.run_day(d, 3, n, src[d], "numpy,toolkit,pandas,matplotlib,pytest", True)
            t = time.perf_counter(); engine.run_day(d, 4, n, src[d], "numpy,toolkit,pandas,matplotlib,pytest", True)
            row[kind] = round(time.perf_counter() - t, 4)
        out[d][n] = row
json.dump(out, open(os.path.join(here, "runtime.json"), "w"), indent=0)
print("ok")
