"""Stage 1 to 3 run before pandas is loaded in the browser. Block pandas and check those tasks still
generate, test and grade. Run: python tests/test_no_pandas.py"""
import json, os, sys
sys.modules["pandas"] = None          # import pandas now fails, as it does in the browser before stage 4
sys.modules["matplotlib"] = None
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(here)); sys.path.insert(0, here)
import engine
from solutions import LOOP, PLAIN, WRONG

G = json.load(open(os.path.join(os.path.dirname(here), "desks.json")))
tools_of = [",".join(st["tools"]) for st in G["stages"]]
early = {d["id"] for d in G["desks"] if "pandas" not in tools_of[d["stage"]]}
stage_of = {d["id"]: d["stage"] for d in G["desks"]}
fails = []
for d in sorted(early):
    for day in (1, 4, 17):
        tk = tools_of[stage_of[d]] or "numpy"
        for code, tools, want in ((PLAIN.get(d) or LOOP[d], "" if d in PLAIN else tk, True), (WRONG[d], tk, False)):
            if d in PLAIN or "pd." not in code:
                r = json.loads(engine.run_day(d, day, 300, code, tools, False, ""))
                if r["correct"] != want or (r["error"] and "pandas" in r["error"]):
                    fails.append(f"{d} day {day} want={want}: {r['error']} {[c['msg'] for c in r['checks'] if not c['ok']][:2]}")
    # the free scratchpad and lesson runs build the same inbox
    s = json.loads(engine.scratch(d, 1, 300, "1", "")) if hasattr(engine, "scratch") else {}
    if s.get("error") and "pandas" in s["error"]:
        fails.append(f"{d} scratch: {s['error'][:120]}")
print("\n".join(fails) if fails else "no pandas ok")
# and every lesson for those stages
import subprocess
out = subprocess.run([sys.executable, os.path.join(here, "test_lessons.py")], env={**os.environ, "NOPANDAS": "1"},
                     capture_output=True, text=True).stdout.strip()
print("lessons without pandas:", out[-300:])
out = subprocess.run([sys.executable, os.path.join(here, "test_tries.py")], env={**os.environ, "NOPANDAS": "1"},
                     capture_output=True, text=True).stdout.strip()
print("scratchpad suggestions without pandas:", out[-300:])
