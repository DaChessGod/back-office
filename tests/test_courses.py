"""Runs every Staff training step in its section's scratchpad, with that stage's tools, in the "course" slot:
the example must run, the check must fail before the answer and pass after it.
Courses use only what their stage allows: no numpy before numpy, no pandas before pandas."""
import json, sys, os
if os.environ.get("NOPANDAS"):
    sys.modules["pandas"] = None; sys.modules["matplotlib"] = None
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, here)
import engine
data = json.load(open(os.path.join(here, "desks.json")))
stage_of = {d["id"]: d["stage"] for d in data["desks"]}
tools_of = [",".join(s["tools"]) for s in data["stages"]]
only = set(sys.argv[1].split(",")) if len(sys.argv) > 1 else None
bad, n_steps, missing = [], 0, []
def sc(desk, code, tools, fresh):
    return json.loads(engine.scratch(desk, 0, 300, code, tools, fresh, "course", ""))
for sec in data["reference"]:
    if only and sec["id"] not in only:
        continue
    steps = sec.get("course") or []
    if len(steps) < 6:
        missing.append((sec["id"], len(steps)))
    desk = sec["after"]; tools = tools_of[stage_of[desk]]
    if os.environ.get("NOPANDAS") and "pandas" in tools:
        continue
    for i, s in enumerate(steps):
        n_steps += 1
        for k in ("title", "body", "example", "task", "check", "answer"):
            if not s.get(k): bad.append((sec["id"], i, "no " + k))
        r = sc(desk, s["example"], tools, True)  # the game runs each step fresh: its example, then the answer
        if r["error"]: bad.append((sec["id"], i, "example", r["error"][-300:]))
        r = sc(desk, "bool(" + s["check"] + ")", tools, False)
        if not r["error"] and r["value"] == "True": bad.append((sec["id"], i, "check passes with nothing"))
        r = sc(desk, s["answer"], tools, False)
        if r["error"]: bad.append((sec["id"], i, "answer", r["error"][-300:]))
        r = sc(desk, "bool(" + s["check"] + ")", tools, False)
        if r["value"] != "True": bad.append((sec["id"], i, "check fails on answer", r.get("error") or r.get("value")))
        code = s["example"] + s["answer"]
        if "numpy" not in tools and "np." in code: bad.append((sec["id"], i, "np before numpy"))
        if "pandas" not in tools and "pd." in code: bad.append((sec["id"], i, "pd before pandas"))
print("steps", n_steps)
if missing: print("thin or missing courses:", missing)
print(bad or "courses ok")
