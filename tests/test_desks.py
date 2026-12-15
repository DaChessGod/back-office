"""Checks every desk on several days and book sizes. Run: python tests/test_desks.py"""
import json, os, sys
here = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(here)); sys.path.insert(0, here)
import engine
from solutions import LOOP, FAST, WRONG, PLAIN, FIXED

G = json.load(open(os.path.join(os.path.dirname(here), "desks.json")))
STARTER = {d["id"]: d["starter"] for d in G["desks"]}
ALL = "numpy,toolkit,pandas,matplotlib,pytest"
OOP = ("products", "office", "launch", "portfolio", "propclass")   # classes: a few dozen ticks even done well
BOSS = ("reconcile", "debitrun", "bordereau", "portfolio")   # chained bosses: a handful more lines
WIDE = ("closeday", "debitday", "schemequote", "bankclose", "recoveries", "bookobject", "capital", "varback")   # bosses that cover a whole stage, and a short sum of binomial terms
SEQ = {d["id"] for d in G["desks"] if d.get("eff_lin")}       # row-at-a-time work: ticks grow with the rows
SUPER = {d["id"] for d in G["desks"] if d.get("super")}       # super bosses: a few dozen lines even done well
fails = []

def run(desk, day, n, code, tools=ALL, event=""):
    return json.loads(engine.run_day(desk, day, n, code, tools, False, event))

def expect(cond, what):
    if not cond:
        fails.append(what)

for d in engine.DESKS:
    for n in (300, 3000, 30000):
        for day in (1, 2, 17, 365):
            r = run(d, day, n, FAST[d])
            expect(r["correct"] and (r["ticks"] <= 8 or d in BOSS and r["ticks"] <= 12 or d in OOP and r["ticks"] <= 200
                                     or d == "fstring" and r["ticks"] <= 40 or d in SUPER and r["ticks"] <= 80 or d in WIDE and r["ticks"] <= 60 or d in SEQ and r["ticks"] <= 60 * r["rows"] + 200), f"{d} fast n={n} day={day}: {r['ticks']} {r['error']} {[c['msg'] for c in r['checks'] if not c['ok']]}")
            w = run(d, day, n, WRONG[d])
            expect(not w["correct"], f"{d} wrong passed n={n} day={day}")
        if d not in ("risk", "catastrophe", "orsa", "codereview", "testparam", "fstring", "superpandas", "linechart", "testfix", "seedpractice", "mcci", "chisq", "supersim", "capital", "bookobject", "recoveries", "nbcounts", "permtest", "varback", "corrcoef", "corrsim") and n <= 3000:   # whole-table or simulation work: no row loop to measure
            for day in (1, 9):
                r = run(d, day, n, LOOP[d])
                expect(r["correct"] and (r["ticks"] >= r["rows"] or d == "office"), f"{d} loop n={n} day={day}: {r['ticks']} {r['error']}")
    s = run(d, 1, 300, STARTER[d])
    expect(s["correct"] == (d == "billing"), f"{d} starter correct={s['correct']} err={s['error']}")

# stage 1 tasks can be done in plain Python, with no numpy
for d, code in PLAIN.items():
    for day in (1, 5):
        r = run(d, day, 300, code, "")
        expect(r["correct"], f"{d} plain day={day}: {r['error']}")

# office crises: unpatched scripts fail, patched ones pass, and still pass on a normal day
for ev, fixes in FIXED.items():
    for d, code in fixes.items():
        for day in (3, 8):
            for n in (300, 3000):
                expect(run(d, day, n, code, ALL, ev)["correct"], f"{ev} fix {d} day={day} n={n}")
                expect(not run(d, day, n, FAST[d], ALL, ev)["correct"], f"{ev} should break {d} day={day} n={n}")
                expect(run(d, day, n, code)["correct"], f"{ev} fix {d} works on a normal day")
for d in engine.DESKS:   # an event that doesn't touch a desk leaves it alone
    for ev in engine.EVENT_DESKS:
        if d not in engine.EVENT_DESKS[ev] and ev != "rush":
            expect(run(d, 4, 300, FAST[d], ALL, ev)["correct"], f"{ev} shouldn't touch {d}")
r = run("billing", 3, 30000, LOOP["billing"], ALL, "rush"); expect(r["capped"], "rush jams a loop at 30000")
r = run("billing", 3, 300, FAST["billing"], ALL, "rush"); expect(r["correct"] and r["rows"] == 1500, "rush makes 5x rows")
# the chart comes back as a picture, and a figure in the scratchpad shows as one too
r = run("wallchart", 2, 300, FAST["wallchart"]); expect(r.get("chart", "").startswith("data:image/png"), "chart png")
s = json.loads(engine.scratch("wallchart", 1, 300, "fig, ax = plt.subplots()\nax.bar([1, 2], [3, 4])\nfig", ALL, True)); expect((s.get("image") or "").startswith("data:image/png"), "scratch image")
# code review: tests that miss bugs, or fail on good code, don't pass; a stuck test can't hang the page
r = run("codereview", 1, 300, "def test_a():\n    assert instalment(1000, 12) == 83.34\n"); expect(not r["correct"] and "correct version" in r["checks"][0]["msg"], "test failing on good code")
r = run("codereview", 1, 300, "def test_a():\n    while True:\n        pass\n"); expect(not r["correct"], "stuck test")
r = run("codereview", 1, 300, "import pytest\ndef test_b():\n    with pytest.raises(ValueError):\n        instalment(10, 5)\n"); expect(not r["correct"] and "1 of 4" in r["checks"][0]["msg"], "pytest import + partial: " + r["checks"][0]["msg"])
# stage 6 tools are gated
r = run("wallchart", 1, 300, "fig, ax = plt.subplots()", "numpy,pandas"); expect(r["error"] and "stage 6" in r["error"], "plt gated")

# loops can't make it at the big book on the heavy desks
for d in ("underwriting", "quotes", "experience"):
    r = run(d, 3, 30000, LOOP[d])
    expect(r["capped"] and not r["correct"], f"{d} loop at 30000 should hit closing")

# tools are gated
r = run("billing", 1, 300, "total = np.sum(premiums)", "")
expect(r["error"] and "stage 2" in r["error"], "np without numpy should say when numpy opens: " + str(r["error"]))
r = run("billing", 1, 300, "import numpy\ntotal = numpy.sum(premiums)", "")
expect(r["error"] and "isn't in your office" in r["error"], "import numpy gated")
r = run("billing", 1, 300, "import re", "numpy")
expect(r["error"] and "stage 4" in r["error"], "re gated until the toolkit stage: " + str(r["error"]))
r = run("billing", 1, 300, "from datetime import date\nx = f'{date(2026, 4, 1):%d %B %Y}'\ntotal = np.sum(premiums)", "numpy,toolkit")
expect(r["correct"] and not r["error"], "date formatting works with the toolkit: " + str(r["error"]))
r = run("billing", 1, 300, "import os", ALL)
expect(r["error"] and "os" in r["error"], "os gated")
# sum() on a list is charged per item
r = run("billing", 1, 300, "total = sum(premiums)", ALL)
expect(r["correct"] and r["ticks"] == 301, f"sum charged: {r['ticks']}")
# errors, syntax, runaway loops, print
r = run("billing", 1, 300, "total = 1 +", ALL); expect("SyntaxError" in r["error"], "syntax")
r = run("billing", 1, 300, "x = 1\ntotal = premiums[999999]", ALL); expect(r["errline"] == 2, "errline")
r = run("billing", 1, 300, "while True:\n    pass", ALL); expect(r["capped"], "runaway capped")
r = run("billing", 1, 300, "print('hi')\ntotal = np.sum(premiums)", ALL); expect(r["out"] == "hi\n" and r["correct"], "print")
# days really differ
a = engine.make("billing", 1, 300)[1]["total"]; b = engine.make("billing", 2, 300)[1]["total"]
expect(a != b, "days differ")
# a hard-coded answer from day 1 fails on day 2
r = run("billing", 2, 300, f"total = {a!r}", ALL); expect(not r["correct"], "hard-coding fails")
# events kept for animation
r = json.loads(engine.run_day("billing", 1, 300, LOOP["billing"], ALL, True)); expect(len(r["events"]) > 100, "events")
# "Show one way" on pandemic-hit tasks passes on a pandemic day too, and still earns gold
SHOWN = {d["id"]: d for d in G["desks"]}
for d in engine.SHOCKED:
    for ev in ("", "pandemic"):
        r = run(d, 5, 300, SHOWN[d]["solution"], ALL, ev)
        expect(r["correct"] and r["ticks"] <= SHOWN[d]["gold"], f"shown answer for {d} event={ev!r}: {r['ticks']} {r['error']}")

# scratchpad: notebook-style, remembers variables, never charged
s = json.loads(engine.scratch("reports", 1, 300, "policies.shape", ALL, True)); expect(s["value"] == "(300, 6)", "scratch value " + str(s))
s = json.loads(engine.scratch("reports", 1, 300, "x = 5", ALL)); expect(s["value"] is None and not s["error"], "scratch assign")
s = json.loads(engine.scratch("reports", 1, 300, "x * 2", ALL)); expect(s["value"] == "10", "scratch remembers")
s = json.loads(engine.scratch("reports", 1, 300, "print('a')\npolicies.head(2)", ALL)); expect(s["out"] == "a\n" and "policy_id" in s["value"], "scratch print+df")
s = json.loads(engine.scratch("billing", 1, 300, "x", ALL)); expect(s["error"] and "NameError" in s["error"], "scratch resets per desk")
s = json.loads(engine.scratch("billing", 1, 300, "while True:\n    pass", ALL)); expect(s["error"] and "stopped" in s["error"], "scratch runaway")
s = json.loads(engine.scratch("billing", 1, 300, "np.sum(premiums)", "")); expect("stage 2" in (s["error"] or ""), "scratch gating")
s = json.loads(engine.scratch("underwriting", 1, 300, "premiums = 1\npremiums", ALL, True))
s2 = json.loads(engine.run_day("underwriting", 1, 300, FAST["underwriting"], ALL, False)); expect(s2["correct"], "scratch doesn't touch the real inbox")

print("all good" if not fails else "\n".join(["FAILED:"] + fails))
sys.exit(1 if fails else 0)
