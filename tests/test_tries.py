"""Every task has scratchpad suggestions (TRIES in app.html), and each one runs on that task's inbox
with the tools its stage has. With NOPANDAS=1 it runs stages 1 to 3 with pandas blocked, as the browser does."""
import json, os, re, sys
if os.environ.get("NOPANDAS"):
    sys.modules["pandas"] = None; sys.modules["matplotlib"] = None
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, here)
import engine
G = json.load(open(os.path.join(here, "desks.json")))
app = open(os.path.join(here, "app.html")).read()
block = app[app.index("const TRIES = {"):app.index("function renderTries")]
TRIES = {m.group(1): json.loads(m.group(2)) for m in re.finditer(r"^  (\w+): (\[.*\]),$", block, re.M)}
tools_of = [",".join(s["tools"]) for s in G["stages"]]
bad = []
for d in G["desks"]:
    tools = tools_of[d["stage"]]
    if os.environ.get("NOPANDAS") and "pandas" in tools:
        continue
    if not TRIES.get(d["id"]):
        bad.append(f"{d['id']}: no scratchpad suggestions"); continue
    for t in TRIES[d["id"]]:
        r = json.loads(engine.scratch(d["id"], 1, 300, t, tools, True))
        if r["error"] and not (d["id"] == "codereview" and "frequency must be" in r["error"]):   # that one shows the error on purpose
            bad.append(f"{d['id']}: {t!r} -> {r['error'][-160:]}")
print("\n".join(bad) if bad else "tries ok")
