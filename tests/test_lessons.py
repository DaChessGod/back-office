"""Runs every lesson step: the example must run, the check must fail before the answer and pass after it.
Each step runs with the tools its stage has, so stage 1 lessons must work in plain Python."""
import json, sys, os
if os.environ.get("NOPANDAS"):   # as in the browser before stage 4: pandas isn't loaded at all
    sys.modules["pandas"] = None; sys.modules["matplotlib"] = None
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, here)
import engine
from lessons import LESSONS, INTROS
data = json.load(open(os.path.join(here, "desks.json")))
stage_of = {d["id"]: d["stage"] for d in data["desks"]}
tools_of = [",".join(s["tools"]) for s in data["stages"]]
bad = []
def sc(desk, code, tools, fresh, day, n):
    return json.loads(engine.scratch(desk, day, n, code, tools, fresh))
runs = [(desk, steps, tools_of[stage_of[desk]]) for desk, steps in LESSONS.items()]
for i, (sid, intro) in enumerate(INTROS.items()):
    k = [s["id"] for s in data["stages"]].index(sid)
    assert stage_of[intro["desk"]] == k, sid
    runs.append((intro["desk"], intro["steps"], tools_of[k]))
if os.environ.get("NOPANDAS"):
    runs = [r for r in runs if "pandas" not in r[2]]
for desk, steps, tools in runs:
    assert desk in engine.DESKS, desk
    for n in (300, 3000, 30000):
      for day in (0, 1, 7):
        for i, s in enumerate(steps):
            r = sc(desk, s["example"], tools, i == 0, day, n)
            if r["error"]: bad.append((desk, i, "example", r["error"][-200:]))
            if "check" in s:
                r = sc(desk, "bool(" + s["check"] + ")", tools, False, day, n)
                if not r["error"] and r["value"] == "True": bad.append((desk, i, "check passes with nothing"))
                r = sc(desk, s["answer"], tools, False, day, n)
                if r["error"]: bad.append((desk, i, "answer", r["error"][-200:]))
                r = sc(desk, "bool(" + s["check"] + ")", tools, False, day, n)
                if r["value"] != "True": bad.append((desk, i, "check fails on answer", r))
            if not tools and ("np." in s["example"] or "np." in s.get("answer", "")):
                bad.append((desk, i, "uses np before numpy"))
print(bad or "lessons ok")
