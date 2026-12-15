"""Build index.html from app.html + engine.py + desks.json (run make_desks.py first if you edit desks)."""
import json, os
here = os.path.dirname(os.path.abspath(__file__))
read = lambda n: open(os.path.join(here, n), encoding="utf-8").read()
engine = read("engine.py")
game = json.dumps(json.loads(read("desks.json")), ensure_ascii=False)
assert "</script" not in engine.lower() and "</script" not in game.lower()
html = read("app.html").replace("{{GAME}}", game).replace("{{ENGINE}}", engine)
open(os.path.join(here, "index.html"), "w", encoding="utf-8").write(html)
print("index.html", len(html), "bytes")
