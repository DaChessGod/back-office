"""Tasks follow the teaching order: every task's needs come earlier in the list, every idea's
required task opens with a lesson and an example, and the Reference tab opens in order too."""
import json, os
here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
G = json.load(open(os.path.join(here, "desks.json")))
order = [t for st in G["stages"] for t in st["tasks"]]
intro_of = {x["desk"]: x["steps"] for x in G["intros"].values()}
for st in G["stages"]:
    for t, ns in st.get("needs", {}).items():
        for n in ns:
            assert order.index(n) < order.index(t), (t, n)
    for c in st["core"]:
        steps = intro_of.get(c, []) + G["lessons"].get(c, [])
        assert steps, ("no lesson", c)
        first = steps[0]
        assert first["title"] != "Now the task" and first["example"].strip(), ("lesson must open with an idea and an example", c)
    # a stage's intro sits on its first required task
    sid = st["id"]
    if sid in G["intros"]:
        assert G["intros"][sid]["desk"] == st["core"][0], (sid, G["intros"][sid]["desk"])
for sec in G["reference"]:
    assert sec["after"] in order, sec["id"]
print("order ok")
