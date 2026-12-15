"""Simulated play-throughs of def insure():: money over real time, shop timing and crises.

Reads the real economy and shop from desks.json and tick counts from tools/ticks.json
(made by tools/ticks.py). Run: python tools/simulate_economy.py
"""
import json, os, random
here = os.path.dirname(os.path.abspath(__file__)); root = os.path.dirname(here)
G = json.load(open(os.environ.get("DESKS") or os.path.join(root, "desks.json")))
T = json.load(open(os.path.join(here, "ticks.json")))
E, SHOP, STAGES = G["econ"], G["shop"], G["stages"]
DESK = {d["id"]: d for d in G["desks"]}
BOOKS = sorted({300} | {it["book"] for it in SHOP if it["kind"] == "book"})

rewards = []   # (stage, task, boss?, first-pass reward, income a minute just before it)
VOL = {}   # line -> volume factor from acquisitions (set ACQ=1 to buy them)
MODELS = {m["id"]: m for m in G.get("models", [])}
FX = {}    # the operating model in force (set MODEL=lean, volume or safe to switch to it once it opens)
fx = lambda k: FX.get(k, 1)

def rows(d, n):
    k = DESK[d]["rows_kind"]
    m = {"fifth": max(60, n // 5), "cap": min(n, 2000), "double": 2 * n, "members": max(30, n // 20),
         "claims": max(30, min(n // 10, 400))}.get(k, n)
    return int(int(m * VOL.get(DESK[d].get("line"), 1)) * fx("vol"))

def ticks(d, n, fast):
    n = int(n * VOL.get(DESK[d].get("line"), 1) * fx("vol"))
    t = T[d][str(n)] if str(n) in T[d] else None
    if t is None:   # book size not measured: scale the nearest one
        m = min(T[d], key=lambda x: abs(int(x) - n)); t = T[d][m]; s = n / int(m)
        return (t["fast"] if fast or t.get("loop") is None else t["loop"] * s)
    v = t["fast"] if fast else t.get("loop")
    return t["fast"] if v is None else v

def play(task_min, boss_min, upgrade, seed=0, verbose=False, perks_on=True):
    rnd = random.Random(seed)
    # play each stage: its needed tasks, then its boss
    plan = []
    for k, st in enumerate(STAGES):
        must = st.get("core") or st["tasks"][:st["need"]]   # core tasks if the stage has groups
        plan += [(k, t, False) for t in (st["tasks"] if os.environ.get("ALLTASKS") else must)] + [(k, st["boss"], True)]
        if os.environ.get("SUPERS") and st.get("super"): plan.append((k, st["super"], False))
    VOL.clear(); FX.clear(); jammed = set()
    money, book, minute, day = E["start_money"], E["start_book"], 0.0, 0
    staffed, fast = [], {}
    log, crises, due, last_crisis_end = [], [], 0, -1e9
    owned = set()
    open_stage = 0
    def stage_open(k): return k <= open_stage
    def perk(k, start=1.0):
        v = start
        for it in SHOP:
            if it["id"] in owned and k in it.get("effect", {}):
                v = max(v, it["effect"][k]) if k == "closing" else v * it["effect"][k]
        return v
    signed = {}   # contract id -> day signed; set CONTRACTS=1 to sign the best ones as they open
    CON = {c["id"]: c for c in G.get("contracts", [])}
    RUSH = next((e["desks"] for e in G.get("events", []) if e["id"] == "rush"), [])
    def con_fees(c):
        ids = [d for d in staffed if DESK[d].get("line") == c["line"]] if c.get("line") else [d for d in staffed if d in RUSH] if c["rule"] == "monthend" else staffed
        return ids, sum(DESK[d]["rate"] * rows(d, book) * (perk("gold_fee") if fast[d] else 1) for d in ids)
    def con_day(c):
        # a careful player: the standard holds every day (claims needs whole-array scripts)
        ids, f = con_fees(c)
        if c["rule"] == "line_eff" and not all(fast[d] for d in ids): return 0
        if c["rule"] == "monthend": return c["days"] * f / E["monthend_every"]
        if c["rule"] == "large" and book < c["book"]: return 0
        return c["share"] * f
    def income_day():
        # fast scripts count as gold medals, so the gold client programme pays on them
        f = w = tk = 0
        f += sum(con_day(CON[c]) for c in signed) * fx("con")
        close = perk("closing", 100000) * fx("closing")
        for d in staffed:
            r = rows(d, book); t = ticks(d, book, fast[d])
            if t > close:   # a loop that can't finish jams; a sensible player takes it off until it's rewritten
                jammed.add(d); continue
            f += DESK[d]["rate"] * r * (perk("gold_fee") if fast[d] else 1); w += t * E["wage"] * perk("wage")
            el = DESK[d].get("eff_lin"); tk += max(0, t - (el[0] + el[1] * r)) if el else t
        return f - w, min(E["max_day_ms"], E["day_ms"] * perk("day") * fx("day") + tk * E["ms_per_tick"] * fx("tick")) / 60000
    shop_times = {}
    rewards.clear()
    for (k, d, boss) in plan:
        work = (boss_min if boss else task_min) * rnd.uniform(0.7, 1.3)
        # the shift runs while you work; buy books as soon as they open and you can afford them
        t_end = minute + work
        while minute < t_end:
            net, dmin = income_day() if staffed else (0, E["day_ms"] / 60000)
            money += net; minute += dmin; day += 1
            # A sensible player: a bigger book first (saving up for it), then perks, cheapest first,
            # as long as they don't eat the money for an open book; office items only with nothing else to buy.
            avail = []
            for it in SHOP:
                if it["id"] in owned or (it["kind"] == "book" and it["book"] <= book): continue
                if it.get("after") and it["after"] not in owned: continue
                if it["kind"] == "port" and (not os.environ.get("ACQ") or (it.get("boss") and open_stage <= DESK[it["boss"]]["stage"])): continue
                need = int(it["needs"].split(":")[1]) - 1 if it.get("needs") else 0
                if stage_open(need):
                    shop_times.setdefault(it["id"], {"opens_min": round(minute), "money_at_open": round(money)})
                    avail.append(it)
            books = sorted((it for it in avail if it["kind"] == "book"), key=lambda it: it["book"])
            perks = sorted((it for it in avail if it["kind"] in ("perk", "port")), key=lambda it: it["price"])
            decor = sorted((it for it in avail if it["kind"] == "office"), key=lambda it: it["price"])
            def take(it):
                nonlocal money, book
                money -= it["price"]; owned.add(it["id"]); shop_times[it["id"]]["bought_min"] = round(minute)
                if it["kind"] == "book": book = it["book"]
                if it["kind"] == "port": VOL[it["line"]] = it["factor"]
            if books and money >= books[0]["price"]: take(books[0]); books = books[1:]
            reserve = books[0]["price"] if books else 0
            for it in perks:
                if perks_on and money - it["price"] >= reserve and money >= it["price"]: take(it)
            if perks_on and not books and not [it for it in perks if it["id"] not in owned]:
                for it in decor:
                    if money >= it["price"]: take(it)
            if os.environ.get("CONTRACTS"):
                slots = max([n for st, n in E.get("contract_slots", []) if open_stage + 1 >= st] or [0])
                for c in sorted(CON.values(), key=con_day, reverse=True):
                    if len(signed) >= slots: break
                    ids, _ = con_fees(c)
                    if c["id"] in signed or open_stage + 1 < c["opens"] or len(ids) < c.get("min_tasks", 0) or con_day(c) <= 0: continue
                    price = max(500, E["contract_sign_days"] * con_day(c))
                    if money - price >= reserve: money -= price; signed[c["id"]] = day; shop_times.setdefault("contract " + c["id"], {"opens_min": round(minute), "money_at_open": round(money)})["bought_min"] = round(minute)
            want = os.environ.get("MODEL")
            if want and not FX and want in MODELS and open_stage + 1 >= E.get("model_stage", 3):
                money -= E.get("model_switch_days", 5) * max(0, income_day()[0]); FX.update(MODELS[want]["fx"]); FX["on"] = 1
            # crisis check (mirrors the page): due after CRISIS_EVERY new passes from stage 2, not while reading a lesson
            in_lesson = (minute - (t_end - work)) < work * 0.4    # first ~40% of a task is the lesson
            if due >= E["crisis_every"] and not in_lesson and minute - last_crisis_end >= E["crisis_gap_min"]:
                crises.append(round(minute, 1)); due = 0; last_crisis_end = minute
        is_fast = k >= 1 or False
        staffed.append(d); fast[d] = is_fast
        if upgrade and k == 1:
            for x in fast:
                if not fast[x]:   # a stage 1 task rewritten with numpy earns Efficient again
                    fast[x] = True
                    if "star_days" in E: money += E["star_days"] * DESK[x]["rate"] * rows(x, book)
        daily = DESK[d]["rate"] * rows(d, book)
        if "star_days" in E:   # stars: Unaided and Sturdy always; Efficient for lean scripts (plain Python counts in stage 1)
            medal_days = E["star_days"] * (2 + (1 if is_fast or (k == 0 and upgrade) else 0))
        else:                  # old medals: silver and gold only for whole-array scripts
            medal_days = (E["silver_days"] + E["gold_days"]) if is_fast else 0
        bdays = E["super_bonus_days"] if DESK[d].get("super") else E["bonus_days"]
        pm_now = (lambda nd: nd[0] / nd[1])(income_day()) if staffed else 0
        # the first pass pays at least a few minutes of what the whole office earns, so it keeps up with passive income
        ob = E.get("first_pass_minutes", {})
        first = max(daily * bdays, max(0, pm_now) * ob.get("super" if DESK[d].get("super") else "boss" if boss else "task", 0))
        stars = round(medal_days / E["star_days"]) if "star_days" in E else 0
        medals = max(daily * medal_days, stars * max(0, pm_now) * ob.get("star", 0))
        rewards.append((k + 1, d, boss or DESK[d].get("super", False), round(first + medals), round(pm_now)))
        money += first + medals
        if k >= 1 or (boss and k == 0):
            due += 1 if k >= 1 else 0
        if boss:
            open_stage = k + 1
            net, dmin = income_day()
            log.append((k + 1, round(minute), round(money), book, round(net / dmin)))
    play.jammed = sorted(jammed)
    return log, shop_times, crises, round(minute), round(money)

if __name__ == "__main__":
    for name, tm, bm, up in (("quick, upgrades loops", 4, 7, True), ("steady, upgrades loops", 6, 10, True), ("steady, keeps loops", 6, 10, False), ("slow", 9, 14, True)):
        log, shop, crises, total, bank = play(tm, bm, up, perks_on=os.environ.get("NOPERKS") is None)
        print(f"\n== {name}: {tm} min a task, {bm} a boss, about {total} min in all")
        for k, m, money, book, pm in log: print(f"  stage {k} boss beaten at {m:>4} min, bank R{money:>11,}, book {book:,}, earning R{pm:,} a minute")
        for i, s in shop.items(): print(f"  {i:<10} opens {s['opens_min']:>4} min with R{s['money_at_open']:>11,} in the bank; bought at {s.get('bought_min', '-')}")
        print(f"  bank when the final boss is beaten: R{bank:,}")
        gaps = [round(b - a, 1) for a, b in zip(crises, crises[1:])]
        print(f"  crises: {len(crises)}, first at {crises[0] if crises else '-'} min, gaps {gaps}")
