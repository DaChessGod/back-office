"""Every Reference example runs in the scratchpad of the task that opens it, with that stage's tools."""
import json, os, sys
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, here)
import engine
G = json.load(open(os.path.join(here, "desks.json")))
stage_of = {d["id"]: d["stage"] for d in G["desks"]}
bad = []
for sec in G["reference"]:
    tools = ",".join(G["stages"][stage_of[sec["after"]]]["tools"])
    for code, _ in sec["items"]:
        r = json.loads(engine.scratch(sec["after"], 1, 300, code, tools, True, "ref"))
        if r.get("error"):
            bad.append((sec["id"], code.split("\n")[0], r["error"]))
assert not bad, bad
print("reference ok")
