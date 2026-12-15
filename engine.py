"""Back Office engine, version 2: the office runs one day at a time.

Every desk gets a fresh, random inbox each day, so a script has to work on
any day's data, not just one. The player's code runs with a tick counter:
- every line of the player's code that runs costs 1 tick
- built-ins that walk a whole list (sum, min, max, sorted, list, ...) cost 1 tick per item
- numpy / pandas calls are C under the hood, so a vectorised line costs just its 1 line tick
A clerk's working day is CLOSING ticks. Work that isn't done by then is late.

The same file runs in the browser (Pyodide) and in the local tests.
"""
import builtins as _bi
import io
import json
import sys
import traceback

import numpy as np

FILENAME = "<office>"
CLOSING = 100_000       # a clerk's working day, in ticks
EVENT_CAP = 3000        # events kept for the animation
SCRATCH_CAP = 3_000_000  # safety net for the free scratchpad

# ---------------------------------------------------------------- data


def qx_table():
    """Toy Gompertz-Makeham table, ages 0..120."""
    x = np.arange(121)
    mu = 0.0005 + 0.00003 * 1.1 ** x
    return np.round(np.minimum(1 - np.exp(-mu), 1.0), 6)


QX = qx_table()
REGIONS = ["Gauteng", "Western Cape", "KwaZulu-Natal", "Eastern Cape", "Free State"]
# Appended, never reordered: a desk's position seeds its daily data.
DESKS = ["billing", "underwriting", "claims", "valuation", "quotes",
         "reports", "experience", "cleanup", "risk",
         "overdue", "biggest", "commission", "indexation", "lapses", "rating", "agents", "catastrophe",
         "monthend", "renewals", "fullval", "boardpack", "products", "office", "wallchart",
         "codereview", "launch", "orsa",
         "brokers", "doublepay", "streaks", "reconcile", "outliers", "debitrun", "groupcover", "bordereau",
         "portfolio", "solvency",
         "avgprem", "bankbal", "agebands", "excess", "loyalty", "claimq", "premfn", "commfn",
         "prodcount", "ratecard", "newclients", "crosssell", "polcodes", "names",
         "instalfn", "lapsefn", "helpers"]
BROKERS = ["Naidoo", "Botha", "Dlamini", "Smith", "Mokoena", "van Wyk", "Pillay", "Khumalo"]
GRADE_MULTIPLE = np.array([1.0, 2.0, 3.0, 4.0])
GROUP_RATE = np.array([[0.6, 1.0], [0.9, 1.6], [1.5, 2.8], [2.8, 5.4], [5.2, 9.9], [9.0, 16.5]])
COVER_CAPS = np.array([500_000.0, 1_000_000.0, 2_000_000.0, 5_000_000.0])
# Office crises. The page picks one now and then; each changes some desks' inbox for a few days.
EVENT_DESKS = {
    "glitch": ("billing", "biggest", "commission", "overdue", "monthend"),
    "pandemic": ("valuation", "quotes", "risk", "fullval", "orsa"),
    "duplicates": ("reports", "agents", "boardpack"),
    "rush": ("billing", "overdue", "biggest", "commission", "underwriting", "claims", "indexation",
             "lapses", "valuation", "rating", "quotes", "reports", "agents", "experience", "cleanup",
             "monthend", "renewals", "fullval", "boardpack"),
}
SHOCKED = EVENT_DESKS["pandemic"]   # these desks always get `shock` (1.0 on a normal day)
PANDEMIC_SHOCK = 1.5
ROWS_FIFTH = ("claims", "quotes", "cleanup", "wallchart", "outliers")
ROWS_CAP = ("risk", "catastrophe", "orsa", "solvency")
FREQS = (1, 2, 4, 12)
AGENTS = [f"Agent {i:02d}" for i in range(1, 13)]
PRODUCTS = ["Funeral", "Life", "Disability", "Dread disease"]
RATE_PER_1000 = np.array([0.0, 0.9, 1.1, 1.6, 2.9, 5.6, 10.8, 19.5])


def _sa(rng, n):
    return np.clip(rng.lognormal(np.log(900_000), 0.65, n) // 1000 * 1000, 100_000, 10_000_000)


def _ids(n):
    return [f"P{i:05d}" for i in range(1, n + 1)]


def rows_for(desk, n, event=""):
    """How many rows land on a desk when the whole book has n policies."""
    if desk in ROWS_FIFTH:
        m = max(60, n // 5)
    elif desk in ROWS_CAP:
        m = min(n, 2000)
    else:
        m = n
    if event == "rush" and desk in EVENT_DESKS["rush"]:
        m *= 5
    return m


def _glitch(rng, xs, frac=0.03):
    """The bank's feed drops some values: they arrive as None."""
    out = list(xs)
    for i in np.flatnonzero(rng.random(len(out)) < frac):
        out[int(i)] = None
    if all(v is not None for v in out):
        out[0] = None
    return out


def _dupe(rng, df):
    """The same rows come through twice."""
    import pandas as pd
    k = max(3, len(df) // 25)
    extra = df.iloc[rng.choice(len(df), k, replace=False)]
    return pd.concat([df, extra]).iloc[rng.permutation(len(df) + k)].reset_index(drop=True)


def make(desk, day, n, event=""):
    """Today's inbox for a desk: (data the player sees, the right answers)."""
    if event not in EVENT_DESKS or desk not in EVENT_DESKS[event]:
        event = ""
    data, exp = _make(desk, day, n, event)
    if desk in SHOCKED:
        data["shock"] = PANDEMIC_SHOCK if event == "pandemic" else 1.0
    return data, exp


def _make(desk, day, n, event):
    rng = np.random.default_rng([DESKS.index(desk), int(day), int(n)])
    erng = np.random.default_rng([DESKS.index(desk), int(day), int(n), 7])   # event noise, separate
    m = rows_for(desk, n, event)
    q = QX
    shock = PANDEMIC_SHOCK if event == "pandemic" else 1.0
    qs = np.minimum(QX * shock, 1.0)    # the mortality the answers use today
    if desk == "billing":
        age = rng.integers(20, 86, m)
        prem = np.round(_sa(rng, m) * q[age] * 1.35 + 600, 2)
        prem = [float(p) for p in prem]
        if event == "glitch":
            prem = _glitch(erng, prem)
        return {"premiums": prem}, {"total": float(sum(p for p in prem if p is not None))}
    if desk == "underwriting":
        age = rng.integers(18, 81, m)
        smoker = rng.random(m) < 0.22
        sa = _sa(rng, m)
        accept = (age <= 65) & ~(smoker & (sa > 2_000_000)) & (sa <= 8_000_000)
        return {"age": age, "smoker": smoker, "sum_assured": sa}, {"accept": accept}
    if desk == "claims":
        sa = _sa(rng, m)
        fraud = rng.random(m) < 0.1
        amount = np.where(fraud, np.round(sa * rng.uniform(1.05, 1.6, m), -2), sa)
        months = rng.integers(0, 121, m)
        months = np.where(rng.random(m) < 0.1, rng.integers(0, 6, m), months)
        pay = (months >= 6) & (amount <= sa)
        return ({"claim_amount": amount, "sum_assured": sa, "months_in_force": months},
                {"pay": pay, "total_paid": float(amount[pay].sum())})
    if desk == "valuation":
        age = rng.integers(20, 86, m)
        sa = _sa(rng, m)
        return ({"age": age, "sum_assured": sa, "qx": q.copy()},
                {"expected_claims": float((qs[age] * sa).sum())})
    if desk == "quotes":
        age = rng.integers(20, 71, m)
        p10 = (1 - qs[age[:, None] + np.arange(10)]).prod(axis=1)
        return {"age": age, "qx": q.copy()}, {"p10": p10}
    if desk == "reports":
        import pandas as pd
        age = rng.integers(20, 86, m)
        smoker = rng.random(m) < 0.18
        sa = _sa(rng, m)
        prem = np.round(sa * q[age] * np.where(smoker, 1.6, 1.0) * 1.35 + 600, 2)
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        df = pd.DataFrame({"policy_id": _ids(m), "region": reg, "age": age,
                           "smoker": smoker, "premium": prem, "sum_assured": sa})
        g = df.groupby("region")["premium"].sum()
        if event == "duplicates":
            df = _dupe(erng, df)
        return {"policies": df}, {"premium_by_region": g, "top_region": str(g.idxmax())}
    if desk == "experience":
        import pandas as pd
        age = rng.integers(20, 86, m)
        expo = np.round(rng.uniform(0.2, 1.0, m), 2)
        died = (rng.random(m) < q[age] * expo * rng.uniform(0.9, 1.3)).astype(int)
        pol = pd.DataFrame({"policy_id": _ids(m), "age": age, "exposure": expo, "died": died})
        table = pd.DataFrame({"age": np.arange(121), "qx": q})
        e = expo * q[age]
        g = pd.DataFrame({"band": age // 10 * 10, "died": died, "e": e}).groupby("band").sum()
        return ({"policies": pol, "table": table},
                {"ae": g["died"] / g["e"], "overall_ae": float(died.sum() / e.sum())})
    if desk == "cleanup":
        import pandas as pd
        years = rng.integers(1945, 2004, m)
        months = rng.integers(1, 13, m)
        days = rng.integers(1, 29, m)
        iso = rng.random(m) < 0.6
        dates = [f"{y}-{mo:02d}-{d:02d}" if i else f"{d:02d}/{mo:02d}/{y}"
                 for y, mo, d, i in zip(years, months, days, iso)]
        miss = rng.random(m)
        dates = [None if u < 0.03 else ("" if u < 0.06 else s) for u, s in zip(miss, dates)]
        sa = _sa(rng, m).astype(int)
        fancy = rng.random(m) < 0.5
        sa_txt = ["R" + f"{v:,}".replace(",", " ") if f else f"{v}.0" for v, f in zip(sa, fancy)]
        smk = rng.random(m) < 0.2
        yes_forms, no_forms = ["Y", "yes", "Yes", "YES"], ["N", "no", "No", "NO"]
        smk_txt = [yes_forms[k] if s else no_forms[k] for s, k in zip(smk, rng.integers(0, 4, m))]
        raw = pd.DataFrame({"policy_id": _ids(m),
                            "birth_date": pd.Series(dates, dtype=object),
                            "sum_assured": pd.Series(sa_txt, dtype=object),
                            "smoker": pd.Series(smk_txt, dtype=object)})
        k = max(3, m // 33)
        dup = rng.choice(m, k, replace=False)
        raw = pd.concat([raw, raw.iloc[dup]]).iloc[rng.permutation(m + k)].reset_index(drop=True)
        keep = np.array([d not in (None, "") for d in dates])
        return ({"raw": raw},
                {"n_clean": int(keep.sum()), "smoker_sa": float(sa[keep & smk].sum()),
                 "mean_birth_year": float(years[keep].mean())})
    if desk == "risk":
        age = rng.integers(20, 86, m)
        sa = _sa(rng, m)
        seed = int(rng.integers(1000, 10_000))
        sims = 500
        died = np.random.default_rng(seed).random((sims, m)) < qs[age]
        claims = (died * sa).sum(axis=1)
        return ({"age": age, "sum_assured": sa, "qx": q.copy(), "seed": seed, "sims": sims},
                {"claims": claims, "var995": float(np.quantile(claims, 0.995))})
    if desk in ("biggest", "commission"):
        age = rng.integers(20, 86, m)
        prem = [float(p) for p in np.round(_sa(rng, m) * q[age] * 1.35 + 600, 2)]
        if event == "glitch":
            prem = _glitch(erng, prem)
        ok = [p for p in prem if p is not None]
        if desk == "biggest":
            top = max(ok)
            return {"premiums": prem}, {"top_premium": top, "top_index": prem.index(top)}
        c = float(sum(0.10 * min(p, 5000) + 0.05 * max(p - 5000, 0) for p in ok))
        return {"premiums": prem}, {"commission": c}
    if desk == "overdue":
        late = np.where(rng.random(m) < 0.65, 0, rng.integers(1, 121, m))
        late = [int(d) for d in late]
        if event == "glitch":
            late = _glitch(erng, late)
        ok = [d for d in late if d is not None]
        return {"days_late": late}, {"n_overdue": sum(1 for d in ok if d > 30), "worst": max(ok)}
    if desk == "indexation":
        age = rng.integers(20, 86, m)
        prem = np.round(_sa(rng, m) * q[age] * 1.35 + 600, 2)
        new = prem * np.where(age < 60, 1.06, 1.03)
        return {"age": age, "premium": prem}, {"new_premium": new, "extra_income": float((new - prem).sum())}
    if desk == "lapses":
        months = np.where(rng.random(m) < 0.8, 0, rng.integers(1, 7, m))
        prem = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 + 600, 2)
        lapsed = months >= 3
        return ({"months_unpaid": months, "premium": prem},
                {"n_lapsed": int(lapsed.sum()), "lapse_rate": float(lapsed.mean()),
                 "lost_premium": float(prem[lapsed].sum())})
    if desk == "rating":
        age = rng.integers(18, 80, m)
        sa = _sa(rng, m)
        prem = RATE_PER_1000[age // 10] * sa / 1000
        return ({"age": age, "sum_assured": sa, "rate_per_1000": RATE_PER_1000.copy()},
                {"premium": prem, "total_premium": float(prem.sum())})
    if desk == "agents":
        import pandas as pd
        agent = rng.choice(AGENTS, m)
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        prem = np.round(rng.lognormal(np.log(4000), 0.7, m), 2)
        df = pd.DataFrame({"sale_id": _ids(m), "agent": agent, "product": prod, "premium": prem})
        exp = {"sales_by_product": df["product"].value_counts(),
               "top_agent": str(df.groupby("agent")["premium"].sum().idxmax())}
        if event == "duplicates":
            return {"sales": _dupe(erng, df)}, exp
        return ({"sales": df},
                {"sales_by_product": df["product"].value_counts(),
                 "top_agent": str(df.groupby("agent")["premium"].sum().idxmax())})
    if desk == "catastrophe":
        lam = float(np.round(rng.uniform(20, 60), 1))
        seed = int(rng.integers(1000, 10_000))
        sims = 10_000
        threshold = int(lam * 1.3)
        counts = np.random.default_rng(seed).poisson(lam, sims)
        return ({"expected_claims": lam, "threshold": threshold, "seed": seed, "sims": sims},
                {"counts": counts, "p_over": float((counts > threshold).mean())})
    return _make_new(desk, day, n, event, rng, erng, m, q, qs)


def instalment_spec(annual, frequency):
    """What the colleague's function is meant to do."""
    if frequency not in FREQS:
        raise ValueError("frequency must be 1, 2, 4 or 12")
    return round(annual / frequency, 2)


def _no_round(annual, frequency):
    if frequency not in FREQS:
        raise ValueError("frequency must be 1, 2, 4 or 12")
    return annual / frequency


def _no_raise(annual, frequency):
    return round(annual / frequency, 2)


def _floor_div(annual, frequency):
    if frequency not in FREQS:
        raise ValueError("frequency must be 1, 2, 4 or 12")
    return round(annual // frequency, 2)


def _quarter_bug(annual, frequency):
    if frequency not in FREQS:
        raise ValueError("frequency must be 1, 2, 4 or 12")
    return round(annual / (3 if frequency == 4 else frequency), 2)


MUTANTS = [("forgets to round to cents", _no_round),
           ("lets a frequency of 3 or 0 through", _no_raise),
           ("drops the cents with //", _floor_div),
           ("divides quarterly premiums by 3", _quarter_bug)]


def _make_new(desk, day, n, event, rng, erng, m, q, qs):
    """The boss tasks and the classes, charts and tests stage."""
    if desk == "monthend":
        age = rng.integers(20, 86, m)
        prem = [float(p) for p in np.round(_sa(rng, m) * q[age] * 1.35 + 600, 2)]
        late = [int(d) for d in np.where(rng.random(m) < 0.65, 0, rng.integers(1, 121, m))]
        if event == "glitch":
            prem, late = _glitch(erng, prem), _glitch(erng, late)
        billed = sum(p for p in prem if p is not None)
        od = [p for p, d in zip(prem, late) if p is not None and d is not None and d > 30]
        return ({"premiums": prem, "days_late": late},
                {"total_billed": float(billed), "n_overdue": sum(1 for d in late if d is not None and d > 30),
                 "overdue_premium": float(sum(od))})
    if desk == "renewals":
        age = rng.integers(20, 86, m)
        smoker = rng.random(m) < 0.2
        prem = np.round(_sa(rng, m) * q[age] * np.where(smoker, 1.6, 1.0) * 1.35 + 600, 2)
        months = np.where(rng.random(m) < 0.8, 0, rng.integers(1, 7, m))
        keep = months < 3
        new = prem * np.where(age < 60, 1.06, 1.03) * np.where(smoker, 1.10, 1.0)
        return ({"age": age, "smoker": smoker, "premium": prem, "months_unpaid": months},
                {"n_renewed": int(keep.sum()), "renewal_premium": float(new[keep].sum())})
    if desk == "fullval":
        age = rng.integers(20, 86, m)
        sa = _sa(rng, m)
        qq = qs[age[:, None] + np.arange(5)]
        alive = np.hstack([np.ones((m, 1)), np.cumprod(1 - qq, axis=1)[:, :-1]])
        by_year = (alive * qq * sa[:, None]).sum(axis=0)
        return ({"age": age, "sum_assured": sa, "qx": q.copy()},
                {"by_year": by_year, "total": float(by_year.sum())})
    if desk == "boardpack":
        import pandas as pd
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        age = rng.integers(20, 86, m)
        prem = np.round(_sa(rng, m) * q[age] * 1.35 + 600, 2)
        pol = pd.DataFrame({"policy_id": _ids(m), "region": reg, "premium": prem})
        k = max(60, m // 8)
        who = rng.choice(m, k)
        amt = np.round(rng.lognormal(np.log(12_000), 0.9, k), 2)
        cl = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, k + 1)],
                           "policy_id": [f"P{i + 1:05d}" for i in who], "amount": amt})
        per = pd.Series(amt).groupby(np.asarray(reg)[who]).sum()
        p_reg = pol.groupby("region")["premium"].sum()
        lr = (per.reindex(p_reg.index).fillna(0) / p_reg)
        if event == "duplicates":
            cl = _dupe(erng, cl)
        return ({"policies": pol, "claims": cl},
                {"loss_ratio": lr, "worst_region": str(lr.idxmax())})
    if desk in ("products", "launch"):
        import pandas as pd
        rates = {p: float(r) for p, r in zip(PRODUCTS, np.round(rng.uniform(0.8, 6.0, 4), 2))}
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        sa = _sa(rng, m)
        prem = np.array([rates[p] for p in prod]) * sa / 1000
        if desk == "products":
            return ({"rates": rates, "sale_product": prod, "sale_sa": sa},
                    {"rates": rates, "total_premium": float(prem.sum())})
        sales = pd.DataFrame({"sale_id": _ids(m), "product": prod, "sum_assured": sa})
        inc = pd.Series(prem).groupby(prod).sum()
        return ({"rates": rates, "sales": sales},
                {"rates": rates, "income_by_product": inc})
    if desk == "office":
        days = 30
        start = float(np.round(rng.uniform(50_000, 150_000), 2)) * max(1, n // 300)
        inc = np.round(rng.uniform(8_000, 14_000, days) * max(1, n // 300), 2)
        cl = np.round(rng.uniform(0, 1, days) ** 3 * 30_000 * max(1, n // 300), 2)
        return ({"start_cash": start, "daily_income": inc, "daily_claims": cl},
                {"final_cash": float(start + (inc - cl).sum()), "start_cash": start,
                 "days": days, "lowest": float((start + np.cumsum(inc - cl)).min())})
    if desk == "wallchart":
        month = rng.integers(1, 13, m).astype(np.intp)  # native ints: np.bincount refuses int64 on 32-bit (browser) numpy
        amt = np.round(rng.lognormal(np.log(15_000), 0.8, m), 2)
        monthly = np.bincount(month, weights=amt, minlength=13)[1:]
        return {"claim_month": month, "claim_amount": amt}, {"monthly": monthly}
    if desk == "codereview":
        k = int(rng.integers(0, len(MUTANTS)))
        return ({"instalment": MUTANTS[k][1]}, {"today_bug": MUTANTS[k][0]})
    if desk == "orsa":
        age = rng.integers(20, 86, m)
        sa = _sa(rng, m)
        seed = int(rng.integers(1000, 10_000))
        sims = 500
        cat_rate = float(np.round(rng.uniform(0.2, 0.8), 2))
        cat_size = float(np.round(rng.uniform(2, 6), 1)) * 1_000_000
        r = np.random.default_rng(seed)
        died = r.random((sims, m)) < qs[age]
        cats = r.poisson(cat_rate, sims)
        losses = (died * sa).sum(axis=1) + cats * cat_size
        v = float(np.quantile(losses, 0.995))
        return ({"age": age, "sum_assured": sa, "qx": q.copy(), "seed": seed, "sims": sims,
                 "cat_rate": cat_rate, "cat_size": cat_size},
                {"losses": losses, "mean_loss": float(losses.mean()), "var995": v,
                 "capital": v - float(losses.mean())})
    return _make_more(desk, day, n, event, rng, erng, m, q, qs)


def _make_more(desk, day, n, event, rng, erng, m, q, qs):
    """The harder optional tasks and the new bosses."""
    if desk == "brokers":
        who = [str(b) for b in rng.choice(BROKERS, m, p=[0.2, 0.17, 0.15, 0.13, 0.11, 0.1, 0.08, 0.06])]
        prem = [float(p) for p in np.round(rng.lognormal(np.log(3500), 0.6, m), 2)]
        g = {}
        for b, p in zip(who, prem):
            g[b] = g.get(b, 0.0) + p
        g = dict(sorted(g.items()))
        return {"broker": who, "premiums": prem}, {"by_broker": g, "top_broker": str(_top(g))}
    if desk == "doublepay":
        k = max(5, m // 12)
        base = [f"P{i:05d}" for i in rng.choice(np.arange(1, 4 * m + 1), m, replace=False)]
        amt0 = np.round(rng.lognormal(np.log(900), 0.5, m), 2)
        extra = rng.choice(m, k)          # some policies paid again (a few three times)
        idx = np.concatenate([np.arange(m), extra])
        idx = idx[rng.permutation(len(idx))]
        refs = [base[i] for i in idx]
        amounts = [float(amt0[i]) for i in idx]
        seen, refund, twice = set(), 0.0, set()
        for r, a in zip(refs, amounts):
            if r in seen:
                refund += a
                twice.add(r)
            seen.add(r)
        return {"refs": refs, "amounts": amounts}, {"n_double": len(twice), "refund": refund}
    if desk == "streaks":
        p_miss = rng.choice([0.03, 0.15, 0.45], m, p=[0.6, 0.3, 0.1])
        grid = rng.random((m, 12)) < p_miss[:, None]
        hist = ["".join("M" if x else "P" for x in row) for row in grid]
        runs = [max(len(s) for s in h.split("P")) for h in hist]
        return ({"history": hist},
                {"n_lapsed": sum(1 for r in runs if r >= 3), "longest": max(runs),
                 "n_clean": sum(1 for h in hist if "M" not in h)})
    if desk == "reconcile":
        refs = _ids(m)
        due = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 / 12 + 60, 2)
        billed = {r: float(d) for r, d in zip(refs, due)}
        kind = rng.choice(4, m, p=[0.72, 0.12, 0.1, 0.06])   # 0 paid, 1 unpaid, 2 short, 3 paid twice
        lines, amts = [], []
        for r, d, k in zip(refs, due, kind):
            if k == 1:
                continue
            a = float(d) if k != 2 else float(np.round(d * rng.uniform(0.3, 0.95), 2))
            lines.append((r, a))
            if k == 3:
                lines.append((r, float(d)))
        u = max(3, m // 40)
        for j in rng.choice(np.arange(90_000, 99_999), u, replace=False):
            lines.append((f"P{j:05d}", float(np.round(rng.uniform(100, 2000), 2))))
        lines = [lines[i] for i in rng.permutation(len(lines))]
        style = rng.integers(0, 4, len(lines))
        out = []
        for (r, a), s in zip(lines, style):
            if s == 0:
                out.append(f"{r} {a:.2f}")
            elif s == 1:
                out.append(f"{r.lower()},{a:.2f}")
            elif s == 2:
                out.append(f"  {r}   R{a:.2f} ")
            else:
                out.append(f"{r},R{a:.2f}")
        for j in rng.choice(len(out) + 1, max(2, m // 50)):
            out.insert(int(j), "")
        got = {}
        unknown = 0.0
        for r, a in lines:
            if r in billed:
                got[r] = got.get(r, 0.0) + a
            else:
                unknown += a
        return ({"billed": billed, "statement": out},
                {"n_unpaid": sum(1 for r in billed if r not in got),
                 "outstanding": float(sum(max(d - got.get(r, 0.0), 0.0) for r, d in billed.items())),
                 "unknown_total": unknown})
    if desk == "outliers":
        k = m
        amt = np.round(rng.lognormal(np.log(18_000), 0.45, k), 2)
        rev = rng.random(k) < 0.05
        amt[rev] = -np.round(rng.uniform(500, 20_000, int(rev.sum())), 2)   # reversals: money coming back
        big = rng.choice(np.flatnonzero(~rev), max(2, k // 60), replace=False)
        amt[big] = np.round(amt[big] * rng.uniform(4, 9, len(big)), 2)
        real = amt[amt > 0]
        cut = real.mean() + 3 * real.std()
        flag = amt > cut
        return ({"amount": amt},
                {"cutoff": float(cut), "flag": flag, "n_flagged": int(flag.sum()),
                 "flagged_total": float(amt[flag].sum())})
    if desk == "debitrun":
        prem = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 / 12 + 60, 2)
        prem[rng.random(m) < 0.04] = np.nan                # no debit order on file yet
        bounced = rng.choice(4, m, p=[0.75, 0.13, 0.08, 0.04])
        arrears = np.where(rng.random(m) < 0.25, np.round(rng.uniform(0, 3, m) * np.nan_to_num(prem), 2), 0.0)
        day = rng.integers(1, 29, m)
        ok = ~np.isnan(prem)
        manual = ok & (bounced >= 2)
        go = ok & ~manual
        amt = np.minimum(prem + arrears, 2 * prem)
        return ({"premium": prem, "arrears": arrears, "bounced": bounced, "debit_day": day},
                {"n_debited": int(go.sum()), "n_manual": int(manual.sum()),
                 "collected": float(amt[go].sum()), "first_week": float(amt[go & (day <= 7)].sum())})
    if desk == "groupcover":
        age = rng.integers(18, 76, m)
        grade = rng.choice(4, m, p=[0.4, 0.3, 0.2, 0.1])
        salary = np.round(rng.lognormal(np.log(380_000), 0.5, m), -3)
        smoker = rng.random(m) < 0.2
        band = np.minimum(age // 10 - 1, 5)
        cover = salary * GRADE_MULTIPLE[grade]
        rate = GROUP_RATE[band, smoker.astype(int)]
        prem = rate * cover / 1000
        by_cap = (rate[:, None] * np.minimum(cover[:, None], COVER_CAPS) / 1000).sum(axis=0)
        return ({"age": age, "grade": grade, "salary": salary, "smoker": smoker,
                 "multiple": GRADE_MULTIPLE.copy(), "rate": GROUP_RATE.copy(), "caps": COVER_CAPS.copy()},
                {"premium": prem, "total": float(prem.sum()), "by_cap": by_cap})
    if desk == "bordereau":
        import pandas as pd
        ids = _ids(m)
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        pol = pd.DataFrame({"policy_id": ids, "product": prod})
        k = max(60, m // 6)
        who = rng.choice(m, k)
        amt = np.round(rng.lognormal(np.log(60_000), 0.9, k), -2)
        raw_id = [ids[i] for i in who]
        raw_id = [s.lower() if u < 0.3 else (f" {s} " if u < 0.5 else s) for s, u in zip(raw_id, rng.random(k))]
        amt_txt = ["R" + f"{int(a):,}".replace(",", " ") if u < 0.5 else f"{a:.2f}" for a, u in zip(amt, rng.random(k))]
        cl = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, k + 1)], "policy_id": raw_id, "amount": amt_txt})
        d = max(2, k // 20)
        cl = pd.concat([cl, cl.iloc[rng.choice(k, d, replace=False)]]).iloc[rng.permutation(k + d)].reset_index(drop=True)
        rec = 0.6 * np.maximum(amt - 50_000, 0)
        by = pd.Series(rec).groupby(np.asarray(prod)[who]).sum()
        by = by.reindex(PRODUCTS).fillna(0.0)
        return ({"policies": pol, "claims": cl},
                {"recovery_by_product": by, "total_recovery": float(rec.sum())})
    if desk == "portfolio":
        import pandas as pd
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        prem = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 + 600, 2)
        pol = pd.DataFrame({"policy_id": _ids(m), "region": reg, "product": prod, "premium": prem})
        stress = float(np.round(rng.uniform(1.05, 1.4), 2))
        g = pol.groupby("region")["premium"].sum()
        return ({"policies": pol, "stress": stress},
                {"income_by_region": g, "stressed_income": float(prem.sum() * stress), "bars": np.sort(g.values)})
    if desk == "solvency":
        scale = max(1, n // 300)
        lam = float(np.round(rng.uniform(6, 14), 1)) * scale
        size = float(np.round(rng.uniform(20, 60), 0)) * 1000
        premium = float(np.round(lam * size * rng.uniform(1.02, 1.08), -2))
        start = float(np.round(np.sqrt(12 * lam) * size * rng.uniform(1.2, 1.8), -3))
        seed = int(rng.integers(1000, 10_000))
        sims = 2000
        counts = np.random.default_rng(seed).poisson(lam, (sims, 12))
        cash = start + np.cumsum(premium - counts * size, axis=1)
        low = cash.min(axis=1)
        return ({"start_capital": start, "monthly_premium": premium, "claims_per_month": lam,
                 "claim_size": size, "seed": seed, "sims": sims},
                {"cash": cash, "p_ruin": float((low < 0).mean()),
                 "extra_capital": float(max(0.0, -np.quantile(low, 0.005)))})
    return _make_practice(desk, day, n, event, rng, erng, m, q, qs)


FIRST = ["Thabo", "Lerato", "Johan", "Anika", "Sipho", "Ayanda", "Pieter", "Nomsa", "Rajesh", "Fatima",
         "Kagiso", "Zanele", "Willem", "Priya", "Bongani", "Chantel", "Musa", "Naledi", "Gert", "Ilse"]
LAST = ["Mokoena", "Botha", "Naidoo", "Dlamini", "Smith", "Khumalo", "Pillay", "Nel", "Ndlovu", "Jacobs",
        "Mahlangu", "Pretorius", "Govender", "Zulu", "Fourie", "Sithole", "Venter", "Maseko", "Daniels", "Mthembu"]
REGION_CODES = ["GP", "WC", "KZN", "EC", "FS"]
PRODUCT_CODES = ["FUN", "LIF", "DIS", "DRD"]


def premium_rule(age, cover):
    """The reference for the Premium rule task."""
    rate = 1.2 if age < 40 else 2.5 if age < 60 else 6.0
    return cover / 1000 * rate


def commission_rule(p):
    return 0.10 * min(p, 5000) + 0.05 * max(p - 5000, 0)


def _messy(rng, name):
    words = name.split()
    out = []
    for w in words:
        k = rng.integers(0, 4)
        w = w.lower() if k == 0 else w.upper() if k == 1 else w
        out.append(w)
    sep = [" ", "  ", "   "]
    s = out[0] + sep[int(rng.integers(0, 3))] + out[1]
    return " " * int(rng.integers(0, 3)) + s + " " * int(rng.integers(0, 3))


def _tally(items):
    """How often each item appears, in order of first appearance (a plain dict, no pandas)."""
    out = {}
    for x in items:
        out[x] = out.get(x, 0) + 1
    return out


def _top(d):
    """The key with the biggest value; ties go to the first one."""
    return max(d, key=d.get)


def _make_practice(desk, day, n, event, rng, erng, m, q, qs):
    """Practice tasks: more goes at each idea, in new office situations.
    Stage 1 runs before pandas is loaded, so these generators stick to numpy and plain Python."""
    if desk == "avgprem":
        prem = [float(p) for p in np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 + 600, 2)]
        return {"premiums": prem}, {"average": sum(prem) / len(prem), "smallest": min(prem)}
    if desk == "bankbal":
        opening = float(np.round(rng.uniform(300, 2500), 2))
        flows = [float(f) for f in np.round(rng.normal(15, 900, m), 2)]
        bal, low, neg = opening, None, 0
        for f in flows:
            bal += f
            low = bal if low is None or bal < low else low
            neg += bal < 0
        return ({"opening": opening, "flows": flows},
                {"closing": bal, "lowest": low, "days_negative": neg})
    if desk == "agebands":
        ages = [int(a) for a in rng.integers(18, 86, m)]
        return ({"ages": ages},
                {"n_young": sum(a < 30 for a in ages), "n_middle": sum(30 <= a < 60 for a in ages),
                 "n_older": sum(a >= 60 for a in ages)})
    if desk == "excess":
        claims = [float(c) for c in np.round(rng.lognormal(np.log(6000), 1.1, m), 2)]
        paid = [min(max(c - 1000, 0), 50000) for c in claims]
        return {"claims": claims}, {"total_paid": float(sum(paid)), "n_paid": sum(c > 1000 for c in claims)}
    if desk == "loyalty":
        years = [int(y) for y in rng.integers(0, 16, m)]
        made = [int(c) for c in np.minimum(rng.poisson(0.6, m), 4)]
        prem = [float(p) for p in np.round(rng.lognormal(np.log(4000), 0.5, m), 2)]
        bonus = []
        for y, c, p in zip(years, made, prem):
            bonus.append(0.10 * p if y >= 5 and c == 0 else 0.05 * p if y >= 3 and c <= 1 else 0.0)
        return ({"years": years, "claims_made": made, "premiums": prem},
                {"bonus_total": float(sum(bonus)), "n_bonus": sum(b > 0 for b in bonus)})
    if desk == "claimq":
        queue = [float(c) for c in np.round(rng.lognormal(np.log(15000), 0.8, m), 2)]
        reserve = float(np.round(sum(queue) * rng.uniform(0.35, 0.75), 2))
        left, k = reserve, 0
        for c in queue:
            if c > left:
                break
            left -= c
            k += 1
        return {"reserve": reserve, "queue": queue}, {"n_paid": k, "left": left}
    if desk == "premfn":
        ages = [int(a) for a in rng.integers(20, 76, m)]
        covers = [int(c) for c in rng.choice([50_000, 100_000, 250_000, 500_000, 1_000_000, 2_000_000], m)]
        cases = [((25, 100_000), 120.0), ((40, 100_000), 250.0), ((59, 200_000), 500.0), ((60, 50_000), 300.0),
                 ((39, 1_000_000), 1200.0), ((85, 1_000_000), 6000.0)]
        return ({"ages": ages, "covers": covers},
                {"premium": cases, "total": float(sum(premium_rule(a, c) for a, c in zip(ages, covers)))})
    if desk == "commfn":
        prem = [float(p) for p in np.round(rng.lognormal(np.log(3500), 0.7, m), 2)]
        c = np.array([commission_rule(p) for p in prem])
        cases = [((2000,), 200.0), ((5000,), 500.0), ((9000,), 700.0), ((0,), 0.0), ((12345.5,), 867.275)]
        return {"premiums": prem}, {"commission_on": cases, "commissions": c, "top": float(c.max())}
    if desk == "prodcount":
        prods = [str(p) for p in rng.choice(PRODUCTS, m, p=[0.42, 0.28, 0.18, 0.12])]
        s = _tally(prods)
        if sorted(s.values())[-1:] == sorted(s.values())[-2:-1]:   # no ties for the top spot
            prods.append(_top(s)); s = _tally(prods)
        return {"products": prods}, {"counts": s, "most_common": str(_top(s))}
    if desk == "ratecard":
        base = {"Funeral": 4.5, "Life": 1.8, "Disability": 2.6, "Dread disease": 3.9}
        rates = {k: float(np.round(v * rng.uniform(0.9, 1.1), 2)) for k, v in base.items()}
        prods = [str(p) for p in rng.choice(PRODUCTS, m)]
        cover = [int(c) for c in rng.choice([20_000, 50_000, 100_000, 250_000, 500_000], m)]
        prem = np.array([rates[p] * c / 1000 for p, c in zip(prods, cover)])
        return {"rates": rates, "product": prods, "cover": cover}, {"premiums": prem, "total": float(prem.sum())}
    if desk == "newclients":
        pool = np.array(_ids(int(m * 1.3)))
        yest = rng.choice(len(pool), m, replace=False)
        keep = yest[rng.random(m) > 0.06]
        others = np.setdiff1d(np.arange(len(pool)), yest)
        new = rng.choice(others, int(m * 0.08), replace=False)
        today = np.concatenate([keep, new])
        today = today[rng.permutation(len(today))]
        y, t = [str(s) for s in pool[yest]], [str(s) for s in pool[today]]
        sy, st = set(y), set(t)
        return ({"yesterday": y, "today": t},
                {"n_new": len(st - sy), "n_lost": len(sy - st), "n_stayed": len(sy & st)})
    if desk == "crosssell":
        pool = np.array([f"C{i:06d}" for i in range(1, int(m * 1.8) + 1)])
        life = [str(s) for s in rng.choice(pool, m, replace=False)]
        fun = [str(s) for s in rng.choice(pool, int(m * 0.8), replace=False)]
        sl, sf = set(life), set(fun)
        return ({"life": life, "funeral": fun},
                {"n_both": len(sl & sf), "n_any": len(sl | sf), "only_life": len(sl - sf)})
    if desk == "polcodes":
        reg = rng.choice(REGION_CODES, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        prod = rng.choice(PRODUCT_CODES, m, p=[0.4, 0.3, 0.18, 0.12])
        codes = [f"{r}-{p}-{int(k):06d}" for r, p, k in zip(reg, prod, rng.integers(1, 999_999, m))]
        by = _tally([c.split("-")[0] for c in codes])
        return {"codes": codes}, {"n_funeral": sum(c.split("-")[1] == "FUN" for c in codes), "by_region": by}
    if desk == "names":
        people = [f"{f} {l}" for f in FIRST for l in LAST]
        k = min(len(people), max(30, m // 3))
        pick = rng.choice(len(people), k, replace=False)
        w = 1 / (np.arange(k) + 1) ** 0.9
        idx = rng.choice(k, m, p=w / w.sum())
        clean = [people[pick[i]] for i in idx]
        counts = _tally(clean)
        if sorted(counts.values())[-1:] == sorted(counts.values())[-2:-1]:   # no ties for the top spot
            clean.append(_top(counts))
        names = [_messy(erng, c) for c in clean]
        s = _tally(clean)
        return {"names": names}, {"n_unique": int(len(s)), "most_common": str(_top(s))}
    if desk == "instalfn":
        annual = [float(x) for x in np.round(rng.lognormal(np.log(4000), 0.6, m), 2)]
        freq = [int(f) for f in rng.choice(FREQS, m, p=[0.15, 0.1, 0.25, 0.5])]
        inst = np.array([a / f for a, f in zip(annual, freq)])
        cases = [((1200,), 100.0), ((1000, 4), 250.0), ((1000, 12, 5), 1000 / 12 + 5), ((600, 1), 600.0), ((900, 2, 2.5), 452.5)]
        return ({"annual": annual, "frequency": freq},
                {"instalment": cases, "instalments": inst, "monthly_total": float(sum(a / 12 for a in annual))})
    if desk == "lapsefn":
        p_miss = rng.choice([0.03, 0.15, 0.45], m, p=[0.6, 0.3, 0.1])
        grid = rng.random((m, 12)) < p_miss[:, None]
        hist = ["".join("M" if x else "P" for x in row) for row in grid]
        cases = [(("PPPMMMPPPPPP",), 1.0), (("PMPMPMPMPMPM",), 0.0), (("MMMMMMMMMMMM",), 1.0), (("PPPPPPPPPPPP",), 0.0), (("PPPPPPPPPMMM",), 1.0)]
        prem = [float(x) for x in np.round(rng.lognormal(np.log(3000), 0.5, m), 2)]
        lapsed = ["MMM" in h for h in hist]
        return ({"history": hist, "premiums": prem},
                {"is_lapsed": cases, "n_lapsed": sum(lapsed),
                 "lost_premium": float(sum(p for p, l in zip(prem, lapsed) if l))})
    if desk == "helpers":
        h = np.round(rng.uniform(1.5, 2.0, m), 2)
        bm = rng.normal(28, 5, m)
        w = np.round(np.clip(bm, 17, 50) * h ** 2, 1)
        base = np.round(rng.lognormal(np.log(2500), 0.4, m), 2)
        weight, height, base_l = [float(x) for x in w], [float(x) for x in h], [float(x) for x in base]
        def rp(b, ww, hh):
            x = ww / hh ** 2
            return b * (1 + (0.0 if x < 30 else 0.25 if x < 35 else 0.5))
        bmi_cases = [((80, 2.0), 20.0), ((90, 1.5), 40.0), ((72.25, 1.7), 72.25 / 1.7 ** 2)]
        rp_cases = [((1000, 80, 2.0), 1000.0), ((1000, 99, 1.75), 1250.0), ((1000, 110, 1.7), 1500.0), ((500, 91.875, 1.75), 625.0), ((800, 107.1875, 1.75), 1200.0)]
        return ({"base": base_l, "weight": weight, "height": height},
                {"bmi": bmi_cases, "risk_premium": rp_cases,
                 "total": float(sum(rp(b, ww, hh) for b, ww, hh in zip(base_l, weight, height)))})
    raise KeyError(desk)


_CACHE = {}


def _get(desk, day, n, event=""):
    key = (desk, int(day), int(n), event or "")
    if key not in _CACHE:
        if len(_CACHE) > 24:
            _CACHE.clear()
        _CACHE[key] = make(desk, day, n, event or "")
    return _CACHE[key]


def _fresh(data):
    out = {}
    for k, v in data.items():
        if isinstance(v, list):
            out[k] = list(v)
        elif hasattr(v, "copy"):
            out[k] = v.copy()
        else:
            out[k] = v
    return out

# ---------------------------------------------------------------- checks


def _fmt(v):
    try:
        f = float(v)
        if abs(f) >= 1000:
            return f"{f:,.2f}".replace(",", " ")
        return f"{f:.6g}"
    except Exception:
        s = repr(v)
        return s if len(s) < 60 else s[:57] + "..."


def num(k):
    return f"{int(k):,}".replace(",", " ")


def _missing(ns, name):
    if name not in ns:
        return f"I couldn't find a variable called `{name}`."
    if ns[name] is Ellipsis:
        return f"`{name}` is still `...`, so there's nothing to check yet."
    return None


def _close(a, b, rtol=1e-7, atol=1e-6):
    return abs(a - b) <= atol + rtol * abs(b)


def check_num(ns, name, exp, integer=False):
    m = _missing(ns, name)
    if m:
        return False, m
    v = ns[name]
    if hasattr(v, "shape") and getattr(v, "shape", ()) not in ((), (1,)):
        return False, f"`{name}` should be a single number, but it has shape {v.shape}."
    try:
        f = float(np.asarray(v).reshape(-1)[0]) if hasattr(v, "shape") else float(v)
    except Exception:
        return False, f"`{name}` should be a number, but it's a {type(v).__name__}."
    if integer:
        ok = f == float(exp)
    else:
        ok = _close(f, float(exp))
    if ok:
        return True, f"`{name}` = {_fmt(f)}, matches the books."
    return False, f"`{name}` came out as {_fmt(f)}, which doesn't match the books."


def check_str(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    v = ns[name]
    if str(v) == exp:
        return True, f"`{name}` = {v}, correct."
    return False, f"`{name}` is {_fmt(v)}, but that's not the one."


def check_arr(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    try:
        v = np.asarray(ns[name], dtype=float)
    except Exception:
        return False, f"`{name}` should be a list or array of numbers."
    if v.shape != exp.shape:
        return False, f"`{name}` has shape {v.shape}, but it should be {exp.shape}."
    if np.allclose(v, exp, rtol=1e-7, atol=1e-9):
        return True, f"`{name}`: all {num(exp.size)} values match."
    bad = int((~np.isclose(v, exp, rtol=1e-7, atol=1e-9)).sum())
    return False, f"`{name}` has the right shape, but {num(bad)} of its values don't match."


def check_series(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    v = ns[name]
    if isinstance(v, dict):   # stage 1 answers are dicts, and pandas may not be loaded yet
        try:
            got = {str(k): float(x) for k, x in v.items()}
        except Exception:
            return False, f"`{name}` should hold numbers."
    else:
        try:
            import pandas as pd
        except ImportError:
            return False, f"`{name}` should be a dict, but it's a {type(v).__name__}."
        if isinstance(v, pd.DataFrame):
            if v.shape[1] != 1:
                return False, f"`{name}` is a table with {v.shape[1]} columns. Pick out the one column you want."
            v = v.iloc[:, 0]
        if not isinstance(v, pd.Series):
            return False, f"`{name}` should be a Series (or dict), but it's a {type(v).__name__}."
        try:
            v = v.astype(float)
        except Exception:
            return False, f"`{name}` should hold numbers."
        got = {str(k): x for k, x in v.items()}
    want = {str(k): x for k, x in exp.items()}
    if set(got) != set(want):
        return False, (f"`{name}` has labels {sorted(got)[:8]}, but the books expect "
                       f"{sorted(want)[:8]}.")
    bad = [k for k in want if not _close(float(got[k]), float(want[k]))]
    if bad:
        return False, f"`{name}` has the right labels, but these don't match: {', '.join(bad[:5])}."
    return True, f"`{name}`: all {len(want)} groups match."


SPEC = {
    "billing": [("total", "num")],
    "underwriting": [("accept", "arr")],
    "claims": [("pay", "arr"), ("total_paid", "num")],
    "valuation": [("expected_claims", "num")],
    "quotes": [("p10", "arr")],
    "reports": [("premium_by_region", "series"), ("top_region", "str")],
    "experience": [("ae", "series"), ("overall_ae", "num")],
    "cleanup": [("n_clean", "int"), ("smoker_sa", "num"), ("mean_birth_year", "num")],
    "risk": [("claims", "arr"), ("var995", "num")],
    "overdue": [("n_overdue", "int"), ("worst", "int")],
    "biggest": [("top_premium", "num"), ("top_index", "int")],
    "commission": [("commission", "num")],
    "indexation": [("new_premium", "arr"), ("extra_income", "num")],
    "lapses": [("n_lapsed", "int"), ("lapse_rate", "num"), ("lost_premium", "num")],
    "rating": [("premium", "arr"), ("total_premium", "num")],
    "agents": [("sales_by_product", "series"), ("top_agent", "str")],
    "catastrophe": [("counts", "arr"), ("p_over", "num")],
    "monthend": [("total_billed", "num"), ("n_overdue", "int"), ("overdue_premium", "num")],
    "renewals": [("n_renewed", "int"), ("renewal_premium", "num")],
    "fullval": [("by_year", "arr"), ("total", "num")],
    "boardpack": [("loss_ratio", "series"), ("worst_region", "str")],
    "products": [("Product", "product"), ("products", "products"), ("total_premium", "num")],
    "office": [("Office", "office"), ("final_cash", "num"), ("lowest", "num")],
    "wallchart": [("monthly", "arr"), ("fig", "fig")],
    "codereview": [("tests", "tests")],
    "launch": [("Product", "product"), ("products", "products"), ("income_by_product", "series"), ("fig", "fig")],
    "orsa": [("losses", "arr"), ("mean_loss", "num"), ("var995", "num"), ("capital", "num")],
    "brokers": [("by_broker", "series"), ("top_broker", "str")],
    "doublepay": [("n_double", "int"), ("refund", "num")],
    "streaks": [("n_clean", "int"), ("n_lapsed", "int"), ("longest", "int")],
    "reconcile": [("n_unpaid", "int"), ("outstanding", "num"), ("unknown_total", "num")],
    "outliers": [("cutoff", "num"), ("n_flagged", "int"), ("flagged_total", "num")],
    "debitrun": [("n_debited", "int"), ("n_manual", "int"), ("collected", "num"), ("first_week", "num")],
    "groupcover": [("premium", "arr"), ("total", "num"), ("by_cap", "arr")],
    "bordereau": [("recovery_by_product", "series"), ("total_recovery", "num")],
    "portfolio": [("Portfolio", "portfolio"), ("income_by_region", "series"), ("stressed_income", "num"), ("fig", "fig")],
    "solvency": [("cash", "arr"), ("p_ruin", "num"), ("extra_capital", "num")],
    "avgprem": [("average", "num"), ("smallest", "num")],
    "bankbal": [("closing", "num"), ("lowest", "num"), ("days_negative", "int")],
    "agebands": [("n_young", "int"), ("n_middle", "int"), ("n_older", "int")],
    "excess": [("total_paid", "num"), ("n_paid", "int")],
    "loyalty": [("bonus_total", "num"), ("n_bonus", "int")],
    "claimq": [("n_paid", "int"), ("left", "num")],
    "premfn": [("premium", "func"), ("total", "num")],
    "commfn": [("commission_on", "func"), ("commissions", "arr"), ("top", "num")],
    "prodcount": [("counts", "series"), ("most_common", "str")],
    "ratecard": [("premiums", "arr"), ("total", "num")],
    "newclients": [("n_new", "int"), ("n_lost", "int"), ("n_stayed", "int")],
    "crosssell": [("n_both", "int"), ("n_any", "int"), ("only_life", "int")],
    "polcodes": [("n_funeral", "int"), ("by_region", "series")],
    "names": [("n_unique", "int"), ("most_common", "str")],
    "instalfn": [("instalment", "func"), ("instalments", "arr"), ("monthly_total", "num")],
    "lapsefn": [("is_lapsed", "func"), ("n_lapsed", "int"), ("lost_premium", "num")],
    "helpers": [("bmi", "func"), ("risk_premium", "func"), ("total", "num")],
}


# ---------------------------------------------------------------- checks for classes, charts and tests

def _guard(fn, *args, cap=200_000):
    """Run a player's function with a line budget, so a stuck test can't freeze the page."""
    st = {"t": 0}

    def local(frame, event, arg):
        if event == "line":
            st["t"] += 1
            if st["t"] > cap:
                raise OutOfTicks()
        return local

    def glob(frame, event, arg):
        return local if frame.f_code.co_filename == FILENAME else None

    old = sys.gettrace()
    sys.settrace(glob)
    try:
        return fn(*args)
    finally:
        sys.settrace(old)


def check_product(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    P = ns[name]
    if not isinstance(P, type):
        return False, f"`{name}` should be a class (made with `class {name}:`), but it's a {type(P).__name__}."
    try:
        p = _guard(P, "Test", 2.0)
    except Exception as e:
        return False, f"`{name}(\"Test\", 2.0)` failed: {type(e).__name__}: {e}. It should take a name and a rate."
    if getattr(p, "name", None) != "Test" or getattr(p, "rate", None) != 2.0:
        return False, f"`{name}(\"Test\", 2.0)` should keep `.name` as \"Test\" and `.rate` as 2.0."
    if not callable(getattr(p, "premium", None)):
        return False, f"A `{name}` needs a `premium(sum_assured)` method."
    try:
        v = float(_guard(p.premium, 1_000_000))
    except Exception as e:
        return False, f"`premium(1_000_000)` failed: {type(e).__name__}: {e}."
    if not _close(v, 2000.0):
        return False, f"With a rate of 2.0, `premium(1_000_000)` should be 2 000, but it gave {_fmt(v)}."
    return True, f"`{name}` works: rate 2.0 on R1 million gives R2 000."


def check_products(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    d, P = ns[name], ns.get("Product")
    if not isinstance(d, dict):
        return False, f"`{name}` should be a dict from product name to `Product`, but it's a {type(d).__name__}."
    if set(map(str, d)) != set(exp["rates"]):
        return False, f"`{name}` should have one entry per product in `rates`: {', '.join(exp['rates'])}."
    for k, r in exp["rates"].items():
        v = d[k]
        if isinstance(P, type) and not isinstance(v, P):
            return False, f"`{name}['{k}']` should be a `Product`, but it's a {type(v).__name__}."
        if not _close(float(getattr(v, "rate", float("nan"))), r):
            return False, f"`{name}['{k}']` has the wrong rate."
    return True, f"`{name}` holds all {len(d)} products with the right rates."


def check_office(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    O = ns[name]
    if not isinstance(O, type):
        return False, f"`{name}` should be a class, but it's a {type(O).__name__}."
    try:
        o = _guard(O, 1000.0)
        r = _guard(o.step, 500.0, 200.0)
        r2 = _guard(o.step, 100.0, 900.0)
    except Exception as e:
        return False, f"Trying `{name}(1000)` then `step(500, 200)` failed: {type(e).__name__}: {e}."
    if not _close(float(getattr(o, "cash", float("nan"))), 500.0):
        return False, f"After `{name}(1000)`, `step(500, 200)` and `step(100, 900)`, `.cash` should be 500."
    try:
        ok_r = _close(float(r), 1300.0) and _close(float(r2), 500.0)
    except Exception:
        ok_r = False
    if not ok_r:
        return False, "`step` should return the cash after that day."
    h = getattr(o, "history", None)
    if not isinstance(h, list) or len(h) != 2 or not _close(float(h[-1]), 500.0):
        return False, "`.history` should be a list with the cash after each step: [1300, 500] in that test."
    run = ns.get("office")
    if run is None or not isinstance(run, O):
        return False, "Make an `office = Office(start_cash)` and step it through all the days."
    if len(getattr(run, "history", [])) != exp["days"]:
        return False, f"`office.history` should have one entry per day ({exp['days']})."
    return True, f"`{name}` works, and `office` ran all {exp['days']} days."


def _figure(v):
    try:
        from matplotlib.figure import Figure
    except Exception:
        return None
    return v if isinstance(v, Figure) else None


def check_fig(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    fig = _figure(ns[name])
    if fig is None:
        return False, f"`{name}` should be a matplotlib figure, like the `fig` from `fig, ax = plt.subplots()`."
    bars = []
    for ax in fig.axes:
        for c in ax.containers:
            if type(c).__name__ == "BarContainer":
                bars += [float(r.get_height()) for r in c]
    want = exp.get("monthly")
    if want is None and "bars" in exp:
        want, bars = exp["bars"], sorted(bars)
    elif want is None:
        want = np.asarray(exp["income_by_product"].values, dtype=float)
        bars, want = sorted(bars), sorted(want)
    if len(bars) != len(want):
        return False, f"The chart should have {len(want)} bars, but it has {len(bars)}. Use `ax.bar(...)`."
    if not np.allclose(bars, want, rtol=1e-7, atol=1e-6):
        return False, "The chart has the right number of bars, but their heights don't match the figures."
    if not any(ax.get_title().strip() for ax in fig.axes):
        return False, "The bars are right. Give the chart a title with `ax.set_title(...)` before it goes on the wall."
    return True, f"The chart has {len(want)} bars of the right heights and a title. It's on the office wall."


def check_tests(ns, name, exp):
    tests = [(k, v) for k, v in ns.items()
             if k.startswith("test") and callable(v) and getattr(getattr(v, "__code__", None), "co_filename", "") == FILENAME]
    if not tests:
        return False, "I couldn't find any test functions. Write functions whose names start with `test_`, each with an `assert`."
    real = ns.get("instalment")

    def run_all(fn):
        ns["instalment"] = fn
        bad = []
        for k, t in tests:
            try:
                _guard(t)
            except OutOfTicks:
                bad.append((k, "ran for too long"))
            except AssertionError as e:
                bad.append((k, f"assert failed{': ' + str(e) if str(e) else ''}"))
            except Exception as e:
                bad.append((k, f"{type(e).__name__}: {e}"))
        return bad

    try:
        bad = run_all(instalment_spec)
        if bad:
            k, why = bad[0]
            return False, (f"`{k}` fails on the correct version of `instalment` ({why}). "
                           "A test should pass on code that does what the spec says.")
        slipped = [label for label, fn in MUTANTS if not run_all(fn)]
    finally:
        ns["instalment"] = real
    caught = len(MUTANTS) - len(slipped)
    if slipped:
        who = "Your test passes" if len(tests) == 1 else f"Your {len(tests)} tests pass"
        verb = "catches" if len(tests) == 1 else "catch"
        return False, (f"{who} on the correct version and {verb} {caught} of {len(MUTANTS)} broken ones. "
                       f"One that slipped through {slipped[0]}.")
    return True, f"Your {len(tests)} tests pass on the correct version and catch all {len(MUTANTS)} broken ones."


def check_portfolio(ns, name, exp):
    import pandas as pd
    m = _missing(ns, name)
    if m:
        return False, m
    P = ns[name]
    if not isinstance(P, type):
        return False, f"`{name}` should be a class, but it's a {type(P).__name__}."
    df = pd.DataFrame({"policy_id": ["A", "B", "C"], "region": ["North", "South", "North"],
                       "product": ["Life", "Life", "Funeral"], "premium": [100.0, 50.0, 25.0]})
    try:
        p = _guard(P, df.copy())
        inc = float(_guard(p.income))
    except Exception as e:
        return False, f"On a 3-policy test book, `{name}(df).income()` failed: {type(e).__name__}: {e}."
    if not _close(inc, 175.0):
        return False, f"On a 3-policy test book with premiums 100, 50 and 25, `.income()` gave {_fmt(inc)}, not 175."
    try:
        by = _guard(p.by, "region")
        by = pd.Series(by) if isinstance(by, dict) else by
        ok_by = _close(float(by["North"]), 125.0) and _close(float(by["South"]), 50.0)
    except Exception as e:
        return False, f"`.by(\"region\")` failed on the test book: {type(e).__name__}: {e}."
    if not ok_by:
        return False, "On the test book, `.by(\"region\")` should give North 125 and South 50."
    try:
        s = _guard(p.stressed, 2.0)
    except Exception as e:
        return False, f"`.stressed(2)` failed on the test book: {type(e).__name__}: {e}."
    if not isinstance(s, P):
        return False, f"`.stressed(2)` should return a new `{name}`, so you can call `.income()` on it."
    try:
        s_inc, p_inc = float(_guard(s.income)), float(_guard(p.income))
    except Exception as e:
        return False, f"`.income()` on the stressed book failed: {type(e).__name__}: {e}."
    if not _close(s_inc, 350.0):
        return False, f"`.stressed(2).income()` should be 350 on the test book, but it's {_fmt(s_inc)}."
    if not _close(p_inc, 175.0):
        return False, "`.stressed(2)` changed the original book too. Build the new one from a copy, so the original keeps its premiums."
    for bad in (0, -1.5):
        try:
            _guard(p.stressed, bad)
        except ValueError:
            continue
        except Exception as e:
            return False, f"`.stressed({bad})` should raise ValueError, but it raised {type(e).__name__}."
        return False, f"`.stressed({bad})` should raise ValueError: a stress factor has to be above 0."
    book = ns.get("book")
    if not isinstance(book, P):
        return False, f"Make `book = {name}(policies)` for today's book, and use it for the answers."
    return True, f"`{name}` passes the test book: income, by, stressed (with a copy) and the ValueError."


def check_func(ns, name, exp):
    """Call the player's function on a few test cases, with a line budget."""
    m = _missing(ns, name)
    if m:
        return False, m
    fn = ns[name]
    if not callable(fn):
        return False, f"`{name}` should be a function (made with `def {name}(...):`), but it's a {type(fn).__name__}."
    cases = exp[name]
    for args, want in cases:
        call = f"{name}({', '.join(repr(x) for x in args)})"
        try:
            got = _guard(fn, *args)
        except OutOfTicks:
            return False, f"`{call}` ran too long."
        except Exception as e:
            return False, f"`{call}` failed: {type(e).__name__}: {e}."
        try:
            g = float(np.asarray(got).reshape(-1)[0]) if hasattr(got, "shape") else float(got)
        except Exception:
            return False, f"`{call}` should give back a number, but it gave {_fmt(got)}. Did you forget `return`?"
        if not _close(g, float(want)):
            return False, f"`{call}` gave {_fmt(g)}, but it should be {_fmt(want)}."
    return True, f"`{name}` gets all {len(cases)} test cases right."


CUSTOM = {"func": check_func, "portfolio": check_portfolio, "product": check_product, "products": check_products, "office": check_office,
          "fig": check_fig, "tests": check_tests}


def _check(desk, ns, exp):
    out = []
    for name, kind in SPEC[desk]:
        try:
            if kind == "num":
                ok, msg = check_num(ns, name, exp[name])
            elif kind == "int":
                ok, msg = check_num(ns, name, exp[name], integer=True)
            elif kind == "arr":
                ok, msg = check_arr(ns, name, exp[name])
            elif kind == "series":
                ok, msg = check_series(ns, name, exp[name])
            elif kind in CUSTOM:
                ok, msg = CUSTOM[kind](ns, name, exp)
            else:
                ok, msg = check_str(ns, name, exp[name])
        except Exception as e:  # never let a check crash the run
            ok, msg = False, f"`{name}` couldn't be checked ({type(e).__name__}: {e})."
        out.append({"name": name, "ok": bool(ok), "msg": msg})
    return out

# ---------------------------------------------------------------- running


class OutOfTicks(Exception):
    pass


CHARGED = ("sum", "min", "max", "sorted", "list", "tuple", "set", "any", "all")
TOOLS = ("numpy", "pandas", "matplotlib", "pytest")


class _Raises:
    def __init__(self, exc):
        self.exc, self.value = exc, None

    def __enter__(self):
        return self

    def __exit__(self, t, v, tb):
        if t is None:
            raise AssertionError(f"DID NOT RAISE {getattr(self.exc, '__name__', self.exc)}")
        if issubclass(t, self.exc):
            self.value = v
            return True
        return False


class _Approx:
    def __init__(self, x, rel=1e-6, abs=1e-12):
        self.x, self.rel, self.abs = x, rel, abs

    def __eq__(self, other):
        return _bi.abs(other - self.x) <= _bi.max(self.abs, self.rel * _bi.abs(self.x))

    def __repr__(self):
        return f"approx({self.x})"


def _make_pytest():
    import types
    m = types.ModuleType("pytest")
    m.__doc__ = "A small stand-in for pytest: raises() and approx()."
    m.raises = _Raises
    m.approx = _Approx
    return m


PYTEST = _make_pytest()


def _plt():
    import os
    os.environ["MPLBACKEND"] = "Agg"
    import matplotlib
    matplotlib.use("Agg")
    matplotlib.rcParams["figure.max_open_warning"] = 0
    import matplotlib.pyplot as plt
    return plt


def _png(fig):
    import base64
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=80, bbox_inches="tight")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def _namespace(desk, day, n, tools, charging=None, importer_note="", event=""):
    allowed = {"math", "dataclasses", "typing"} | {t for t in tools.split(",") if t in TOOLS}
    real_import = _bi.__import__

    def office_import(name, globals=None, locals=None, fromlist=(), level=0):
        root = name.split(".")[0]
        if root not in allowed:
            raise ImportError(f"'{root}' isn't in your office yet{importer_note}. "
                              f"You have: {', '.join(sorted(allowed))}.")
        if root == "pytest":
            return PYTEST
        return real_import(name, globals, locals, fromlist, level)

    bdict = dict(_bi.__dict__)
    if charging:
        for nm in CHARGED:
            bdict[nm] = charging(getattr(_bi, nm))
    bdict["__import__"] = office_import
    bdict.pop("input", None)
    bdict.pop("open", None)
    ns = {"__builtins__": bdict, "__name__": "__office__"}
    if "numpy" in allowed:
        ns["np"] = np
    if "pandas" in allowed:
        import pandas as pd
        ns["pd"] = pd
    if "matplotlib" in allowed:
        ns["plt"] = _plt()
    if "pytest" in allowed:
        ns["pytest"] = PYTEST
    data, exp = _get(desk, day, n, event)
    ns.update(_fresh(data))
    return ns, exp


def _errline(e):
    ln = None
    tb = e.__traceback__
    while tb is not None:
        if tb.tb_frame.f_code.co_filename == FILENAME:
            ln = tb.tb_lineno
        tb = tb.tb_next
    return ln


def _errmsg(e):
    msg = "".join(traceback.format_exception_only(type(e), e)).strip()
    if isinstance(e, NameError) and "'np'" in msg:
        msg += "  (numpy opens at stage 2; stick to plain Python here)"
    if isinstance(e, NameError) and "'pd'" in msg:
        msg += "  (pandas opens at stage 4)"
    if isinstance(e, NameError) and ("'plt'" in msg or "'pytest'" in msg):
        msg += "  (matplotlib and tests open at stage 5)"
    if "ellipsis" in msg:
        msg += "  (there's still a ... in your script to fill in)"
    return msg


def run_day(desk, day, n, code, tools, want_events=True, event=""):
    """Run one desk's script on one day's inbox. Returns JSON."""
    st = {"t": 0}
    hist = {}
    events = []

    def add(ln, k, kind):
        st["t"] += k
        hist[ln] = hist.get(ln, 0) + k
        if want_events and len(events) < EVENT_CAP:
            events.append([ln, k, kind])
        if st["t"] > CLOSING:
            raise OutOfTicks()

    def local(frame, event, arg):
        if event == "line":
            add(frame.f_lineno, 1, 0)
        return local

    def glob(frame, event, arg):
        if frame.f_code.co_filename == FILENAME:
            return local
        return None

    def charging(fn):
        def wrapped(*args, **kw):
            if len(args) == 1:
                a = args[0]
                if not hasattr(a, "__len__"):
                    a = list(a)
                    args = (a,)
                try:
                    k = len(a)
                except Exception:
                    k = 0
                f = sys._getframe(1)
                if k and f.f_code.co_filename == FILENAME:
                    add(f.f_lineno, k, 1)
            return fn(*args, **kw)
        wrapped.__name__ = fn.__name__
        wrapped.__doc__ = fn.__doc__
        return wrapped

    if "matplotlib" in tools:
        _plt().close("all")
    ns, exp = _namespace(desk, day, n, tools, charging, event=event)
    if event and event in EVENT_DESKS and desk not in EVENT_DESKS[event]:
        event = ""
    res = {"ticks": 0, "closing": CLOSING, "error": None, "capped": False,
           "checks": [], "correct": False, "rows": rows_for(desk, int(n), event),
           "hist": [], "events": [], "out": ""}
    try:
        compiled = compile(code, FILENAME, "exec")
    except SyntaxError as e:
        res["error"] = f"SyntaxError on line {e.lineno}: {e.msg}"
        res["errline"] = e.lineno
        return json.dumps(res)

    out = io.StringIO()
    old_out, old_trace = sys.stdout, sys.gettrace()
    sys.stdout = out
    sys.settrace(glob)
    try:
        exec(compiled, ns)
    except OutOfTicks:
        res["capped"] = True
        res["error"] = (f"Closing time: your clerk hit {CLOSING:,} ticks and went home "
                        f"before the work was done.").replace(",", " ")
    except Exception as e:
        sys.settrace(old_trace)
        res["error"] = _errmsg(e)
        ln = _errline(e)
        if ln:
            res["error"] = f"Line {ln}: " + res["error"]
        res["errline"] = ln
    finally:
        sys.settrace(old_trace)
        sys.stdout = old_out

    res["ticks"] = st["t"]
    res["hist"] = sorted([[k, v] for k, v in hist.items()])
    res["events"] = events
    text = out.getvalue()
    res["out"] = text if len(text) < 4000 else text[:4000] + "\n... (output cut short)"
    if not res["error"]:
        res["checks"] = _check(desk, ns, exp)
        res["correct"] = all(c["ok"] for c in res["checks"])
        fig = _figure(ns.get("fig")) if "matplotlib" in tools else None
        if fig is not None:
            try:
                res["chart"] = _png(fig)
            except Exception:
                pass
    if "matplotlib" in tools:
        _plt().close("all")
    return json.dumps(res)


# ---------------------------------------------------------------- scratchpad

_SCRATCH = {}


def scratch(desk, day, n, code, tools, fresh=False, slot="pad", event=""):
    """Free console: runs code on today's inbox, keeps its variables, costs nothing.
    If the last line is an expression, its value is shown, like a notebook.
    Each slot (the scratchpad, the lesson) keeps its own variables."""
    import ast
    key = (desk, int(day), int(n), tools, event or "")
    box = _SCRATCH.setdefault(slot, {})
    if fresh or box.get("key") != key:
        ns, _ = _namespace(desk, day, n, tools, event=event or "")
        box.clear()
        box.update(key=key, ns=ns)
    ns = box["ns"]
    st = {"t": 0}

    def local(frame, event, arg):
        if event == "line":
            st["t"] += 1
            if st["t"] > SCRATCH_CAP:
                raise OutOfTicks()
        return local

    def glob(frame, event, arg):
        return local if frame.f_code.co_filename == FILENAME else None

    out = io.StringIO()
    res = {"out": "", "value": None, "error": None}
    try:
        tree = ast.parse(code, FILENAME, "exec")
    except SyntaxError as e:
        res["error"] = f"SyntaxError on line {e.lineno}: {e.msg}"
        return json.dumps(res)
    last = None
    if tree.body and isinstance(tree.body[-1], ast.Expr):
        last = ast.Expression(tree.body.pop().value)
    old_out, old_trace = sys.stdout, sys.gettrace()
    sys.stdout = out
    sys.settrace(glob)
    try:
        exec(compile(tree, FILENAME, "exec"), ns)
        if last is not None:
            v = eval(compile(last, FILENAME, "eval"), ns)
            if _figure(v) is not None:
                res["image"] = _png(v)
                v = None
            if v is not None:
                try:
                    import pandas as pd
                    with pd.option_context("display.max_rows", 20, "display.max_columns", 12,
                                           "display.width", 100):
                        res["value"] = repr(v)
                except Exception:
                    res["value"] = repr(v)
    except OutOfTicks:
        res["error"] = "That ran for a very long time, so I stopped it. Is there a loop that never ends?"
    except Exception as e:
        sys.settrace(old_trace)
        res["error"] = _errmsg(e)
    finally:
        sys.settrace(old_trace)
        sys.stdout = old_out
    text = out.getvalue()
    res["out"] = text if len(text) < 6000 else text[:6000] + "\n... (output cut short)"
    if res["value"] and len(res["value"]) > 6000:
        res["value"] = res["value"][:6000] + "\n..."
    return json.dumps(res)


def preload(desk, day, n, event=""):
    _get(desk, int(day), int(n), event or "")
    return "ok"
