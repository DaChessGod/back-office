"""Balance simulations for def insure(): many player types through the whole game.

Uses the real economy, shop, contracts, models and courses from desks.json, and tick counts
from tools/ticks.json (python tools/ticks.py remakes it). Each player plays every stage's
tasks while the shift runs, buys from the shop by a strategy, and maybe idles.
Run: python tools/balance.py            (the summary table)
     python tools/balance.py items      (what each shop item costs and pays back, for each player)
"""
import json, os, random, sys, math
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
G = json.load(open(os.environ.get("DESKS") or os.path.join(root, "desks.json")))
T = json.load(open(os.path.join(here, "ticks.json")))
RT = json.load(open(os.path.join(here, "runtime.json")))   # CPython seconds per task per day (tools/runtime.py)
PYODIDE = float(os.environ.get("PYODIDE", 2.0))            # the browser's Python is about this much slower
REAL = os.environ.get("REAL", "1") == "1"                  # 0: ignore how long the scripts take to run
E, SHOP, STAGES = G["econ"], G["shop"], G["stages"]
DESK = {d["id"]: d for d in G["desks"]}
CON = {c["id"]: c for c in G.get("contracts", [])}
MODELS = {m["id"]: m for m in G.get("models", [])}
RUSH = next((e["desks"] for e in G.get("events", []) if e["id"] == "rush"), [])
REF = G["reference"]

def rows_base(d, n):
    k = DESK[d]["rows_kind"]
    return {"fifth": max(60, n // 5), "cap": min(n, 2000), "double": 2 * n, "members": max(30, n // 20),
            "claims": max(30, min(n // 10, 400))}.get(k, n)

def ticks_at(d, n, fast):
    m = min(T[d], key=lambda x: abs(math.log(int(x)) - math.log(max(n, 1))))
    t = T[d][m]; s = n / int(m)
    if fast or t.get("loop") is None and "loop" not in t:
        return t["fast"]
    if t.get("loop") is None:          # the loop can't finish at the measured size
        return 10 ** 9
    return t["loop"] * s

def runtime_at(d, n, fast):
    m = min(RT[d], key=lambda x: abs(math.log(int(x)) - math.log(max(n, 1))))
    r = RT[d][m]; v = r.get("fast" if fast else "loop", r.get("fast", 0.01))
    return v * max(1, n / int(m)) if n > int(m) else v

class Office:
    def __init__(s, P):
        s.P = P; s.money = E["start_money"]; s.book = E["start_book"]; s.owned = set(); s.vol = {}; s.fx = {}
        s.staffed = {}; s.signed = {}; s.trained = set(); s.minute = 0.0; s.day = 0; s.open_stage = 0
        s.log = []; s.items = {}; s.jams = 0; s.boss_pay = []; s.crisis = 0; s.crisis_due = 0; s.last_crisis = -1e9
        s.passes_since = 0
    def perk(s, k, start=1.0):
        v = start
        for it in SHOP:
            if it["id"] in s.owned and k in it.get("effect", {}):
                v = max(v, it["effect"][k]) if k == "closing" else v * it["effect"][k]
        return v
    def f(s, k): return s.fx.get(k, 1)
    def rows(s, d): return int(int(rows_base(d, s.book) * s.vol.get(DESK[d].get("line"), 1)) * s.f("vol"))
    def ticks(s, d):
        n = int(s.book * s.vol.get(DESK[d].get("line"), 1) * s.f("vol"))
        return ticks_at(d, n, s.staffed[d])
    def cut(s, d):
        return E.get("train_cut", 0.85) ** sum(1 for sec in REF if sec["id"] in s.trained and d in sec.get("covers", []))
    def con_fees(s, c):
        st = s.staffed
        ids = [d for d in st if DESK[d].get("line") == c["line"]] if c.get("line") else [d for d in st if d in RUSH] if c["rule"] == "monthend" else list(st)
        return ids, sum(DESK[d]["rate"] * s.rows(d) * (s.perk("gold_fee") if st[d] else 1) for d in ids)
    def con_day(s, c):
        ids, fe = s.con_fees(c)
        if c["rule"] == "line_eff" and not all(s.staffed[d] for d in ids): return 0
        if c["rule"] == "monthend": return c["days"] * fe / E["monthend_every"]
        if c["rule"] == "large" and s.book < c["book"]: return 0
        if c["rule"] == "nojam" and not s.P.get("careful", True): return 0
        return c["share"] * fe
    def key(s):
        return (s.book, tuple(sorted(s.owned)), tuple(sorted(s.vol.items())), tuple(sorted(s.fx.items())),
                tuple(sorted(s.staffed.items())), tuple(sorted(s.signed)), len(s.trained))
    def income(s, extra=None):
        k = (s.key(), extra["id"] if extra else None)
        c = s.__dict__.setdefault("_cache", {})
        if k not in c:
            if len(c) > 20000: c.clear()
            c[k] = s._income(extra)
        return c[k]
    def _income(s, extra=None):
        """(net a day, minutes a day). extra: a shop item to price in as if owned."""
        if extra: s.owned.add(extra["id"]); old = dict(s.vol)
        if extra and extra["kind"] == "port": s.vol[extra["line"]] = extra["factor"]
        book0 = s.book
        if extra and extra["kind"] == "book": s.book = extra["book"]
        fe = sum(s.con_day(CON[c]) for c in s.signed) * s.f("con"); w = tk = 0
        close = s.perk("closing", 100000) * s.f("closing")
        for d, fast in s.staffed.items():
            t = s.ticks(d)
            if t > close: continue      # jams: off the floor until the player rewrites it
            fe += DESK[d]["rate"] * s.rows(d) * (s.perk("gold_fee") if fast else 1)
            w += t * E["wage"] * s.perk("wage") * s.cut(d)
            el = DESK[d].get("eff_lin"); r = s.rows(d)
            tk += max(0, t - (el[0] + el[1] * r)) if el else t
        dm = min(E["max_day_ms"], E["day_ms"] * s.perk("day") * s.f("day") + tk * E["ms_per_tick"] * s.f("tick")) / 60000
        if REAL and s.staffed:   # the page runs every script, then animates the busiest six (about a third of a second each)
            rt = sum(runtime_at(d, int(s.book * s.vol.get(DESK[d].get("line"), 1) * s.f("vol")), f) for d, f in s.staffed.items())
            dm = PYODIDE * rt / 60 + max(dm, min(6, len(s.staffed)) * 0.35 / 60)
        if extra:
            s.owned.discard(extra["id"]); s.vol = old; s.book = book0
        return fe - w, dm
    def per_min(s, extra=None):
        n, dm = s.income(extra); return n / dm
    def run_until(s, t_end):
        while s.minute < t_end:
            if s.staffed: n, dm = s.income()
            else: n, dm = 0, E["day_ms"] / 60000
            s.money += n; s.minute += dm; s.day += 1
            s.shop()
            if s.crisis_due >= E["crisis_every"] and s.minute - s.last_crisis >= E["crisis_gap_min"]:
                s.crisis += 1; s.crisis_due = 0; s.last_crisis = s.minute
                # a crisis takes its tasks off for its days unless patched; an active player patches in ~2 minutes
                hit = 6 * s.perk("crisis_days")
                s.money -= hit * max(0, n) * 0.15 if s.P.get("idle_min", 0) == 0 else hit * max(0, n) * 0.3
        s.money = s.money
    def avail(s):
        out = []
        for it in SHOP:
            if it["id"] in s.owned or (it["kind"] == "book" and it["book"] <= s.book): continue
            if it.get("after") and it["after"] not in s.owned: continue
            need = int(it["needs"].split(":")[1]) - 1 if it.get("needs") else 0
            if need > s.open_stage: continue
            if it.get("into") and sum(1 for st in STAGES[need:] for t in st["tasks"] if t in s.staffed) < it["into"]: continue
            if it["kind"] == "port" and it.get("boss") and s.open_stage <= DESK[it["boss"]]["stage"]: continue
            out.append(it)
        return out
    def note_open(s, it):
        if it["id"] in s.items: return
        pm = s.per_min(); gain = s.per_min(it) - pm
        s.items[it["id"]] = {"open": s.minute, "bank": s.money, "pm": pm, "price": it["price"], "gain": gain,
                             "afford_min": max(0, it["price"] - s.money) / pm if pm > 0 else None,
                             "payback_min": it["price"] / gain if gain > 0 else None}
    def take(s, it):
        s.money -= it["price"]; s.owned.add(it["id"]); s.items[it["id"]]["bought"] = s.minute
        if it["kind"] == "book": s.book = it["book"]
        if it["kind"] == "port": s.vol[it["line"]] = it["factor"]
    def shop(s):
        st = s.P.get("shop", "books")
        av = s.avail()
        for it in av: s.note_open(it)
        if st == "none": return
        books = sorted((it for it in av if it["kind"] == "book"), key=lambda it: it["book"])
        perks = [it for it in av if it["kind"] == "perk" or (it["kind"] == "port" and s.P.get("acq"))]
        office = sorted((it for it in av if it["kind"] == "office"), key=lambda it: it["price"])
        # a careful buyer only buys what pays back: books only help fast scripts
        if st == "smart":
            def gain(it): return s.per_min(it) - s.per_min()
            cand = [it for it in books + perks if gain(it) > 0]
            cand.sort(key=lambda it: it["price"] / gain(it))
            for it in cand[:1]:
                if s.money >= it["price"]: s.take(it)
        else:
            if books and (st == "books" or not perks):
                if s.money >= books[0]["price"]: s.take(books[0]); books = books[1:]
            reserve = books[0]["price"] if books and st == "books" else 0
            for it in sorted(perks, key=lambda it: it["price"]):
                if s.money - it["price"] >= reserve: s.take(it)
            if st == "perks" and books and s.money >= books[0]["price"]: s.take(books[0])
        if not books and not [p for p in perks if p["id"] not in s.owned]:
            for it in office:
                if s.money >= it["price"] * 2: s.take(it)
        if s.P.get("contracts"):
            slots = max([n for stg, n in E.get("contract_slots", []) if s.open_stage + 1 >= stg] or [0])
            for c in sorted(CON.values(), key=s.con_day, reverse=True):
                if len(s.signed) >= slots: break
                ids, _ = s.con_fees(c)
                if c["id"] in s.signed or s.open_stage + 1 < c["opens"] or len(ids) < c.get("min_tasks", 0) or s.con_day(c) <= 0: continue
                price = max(500, E["contract_sign_days"] * s.con_day(c))
                s.items.setdefault("contract " + c["id"], {"open": s.minute, "bank": s.money, "pm": s.per_min(), "price": price,
                    "afford_min": None, "payback_min": price / (s.con_day(c) / s.income()[1]) if s.con_day(c) > 0 else None})
                if s.money >= price * 1.5: s.money -= price; s.signed[c["id"]] = s.day; s.items["contract " + c["id"]]["bought"] = s.minute
        want = s.P.get("model")
        if want and not s.fx and s.open_stage + 1 >= E.get("model_stage", 3):
            s.money -= max(E.get("model_switch_min", 1000), E.get("model_switch_days", 5) * max(0, s.income()[0]))
            before = s.per_min(); s.fx = dict(MODELS[want]["fx"]); s.model_gain = s.per_min() / before if before > 0 else 0
    def first_pass(s, d, boss):
        daily = DESK[d]["rate"] * s.rows(d) if s.staffed else 0
        pm = max(0, s.per_min()) if s.staffed else 0
        ob = E.get("first_pass_minutes", {})
        sup = DESK[d].get("super")
        first = max(daily * (E["super_bonus_days"] if sup else E["bonus_days"]), pm * ob.get("super" if sup else "boss" if boss else "task", 0))
        stars = 3 if s.staffed.get(d) else 2
        medals = max(daily * E["star_days"] * stars, stars * pm * ob.get("star", 0))
        if boss: s.boss_pay.append((first + medals) / pm if pm else 0)
        return first + medals

def play(P, seed=0):
    rnd = random.Random(seed); s = Office(P)
    for k, st in enumerate(STAGES):
        groups = st.get("groups") or [["", st["tasks"]]]
        core = st.get("core") or st["tasks"][:st["need"]]
        tasks = list(core) if P.get("core_only") else [t for g in groups for t in g[1]]
        tasks = [t for t in tasks if t in core] + [t for t in tasks if t not in core]
        if not P.get("core_only"):   # extras after the boss for a completionist, before it otherwise doesn't matter much
            plan = [(t, False) for t in core] + [(st["boss"], True)] + [(t, False) for t in tasks if t not in core]
            if st.get("super") and P.get("supers"): plan.append((st["super"], False))
        else:
            plan = [(t, False) for t in core] + [(st["boss"], True)]
        for d, boss in plan:
            s.run_until(s.minute + (P["boss_min"] if boss else P["task_min"]) * rnd.uniform(0.7, 1.3))
            ans = P["answers"]
            fast = ans == "fast" or (ans == "mix" and k >= 1) or (ans == "plain" and boss and k >= 2) or k == 6
            if ans == "plain" and k >= 1 and ticks_at(d, s.book, False) > s.perk("closing", 100000) * s.f("closing"):
                fast = True                   # a loop that can't finish gets rewritten with the stage's tools
            s.staffed[d] = fast
            s.money += s.first_pass(d, boss)
            if k >= 1: s.crisis_due += 1
            if P.get("upgrade") and k == 1:
                for x in s.staffed: s.staffed[x] = True
            if boss:
                s.open_stage = k + 1
                s.log.append((k + 1, s.minute, s.money, s.book, s.per_min()))
                if P.get("idle_min"): s.run_until(s.minute + P["idle_min"])
            if P.get("train"):        # does one course per task passed, in the sections open so far
                for sec in REF:
                    if sec["id"] not in s.trained and sec.get("after") in s.staffed and sec.get("course"):
                        s.run_until(s.minute + P.get("course_min", 8)); s.trained.add(sec["id"]); break
    s.total = s.minute
    return s

PLAYERS = {
    "steady, efficient":        dict(answers="fast", task_min=6, boss_min=10, shop="books"),
    "steady, plain loops":      dict(answers="plain", task_min=6, boss_min=10, shop="books"),
    "steady, mix":              dict(answers="mix", task_min=6, boss_min=10, shop="books", upgrade=True),
    "quick, efficient":         dict(answers="fast", task_min=3, boss_min=6, shop="books"),
    "slow, plain":              dict(answers="plain", task_min=10, boss_min=16, shop="books"),
    "core only, efficient":     dict(answers="fast", task_min=6, boss_min=10, shop="books", core_only=True),
    "perks first":              dict(answers="fast", task_min=6, boss_min=10, shop="perks"),
    "smart buyer":              dict(answers="mix", task_min=6, boss_min=10, shop="smart", upgrade=True),
    "no shop":                  dict(answers="fast", task_min=6, boss_min=10, shop="none"),
    "acquisitions":             dict(answers="fast", task_min=6, boss_min=10, shop="books", acq=True),
    "contracts":                dict(answers="fast", task_min=6, boss_min=10, shop="books", contracts=True),
    "contracts+acq":            dict(answers="fast", task_min=6, boss_min=10, shop="books", contracts=True, acq=True),
    "lean model":               dict(answers="fast", task_min=6, boss_min=10, shop="books", model="lean"),
    "volume model":             dict(answers="fast", task_min=6, boss_min=10, shop="books", model="volume"),
    "plain + volume":           dict(answers="plain", task_min=6, boss_min=10, shop="books", model="volume"),
    "trains every course":      dict(answers="mix", task_min=6, boss_min=10, shop="books", train=True, upgrade=True),
    "plain, trains":            dict(answers="plain", task_min=6, boss_min=10, shop="books", train=True),
    "idle 60 min a stage":      dict(answers="fast", task_min=6, boss_min=10, shop="books", idle_min=60),
    "idle 8 h after stage":     dict(answers="mix", task_min=6, boss_min=10, shop="books", idle_min=480, upgrade=True),
}

def fmt(x):
    for u, d in (("bn", 1e9), ("m", 1e6), ("k", 1e3)):
        if abs(x) >= d: return f"R{x / d:.1f}{u}"
    return f"R{x:.0f}"

if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "summary"
    only = sys.argv[2:] or list(PLAYERS)
    for name in only:
        P = PLAYERS[name]
        runs = [play(P, seed) for seed in range(int(os.environ.get("SEEDS", 1)))]
        s = runs[0]
        if mode == "summary":
            print(f"\n== {name}: {s.total / 60:.1f} h, bank {fmt(s.money)}, crises {s.crisis}, boss pay {', '.join(f'{b:.1f}' for b in s.boss_pay)} min of income")
            print("   " + " | ".join(f"s{k}: {m / 60:.1f}h {fmt(pm)}/min {fmt(mo)} bk{bk // 1000}k" for k, m, mo, bk, pm in s.log))
            if P.get("model"): print(f"   model gain x{getattr(s, 'model_gain', 0):.2f}")
            if P.get("train"): print(f"   trained {len(s.trained)} courses")
        else:
            print(f"\n== {name}")
            for i, v in s.items.items():
                pb = v["payback_min"]; af = v["afford_min"]
                print(f"   {i:<22} opens {v['open'] / 60:5.1f}h price {fmt(v['price']):>9} bank {fmt(v['bank']):>9} income {fmt(v['pm']):>8}/min "
                      f"wait {('%.0f' % af) if af is not None else '-':>5} min  payback {('%.0f' % pb) if pb else 'never':>6} min  bought {('%.1fh' % (v['bought'] / 60)) if 'bought' in v else '-'}")
