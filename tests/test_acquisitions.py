"""Checks acquisitions: every portfolio names a real line with tasks, tier II follows tier I, and the engine's
row counts with bought-in volume match what the page works out (the page mirrors rows_for in JavaScript)."""
import json, os, sys
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, root)
import engine
G = json.load(open(os.path.join(root, "desks.json")))
D = {d["id"]: d for d in G["desks"]}
fails = []
ports = [it for it in G["shop"] if it["kind"] == "port"]
ids = {it["id"] for it in ports}
for it in ports:
    if it["line"] not in G["lines"] or not any(d.get("line") == it["line"] for d in D.values()):
        fails.append(f"{it['id']}: line {it['line']} has no tasks")
    if it.get("after") and it["after"] not in ids:
        fails.append(f"{it['id']}: after {it['after']} is not a portfolio")
    if it.get("boss") and not D.get(it["boss"], {}).get("boss"):
        fails.append(f"{it['id']}: {it['boss']} is not a boss")
    if not 1 < it["factor"] <= 2 or it["price"] <= 0:
        fails.append(f"{it['id']}: factor {it['factor']} price {it['price']}")


def js_rows(d, n, factor, rush):
    k = D[d]["rows_kind"]
    m = (max(60, n // 5) if k == "fifth" else min(n, 2000) if k == "cap" else 2 * n if k == "double"
         else max(30, n // 20) if k == "members" else max(30, min(n // 10, 400)) if k == "claims" else n)
    if factor != 1:
        m = int(m * factor)   # Math.floor on a positive number
    return m * 5 if rush else m


for line in G["lines"]:
    desks = [d for d in D if D[d].get("line") == line]
    for factor in (1.5, 2.0):
        engine.set_portfolio(json.dumps({"vol": {d: factor for d in desks}, "rush": desks}))
        for d in desks:
            for n in (300, 1000, 3000, 10000, 30000):
                for ev in ("", "rush"):
                    a, b = engine.rows_for(d, n, ev), js_rows(d, n, factor, ev == "rush")
                    if a != b:
                        fails.append(f"{d} n={n} x{factor} {ev}: engine {a}, page {b}")
engine.set_portfolio("{}")
d = next(d for d in D if D[d].get("line") == "brokers")
if engine.rows_for(d, 3000) != js_rows(d, 3000, 1, False):
    fails.append("portfolio didn't clear")
# a desk with volume gets a bigger inbox from the engine too
engine.set_portfolio(json.dumps({"vol": {"brokers": 2.0}, "rush": ["brokers"]}))
big = json.loads(engine.run_day("brokers", 3, 1000, "", "numpy,toolkit,pandas", False))["rows"]
engine.set_portfolio("{}")
small = json.loads(engine.run_day("brokers", 3, 1000, "", "numpy,toolkit,pandas", False))["rows"]
if big != 2 * small:
    fails.append(f"run_day rows with volume {big}, without {small}")
print("\n".join(fails) or "acquisitions ok")
sys.exit(1 if fails else 0)
