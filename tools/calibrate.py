"""Suggests shop prices from the balance simulation (tools/balance.py).

An upgrade's price is what it adds to the office's income, times a payback time: bought when it opens,
it pays for itself in about that many minutes of play, for the player it helps most. So no upgrade is a
trap, and the big ones (a bigger book) cost the most to save for. Upgrades the simulation can't value
(fines, crisis length, cheaper answers, closing time) cost a set number of minutes of a loop-writer's
income instead, and the office items cost minutes of a whole-array player's income.
Iterates, since prices change the curve. Run: python tools/calibrate.py
make_desks.py holds the real prices (TUNED_PRICES); paste the output there."""
import json, math, os, sys
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here)
import balance as B

REF = dict(answers="mix", task_min=6, boss_min=10, shop="books", upgrade=True, acq=True)   # whole arrays from stage 2
LOW = dict(answers="plain", task_min=6, boss_min=10, shop="books", acq=True)               # keeps plain loops

PAYBACK = {   # minutes to pay back, and whose office it's measured on
    "book3000": (45, "ref"), "book10000": (35, "ref"), "book30000": (35, "ref"),
    "juniors2": (60, "low"), "juniors3": (60, "low"),
    "express": (60, "ref"), "express2": (60, "ref"), "express3": (60, "ref"),
    "goldclients": (60, "ref"), "goldclients2": (60, "ref"), "goldclients3": (60, "ref"),
    "acq_brokers1": (60, "ref"), "acq_brokers2": (60, "ref"), "acq_pensions1": (60, "ref"), "acq_pensions2": (60, "ref"),
    "acq_group1": (60, "ref"), "acq_group2": (60, "ref"), "acq_reinsurance1": (60, "ref"), "acq_reinsurance2": (60, "ref"),
}
FLAT = {      # minutes of income at opening, for what the simulation can't value
    "legal": (8, "low"), "legal2": (10, "low"), "drplan": (8, "low"), "drplan2": (10, "low"),
    "overtime": (10, "low"), "overtime2": (15, "low"), "training2": (8, "low"),
    "espresso": (60, "ref"), "garden": (180, "ref"),
}
FIXED = {"jet": 50_000_000_000}   # the long game after the corner office

def nice(x):
    if x <= 0: return 0
    e = 10 ** math.floor(math.log10(x))
    for m in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 7.5, 8, 10):
        if x <= m * e * 1.1: return int(m * e)
    return int(10 * e)

def run(rounds=8, quiet=False):
    for it in B.SHOP:
        if it["id"] in FIXED: it["price"] = FIXED[it["id"]]
    for r in range(rounds):
        sims = {"ref": B.play(REF, 0), "low": B.play(LOW, 0)}
        changed = 0
        for it in B.SHOP:
            i = it["id"]
            if i in PAYBACK:
                m, who = PAYBACK[i]; v = sims[who].items.get(i)
                if not v: continue
                # an upgrade that adds nothing at opening (say, more rows on a line whose scripts are slow to run)
                # still costs a few minutes of income
                p = nice(max(m * v["gain"], 5 * v["pm"]))
            elif i in FLAT:
                m, who = FLAT[i]; v = sims[who].items.get(i)
                if not v: continue
                p = nice(m * v["pm"])
            else:
                continue
            p = max(p, 1000)
            if p != it["price"]: it["price"] = p; changed += 1
        if not quiet: print(f"round {r}: {changed} changed, game {sims['ref'].total / 60:.1f} h, bank {B.fmt(sims['ref'].money)}")
        if not changed: break
    return {it["id"]: it["price"] for it in B.SHOP if it["id"] in PAYBACK or it["id"] in FLAT or it["id"] in FIXED}

def report(P, name=""):
    s = B.play(P, 0)
    print(f"\n== {name}: {s.total / 60:.1f} h, bank {B.fmt(s.money)}, crises {s.crisis}, boss pay {', '.join(f'{b:.0f}' for b in s.boss_pay)} min")
    print("   " + " | ".join(f"s{k}: {m / 60:.1f}h {B.fmt(pm)}/min {B.fmt(mo)}" for k, m, mo, bk, pm in s.log))
    for i, v in s.items.items():
        if v["open"] < 1: continue
        b = v.get("bought"); w = (b - v["open"]) if b is not None else None
        pb = v["price"] / v["gain"] if v["gain"] > 0 else None
        print(f"   {i:<18} open {v['open'] / 60:5.1f}h {B.fmt(v['price']):>8} = {v['price'] / v['pm'] if v['pm'] > 0 else 0:5.0f} min of income, "
              f"bank {v['bank'] / v['pm'] if v['pm'] > 0 else 0:4.0f} min, waited {('%.0f' % w) if w is not None else 'never':>5}, pays back in {('%.0f min' % pb) if pb else 'n/a'}")

if __name__ == "__main__":
    print(json.dumps(run(), indent=0))
    for n in sys.argv[1:]: report(B.PLAYERS.get(n, REF), n)
