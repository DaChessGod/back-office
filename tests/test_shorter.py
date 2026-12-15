"""The "could be shorter" tips: each pattern fires on its long-hand form, stays quiet on the short
form, and only names tools from Reference sections the player has opened."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import engine

ALL = ["list", "loops", "func", "dict", "set", "str", "np", "mask", "pd", "comp"]
CASES = {
    "comp": ("out = []\nfor x in xs:\n    if x > 3:\n        out.append(x * 2)\n", "out = [x * 2 for x in xs if x > 3]"),
    "sum": ("total = 0\nfor x in xs:\n    total += x\n", "total = sum(xs)"),
    "sumgen": ("total = 0\nfor x in xs:\n    if x > 5:\n        total = total + x * 2\n", None),
    "count": ("n = 0\nfor p in products:\n    if p == 'Life':\n        n += 1\n", None),
    "maxmin": ("best = xs[0]\nfor x in xs:\n    if x > best:\n        best = x\n", "best = max(xs)"),
    "join": ("s = ''\nfor w in words:\n    s += w + ', '\n", None),
    "direct": ("for i in range(len(xs)):\n    print(xs[i])\n", None),
    "zip": ("for i in range(len(names)):\n    print(names[i], ages[i])\n", None),
    "ternary": ("if age < 60:\n    rate = 0.06\nelse:\n    rate = 0.03\n", None),
    "boolret": ("def big(x):\n    if x > 5:\n        return True\n    else:\n        return False\n", "return x > 5"),
    "dictget": ("d = {}\nfor p in ps:\n    if p in d:\n        d[p] += 1\n    else:\n        d[p] = 1\n", None),
    "dictzip": ("d = {}\nfor k, v in zip(keys, vals):\n    d[k] = v\n", "d = dict(zip(keys, vals))"),
    "npwhere": ("new = premium * 1.0\nfor i in range(len(age)):\n    new[i] = premium[i] * (1.06 if age[i] < 60 else 1.03)\n", "new = premium * np.where(age < 60, 1.06, 1.03)"),
    "vector": ("out = premium * 0\nfor i in range(len(premium)):\n    out[i] = premium[i] * 1.06 + 5\n", "out = premium * 1.06 + 5"),
    "masksum": ("n = 0\nfor a in age:\n    if a > 60:\n        n += 1\n", "n = (age > 60).sum()"),
    "iterrows": ("for i, row in df.iterrows():\n    print(row)\n", None),
}
bad = 0
for key, (code, ex) in CASES.items():
    tips = json.loads(engine.shorter(code, ALL, ["age", "premium"]))
    keys = [t["key"] for t in tips]
    if key not in keys or (ex and tips[keys.index(key)]["ex"] != ex):
        print("FAIL", key, tips); bad += 1
    compile(tips[keys.index(key)]["gen"] if key in keys else "", "gen", "exec")
for code in ["new = np.where(age < 60, premium * 1.06, premium * 1.03)\n", "total = sum(xs)\n", "out = [x for x in xs]\n", "def f(:\n"]:
    if json.loads(engine.shorter(code, ALL, ["age", "premium"])):
        print("FAIL quiet", code); bad += 1
if json.loads(engine.shorter(CASES["comp"][0], ["list"], [])):
    print("FAIL gating"); bad += 1
assert not bad
print("shorter ok", len(CASES), "patterns")
