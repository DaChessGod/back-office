"""Checks operating models: each model's numbers are sensible, and every task still works when a model adds
rows on top of an acquisition, with the engine and the page agreeing on the row count. Run: python tests/test_models.py"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(here)); sys.path.insert(0, here)
import engine
from solutions import FAST

G = json.load(open(os.path.join(os.path.dirname(here), "desks.json")))
D = {d["id"]: d for d in G["desks"]}
ALL = "numpy,toolkit,pandas,matplotlib,pytest"
fails = []
M = {m["id"]: m for m in G.get("models", [])}
if "standard" not in M or M["standard"]["fx"]:
    fails.append("standard must exist and change nothing")
for m in M.values():
    for k, v in m["fx"].items():
        if k not in ("day", "closing", "vol", "tick") or not 0 < v <= 3:
            fails.append(f"{m['id']}: odd effect {k}={v}")
    for k in ("name", "gain", "cost", "suits"):
        if not m.get(k):
            fails.append(f"{m['id']}: no {k}")


def js_rows(d, n, v):
    k = D[d]["rows_kind"]
    m = (max(60, n // 5) if k == "fifth" else min(n, 2000) if k == "cap" else 2 * n if k == "double"
         else max(30, n // 20) if k == "members" else max(30, min(n // 10, 400)) if k == "claims" else n)
    return int(m * v) if v != 1 else m   # Math.floor on a positive number


vols = sorted({m["fx"].get("vol", 1) for m in M.values()} - {1})
for base in vols:
    for acq in (1, 1.5, 2):
        v = acq * base
        engine.set_portfolio(json.dumps({"vol": {d: v for d in engine.DESKS}, "rush": []}))
        for d in engine.DESKS:
            for n in (300, 3000):
                if engine.rows_for(d, n) != js_rows(d, n, v):
                    fails.append(f"{d} n={n} x{v}: engine {engine.rows_for(d, n)}, page {js_rows(d, n, v)}")
            if acq == 1.5:
                continue
            for n, day in ((300, 4), (3000, 11)):
                r = json.loads(engine.run_day(d, day, n, FAST[d], ALL, False, ""))
                if not r["correct"]:
                    fails.append(f"{d} x{v} n={n} day={day}: {r['error']} {[c['msg'] for c in r['checks'] if not c['ok']]}")
engine.set_portfolio("{}")
print("\n".join(fails) or "models ok")
sys.exit(1 if fails else 0)
