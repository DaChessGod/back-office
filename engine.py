"""def insure(): engine, version 2: the office runs one day at a time.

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
import re
import sys
import traceback

import numpy as np

# The browser runs 32-bit numpy, where np.repeat and np.bincount refuse the int64 arrays that
# rng.poisson and rng.integers hand back. Cast those to the platform's own int first, so the same
# code works in the browser and on a laptop (on 64-bit numpy this changes nothing).
if not getattr(np, "_office_int_patch", False):
    _np_repeat, _np_bincount = np.repeat, np.bincount

    def _as_intp(a):
        arr = np.asarray(a)
        return arr.astype(np.intp) if arr.dtype.kind in "iub" and arr.dtype != np.intp else a

    def _repeat(a, repeats, axis=None):
        return _np_repeat(a, _as_intp(repeats), axis=axis)

    def _bincount(x, weights=None, minlength=0):
        return _np_bincount(_as_intp(x), weights, minlength=minlength)

    _repeat.__doc__, _bincount.__doc__ = _np_repeat.__doc__, _np_bincount.__doc__
    np.repeat, np.bincount = _repeat, _bincount
    np._office_int_patch = True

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
QX2 = np.round(np.vstack([QX, np.minimum(QX * 0.72, 1.0)]), 6)   # row 0 men, row 1 women


def annuity_table(qx2, i=0.07):
    """Annuity due of 1 a year for life, by sex and age: sum over k of k-year survival times v^k."""
    v = 1 / (1 + i)
    out = np.zeros_like(qx2)
    for s in range(qx2.shape[0]):
        a = 1.0
        for x in range(qx2.shape[1] - 1, -1, -1):
            a = 1 + v * (1 - qx2[s, x]) * (a if x < qx2.shape[1] - 1 else 0.0)
            out[s, x] = a
    return np.round(out, 6)


ANN = annuity_table(QX2)
TERM_RATES = np.array([[0.9, 1.1, 1.4, 1.8], [1.3, 1.7, 2.2, 2.9], [2.6, 3.4, 4.4, 5.6],
                       [5.4, 7.0, 8.9, 11.2], [11.0, 14.1, 17.6, 21.9]])
SCEN_GROWTH = np.array([0.0, 0.04, 0.07, 0.11])
SCEN_LAPSE = np.array([0.02, 0.05, 0.08, 0.15])
REGIONS = ["Gauteng", "Western Cape", "KwaZulu-Natal", "Eastern Cape", "Free State"]
# Appended, never reordered: a desk's position seeds its daily data.
DESKS = ["billing", "underwriting", "claims", "valuation", "quotes",
         "reports", "experience", "cleanup", "risk",
         "overdue", "biggest", "commission", "indexation", "lapses", "rating", "agents", "catastrophe",
         "monthend", "renewals", "fullval", "boardpack", "products", "office", "wallchart",
         "codereview", "launch", "orsa",
         "brokers", "doublepay", "streaks", "reconcile", "worstweek", "debitrun", "groupcover", "bordereau",
         "portfolio", "solvency",
         "abovavg", "bankbal", "agebands", "excess", "loyalty", "claimq", "premfn", "trimfn",
         "prodcount", "ratecard", "newclients", "territory", "polcodes", "names",
         "instalfn", "behindfn", "helpers",
         "compfilter", "dictcomp", "compnest", "superpy",
         "fraudflags", "unclaimed", "discounts", "describe", "zscores", "vecfn", "pvfn", "supernumpy",
         "pensaudit", "twoway", "ratemoves", "scenarios", "superlookup",
         "safeparse", "raisefn", "fixscript", "csvread", "jsonread", "writecsv", "datesdue", "agecalc", "graceperiod",
         "regexids", "regexphone", "fstring", "statement", "monthclose", "supertoolkit",
         "bigcover", "newcols", "multiagg", "joinrates", "pdates", "readcsv", "pivot", "superpandas",
         "policyclass", "typed1", "typed2", "modules1", "modules2", "linechart", "testfix", "superoop",
         "seedpractice", "aggregate", "mcci", "bootstrap", "fitmom", "trend", "chisq", "supersim",
         "closeday", "debitday", "schemequote", "bankclose", "recoveries", "bookobject", "capital",
         "bandfees", "loyaltyidx", "sexrates", "claimgrid", "ratereview", "discgrid", "coveropts", "nearest",
         "survcurve", "paygrid", "annuityval",
         "minprem", "referrals", "riskclass", "outliers", "taxfn", "topclaims", "brokercodes", "paretoclaims",
         "fstrcodes", "fstrtable", "sortkey", "sortbroker", "sortnames",
         "pdquery", "pdcut", "gbtransform", "pdconcat", "fillgroup", "crosstab", "rolling", "resample", "fundpeak",
         "propclass", "dunders", "classfactory", "typed3", "dataclass1", "dataclass2", "dcfield", "testparam",
         "simmix", "nbcounts", "propci", "mlefit", "permtest", "varback", "corrcoef", "regress", "corrsim"]
DENSE_FIRST = "bandfees"
PENDING_DESKS = []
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
ROWS_FIFTH = ("claims", "quotes", "cleanup", "wallchart", "worstweek")
ROWS_CAP = ("risk", "catastrophe", "orsa", "solvency", "superpy")
ROWS_DOUBLE = ("supernumpy",)
ROWS_MEMBERS = ("superlookup",)
ROWS_CAP = ROWS_CAP + ("safeparse", "raisefn", "fixscript", "csvread", "jsonread", "writecsv", "datesdue", "agecalc", "graceperiod",
                       "regexids", "regexphone", "fstring", "statement", "monthclose")
ROWS_CAP = ROWS_CAP + ("policyclass", "typed2", "modules1", "modules2", "superoop",
                       "seedpractice", "aggregate", "mcci", "bootstrap", "fitmom", "chisq", "supersim")
ROWS_CAP = ROWS_CAP + ("bankclose", "capital")
ROWS_CAP = ROWS_CAP + ("fstrcodes", "fstrtable", "sortkey", "sortbroker", "sortnames")
ROWS_CAP = ROWS_CAP + ("rolling", "resample", "fundpeak")
ROWS_CAP = ROWS_CAP + ("propclass", "dunders", "classfactory", "typed3", "dataclass1", "dataclass2", "dcfield", "testparam")
ROWS_CAP = ROWS_CAP + ("simmix", "nbcounts", "propci", "mlefit", "permtest", "varback", "corrcoef", "regress", "corrsim")
ROWS_CLAIMS = ("supertoolkit",)   # claims, each with a handful of events   # a pension fund: one row per member, 45 years each
FREQS = (1, 2, 4, 12)
AGENTS = [f"Agent {i:02d}" for i in range(1, 13)]
PRODUCTS = ["Funeral", "Life", "Disability", "Dread disease"]
RATE_PER_1000 = np.array([0.0, 0.9, 1.1, 1.6, 2.9, 5.6, 10.8, 19.5])


def _sa(rng, n):
    return np.clip(rng.lognormal(np.log(900_000), 0.65, n) // 1000 * 1000, 100_000, 10_000_000)


def _ids(n):
    return [f"P{i:05d}" for i in range(1, n + 1)]


# Acquisitions: the page tells the engine which tasks have bought-in volume (desk -> factor) and which
# extra tasks the month-end rush now reaches. The factor is applied after the row caps, so capped tasks grow too.
PORTFOLIO = {}
RUSH_ALSO = set()
_VOL_ON = [True]


def set_portfolio(spec):
    """spec is JSON: {"vol": {desk: factor}, "rush": [desk, ...]}."""
    global PORTFOLIO, RUSH_ALSO
    d = json.loads(spec) if isinstance(spec, str) else dict(spec)
    vol = {k: float(v) for k, v in (d.get("vol") or {}).items() if float(v) != 1.0}
    rush = set(d.get("rush") or [])
    if vol == PORTFOLIO and rush == RUSH_ALSO:
        return
    PORTFOLIO, RUSH_ALSO = vol, rush
    _CACHE.clear()


def vol_of(desk):
    return PORTFOLIO.get(desk, 1.0) if _VOL_ON[0] else 1.0


def _event_hits(event, desk):
    if event not in EVENT_DESKS:
        return False
    return desk in EVENT_DESKS[event] or (event == "rush" and _VOL_ON[0] and desk in RUSH_ALSO)


def rows_for(desk, n, event=""):
    """How many rows land on a desk when the whole book has n policies."""
    if desk in ROWS_FIFTH:
        m = max(60, n // 5)
    elif desk in ROWS_CAP:
        m = min(n, 2000)
    elif desk in ROWS_DOUBLE:
        m = 2 * n
    elif desk in ROWS_MEMBERS:
        m = max(30, n // 20)
    elif desk in ROWS_CLAIMS:
        m = max(30, min(n // 10, 400))
    else:
        m = n
    v = vol_of(desk)
    if v != 1.0:
        m = int(m * v)
    if event == "rush" and _event_hits("rush", desk):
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
    if not _event_hits(event, desk):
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
    if desk in DENSE_DESKS:     # tasks added later go straight to their own makers (no pandas import on the way)
        return _make_dense(desk, day, n, event, rng, erng, m, q, qs)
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
    if desk == "worstweek":
        k = max(m, 21)
        base = rng.lognormal(np.log(60_000), 0.3)
        daily = rng.gamma(4, base / 4, k)
        s = int(rng.integers(0, k - 7))
        daily[s:s + 7] *= rng.uniform(1.8, 2.6)   # a storm week
        daily = np.round(daily, 2)
        w = np.convolve(daily, np.ones(7), "valid")
        st = int(np.argmax(w))
        return {"daily": daily}, {"weekly": w, "worst_start": st, "worst_total": float(w[st])}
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
    if desk == "abovavg":
        prem = [float(p) for p in np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 + 600, 2)]
        avg = sum(prem) / len(prem)
        return {"premiums": prem}, {"average": avg, "n_above": sum(p > avg for p in prem)}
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
    if desk == "trimfn":
        def tm(v, cut=1):
            s = sorted(v)[cut:len(v) - cut]
            return sum(s) / len(s)
        sales = {}
        for i in range(max(4, m // 12)):
            base = rng.lognormal(np.log(40_000), 0.35)
            days = np.round(rng.normal(base, base * 0.15, 12), 2)
            j = rng.choice(12, 2, replace=False)
            days[j[0]] = np.round(days[j[0]] * rng.uniform(3, 6), 2)       # a one-off big deal
            days[j[1]] = np.round(days[j[1]] * rng.uniform(0.0, 0.2), 2)   # the system was down
            sales[f"Branch {i + 1:02d}"] = [float(x) for x in days]
        tri = {k: tm(v) for k, v in sales.items()}
        cases = [(([5.0, 1.0, 3.0, 100.0, 2.0],), 10 / 3), (([10.0, 20.0, 30.0, 40.0], 1), 25.0),
                 (([1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0], 2), 4.0), (([4.0, 4.0, 9.0], 0), 17 / 3)]
        return {"sales": sales}, {"trimmed_mean": cases, "by_branch": tri, "best_branch": _top(tri)}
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
    if desk == "territory":
        codes = np.arange(1000, 1000 + max(40, m // 3))
        areas = {a: sorted(int(c) for c in rng.choice(codes, max(4, int(len(codes) * 0.13)), replace=False)) for a in AGENTS[:8]}
        leads = [int(c) for c in rng.choice(codes, m)]
        cnt = {}
        for v in areas.values():
            for c in v:
                cnt[c] = cnt.get(c, 0) + 1
        return ({"leads": leads, "areas": areas},
                {"n_uncovered": len(set(leads) - set(cnt)), "n_shared": sum(1 for c in cnt.values() if c >= 2)})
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
    if desk == "behindfn":
        p_miss = rng.choice([0.03, 0.15, 0.45], m, p=[0.6, 0.3, 0.1])
        grid = rng.random((m, 12)) < p_miss[:, None]
        hist = ["".join("M" if x else "P" for x in row) for row in grid]
        prem = [float(x) for x in np.round(rng.lognormal(np.log(3000), 0.5, m), 2)]
        b = [len(h) - len(h.rstrip("M")) for h in hist]
        cases = [(("PPPPPPPPPPPP",), 0.0), (("PPPPPPPPPMMM",), 3.0), (("MMMPPPPPPPPP",), 0.0),
                 (("PMPMPMPMPMPM",), 1.0), (("MMMMMMMMMMMM",), 12.0), (("PPMMMMPPPPMM",), 2.0)]
        return ({"history": hist, "premiums": prem},
                {"months_behind": cases, "n_behind": sum(x > 0 for x in b),
                 "owed": float(sum(x * p for x, p in zip(b, prem)))})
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
    return _make_extra(desk, day, n, event, rng, erng, m, q, qs)


# ---------------------------------------------------------------- the stage 1 super boss: a policy ledger

def parse_amount(text):
    """ "R 250 000" -> 250000.0, "182,50" -> 182.5"""
    return float(str(text).strip().upper().replace("R", "").replace(" ", "").replace(",", "."))


def migrate(ledger):
    """Replay a ledger of policy events, in order. Returns the answers."""
    pol, rej, back = {}, 0, 0
    for line in ledger:
        parts = [x.strip() for x in line.split("|")]
        kind, pid = parts[1].upper(), parts[2].upper()
        p = pol.get(pid)
        if kind == "NEW" and p is None:
            pol[pid] = {"product": parts[3].upper(), "cover": parse_amount(parts[4]),
                        "premium": parse_amount(parts[5]), "active": True}
        elif kind == "LAPSE" and p and p["active"]:
            p["active"] = False
        elif kind == "REINSTATE" and p and not p["active"]:
            p["active"] = True
            back += 1
        elif kind == "COVER" and p and p["active"]:
            new = parse_amount(parts[3])
            p["premium"] = round(p["premium"] * new / p["cover"], 2)
            p["cover"] = new
        elif kind == "PREM" and p and p["active"]:
            p["premium"] = parse_amount(parts[3])
        else:
            rej += 1
    act = [p for p in pol.values() if p["active"]]
    by = {}
    for p in act:
        by[p["product"]] = by.get(p["product"], 0) + 1
    return {"n_active": len(act), "active_premium": float(sum(p["premium"] for p in act)),
            "by_product": by, "n_rejected": rej, "n_reinstated": back}


def _rand_money(rng, x, rand_style=True):
    """Write an amount the way the old system did: sometimes R-prefixed, spaced thousands, a decimal comma."""
    k = rng.integers(0, 4) if rand_style else 0
    if float(x).is_integer() and k in (1, 2):
        t = f"{int(x):,}".replace(",", " ")
        return ("R " if k == 1 else "R") + t
    t = f"{x:.2f}"
    return t.replace(".", ",") if k == 3 else t


def _ledger(rng, m):
    import datetime as _dt
    day0 = _dt.date(2026, 1, 1)
    pol, lines, next_id = {}, [], 1
    for i in range(m):
        d = (day0 + _dt.timedelta(days=int(i * 300 / max(m, 1)))).isoformat()
        r = rng.random()
        keys = list(pol)
        bad = rng.random() < 0.09
        if r < 0.35 or not keys:
            if bad and keys:
                pid = keys[int(rng.integers(len(keys)))]      # a NEW for a policy that already exists
            else:
                pid = f"P{next_id:05d}"; next_id += 1
            prod = str(rng.choice(["FUN", "LIF", "DIS", "DRD"], p=[0.4, 0.3, 0.18, 0.12]))
            cover = float(rng.choice([20_000, 50_000, 100_000, 250_000, 500_000, 1_000_000]))
            prem = float(np.round(cover / 1000 * rng.uniform(0.8, 6.0), 2))
            if pid not in pol:
                pol[pid] = True
            f = [d, "NEW", pid, prod if rng.random() > 0.2 else prod.lower(), _rand_money(rng, cover), _rand_money(rng, prem)]
        else:
            if bad and rng.random() < 0.4:
                pid = f"P{int(rng.integers(next_id, next_id + 500)):05d}"   # a policy nobody has heard of
            else:
                pid = keys[int(rng.integers(len(keys)))]
            kind = str(rng.choice(["LAPSE", "REINSTATE", "COVER", "PREM", "LAPSE"] + (["MOVE"] if bad else [])))
            if kind == "COVER":
                f = [d, kind, pid, _rand_money(rng, float(rng.choice([50_000, 100_000, 200_000, 300_000, 750_000])))]
            elif kind == "PREM":
                f = [d, kind, pid, _rand_money(rng, float(np.round(rng.uniform(40, 3000), 2)))]
            else:
                f = [d, kind, pid]
        if rng.random() < 0.15:
            f[1] = f[1].lower()
        if rng.random() < 0.1:
            f[2] = f[2].lower()
        sep = " | " if rng.random() < 0.2 else "|"
        lines.append(sep.join(f))
    return lines


def _make_extra(desk, day, n, event, rng, erng, m, q, qs):
    if desk == "compfilter":
        prem = [float(p) for p in np.round(rng.lognormal(np.log(3000), 0.8, m), 2)]
        return {"premiums": prem}, {"big": np.array([p for p in prem if p > 5000]),
                                    "with_vat": np.array([p * 1.15 for p in prem])}
    if desk == "dictcomp":
        ids = _ids(m)
        prem = [float(p) for p in np.round(rng.lognormal(np.log(800), 0.7, m), 2)]
        return ({"policy_ids": ids, "premiums": prem},
                {"monthly": dict(zip(ids, prem)),
                 "annual_big": {i: 12 * p for i, p in zip(ids, prem) if p >= 1000}})
    if desk == "compnest":
        ages = [int(a) for a in rng.integers(20, 76, m)]
        smoker = [bool(x) for x in rng.random(m) < 0.25]
        covers = [int(c) for c in rng.choice([50_000, 100_000, 250_000, 500_000], m)]
        rates = [6.0 if s else 2.5 if a >= 50 else 1.2 for a, s in zip(ages, smoker)]
        bands = [a // 10 * 10 for a in ages]
        return ({"ages": ages, "smoker": smoker, "covers": covers},
                {"rates": np.array(rates), "total": float(sum(r * c / 1000 for r, c in zip(rates, covers))),
                 "per_band": {b: bands.count(b) for b in set(bands)}})
    if desk == "superpy":
        ledger = _ledger(rng, m)
        exp = migrate(ledger)
        exp["parse_amount"] = [(("R 250 000",), 250000.0), (("182.50",), 182.5), (("R1 200,75",), 1200.75),
                               ((" 90 ",), 90.0), (("r 5 000",), 5000.0)]
        return {"ledger": ledger}, exp
    return _make_numpy(desk, day, n, event, rng, erng, m, q, qs)


def net_premium_rule(premium, commission):
    return np.asarray(premium) * (1 - np.minimum(commission, 0.35))


def hail_rules(claim, insured, excess, hours, photos, prior):
    refuse = hours > 168
    wo = ~refuse & (claim > 0.6 * insured)
    auto = ~refuse & ~wo & (claim <= 15_000) & (photos >= 2) & (prior == 0) & (hours <= 72)
    assess = ~refuse & ~wo & ~auto
    decision = np.select([refuse, wo, auto], [0, 3, 1], 2)
    payout = np.select([refuse, wo, auto],
                       [0.0, insured - excess, np.maximum(np.minimum(claim, insured) - excess, 0)],
                       np.maximum(0.9 * claim - excess, 0))
    return decision, payout


def _make_numpy(desk, day, n, event, rng, erng, m, q, qs):
    if desk == "fraudflags":
        avg = np.round(rng.lognormal(np.log(12000), 0.6, m), 2)
        claim = np.round(avg * rng.lognormal(0, 0.7, m), 2)
        days = rng.integers(0, 2000, m)
        hosp = rng.random(m) < 0.3
        flag = (claim > 3 * avg) | ((days < 60) & ~hosp)
        return ({"claim": claim, "avg_claim": avg, "days_since_start": days, "hospital": hosp},
                {"flagged": flag, "n_flagged": int(flag.sum()), "flagged_value": float(claim[flag].sum())})
    if desk == "unclaimed":
        died = rng.random(m) < 0.08
        paid = died & (rng.random(m) < 0.75)
        benefit = _sa(rng, m) / 10
        days = np.where(died, rng.integers(1, 1500, m), 0)
        u = died & ~paid
        return ({"died": died, "paid": paid, "benefit": benefit, "days_since_death": days},
                {"n_unclaimed": int(u.sum()), "unclaimed_total": float(benefit[u].sum()),
                 "oldest": int(days[u].max()) if u.any() else 0, "urgent": int((u & (days > 365)).sum())})
    if desk == "discounts":
        years = rng.integers(0, 16, m)
        prem = np.round(rng.lognormal(np.log(900), 0.5, m), 2)
        rate = np.where(years >= 10, 0.15, np.where(years >= 5, 0.10, np.where(years >= 2, 0.05, 0.0)))
        new = prem * (1 - rate)
        return {"years": years, "premium": prem}, {"new_premium": new, "total_discount": float((prem - new).sum())}
    if desk == "describe":
        c = np.round(rng.lognormal(np.log(25000), 1.1, m), 2)
        return {"claims": c}, {"mean": float(c.mean()), "median": float(np.median(c)), "std": float(c.std()),
                               "p90": float(np.percentile(c, 90)), "p99": float(np.percentile(c, 99)),
                               "share_big": float((c > 100_000).mean())}
    if desk == "zscores":
        sales = np.round(rng.normal(250_000, 60_000, m), 2)
        k = max(2, m // 50)
        hot = rng.choice(m, k, replace=False)
        sales[hot] = sales[hot] + rng.choice([-1, 1], k) * rng.uniform(150_000, 250_000, k)
        z = (sales - sales.mean()) / sales.std()
        return {"sales": sales}, {"z": z, "stars": int((z > 2).sum()), "concerns": int((z < -2).sum())}
    if desk == "vecfn":
        prem = np.round(rng.lognormal(np.log(2500), 0.6, m), 2)
        comm = np.round(rng.uniform(0.05, 0.5, m), 3)
        net = net_premium_rule(prem, comm)
        cases = [((1000.0, 0.2), 800.0), ((1000.0, 0.5), 650.0),
                 ((np.array([1000.0, 2000.0, 300.0]), np.array([0.1, 0.5, 0.35])), [900.0, 1300.0, 195.0]),
                 ((np.array([500.0, 800.0]), 0.4), [325.0, 520.0])]
        return {"premiums": prem, "commission": comm}, {"net_premium": cases, "net": net, "net_total": float(net.sum())}
    if desk == "pvfn":
        amount = np.round(rng.lognormal(np.log(80_000), 0.9, m), 2)
        years = rng.integers(0, 11, m)
        rate = float(np.round(rng.uniform(0.06, 0.1), 3))
        v = amount / (1 + rate) ** years
        cases = [((1000.0, 0.1, 1), 1000 / 1.1), ((1210.0, 0.1, 2), 1000.0), ((500.0, 0.08, 0), 500.0),
                 ((np.array([100.0, 200.0]), 0.05, np.array([1, 2])), [100 / 1.05, 200 / 1.05 ** 2]),
                 ((np.array([1331.0, 1100.0]), 0.1, 3), [1000.0, 1100 / 1.331])]
        return ({"amount": amount, "years": years, "rate": rate},
                {"pv": cases, "values": v, "saving": float(amount.sum() - v.sum())})
    if desk == "supernumpy":
        insured = np.round(rng.choice([60_000, 120_000, 180_000, 250_000, 400_000], m) * rng.uniform(0.9, 1.1, m), -2)
        claim = np.round(np.minimum(rng.lognormal(np.log(22_000), 1.0, m), insured * 1.2), 2)
        excess = rng.choice([2500.0, 5000.0, 7500.0], m)
        region = rng.integers(0, 5, m)
        hours = np.round(rng.exponential(40, m), 1)
        photos = rng.integers(0, 5, m)
        prior = rng.poisson(0.4, m)
        dec, pay = hail_rules(claim, insured, excess, hours, photos, prior)
        paid = pay[pay > 0]
        cases = [((10_000.0, 100_000.0, 2500.0, 10.0, 3, 0), 7500.0), ((10_000.0, 100_000.0, 2500.0, 200.0, 3, 0), 0.0),
                 ((70_000.0, 100_000.0, 5000.0, 5.0, 4, 0), 95_000.0), ((30_000.0, 100_000.0, 2500.0, 5.0, 4, 0), 24_500.0),
                 ((12_000.0, 100_000.0, 2500.0, 80.0, 3, 0), 8300.0), ((1000.0, 100_000.0, 2500.0, 1.0, 2, 0), 0.0)]
        return ({"claim": claim, "sum_insured": insured, "excess": excess, "region": region, "hours": hours,
                 "photos": photos, "prior_claims": prior},
                {"payout_for": cases, "decision": dec, "payout": pay, "p95": float(np.percentile(paid, 95)),
                 "region_total": np.bincount(region, weights=pay, minlength=5),
                 "assessor_days": int(np.ceil((dec == 2).sum() / 240))})
    return _make_lookup(desk, day, n, event, rng, erng, m, q, qs)


def pension_fund(age, sex, salary, qx2=None, ann=None):
    """The super boss sum: per member, PV of future contributions and of the pension at 65."""
    qx2 = QX2 if qx2 is None else qx2
    ann = ANN if ann is None else ann
    t = np.arange(45)
    att = np.minimum(age[:, None] + t, 120)
    q = qx2[sex[:, None], att]
    surv = np.hstack([np.ones((len(age), 1)), np.cumprod(1 - q, axis=1)[:, :-1]])
    v = 1.07 ** -t
    working = (age[:, None] + t) < 65
    contrib = 0.15 * salary[:, None] * 1.05 ** t * working
    pv_c = (surv * contrib * v).sum(axis=1)
    n = 65 - age
    final = salary * 1.05 ** (n - 1)
    pension = 0.025 * n * final
    s65 = surv[np.arange(len(age)), n]
    pv_p = pension * ann[sex, 65] * s65 * 1.07 ** -n
    return pv_c, pv_p


def _make_lookup(desk, day, n, event, rng, erng, m, q, qs):
    if desk == "pensaudit":
        age = rng.integers(55, 96, m)
        pension = np.round(rng.lognormal(np.log(90_000), 0.6, m), -2)
        ax = ANN[0].copy()
        fair = pension * ax[age]
        quoted = np.round(fair * rng.normal(1.0, 0.03, m), -2)
        gap = fair - quoted
        short = quoted < fair * 0.98
        return ({"age": age, "pension": pension, "quoted": quoted, "ax": ax},
                {"fair": fair, "n_short": int(short.sum()), "shortfall": float(gap[short].sum()), "worst": int(np.argmax(gap))})
    if desk == "twoway":
        age = rng.integers(20, 70, m)
        term = rng.choice([5, 10, 15, 20], m)
        cover = rng.choice([250_000.0, 500_000.0, 1_000_000.0, 2_000_000.0], m)
        p = TERM_RATES[(age - 20) // 10, term // 5 - 1] * cover / 1000
        return ({"age": age, "term": term, "cover": cover, "rates": TERM_RATES.copy()},
                {"premium": p, "total": float(p.sum())})
    if desk == "ratemoves":
        age = rng.integers(20, 70, m)
        term = rng.choice([5, 10, 15, 20], m)
        old = TERM_RATES.copy()
        new = np.round(old * rng.uniform(0.85, 1.25, old.shape), 2)
        diff = new - old
        ch = diff[(age - 20) // 10, term // 5 - 1]
        r, c = np.unravel_index(int(np.argmax(diff)), diff.shape)
        return ({"age": age, "term": term, "old_rates": old, "new_rates": new},
                {"change": ch, "n_up": int((ch > 0).sum()), "worst_row": int(r), "worst_col": int(c)})
    if desk == "scenarios":
        prem = np.round(rng.lognormal(np.log(6000), 0.6, m), 2)
        g = np.round(SCEN_GROWTH * rng.uniform(0.6, 1.4, 4), 4)
        l = np.round(SCEN_LAPSE * rng.uniform(0.6, 1.4, 4), 4)
        table = prem[:, None] * ((1 + g) * (1 - l)) ** 5
        tot = table.sum(axis=0)
        return ({"premium": prem, "growth": g, "lapse": l},
                {"projected": table, "totals": tot, "worst": int(np.argmin(tot))})
    if desk == "superlookup":
        age = rng.integers(25, 61, m)
        sex = rng.integers(0, 2, m)
        salary = np.round(rng.lognormal(np.log(420_000), 0.45, m), -3)
        pv_c, pv_p = pension_fund(age, sex, salary)
        gap = pv_p - pv_c
        return ({"age": age, "sex": sex, "salary": salary, "qx": QX2.copy(), "annuity": ANN.copy()},
                {"pv_contrib": pv_c, "pv_pension": pv_p, "funding_gap": float(gap.sum()), "worst_member": int(np.argmax(gap))})
    return _make_toolkit(desk, day, n, event, rng, erng, m, q, qs)


# ---------------------------------------------------------------- stage 4: files, dates, text and errors
import datetime as _dt

TODAY0 = _dt.date(2026, 3, 2)          # day 1 of the game is Monday 2 March 2026; each day moves on one day
QUOTE_RATES = [0.0, 1.1, 1.3, 1.9, 3.2, 5.6, 9.8, 16.0]   # rate per R1 000, by decade of age (index age // 10)
JUNK = ["n/a", "", "TBC", "R 450", "1.250.00", "--", "see note", "twelve hundred"]


def to_amount(text):
    """Reference for the safe parse task: a number, or None when it can't be read."""
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return None


def quote_for(age, cover):
    if age < 18 or age > 70:
        raise ValueError(f"age {age} is outside 18 to 70")
    if cover <= 0:
        raise ValueError("cover must be positive")
    return cover * QUOTE_RATES[age // 10] / 1000


POLICY_RE = re.compile(r"POL[- ]?(\d{6})", re.I)


def find_policy(text):
    m = POLICY_RE.search(text)
    return f"POL-{m.group(1)}" if m else ""


def clean_phone(text):
    t = re.sub(r"[\s\-()]", "", text)
    if t.startswith("+27"):
        t = "0" + t[3:]
    elif t.startswith("27") and len(t) == 11:
        t = "0" + t[2:]
    return t if re.fullmatch(r"0[6-8]\d{8}", t) else ""


def statement_line(name, amount, due):
    return f"{name}: R{amount:,.2f} due {_dt.date.fromisoformat(due):%d %B %Y}"


def _pol(rng):
    return f"{int(rng.integers(100000, 1000000))}"


def _narrative(rng, pid, kind):
    first, last = FIRST[int(rng.integers(len(FIRST)))], LAST[int(rng.integers(len(LAST)))]
    if kind == 0:
        return f"EFT PMT POL-{pid} {first[0]} {last.upper()}"
    if kind == 1:
        return f"{first} {last} pol {pid} monthly"
    if kind == 2:
        return f"Ref: POL{pid} debit order"
    if kind == 3:
        return f"DEPOSIT {last.upper()} Pol {pid}"
    return [f"CASH DEP {last.upper()}", f"EFT {first} {last}", f"Transfer ref {int(rng.integers(1000, 99999))}", "Unknown deposit"][int(rng.integers(4))]


def _phone(rng):
    d = f"0{int(rng.integers(6, 9))}{int(rng.integers(0, 10))}{int(rng.integers(1000000, 10000000))}"
    k = int(rng.integers(0, 7))
    if k == 0:
        return d
    if k == 1:
        return f"{d[:3]} {d[3:6]} {d[6:]}"
    if k == 2:
        return f"+27 {d[1:3]} {d[3:6]} {d[6:]}"
    if k == 3:
        return "27" + d[1:]
    if k == 4:
        return f"({d[:3]}) {d[3:6]}-{d[6:]}"
    if k == 5:
        return d[:int(rng.integers(4, 9))]                      # cut short
    return "0" + str(int(rng.integers(1, 6))) + d[2:]            # a landline, not a cellphone


def _report(names, amounts, width=12):
    lines = [f"{nm:<{width}}{x:>14,.2f}" for nm, x in zip(names, amounts)]
    lines.append(f"{'Total':<{width}}{sum(amounts):>14,.2f}")
    return "\n".join(lines)


def audit_trail(lines):
    """Reference for the audit trail super boss."""
    seen, bad, events = set(), 0, []
    for ln in lines:
        if ln in seen:
            continue
        seen.add(ln)
        try:
            events.append(json.loads(ln))
        except json.JSONDecodeError:
            bad += 1
    first, last, paid = {}, {}, 0.0
    for e in events:
        at = _dt.datetime.strptime(e["at"], "%Y-%m-%d %H:%M")
        if e["type"] == "notified":
            first[e["claim"]] = min(first.get(e["claim"], at), at)
        if e["type"] == "paid":
            last[e["claim"]] = max(last.get(e["claim"], at), at)
            paid += to_amount(e["amount"].replace("R", "").strip())
    days = {c: (last[c] - first[c]).days for c in last if c in first}
    rows = sorted(days.items(), key=lambda kv: (-kv[1], kv[0]))
    br = [r for r in rows if r[1] > 30]
    csvtext = "claim,days\n" + "".join(f"{c},{d}\n" for c, d in br)
    return {"bad_lines": bad, "paid_total": paid, "mean_days": float(np.mean(list(days.values()))),
            "n_breaches": len(br), "breaches.csv": csvtext}


def _make_toolkit(desk, day, n, event, rng, erng, m, q, qs):
    today = TODAY0 + _dt.timedelta(days=int(day))
    if desk == "safeparse":
        good = np.round(rng.lognormal(np.log(900), 0.7, m), 2)
        txt = []
        for x in good:
            r = rng.random()
            txt.append(JUNK[int(rng.integers(len(JUNK)))] if r < 0.08 else f"{x:,.2f}" if r < 0.35 else f" {x:.2f} " if r < 0.45 else f"{x:.2f}")
        vals = [to_amount(t) for t in txt]
        ok = [v for v in vals if v is not None]
        cases = [(["1250.00"], 1250.0), (["3,400.50"], 3400.5), ([" 99.9 "], 99.9), (["n/a"], None), ([""], None), (["R 450"], None)]
        return {"amounts": txt}, {"to_amount": cases, "total": float(sum(ok)), "n_bad": len(vals) - len(ok)}
    if desk == "raisefn":
        age = rng.integers(14, 80, m)
        cover = np.round(rng.choice([250_000, 500_000, 1_000_000, 0, -50_000], m, p=[0.35, 0.35, 0.24, 0.04, 0.02]).astype(float))
        prems, bad = [], 0
        for a, c in zip(age, cover):
            try:
                prems.append(quote_for(int(a), float(c)))
            except ValueError:
                bad += 1
        cases = [([35, 500000.0], 950.0), ([62, 1000000.0], 9800.0), ([17, 500000.0], {"raises": "ValueError"}),
                 ([71, 250000.0], {"raises": "ValueError"}), ([40, 0.0], {"raises": "ValueError"}), ([70, 100000.0], 1600.0)]
        return ({"age": [int(a) for a in age], "cover": [float(c) for c in cover], "rate_per_1000": list(QUOTE_RATES)},
                {"quote": cases, "total": float(sum(prems)), "n_refused": bad})
    if desk == "fixscript":
        pols = list(dict.fromkeys(f"POL-{_pol(rng)}" for _ in range(max(10, m // 4))))
        due = {p: float(np.round(rng.uniform(150, 2500), 2)) for p in pols}
        pays = []
        for _ in range(m):
            p = pols[int(rng.integers(len(pols)))]
            pays.append({"policy": p, "amount": f"{due[p] * rng.choice([1.0, 1.0, 0.5, 0.25]):.2f}"})
        paid = {}
        for x in pays:
            paid[x["policy"]] = paid.get(x["policy"], 0.0) + float(x["amount"])
        short = {p: 3 * due[p] - paid.get(p, 0.0) for p in pols if paid.get(p, 0.0) < 3 * due[p] - 1e-9}
        return ({"payments": pays, "due": due, "policies": pols},
                {"paid": paid, "n_short": len(short), "short_total": float(sum(short.values()))})
    if desk == "csvread":
        rows, coll, nf, fa = ["policy,amount,status"], 0.0, 0, 0.0
        for _ in range(m):
            a = float(np.round(rng.lognormal(np.log(800), 0.6), 2))
            s = rng.choice(["paid", "paid", "paid", "paid", "failed", "pending"])
            rows.append(f"POL-{_pol(rng)},{a:.2f},{s}")
            if s == "paid":
                coll += a
            elif s == "failed":
                nf += 1; fa += a
        return {"files": {"debits.csv": "\n".join(rows) + "\n"}}, {"collected": coll, "n_failed": nf, "failed_amount": fa}
    if desk == "jsonread":
        claims, st, nopen, paidt = [], {}, 0, 0.0
        for i in range(m):
            s = str(rng.choice(["open", "open", "paid", "paid", "paid", "declined"]))
            c = float(np.round(rng.lognormal(np.log(25000), 0.9), 2))
            p = float(np.round(c * rng.uniform(0.6, 1.0), 2)) if s == "paid" else 0.0
            claims.append({"id": f"CLM-{i + 1:05d}", "policy": f"POL-{_pol(rng)}", "status": s, "amounts": {"claimed": c, "paid": p}})
            st[s] = st.get(s, 0) + 1
            nopen += s == "open"
            paidt += p
        return {"files": {"claims.json": json.dumps(claims, indent=1)}}, {"n_open": nopen, "paid_total": paidt, "by_status": {k: float(v) for k, v in st.items()}}
    if desk == "writecsv":
        reg = [REGIONS[int(i)] for i in rng.integers(0, 5, m)]
        prem = [float(x) for x in np.round(rng.lognormal(np.log(700), 0.6, m), 2)]
        tot, cnt = {}, {}
        for r, p in zip(reg, prem):
            tot[r] = tot.get(r, 0.0) + p; cnt[r] = cnt.get(r, 0) + 1
        text = "region,policies,premium\n" + "".join(f"{r},{cnt[r]},{tot[r]:.2f}\n" for r in sorted(tot))
        return {"region": reg, "premium": prem, "files": {"readme.txt": "Write summary.csv here.\n"}}, {"summary.csv": text}
    if desk == "datesdue":
        nd = rng.integers(0, 120, m)
        noti = [(today - _dt.timedelta(days=int(k))).isoformat() for k in nd]
        return {"notified": noti, "today": today.isoformat()}, {"days_open": nd.astype(float), "n_over_30": int((nd > 30).sum()), "oldest": int(nd.max())}
    if desk == "agecalc":
        dob = [today - _dt.timedelta(days=int(k)) for k in rng.integers(18 * 365, 80 * 365, m)]
        ages = np.array([today.year - d.year - ((today.month, today.day) < (d.month, d.day)) for d in dob])
        return ({"dob": [d.isoformat() for d in dob], "valuation_date": today.isoformat()},
                {"ages": ages.astype(float), "mean_age": float(ages.mean()), "n_65_plus": int((ages >= 65).sum())})
    if desk == "graceperiod":
        dues, paids, lapsed, ingrace = [], [], 0, 0
        for _ in range(m):
            d = today - _dt.timedelta(days=int(rng.integers(0, 90)))
            r = rng.random()
            if r < 0.15:
                p = ""
            else:
                p = (d + _dt.timedelta(days=int(rng.integers(-5, 45)))).isoformat()
                if _dt.date.fromisoformat(p) > today:
                    p = ""
            dues.append(d.isoformat()); paids.append(p)
            limit = d + _dt.timedelta(days=30)
            if p == "":
                lapsed += today > limit
            elif _dt.date.fromisoformat(p) > limit:
                lapsed += 1
            elif _dt.date.fromisoformat(p) > d:
                ingrace += 1
        return {"due": dues, "paid_on": paids, "today": today.isoformat()}, {"n_lapsed": lapsed, "n_in_grace": ingrace}
    if desk == "regexids":
        nar, amt = [], []
        for _ in range(m):
            k = int(rng.choice([0, 0, 1, 2, 3, 4], p=[0.3, 0.2, 0.15, 0.15, 0.1, 0.1]))
            nar.append(_narrative(rng, _pol(rng), k))
            amt.append(float(np.round(rng.lognormal(np.log(900), 0.6), 2)))
        pol = [find_policy(t) for t in nar]
        mt = sum(a for p, a in zip(pol, amt) if p)
        cases = [(["EFT PMT POL-123456 T MOKOENA"], "POL-123456"), (["Lerato Botha pol 654321 monthly"], "POL-654321"),
                 (["Ref: POL777001 debit order"], "POL-777001"), (["CASH DEP NAIDOO"], ""), (["POL-12345 short"], "")]
        return {"narrative": nar, "amount": amt}, {"find_policy": cases, "n_matched": sum(1 for p in pol if p), "matched_total": float(mt)}
    if desk == "regexphone":
        ph = [_phone(rng) for _ in range(m)]
        cl = [clean_phone(p) for p in ph]
        cases = [(["082 123 4567"], "0821234567"), (["+27 72 555 0101"], "0725550101"), (["27831112222"], "0831112222"),
                 (["(061) 234-5678"], "0612345678"), (["011 555 1234"], ""), (["08212"], "")]
        return {"phones": ph}, {"clean_phone": cases, "n_valid": sum(1 for c in cl if c)}
    if desk == "fstring":
        k = int(rng.integers(5, 9))
        names = [nm for nm in ["Sandton", "Durban", "Gqeberha", "Bellville", "Polokwane", "Mahikeng", "Kimberley", "Mbombela", "Bloemfontein"]][:k]
        prem = [float(x) for x in np.round(rng.lognormal(np.log(m * 900 / k), 0.5, k), 2)]
        return {"branches": names, "premium": prem}, {"report": _report(names, prem)}
    if desk == "statement":
        nm = [f"{FIRST[int(i)]} {LAST[int(j)]}" for i, j in zip(rng.integers(0, 20, m), rng.integers(0, 20, m))]
        am = [float(x) for x in np.round(rng.lognormal(np.log(600), 0.8, m), 2)]
        du = [(today + _dt.timedelta(days=int(k))).isoformat() for k in rng.integers(5, 40, m)]
        cases = [(["Sipho Dlamini", 1234.5, "2026-04-01"], "Sipho Dlamini: R1,234.50 due 01 April 2026"),
                 (["Anika Nel", 99.0, "2026-12-25"], "Anika Nel: R99.00 due 25 December 2026"),
                 (["Musa Zulu", 1000000.0, "2027-01-07"], "Musa Zulu: R1,000,000.00 due 07 January 2027")]
        return ({"names": nm, "amounts": am, "due_dates": du},
                {"statement_line": cases, "letters": "\n".join(statement_line(a, b, c) for a, b, c in zip(nm, am, du))})
    if desk == "monthclose":
        month = (today.replace(day=1) - _dt.timedelta(days=1)).strftime("%Y-%m")
        start = _dt.date.fromisoformat(month + "-01") - _dt.timedelta(days=10)
        rows, by, un, bad, k = ["date,narrative,amount"], {}, 0.0, 0, 0
        for _ in range(m):
            d = start + _dt.timedelta(days=int(rng.integers(0, 45)))
            nar = _narrative(rng, _pol(rng), int(rng.choice([0, 1, 2, 3, 4], p=[0.35, 0.15, 0.15, 0.15, 0.2])))
            a = float(np.round(rng.lognormal(np.log(900), 0.6), 2))
            at = JUNK[int(rng.integers(len(JUNK)))] if rng.random() < 0.05 else f"{a:.2f}"
            rows.append(f"{d.isoformat()},{nar},{at}")
            if not d.isoformat().startswith(month):
                continue
            v = to_amount(at)
            if v is None:
                bad += 1
                continue
            k += 1
            p = find_policy(nar)
            if p:
                by[p] = by.get(p, 0.0) + v
            else:
                un += v
        summary = f"{month}: {k} payments, R{sum(by.values()):,.2f} matched, R{un:,.2f} unmatched, {bad} unreadable"
        return {"files": {"bank.csv": "\n".join(rows) + "\n"}, "month": month}, {"by_policy": by, "bad_rows": bad, "summary": summary}
    if desk == "supertoolkit":
        lines = []
        for c in range(m):
            cid = f"CLM-{c + 1:05d}"
            t = _dt.datetime.combine(today, _dt.time(8)) - _dt.timedelta(days=int(rng.integers(20, 120)), minutes=int(rng.integers(0, 600)))
            evs = [("notified", t)]
            t += _dt.timedelta(days=int(rng.integers(1, 15)), hours=int(rng.integers(0, 9)))
            evs.append(("docs", t))
            if rng.random() < 0.8:
                t += _dt.timedelta(days=int(rng.integers(1, 25)), hours=int(rng.integers(0, 9)))
                evs.append(("approved", t))
                t += _dt.timedelta(days=int(rng.integers(0, 12)), hours=int(rng.integers(0, 9)))
                evs.append(("paid", t))
                if rng.random() < 0.1:   # reopened and paid again later
                    t += _dt.timedelta(days=int(rng.integers(3, 20)))
                    evs += [("reopened", t), ("paid", t + _dt.timedelta(days=int(rng.integers(1, 6))))]
            for ty, at in evs:
                amt = _rand_money(rng, float(np.round(rng.lognormal(np.log(18000), 0.7), 2)), False) if ty == "paid" else ""
                if ty == "paid" and rng.random() < 0.5:
                    a = float(amt)
                    amt = f"R{a:,.2f}"
                lines.append(json.dumps({"claim": cid, "at": at.strftime("%Y-%m-%d %H:%M"), "type": ty, "amount": amt}))
        order = rng.permutation(len(lines))
        lines = [lines[i] for i in order]
        out = []
        for ln in lines:
            out.append(ln)
            r = rng.random()
            if r < 0.04:
                out.append(ln)                       # sent twice
            elif r < 0.07:
                out.append(ln[: int(rng.integers(5, len(ln) - 5))])   # cut off mid-line
        exp = audit_trail(out)
        return {"files": {"events.jsonl": "\n".join(out) + "\n"}}, exp
    if desk in ("closeday", "debitday", "schemequote", "bankclose"):   # bosses of stages 1 to 4: no pandas in the browser yet
        return _make_bosses(desk, day, n, event, rng, erng, m, q, qs)
    return _make_late(desk, day, n, event, rng, erng, m, q, qs)


# ---------------------------------------------------------------- stages 5 to 7: pandas practice, classes and modules, statistics

JR_BANDS = np.arange(20, 90, 10)
JR_RATE = np.array([1.0, 1.4, 2.6, 5.1, 9.8, 18.0, 31.0])          # non-smokers, per R1 000, by 10-year band
RATING_RATES = {20: 1.1, 30: 1.6, 40: 2.9, 50: 5.6, 60: 10.8}       # rating.py's table (the task gives it)
FUNERAL_RATE, FUNERAL_MAX = 4.5, 100_000.0
BROKERS2 = BROKERS + ["Fourie", "Ndlovu"]
VALUATION_YEAR = 2025


def payout_spec(claim, excess, limit):
    """What the vendor's payout function is meant to do."""
    if claim < 0:
        raise ValueError("a claim can't be negative")
    return round(min(max(claim - excess, 0), limit), 2)


def _po_nolimit(claim, excess, limit):
    if claim < 0:
        raise ValueError("a claim can't be negative")
    return round(max(claim - excess, 0), 2)


def _po_negative(claim, excess, limit):
    if claim < 0:
        raise ValueError("a claim can't be negative")
    return round(min(claim - excess, limit), 2)


def _po_order(claim, excess, limit):
    if claim < 0:
        raise ValueError("a claim can't be negative")
    return round(max(min(claim, limit) - excess, 0), 2)


def _po_noraise(claim, excess, limit):
    return round(min(max(claim - excess, 0), limit), 2)


PAYOUT_MUTANTS = [("pays more than the limit", _po_nolimit),
                  ("pays a negative amount when the claim is under the excess", _po_negative),
                  ("caps the claim at the limit before taking off the excess", _po_order),
                  ("accepts a negative claim", _po_noraise)]


def life_rate(age):
    return float(RATE_PER_1000[int(age) // 10])


def triangle(pay, valuation_year=VALUATION_YEAR):
    """Cumulative paid triangle, chain-ladder factors and the reserve, from a clean payments table."""
    import pandas as pd
    p = pay.drop_duplicates()
    p = p[pd.to_datetime(p["paid_date"]).dt.year <= valuation_year]
    ay = pd.to_datetime(p["accident_date"]).dt.year
    dev = pd.to_datetime(p["paid_date"]).dt.year - ay
    inc = p.assign(ay=ay, dev=dev).pivot_table(index="ay", columns="dev", values="amount", aggfunc="sum", fill_value=0.0)
    years = list(range(valuation_year - 5, valuation_year + 1))
    inc = inc.reindex(index=years, columns=range(6), fill_value=0.0)
    cum = inc.cumsum(axis=1)
    known = np.array([[y + d <= valuation_year for d in range(6)] for y in years])
    tri = cum.where(known)
    f = []
    for j in range(5):
        rows = known[:, j + 1]
        f.append(float(cum.values[rows, j + 1].sum() / cum.values[rows, j].sum()))
    f = np.array(f)
    latest = np.array([tri.loc[y].dropna().iloc[-1] for y in years])
    last_dev = np.array([valuation_year - y for y in years])
    ult = np.array([l * np.prod(f[k:]) for l, k in zip(latest, last_dev)])
    tri.index.name, tri.columns.name = "accident_year", "dev"
    return tri.astype(float), f, float((ult - latest).sum()), pd.Series(ult, index=years)


def _make_late(desk, day, n, event, rng, erng, m, q, qs):
    import pandas as pd
    today = TODAY0 + _dt.timedelta(days=int(day))
    # ---- stage 5: pandas
    if desk == "bigcover":
        sa = _sa(rng, m)
        retention = float(rng.choice([1_500_000, 2_000_000, 2_500_000, 3_000_000]))
        df = pd.DataFrame({"policy_id": _ids(m), "region": rng.choice(REGIONS, m), "product": rng.choice(PRODUCTS, m),
                           "sum_assured": sa})
        over = sa[sa > retention]
        return ({"policies": df, "retention": retention},
                {"n_ceded": int(over.size), "ceded_amount": float((over - retention).sum()),
                 "top10_total": float(np.sort(sa)[-10:].sum())})
    if desk == "newcols":
        age = rng.integers(20, 76, m)
        sa = _sa(rng, m)
        smoker = rng.random(m) < 0.2
        monthly = np.round(sa * q[age] * rng.uniform(0.9, 1.6, m) / 12 + 40, 2)
        limit = float(rng.choice([4.0, 5.0, 6.0]))
        annual = monthly * 12 * np.where(smoker, 1.25, 1.0)
        rate = annual / sa * 1000
        flag = rate > limit
        df = pd.DataFrame({"policy_id": _ids(m), "age": age, "smoker": smoker, "sum_assured": sa, "monthly_premium": monthly})
        return ({"policies": df, "limit": limit},
                {"annual_total": float(annual.sum()), "n_review": int(flag.sum()), "review_premium": float(annual[flag].sum())})
    if desk == "multiagg":
        min_sales = max(10, m // 40)
        broker = rng.choice(BROKERS, m).astype(object)
        bad = dict(zip(BROKERS, rng.uniform(0.08, 0.3, len(BROKERS))))
        lapsed = rng.random(m) < np.array([bad[b] for b in broker])
        spots = rng.permutation(m)
        k1, k2 = (int(k) for k in rng.integers(3, min_sales, 2))
        for who, idx in (("Fourie", spots[:k1]), ("Ndlovu", spots[k1:k1 + k2])):   # two new brokers: few sales, mostly lapsed
            broker[idx] = who
            lapsed[idx] = True
            lapsed[idx[0]] = False
        broker = broker.astype(str)
        prem = np.round(rng.lognormal(np.log(450), 0.5, m), 2)
        df = pd.DataFrame({"sale_id": _ids(m), "broker": broker, "premium": prem, "lapsed": lapsed})
        g = df.groupby("broker")
        n_sales, rate = g.size().astype(float), g["lapsed"].mean()
        ok = rate[n_sales >= min_sales]
        return ({"sales": df, "min_sales": min_sales},
                {"n_sales": n_sales, "lapse_rate": rate, "worst_broker": str(ok.idxmax())})
    if desk == "joinrates":
        age = rng.integers(20, 90, m)
        smoker = np.where(rng.random(m) < 0.2, "Y", "N")
        sa = _sa(rng, m)
        reg = rng.choice(REGIONS, m)
        rates = pd.DataFrame({"band": np.tile(JR_BANDS, 2), "smoker": ["N"] * 7 + ["Y"] * 7,
                              "rate": np.concatenate([JR_RATE, np.round(JR_RATE * 1.7, 2)])})
        rt = dict(zip(zip(rates["band"], rates["smoker"]), rates["rate"]))
        new = np.array([rt[(a // 10 * 10, s)] for a, s in zip(age, smoker)]) * sa / 1000
        cur = np.round(new * rng.uniform(0.8, 1.15, m), 2)
        df = pd.DataFrame({"policy_id": _ids(m), "region": reg, "age": age, "smoker": smoker, "sum_assured": sa, "premium": cur})
        ch = pd.Series(new - cur).groupby(reg).sum()
        return ({"policies": df, "rates": rates},
                {"total_new": float(new.sum()), "n_up": int((new > cur).sum()), "change_by_region": ch})
    if desk == "pdates":
        ev = [today - _dt.timedelta(days=int(k)) for k in rng.integers(30, 400, m)]
        delay = np.where(rng.random(m) < 0.12, rng.integers(91, 300, m), rng.integers(0, 60, m))
        rep = [min(e + _dt.timedelta(days=int(d)), today) for e, d in zip(ev, delay)]
        real = np.array([(r - e).days for e, r in zip(ev, rep)])
        df = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, m + 1)],
                           "event_date": [e.isoformat() for e in ev],
                           "reported": [r.strftime("%d %b %Y") for r in rep]})
        months = pd.Series([r.month for r in rep]).value_counts().astype(float)
        return ({"claims": df}, {"mean_delay": float(real.mean()), "n_late": int((real > 90).sum()), "by_month": months})
    if desk == "readcsv":
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        prem = np.round(rng.lognormal(np.log(380), 0.6, m), 2)
        gap = rng.random(m) < 0.05
        start = [(today - _dt.timedelta(days=int(k))).isoformat() for k in rng.integers(0, 60, m)]
        lines = ["policy_id,product,premium,start_date"] + [
            f"{p},{pr},{'' if g else f'{x:.2f}'},{s}" for p, pr, x, g, s in zip(_ids(m), prod, prem, gap, start)]
        by = pd.Series(np.where(gap, 0.0, prem)).groupby(prod).sum()
        return ({"files": {"upload.csv": "\n".join(lines) + "\n"}},
                {"n_rows": m, "n_missing": int(gap.sum()), "premium_by_product": by})
    if desk == "pivot":
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        prem = np.round(rng.lognormal(np.log(420), 0.6, m), 2)
        df = pd.DataFrame({"policy_id": _ids(m), "region": reg, "product": prod, "premium": prem})
        mix = df.pivot_table(index="region", columns="product", values="premium", aggfunc="sum", fill_value=0.0)
        return ({"policies": df}, {"mix": mix, "life_share": mix["Life"] / mix.sum(axis=1)})
    if desk == "superpandas":
        years = np.arange(VALUATION_YEAR - 5, VALUATION_YEAR + 1)
        pattern = np.array([0.42, 0.28, 0.14, 0.08, 0.05, 0.03])
        k = max(30, m // 3)
        ay = rng.choice(years, k)
        acc = [_dt.date(int(y), 1, 1) + _dt.timedelta(days=int(d)) for y, d in zip(ay, rng.integers(0, 365, k))]
        size = rng.lognormal(np.log(40_000), 0.8, k)
        rows = []
        for i in range(k):
            for d in range(6):
                if rng.random() < 0.75 or d == 0:
                    y = int(ay[i]) + d
                    if y > VALUATION_YEAR + 1:
                        continue
                    pd_ = _dt.date(y, int(rng.integers(1, 13)), int(rng.integers(1, 29)))
                    if pd_ < acc[i]:
                        pd_ = acc[i]
                    amt = round(float(size[i] * pattern[d] * rng.uniform(0.5, 1.5)), 2)
                    if rng.random() < 0.03:
                        amt = -round(amt * 0.3, 2)    # a recovery
                    rows.append((f"C{i + 1:05d}", acc[i].isoformat(), pd_.isoformat(), amt))
        pay = pd.DataFrame(rows, columns=["claim_id", "accident_date", "paid_date", "amount"])
        d = max(3, len(pay) // 40)
        pay = pd.concat([pay, pay.iloc[rng.choice(len(pay), d, replace=False)]])
        pay = pay.iloc[rng.permutation(len(pay))].reset_index(drop=True)
        tri, f, res, ult = triangle(pay)
        return ({"payments": pay, "valuation_year": VALUATION_YEAR},
                {"triangle": tri, "factors": f, "reserve": res, "ultimate": ult})
    # ---- stage 6: classes, modules, charts and tests
    if desk == "policyclass":
        month = int(rng.integers(4, 13))
        paid_to = month - rng.choice([-1, 0, 0, 0, 1, 1, 2, 3, 4, 6], m)
        prem = np.round(rng.lognormal(np.log(350), 0.5, m), 2)
        book = pd.DataFrame({"policy_id": _ids(m), "monthly_premium": prem, "paid_to": paid_to.astype(int)})
        late = month - paid_to
        cases = [(("P1", 450.0, 10), [("arrears", [12], 900.0), ("is_lapsed", [12], False)]),
                 (("P2", 300.0, 8), [("arrears", [12], 1200.0), ("is_lapsed", [12], True)]),
                 (("P3", 199.99, 12), [("arrears", [12], 0.0), ("is_lapsed", [12], False)]),
                 (("P4", 100.0, 14), [("arrears", [12], 0.0), ("is_lapsed", [12], False)]),
                 (("P5", 250.0, 2), [("arrears", [5], 750.0), ("is_lapsed", [5], True)])]
        return ({"book": book, "this_month": month},
                {"Policy": cases, "total_arrears": float((np.maximum(late, 0) * prem).sum()), "n_lapsed": int((late >= 3).sum())})
    if desk == "typed1":
        claims = np.round(rng.lognormal(np.log(15_000), 1.0, m), 2)
        excess = float(rng.choice([1000, 2500, 5000]))
        limit = float(rng.choice([50_000, 100_000, 150_000]))
        cases = [([12000.0, 1000.0, 50000.0], 11000.0), ([800.0, 1000.0, 50000.0], 0.0),
                 ([90000.0, 2500.0, 50000.0], 50000.0), ([1000.0, 1000.0, 5000.0], 0.0), ([5000.5, 500.0, 9000.0], 4500.5)]
        return ({"claims": claims, "excess": excess, "limit": limit},
                {"net_claim": cases, "total_paid": float(np.minimum(np.maximum(claims - excess, 0), limit).sum())})
    if desk == "typed2":
        annual = [float(x) for x in np.round(rng.lognormal(np.log(6000), 0.6, m), 2)]
        freq = [int(f) for f in rng.choice(FREQS, m, p=[0.15, 0.1, 0.25, 0.5])]
        sch = [schedule_spec(a, f) for a, f in zip(annual, freq)]
        cases = [([1000.0], schedule_spec(1000.0)), ([1000.0, 4], schedule_spec(1000.0, 4)),
                 ([500.0, 12], schedule_spec(500.0, 12)), ([1234.56, 12], schedule_spec(1234.56, 12)), ([99.0, 1], [99.0])]
        return ({"annual": annual, "payments": freq},
                {"schedule": cases, "last_payments": np.array([s[-1] for s in sch]),
                 "n_uneven": int(sum(abs(s[-1] - s[0]) > 0.001 for s in sch))})
    if desk == "modules1":
        age = [int(a) for a in rng.integers(20, 70, m)]
        cover = [float(c) for c in _sa(rng, m)]
        tot = sum(RATING_RATES[a // 10 * 10] * c / 1000 for a, c in zip(age, cover))
        return ({"age": age, "cover": cover},
                {"rating": {"rate_for": [([25], 1.1), ([69], 10.8), ([40], 2.9), ([59], 5.6)],
                            "premium": [([35, 500000.0], 800.0), ([62, 1000000.0], 10800.0), ([20, 250000.0], 275.0)]},
                 "total": float(tot)})
    if desk == "modules2":
        ids, amts, nv, tot, nbi = [], [], 0, 0.0, 0
        for _ in range(m):
            r = rng.random()
            pid = f"POL-{int(rng.integers(0, 1_000_000)):06d}"
            if r < 0.06:
                pid = pid.lower()
            elif r < 0.1:
                pid = pid[:-1]
            elif r < 0.16:
                pid = f" {pid} "
            u = rng.random()
            amt = f"{rng.lognormal(np.log(600), 0.6):.2f}"
            if u < 0.05:
                amt = "n/a"
            elif u < 0.08:
                amt = "-" + amt
            elif u < 0.1:
                amt = "0"
            ids.append(pid); amts.append(amt)
            okid, oka = valid_id_spec(pid), valid_amount_spec(amt)
            nbi += not okid
            if okid and oka:
                nv += 1
                tot += float(amt)
        return ({"ids": ids, "amounts": amts},
                {"checks": {"valid_id": [(["POL-123456"], True), ([" POL-000001 "], True), (["POL-12345"], False),
                                         (["pol-123456"], False), (["POL-1234567"], False), (["XPOL-123456"], False)],
                            "valid_amount": [(["450.00"], True), (["-20"], False), (["n/a"], False), (["0"], False), ([" 99.5 "], True)]},
                 "n_valid": nv, "valid_total": tot, "n_bad_id": nbi})
    if desk == "linechart":
        inforce = np.round(np.full(24, max(200.0, n * 1.0)) * np.cumprod(rng.uniform(0.99, 1.02, 24))).astype(float)
        base = rng.uniform(0.008, 0.015)
        lapses = np.round(inforce * (base + np.linspace(0, rng.uniform(0.004, 0.012), 24) + rng.normal(0, 0.0015, 24)).clip(0.001)).astype(float)
        rate = lapses / inforce
        return ({"inforce": inforce, "lapses": lapses},
                {"rate": rate, "line": rate, "worst_month": int(rate.argmax()) + 1})
    if desk == "testfix":
        k = int(rng.integers(0, len(PAYOUT_MUTANTS)))
        return ({"payout": PAYOUT_MUTANTS[k][1]}, {"today_bug": PAYOUT_MUTANTS[k][0], "target": "payout"})
    if desk == "superoop":
        codes = rng.choice(["FUN", "LIF", "DIS", "XYZ"], m, p=[0.4, 0.35, 0.22, 0.03])
        age = rng.integers(18, 80, m)
        cover = np.where(codes == "FUN", rng.choice([20_000, 50_000, 80_000, 100_000, 150_000], m, p=[0.3, 0.3, 0.2, 0.15, 0.05]),
                         _sa(rng, m)).astype(float)
        prem, refused, by = [], 0, {}
        for c, a, s in zip(codes, age, cover):
            if c == "XYZ" or (c == "FUN" and s > FUNERAL_MAX):
                refused += 1
                continue
            r = FUNERAL_RATE if c == "FUN" else life_rate(a) * (1.4 if c == "DIS" else 1.0)
            p = r * s / 1000
            prem.append(p)
            by[str(c)] = by.get(str(c), 0.0) + p
        apps = pd.DataFrame({"app_id": _ids(m), "code": codes, "age": age, "cover": cover})
        return ({"applications": apps},
                {"total_premium": float(sum(prem)), "n_refused": refused, "by_product": pd.Series(by)})
    # ---- stage 7: simulation and statistics
    if desk == "seedpractice":
        p = rng.choice([0.01, 0.02, 0.04], m, p=[0.5, 0.3, 0.2])
        prem = np.round(rng.lognormal(np.log(400), 0.5, m), 2)
        seed = int(rng.integers(1000, 10_000))
        gone = np.logical_or.accumulate(np.random.default_rng(seed).random((12, m)) < p, axis=0)
        inforce = (m - gone.sum(axis=1)).astype(float)
        return ({"lapse_prob": p, "premium": prem, "seed": seed},
                {"inforce": inforce, "retention": float(inforce[-1] / m), "premium_kept": float(prem[~gone[-1]].sum())})
    if desk == "aggregate":
        lam = float(np.round(rng.uniform(20, 60), 1))
        mu = float(np.round(np.log(rng.uniform(15_000, 40_000)), 3))
        sigma = float(np.round(rng.uniform(0.8, 1.3), 2))
        seed = int(rng.integers(1000, 10_000))
        sims = 10_000
        budget = float(np.round(lam * np.exp(mu + sigma ** 2 / 2) * rng.uniform(1.2, 1.5), -3))
        r = np.random.default_rng(seed)
        counts = r.poisson(lam, sims)
        sev = r.lognormal(mu, sigma, int(counts.sum()))
        totals = np.bincount(np.repeat(np.arange(sims), counts), weights=sev, minlength=sims)
        return ({"expected_claims": lam, "mu": mu, "sigma": sigma, "seed": seed, "sims": sims, "budget": budget},
                {"totals": totals, "mean_total": float(totals.mean()), "p_over": float((totals > budget).mean())})
    if desk == "mcci":
        mu = float(np.round(np.log(rng.uniform(2e6, 6e6)), 3))
        sigma = float(np.round(rng.uniform(0.3, 0.7), 2))
        seed = int(rng.integers(1000, 10_000))
        sims = m
        target = float(np.round(np.exp(mu) * rng.uniform(0.005, 0.02), -3))
        c = np.random.default_rng(seed).lognormal(mu, sigma, sims)
        sd = c.std(ddof=1)
        se = sd / np.sqrt(sims)
        return ({"mu": mu, "sigma": sigma, "seed": seed, "sims": sims, "target": target},
                {"mean_cost": float(c.mean()), "se": float(se), "ci_low": float(c.mean() - 1.96 * se),
                 "ci_high": float(c.mean() + 1.96 * se), "sims_needed": int(np.ceil((1.96 * sd / target) ** 2))})
    if desk == "bootstrap":
        claims = np.round(rng.lognormal(np.log(18_000), 1.1, m), 2)
        seed = int(rng.integers(1000, 10_000))
        B = 1000
        boot = np.random.default_rng(seed).choice(claims, (B, m)).mean(axis=1)
        lo, hi = np.percentile(boot, [2.5, 97.5])
        return ({"claims": claims, "seed": seed, "B": B},
                {"boot_means": boot, "ci_low": float(lo), "ci_high": float(hi)})
    if desk == "fitmom":
        claims = np.round(rng.lognormal(np.log(rng.uniform(10_000, 30_000)), rng.uniform(0.7, 1.3), m), 2)
        limit = float(np.round(np.quantile(claims, rng.uniform(0.9, 0.98)), -3))
        mean, var = claims.mean(), claims.var()
        s2 = np.log(1 + var / mean ** 2)
        mu, sigma = np.log(mean) - s2 / 2, np.sqrt(s2)
        from statistics import NormalDist
        return ({"claims": claims, "limit": limit},
                {"mu": float(mu), "sigma": float(sigma),
                 "p_model": float(1 - NormalDist().cdf((np.log(limit) - mu) / sigma)),
                 "p_observed": float((claims > limit).mean())})
    if desk == "trend":
        years = np.arange(2016, 2026)
        infl = rng.uniform(0.04, 0.09)
        base = rng.uniform(9000, 14_000)
        yr = rng.choice(years, m)
        amt = np.round(base * (1 + infl) ** (yr - 2016) * rng.lognormal(0, 0.5, m) * np.exp(-0.125), 2)
        for y in years:                       # every year gets a claim
            if not (yr == y).any():
                yr[int(rng.integers(m))] = y
        df = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, m + 1)], "year": yr, "amount": amt})
        avg = df.groupby("year")["amount"].mean()
        b, a = np.polyfit(avg.index.values.astype(float), np.log(avg.values), 1)
        return ({"claims": df}, {"avg_by_year": avg, "inflation": float(np.exp(b) - 1), "projected": float(np.exp(a + b * 2026))})
    if desk == "chisq":
        qb = np.array([0.0009, 0.0012, 0.0025, 0.0058, 0.0135, 0.031])
        share = np.array([0.18, 0.22, 0.21, 0.18, 0.13, 0.08])
        lives = np.round(share * max(m, 300) * 25).astype(np.int64)
        f = 1.0 if rng.random() < 0.55 else rng.uniform(1.12, 1.3)
        deaths = rng.binomial(lives, np.minimum(qb * f, 1)).astype(np.int64)
        seed = int(rng.integers(1000, 10_000))
        sims = 5000
        E = lives * qb
        stat = float(((deaths - E) ** 2 / E).sum())
        D = np.random.default_rng(seed).binomial(lives, qb, (sims, 6))
        sstat = ((D - E) ** 2 / E).sum(axis=1)
        p = float((sstat >= stat).mean())
        return ({"bands": ["20-29", "30-39", "40-49", "50-59", "60-69", "70-79"], "lives": lives, "deaths": deaths,
                 "qx": qb.copy(), "seed": seed, "sims": sims},
                {"expected": E, "stat": stat, "p_value": p, "verdict": "review" if p < 0.05 else "keep"})
    if desk == "supersim":
        lam = float(np.round(rng.uniform(25, 50), 1))
        mu = float(np.round(np.log(rng.uniform(30_000, 60_000)), 3))
        sigma = float(np.round(rng.uniform(1.0, 1.4), 2))
        seed = int(rng.integers(1000, 10_000))
        sims = 5000
        R = float(np.round(np.exp(mu) * rng.uniform(3, 6), -4))
        L = float(np.round(R * rng.uniform(2, 5), -4))
        r = np.random.default_rng(seed)
        counts = r.poisson(lam, sims)
        x = r.lognormal(mu, sigma, int(counts.sum()))
        who = np.repeat(np.arange(sims), counts)
        rec = np.minimum(np.maximum(x - R, 0), L)
        gross = np.bincount(who, weights=x, minlength=sims)
        xlrec = np.bincount(who, weights=rec, minlength=sims)
        xl_premium = float(np.round(xlrec.mean() * rng.uniform(1.1, 1.6), -2))
        qs_premium = float(np.round(0.3 * gross.mean() * rng.uniform(1.0, 1.08), -2))
        net = np.column_stack([gross, gross - xlrec + xl_premium, gross * 0.7 + qs_premium])
        mean = net.mean(axis=0)
        var = np.quantile(net, 0.995, axis=0)
        score = mean + 0.1 * (var - mean)
        return ({"expected_claims": lam, "mu": mu, "sigma": sigma, "seed": seed, "sims": sims, "retention": R, "xl_limit": L,
                 "xl_premium": xl_premium, "qs_share": 0.3, "qs_premium": qs_premium, "cost_of_capital": 0.1},
                {"net": net, "mean_net": mean, "var995": var, "best": ["none", "xl", "quota"][int(score.argmin())]})
    return _make_bosses(desk, day, n, event, rng, erng, m, q, qs)


# ---- the bosses as they are now: each one uses every idea in its stage, mixed together, plus one or two older ones.
# The bosses before these (reconcile, debitrun, groupcover, monthclose, bordereau, portfolio, solvency) stay on as
# optional harder tasks, and a save that beat one keeps its stage done.
def parse_line(line):
    """Reference for the stage 1 boss: (reference, amount) from a messy statement line, or None for a blank one."""
    parts = line.strip().upper().replace(",", " ").replace("R", "").split()
    if not parts:
        return None
    return (parts[0].replace("P", "P"), float(parts[1]))


def bank_amount(text):
    """Reference for the stage 4 boss: a number from the bank file, or ValueError when it can't be read."""
    t = text.strip().replace(",", "")
    try:
        return float(t)
    except ValueError:
        raise ValueError(f"can't read {text!r} as an amount")


def loss_ratio_spec(claims, premium):
    if premium <= 0:
        raise ValueError("premium must be above 0")
    return claims / premium


def _lr_swapped(claims, premium):
    if premium <= 0:
        raise ValueError("premium must be above 0")
    return premium / claims


def _lr_noraise(claims, premium):
    return claims / premium


def _lr_percent(claims, premium):
    if premium <= 0:
        raise ValueError("premium must be above 0")
    return 100 * claims / premium


def _lr_zero_only(claims, premium):
    if premium == 0:
        raise ValueError("premium must be above 0")
    return claims / premium


LR_MUTANTS = [("divides premium by claims", _lr_swapped),
              ("never raises, so a zero premium crashes with ZeroDivisionError", _lr_noraise),
              ("gives a percentage (times 100)", _lr_percent),
              ("lets a negative premium through", _lr_zero_only)]


def _statement_lines(rng, lines):
    """Policy lines typed every which way, shuffled, with a few blank ones."""
    lines = [lines[i] for i in rng.permutation(len(lines))]
    out = []
    for (r, a), st in zip(lines, rng.integers(0, 4, len(lines))):
        out.append([f"{r} {a:.2f}", f"{r.lower()},{a:.2f}", f"  {r}   R{a:.2f} ", f"{r},R{a:.2f}"][int(st)])
    for j in rng.choice(len(out) + 1, max(2, len(out) // 50)):
        out.insert(int(j), "")
    return lines, out


def _make_bosses(desk, day, n, event, rng, erng, m, q, qs):
    import datetime as _d
    today = TODAY0 + _dt.timedelta(days=int(day))
    if desk == "closeday":
        refs = _ids(m)
        due = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 / 12 + 60, 2)
        billed = {r: float(d) for r, d in zip(refs, due)}
        kind = rng.choice(5, m, p=[0.62, 0.12, 0.1, 0.06, 0.1])   # paid, unpaid, short, paid twice, overpaid
        lines = []
        for r, d, k in zip(refs, due, kind):
            if k == 1:
                continue
            a = float(d) if k in (0, 3) else float(np.round(d * (rng.uniform(0.3, 0.95) if k == 2 else rng.uniform(1.05, 1.5)), 2))
            lines.append((r, a))
            if k == 3:
                lines.append((r, float(d)))
        for j in rng.choice(np.arange(90_000, 99_999), max(3, m // 40), replace=False):
            lines.append((f"P{j:05d}", float(np.round(rng.uniform(100, 2000), 2))))
        lines, out = _statement_lines(rng, lines)
        seen = sorted({r for r, _ in lines})
        hold = [str(x) for x in rng.choice(refs + [r for r in seen if r not in billed], max(4, m // 25))]
        hold.insert(int(rng.integers(len(hold) + 1)), seen[0])   # someone put the same policy on hold twice
        hold.insert(int(rng.integers(len(hold) + 1)), seen[0])
        got, unknown = {}, 0.0
        for r, a in lines:
            if r in billed:
                got[r] = got.get(r, 0.0) + a
            else:
                unknown += a
        counts = {"paid": 0, "short": 0, "over": 0, "unpaid": 0}
        for r, d in billed.items():
            g = round(got.get(r, 0.0), 2)
            counts["unpaid" if g == 0 else "short" if g < d else "over" if g > d else "paid"] += 1
        cases = [(["P00042 812.40"], ("P00042", 812.4)), (["p00042,812.40"], ("P00042", 812.4)),
                 (["  P00107   R99.95 "], ("P00107", 99.95)), (["P31000,R1500.00"], ("P31000", 1500.0)),
                 ([""], None), (["   "], None)]
        return ({"billed": billed, "statement": out, "on_hold": hold},
                {"parse_line": cases, "n_unpaid": counts["unpaid"],
                 "outstanding": float(sum(max(d - got.get(r, 0.0), 0.0) for r, d in billed.items())),
                 "unknown_total": unknown, "counts": counts,
                 "held_paid": len(set(hold) & {r for r, _ in lines})})
    if desk == "debitday":
        prem = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 / 12 + 60, 2)
        prem[rng.random(m) < 0.04] = np.nan
        bounced = rng.choice(4, m, p=[0.75, 0.13, 0.08, 0.04])
        arrears = np.where(rng.random(m) < 0.25, np.round(rng.uniform(0, 3, m) * np.nan_to_num(prem), 2), 0.0)
        dday = rng.integers(1, 29, m)
        ok = ~np.isnan(prem)
        manual = ok & (bounced >= 2)
        go = ok & ~manual
        amount = np.where(go, np.minimum(prem + arrears, 2 * prem), 0.0)
        paid = amount[go]
        cases = [([np.array([100.0, 200.0, 50.0]), np.array([0.0, 500.0, 20.0])], np.array([100.0, 400.0, 70.0])),
                 ([np.array([300.0]), np.array([300.0])], np.array([600.0])),
                 ([np.array([80.0, 80.0]), np.array([1000.0, 0.0])], np.array([160.0, 80.0]))]
        return ({"premium": prem, "arrears": arrears, "bounced": bounced, "debit_day": dday},
                {"debit_amount": cases, "amount": amount, "n_debited": int(go.sum()), "n_manual": int(manual.sum()),
                 "collected": float(paid.sum()), "first_week": float(amount[go & (dday <= 7)].sum()),
                 "median_debit": float(np.median(paid)), "p90_debit": float(np.percentile(paid, 90)),
                 "bounce_counts": {int(k): int((bounced[ok] == k).sum()) for k in range(4)}})
    if desk == "schemequote":
        age = rng.integers(18, 76, m)
        grade = rng.choice(4, m, p=[0.4, 0.3, 0.2, 0.1])
        salary = np.round(rng.lognormal(np.log(380_000), 0.5, m), -3)
        smoker = rng.random(m) < 0.2
        band = np.minimum(age // 10 - 1, 5)
        cover = salary * GRADE_MULTIPLE[grade]
        rate = GROUP_RATE[band, smoker.astype(int)]
        prem = rate * cover / 1000
        by_cap = (rate[:, None] * np.minimum(cover[:, None], COVER_CAPS) / 1000).sum(axis=0)
        gm = np.array([prem[grade == g].mean() if (grade == g).any() else 0.0 for g in range(4)])
        return ({"age": age, "grade": grade, "salary": salary, "smoker": smoker,
                 "multiple": GRADE_MULTIPLE.copy(), "rate": GROUP_RATE.copy(), "caps": COVER_CAPS.copy()},
                {"premium": prem, "total": float(prem.sum()), "by_cap": by_cap,
                 "n_over_cap": int((cover > COVER_CAPS.max()).sum()), "grade_mean": gm,
                 "smoker_share": float(prem[smoker].sum() / prem.sum())})
    if desk == "bankclose":
        month = (today.replace(day=1) - _dt.timedelta(days=1)).strftime("%Y-%m")
        start = _dt.date.fromisoformat(month + "-01") - _dt.timedelta(days=10)
        rows, by, un_rows, bad, k, wk = ["date,narrative,amount"], {}, ["date,amount"], 0, 0, 0
        un = 0.0
        for _ in range(m):
            d = start + _dt.timedelta(days=int(rng.integers(0, 45)))
            nar = _narrative(rng, _pol(rng), int(rng.choice([0, 1, 2, 3, 4], p=[0.35, 0.15, 0.15, 0.15, 0.2])))
            a = float(np.round(rng.lognormal(np.log(900), 0.6), 2))
            at = JUNK[int(rng.integers(len(JUNK)))] if rng.random() < 0.05 else (f"{a:,.2f}" if rng.random() < 0.3 else f"{a:.2f}")
            rows.append(f'{d.isoformat()},{nar},"{at}"' if "," in at else f"{d.isoformat()},{nar},{at}")
            if not d.isoformat().startswith(month):
                continue
            try:
                v = bank_amount(at)
            except ValueError:
                bad += 1
                continue
            k += 1
            wk += d.weekday() >= 5
            p = find_policy(nar)
            if p:
                by[p] = by.get(p, 0.0) + v
            else:
                un += v
                un_rows.append(f"{d.isoformat()},{v:.2f}")
        summary = f"{month}: {k} payments, R{sum(by.values()):,.2f} matched, R{un:,.2f} unmatched, {bad} unreadable"
        cases = [([" 1,234.50 "], 1234.5), (["800"], 800.0), (["0.99"], 0.99)] + [([j], {"raises": "ValueError"}) for j in ("n/a", "", "TBC", "1.250.00")]
        return ({"files": {"bank.csv": "\n".join(rows) + "\n"}, "month": month},
                {"bank_amount": cases, "by_policy": by, "bad_rows": bad, "summary": summary, "n_weekend": int(wk),
                 "big_payers": {p: v for p, v in by.items() if v > 2000}, "unmatched.csv": "\n".join(un_rows) + "\n"})
    if desk == "recoveries":
        import pandas as pd
        ids = _ids(m)
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        start = [(today - _dt.timedelta(days=int(x))).isoformat() for x in rng.integers(400, 3000, m)]
        pol_csv = "policy_id,product,start_date\n" + "".join(f"{a},{b},{c}\n" for a, b, c in zip(ids, prod, start))
        k = max(60, m // 6)
        who = rng.choice(m, k)
        amt = np.round(rng.lognormal(np.log(60_000), 0.9, k), -2)
        loss = [today - _dt.timedelta(days=int(x)) for x in rng.integers(20, 3 * 365, k)]
        raw_id = [ids[i] for i in who]
        raw_id = [s.lower() if u < 0.3 else (f" {s} " if u < 0.5 else s) for s, u in zip(raw_id, rng.random(k))]
        amt_txt = ["R" + f"{int(a):,}".replace(",", " ") if u < 0.5 else f"{a:.2f}" for a, u in zip(amt, rng.random(k))]
        loss_txt = [d.isoformat() if u < 0.6 else d.strftime("%d %b %Y") for d, u in zip(loss, rng.random(k))]
        cl = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, k + 1)], "policy_id": raw_id, "amount": amt_txt, "loss_date": loss_txt})
        dd = max(2, k // 20)
        cl = pd.concat([cl, cl.iloc[rng.choice(k, dd, replace=False)]]).iloc[rng.permutation(k + dd)].reset_index(drop=True)
        rec = 0.6 * np.maximum(amt - 50_000, 0)
        p_of = np.asarray(prod)[who]
        by = pd.Series(rec).groupby(p_of).sum().reindex(PRODUCTS).fillna(0.0)
        t = pd.DataFrame({"year": [d.year for d in loss], "product": p_of, "recovery": rec})
        piv = t.pivot_table(index="year", columns="product", values="recovery", aggfunc="sum", fill_value=0.0)
        n_big = int((amt > 50_000).sum())
        return ({"files": {"policies.csv": pol_csv}, "claims": cl},
                {"recovery_by_product": by, "total_recovery": float(rec.sum()), "by_year": piv,
                 "summary": f"{n_big} claims over R50 000, R{rec.sum():,.2f} to recover"})
    if desk == "bookobject":
        import pandas as pd
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        prem = np.round(_sa(rng, m) * q[rng.integers(20, 86, m)] * 1.35 + 600, 2)
        pol = pd.DataFrame({"policy_id": _ids(m), "region": reg, "product": prod, "premium": prem})
        claims = pd.DataFrame({"region": REGIONS, "claims": np.round(pol.groupby("region")["premium"].sum().reindex(REGIONS).values * rng.uniform(0.4, 1.1, 5), 2)})
        stress = float(np.round(rng.uniform(1.05, 1.4), 2))
        g = pol.groupby("region")["premium"].sum()
        lr = (claims.set_index("region")["claims"] / g.reindex(REGIONS)).to_dict()
        cases = [([50.0, 100.0], 0.5), ([0.0, 10.0], 0.0), ([1200.0, 800.0], 1.5),
                 ([30.0, 0.0], {"raises": "ValueError"}), ([5.0, -1.0], {"raises": "ValueError"})]
        return ({"policies": pol, "claims": claims, "stress": stress},
                {"portfolio_tools": ["Portfolio", "loss_ratio"], "loss_ratio": cases, "target": "loss_ratio",
                 "income_by_region": g, "stressed_income": float(prem.sum() * stress), "loss_ratios": lr,
                 "bars": np.sort(g.values)})
    if desk == "capital":
        scale = max(1, n // 300)
        lam_true = float(np.round(rng.uniform(6, 14), 1)) * scale
        hist = rng.poisson(lam_true, 24) if rng.random() < 0.6 else rng.negative_binomial(3, 3 / (3 + lam_true), 24)
        mu_t, sig_t = np.log(rng.uniform(20_000, 50_000)), rng.uniform(0.5, 0.9)
        past = np.round(rng.lognormal(mu_t, sig_t, 200), 2)
        lam = float(hist.mean()) if hist.mean() > 0 else 1.0
        hist = hist if hist.mean() > 0 else hist + 1
        lam = float(hist.mean())
        mu, sigma = float(np.log(past).mean()), float(np.log(past).std())
        size = float(np.exp(mu + sigma ** 2 / 2))
        premium = float(np.round(lam * size * rng.uniform(1.03, 1.1), -2))
        start = float(np.round(np.sqrt(12 * lam) * size * rng.uniform(1.0, 1.6), -3))
        test_seed, seed = int(rng.integers(1000, 10_000)), int(rng.integers(1000, 10_000))
        sims = 2000
        stat = float(((hist - lam) ** 2).sum() / lam)
        H = np.random.default_rng(test_seed).poisson(lam, (sims, 24))
        hm = H.mean(axis=1)
        sstat = ((H - hm[:, None]) ** 2).sum(axis=1) / np.where(hm > 0, hm, 1)
        p_value = float((sstat >= stat).mean())
        g = np.random.default_rng(seed)
        counts = g.poisson(lam, (sims, 12))
        sizes = g.lognormal(mu, sigma, int(counts.sum()))
        idx = np.repeat(np.arange(sims * 12), counts.ravel())
        monthly = np.bincount(idx, weights=sizes, minlength=sims * 12).reshape(sims, 12)
        cash = start + np.cumsum(premium - monthly, axis=1)
        low = cash.min(axis=1)
        p = float((low < 0).mean())
        half = 1.96 * np.sqrt(p * (1 - p) / sims)
        return ({"history": hist, "past_sizes": past, "start_capital": start, "monthly_premium": premium,
                 "test_seed": test_seed, "seed": seed, "sims": sims},
                {"lam": lam, "mu": mu, "sigma": sigma, "p_value": p_value, "verdict": "Poisson fits" if p_value >= 0.05 else "too spread out",
                 "p_ruin": p, "ruin_ci": np.array([p - half, p + half]), "extra_capital": float(max(0.0, -np.quantile(low, 0.005)))})
    return _make_dense(desk, day, n, event, rng, erng, m, q, qs)


# ---------------------------------------------------------------- extra practice added later, stage by stage
COMM_EDGES = np.array([0.0, 2_000.0, 6_000.0, 15_000.0, 40_000.0])
COMM_RATES = np.array([0.12, 0.10, 0.08, 0.06, 0.05])
LOYAL_DISC = np.array([0.0, 0.0, 0.01, 0.02, 0.03, 0.04, 0.05, 0.06, 0.07, 0.08, 0.10])
COVER_OPTIONS = np.array([250_000.0, 500_000.0, 1_000_000.0, 2_000_000.0])


DENSE_DESKS = set(DESKS[DESKS.index(DENSE_FIRST):]) | set(PENDING_DESKS)


def _make_dense(desk, day, n, event, rng, erng, m, q, qs):
    for f in (_dense_lookups, _dense_numpy, _dense_toolkit, _dense_pandas, _dense_oop, _dense_sim):
        r = f(desk, rng, m, q)
        if r is not None:
            return r
    raise KeyError(desk)


def lump_tax_rule(amount):
    """Tax on a retirement lump sum: the first R550 000 free, 18% up to R770 000, 27% up to R1 155 000, 36% above."""
    a = np.asarray(amount, dtype=float)
    t = (0.18 * np.clip(a - 550_000, 0, 220_000) + 0.27 * np.clip(a - 770_000, 0, 385_000)
         + 0.36 * np.maximum(a - 1_155_000, 0))
    return t if np.ndim(amount) else float(t)


def _dense_numpy(desk, rng, m, q):
    if desk == "minprem":
        age = rng.integers(18, 70, m)
        prem = np.round(_sa(rng, m) * q[age] * rng.uniform(0.6, 1.6, m), 2)
        floor = float(rng.choice([300.0, 400.0, 500.0]))
        new = np.round(np.maximum(prem, floor))
        return ({"premium": prem, "minimum": floor},
                {"charged": new, "n_floored": int((prem < floor).sum()), "uplift": float((new - prem).sum())})
    if desk == "referrals":
        age = rng.integers(18, 76, m)
        sa = _sa(rng, m)
        bmi = np.round(rng.normal(27, 5, m), 1)
        diab = rng.random(m) < 0.08
        refer = ((age >= 50) & (sa > 1_500_000)) | (bmi >= 38) | (diab & ~(age < 30))
        return ({"age": age, "sum_assured": sa, "bmi": bmi, "diabetic": diab},
                {"refer": refer, "n_refer": int(refer.sum()), "refer_cover": float(sa[refer].sum())})
    if desk == "riskclass":
        age = rng.integers(18, 76, m)
        smoker = rng.random(m) < 0.2
        bmi = np.round(rng.normal(27, 5, m), 1)
        rated = smoker | (bmi >= 35)
        preferred = ~smoker & (age < 40) & (bmi < 30)
        standard = ~rated & ~preferred
        return ({"age": age, "smoker": smoker, "bmi": bmi},
                {"n_preferred": int(preferred.sum()), "n_standard": int(standard.sum()), "n_rated": int(rated.sum()),
                 "rated_share": float(rated.mean())})
    if desk == "outliers":
        claims = np.round(rng.lognormal(np.log(18_000), 0.8, m), 2)
        q1, q3 = np.percentile(claims, [25, 75])
        hi = q3 + 1.5 * (q3 - q1)
        out = claims > hi
        return ({"claims": claims},
                {"limit": float(hi), "n_outliers": int(out.sum()), "typical_mean": float(claims[~out].mean()),
                 "outlier_share": float(claims[out].sum() / claims.sum())})
    if desk == "taxfn":
        amount = np.round(rng.lognormal(np.log(700_000), 0.7, m), -2)
        tax = lump_tax_rule(amount)
        cases = [((500_000.0,), 0.0), ((600_000.0,), 9_000.0), ((800_000.0,), 39_600.0 + 8_100.0),
                 ((2_000_000.0,), 39_600.0 + 103_950.0 + 304_200.0),
                 ((np.array([550_000.0, 770_000.0, 1_155_000.0]),), [0.0, 39_600.0, 39_600.0 + 103_950.0])]
        return ({"amount": amount}, {"lump_tax": cases, "tax": tax, "total_tax": float(tax.sum()),
                                     "n_free": int((amount <= 550_000).sum())})
    if desk == "topclaims":
        claims = np.round(rng.lognormal(np.log(25_000), 1.0, m), 2)
        order = np.argsort(claims)[::-1]
        top = order[:10]
        return ({"claims": claims},
                {"top10": claims[top], "top10_pos": top, "top10_share": float(claims[top].sum() / claims.sum())})
    if desk == "brokercodes":
        k = 40
        weights = rng.dirichlet(np.ones(k) * 0.6)
        broker = rng.choice(np.arange(100, 100 + k), m, p=weights)
        prem = np.round(rng.lognormal(np.log(4000), 0.7, m), 2)
        codes = np.unique(broker)
        totals = np.array([prem[broker == c].sum() for c in codes])
        best = codes[np.argsort(totals)[::-1][:5]]
        return ({"broker": broker, "premium": prem},
                {"n_brokers": int(len(codes)), "top5": best.astype(float), "top5_share": float(np.sort(totals)[::-1][:5].sum() / prem.sum())})
    if desk == "paretoclaims":
        claims = np.round(rng.lognormal(np.log(20_000), 1.3, m), 2)
        big = np.sort(claims)[::-1]
        run = np.cumsum(big) / big.sum()
        k = int(np.searchsorted(run, 0.5) + 1)
        return ({"claims": claims},
                {"running_share": run, "n_half": k, "share_of_claims": float(k / len(claims))})
    return None


def _dense_lookups(desk, rng, m, q):
    if desk == "bandfees":
        prem = np.round(rng.lognormal(np.log(7000), 0.9, m), -2)
        band = np.searchsorted(COMM_EDGES, prem, side="right") - 1
        comm = prem * COMM_RATES[band]
        return ({"premium": prem, "edges": COMM_EDGES.copy(), "rates": COMM_RATES.copy()},
                {"band": band, "commission": comm, "total": float(comm.sum())})
    if desk == "loyaltyidx":
        years = rng.integers(0, 26, m)
        prem = np.round(rng.lognormal(np.log(5500), 0.6, m), 2)
        disc = LOYAL_DISC[np.minimum(years, 10)]
        new = prem * (1 - disc)
        return ({"years": years, "premium": prem, "discount_by_year": LOYAL_DISC.copy()},
                {"discount": disc, "new_premium": new, "saved": float((prem - new).sum())})
    if desk == "sexrates":
        age = rng.integers(20, 91, m)
        sex = rng.integers(0, 2, m)
        sa = _sa(rng, m)
        e = QX2[sex, age] * sa
        return ({"age": age, "sex": sex, "sum_assured": sa, "qx": QX2.copy()},
                {"expected": float(e.sum()), "men_expected": float(e[sex == 0].sum()), "women_share": float(e[sex == 1].sum() / e.sum())})
    if desk == "claimgrid":
        region = rng.choice(5, m, p=rng.permutation([0.36, 0.22, 0.2, 0.12, 0.1]))
        product = rng.choice(4, m, p=rng.permutation([0.4, 0.3, 0.2, 0.1]))
        counts = np.bincount(region * 4 + product, minlength=20).reshape(5, 4)
        return ({"region": region, "product": product},
                {"counts": counts.astype(float), "busiest_region": int(counts.sum(axis=1).argmax()),
                 "busiest_product": int(counts.sum(axis=0).argmax())})
    if desk == "ratereview":
        age = rng.integers(20, 70, m)
        term = rng.choice([5, 10, 15, 20], m)
        cover = rng.choice(COVER_OPTIONS, m)
        up = float(np.round(rng.uniform(1.05, 1.2), 2))
        cap = float(np.round(rng.uniform(15, 20), 1))
        new = TERM_RATES.copy()
        new[3:, :] = new[3:, :] * up
        new = np.minimum(new, cap)
        r, c = (age - 20) // 10, term // 5 - 1
        prem = new[r, c] * cover / 1000
        return ({"age": age, "term": term, "cover": cover, "rates": TERM_RATES.copy(), "increase": up, "cap": cap},
                {"new_rates": new, "premium": prem, "extra": float((prem - TERM_RATES[r, c] * cover / 1000).sum())})
    if desk == "discgrid":
        rates = np.round(np.sort(rng.uniform(0.03, 0.12, 5)), 4)
        payment = np.round(rng.lognormal(np.log(40_000), 0.6, m), -2)
        term = rng.integers(1, 31, m)
        table = np.cumsum((1 + rates[:, None]) ** -np.arange(31), axis=1) - 1
        pv = payment[:, None] * table[:, term].T
        tot = pv.sum(axis=0)
        return ({"rates": rates, "payment": payment, "term": term},
                {"factors": table, "pv": pv, "spread": float(tot[0] - tot[-1])})
    if desk == "coveropts":
        age = rng.integers(20, 71, m)
        budget = np.round(rng.lognormal(np.log(1500), 0.7, m), 2)
        loading = 1.35
        grid = q[age][:, None] * COVER_OPTIONS * loading
        ok = grid <= budget[:, None]
        return ({"age": age, "budget": budget, "qx": q.copy(), "covers": COVER_OPTIONS.copy(), "loading": loading},
                {"premium": grid, "affordable": ok.sum(axis=0).astype(float), "best_cover": np.where(ok, COVER_OPTIONS, 0.0).max(axis=1)})
    if desk == "nearest":
        bx = np.round(rng.uniform(0, 100, 8), 1)
        by = np.round(rng.uniform(0, 100, 8), 1)
        cx = np.round(rng.uniform(0, 100, m), 1)
        cy = np.round(rng.uniform(0, 100, m), 1)
        d = np.sqrt((cx[:, None] - bx) ** 2 + (cy[:, None] - by) ** 2)
        near = d.argmin(axis=1)
        return ({"client_x": cx, "client_y": cy, "branch_x": bx, "branch_y": by},
                {"nearest": near, "per_branch": np.bincount(near, minlength=8).astype(float), "farthest": float(d.min(axis=1).max())})
    if desk == "survcurve":
        age = rng.integers(20, 86, m)
        s = np.cumprod(1 - q[age[:, None] + np.arange(20)], axis=1)
        return ({"age": age, "qx": q.copy()},
                {"survival": s, "expected_years": s.sum(axis=1), "n_likely": int((s[:, -1] > 0.9).sum())})
    if desk == "paygrid":
        prem = np.round(rng.lognormal(np.log(600), 0.5, m), 2)
        miss = rng.random((m, 12)) < rng.uniform(0.03, 0.12, (m, 1))
        paid = np.where(miss, 0.0, prem[:, None])
        per_month = paid.sum(axis=0)
        return ({"paid": paid},
                {"per_policy": paid.sum(axis=1), "per_month": per_month,
                 "n_missed3": int(((paid == 0).sum(axis=1) >= 3).sum()), "worst_month": int(per_month.argmin())})
    if desk == "annuityval":
        age = rng.integers(55, 91, m)
        pension = np.round(rng.lognormal(np.log(90_000), 0.5, m), -2)
        i = float(np.round(rng.uniform(0.04, 0.09), 3))
        s = np.cumprod(1 - q[age[:, None] + np.arange(30)], axis=1)
        a = (s * (1 + i) ** -np.arange(1, 31)).sum(axis=1)
        return ({"age": age, "pension": pension, "qx": q.copy(), "interest": i},
                {"annuity": a, "total_cost": float((pension * a).sum()), "share_over_10": float((a > 10).mean())})
    return None


def schedule_spec(annual, payments=12):
    first = round(annual / payments, 2)
    return [first] * (payments - 1) + [round(annual - first * (payments - 1), 2)]


def valid_id_spec(code):
    return re.fullmatch(r"POL-\d{6}", code.strip()) is not None


def valid_amount_spec(text):
    try:
        return float(text) > 0
    except ValueError:
        return False


_CACHE = {}


def _get(desk, day, n, event=""):
    key = (desk, int(day), int(n), event or "", vol_of(desk), _event_hits(event or "", desk))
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


def _lab(k):
    """A label as text, so 2024, 2024.0 and "2024" all name the same group."""
    try:
        f = float(k)
        if f == int(f) and not isinstance(k, (bool, np.bool_)):
            return str(int(f))
    except (TypeError, ValueError, OverflowError):
        pass
    return str(k)


def check_frame(ns, name, exp):
    """A table: the same row and column labels, and the same numbers (blank where the books are blank)."""
    m = _missing(ns, name)
    if m:
        return False, m
    import pandas as pd
    v, want = ns[name], exp[name]
    if not isinstance(v, pd.DataFrame):
        return False, f"`{name}` should be a DataFrame (a table), but it's a {type(v).__name__}."
    ri, ci = [_lab(k) for k in v.index], [_lab(k) for k in v.columns]
    wi, wc = [_lab(k) for k in want.index], [_lab(k) for k in want.columns]
    if sorted(ri) != sorted(wi):
        return False, f"`{name}` has rows {ri[:8]}, but the books expect rows {wi[:8]}."
    if sorted(ci) != sorted(wc):
        return False, f"`{name}` has columns {ci[:8]}, but the books expect columns {wc[:8]}."
    try:
        g = v.copy()
        g.index, g.columns = ri, ci
        g = g.loc[wi, wc].astype(float).values
    except Exception:
        return False, f"`{name}` should hold numbers."
    w = want.astype(float).values
    if (np.isnan(g) != np.isnan(w)).any():
        k = int((np.isnan(g) != np.isnan(w)).sum())
        return False, f"`{name}` has {k} cell{'s' if k > 1 else ''} blank where the books have a number, or the other way round."
    ok = np.isclose(np.nan_to_num(g), np.nan_to_num(w), rtol=1e-7, atol=1e-6)
    if not ok.all():
        r, c = np.argwhere(~ok)[0]
        return False, f"`{name}` has the right shape, but {int((~ok).sum())} cells don't match, starting at row {wi[r]}, column {wc[c]}."
    return True, f"`{name}`: all {w.size} cells match."


def check_series(ns, name, exp):
    m = _missing(ns, name)
    if m:
        return False, m
    v = ns[name]
    if isinstance(v, dict):   # stage 1 answers are dicts, and pandas may not be loaded yet
        try:
            got = {_lab(k): float(x) for k, x in v.items()}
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
        got = {_lab(k): x for k, x in v.items()}
    want = {_lab(k): x for k, x in exp.items()}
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
    "worstweek": [("weekly", "arr"), ("worst_start", "int"), ("worst_total", "num")],
    "debitrun": [("n_debited", "int"), ("n_manual", "int"), ("collected", "num"), ("first_week", "num")],
    "groupcover": [("premium", "arr"), ("total", "num"), ("by_cap", "arr")],
    "bordereau": [("recovery_by_product", "series"), ("total_recovery", "num")],
    "portfolio": [("Portfolio", "portfolio"), ("income_by_region", "series"), ("stressed_income", "num"), ("fig", "fig")],
    "solvency": [("cash", "arr"), ("p_ruin", "num"), ("extra_capital", "num")],
    "abovavg": [("average", "num"), ("n_above", "int")],
    "bankbal": [("closing", "num"), ("lowest", "num"), ("days_negative", "int")],
    "agebands": [("n_young", "int"), ("n_middle", "int"), ("n_older", "int")],
    "excess": [("total_paid", "num"), ("n_paid", "int")],
    "loyalty": [("bonus_total", "num"), ("n_bonus", "int")],
    "claimq": [("n_paid", "int"), ("left", "num")],
    "premfn": [("premium", "func"), ("total", "num")],
    "trimfn": [("trimmed_mean", "func"), ("by_branch", "series"), ("best_branch", "str")],
    "prodcount": [("counts", "series"), ("most_common", "str")],
    "ratecard": [("premiums", "arr"), ("total", "num")],
    "newclients": [("n_new", "int"), ("n_lost", "int"), ("n_stayed", "int")],
    "territory": [("n_uncovered", "int"), ("n_shared", "int")],
    "polcodes": [("n_funeral", "int"), ("by_region", "series")],
    "names": [("n_unique", "int"), ("most_common", "str")],
    "instalfn": [("instalment", "func"), ("instalments", "arr"), ("monthly_total", "num")],
    "behindfn": [("months_behind", "func"), ("n_behind", "int"), ("owed", "num")],
    "helpers": [("bmi", "func"), ("risk_premium", "func"), ("total", "num")],
    "compfilter": [("big", "arr"), ("with_vat", "arr")],
    "dictcomp": [("monthly", "series"), ("annual_big", "series")],
    "compnest": [("rates", "arr"), ("total", "num"), ("per_band", "series")],
    "fraudflags": [("flagged", "arr"), ("n_flagged", "int"), ("flagged_value", "num")],
    "unclaimed": [("n_unclaimed", "int"), ("unclaimed_total", "num"), ("oldest", "int"), ("urgent", "int")],
    "discounts": [("new_premium", "arr"), ("total_discount", "num")],
    "describe": [("mean", "num"), ("median", "num"), ("std", "num"), ("p90", "num"), ("p99", "num"), ("share_big", "num")],
    "zscores": [("z", "arr"), ("stars", "int"), ("concerns", "int")],
    "vecfn": [("net_premium", "func"), ("net", "arr"), ("net_total", "num")],
    "pvfn": [("pv", "func"), ("values", "arr"), ("saving", "num")],
    "supernumpy": [("payout_for", "func"), ("decision", "arr"), ("payout", "arr"), ("p95", "num"),
                   ("region_total", "arr"), ("assessor_days", "int")],
    "safeparse": [("to_amount", "func"), ("total", "num"), ("n_bad", "int")],
    "raisefn": [("quote", "func"), ("total", "num"), ("n_refused", "int")],
    "fixscript": [("paid", "series"), ("n_short", "int"), ("short_total", "num")],
    "csvread": [("collected", "num"), ("n_failed", "int"), ("failed_amount", "num")],
    "jsonread": [("n_open", "int"), ("paid_total", "num"), ("by_status", "series")],
    "writecsv": [("summary.csv", "file")],
    "datesdue": [("days_open", "arr"), ("n_over_30", "int"), ("oldest", "int")],
    "agecalc": [("ages", "arr"), ("mean_age", "num"), ("n_65_plus", "int")],
    "graceperiod": [("n_lapsed", "int"), ("n_in_grace", "int")],
    "regexids": [("find_policy", "func"), ("n_matched", "int"), ("matched_total", "num")],
    "regexphone": [("clean_phone", "func"), ("n_valid", "int")],
    "fstring": [("report", "text")],
    "statement": [("statement_line", "func"), ("letters", "text")],
    "monthclose": [("by_policy", "series"), ("bad_rows", "int"), ("summary", "str")],
    "supertoolkit": [("bad_lines", "int"), ("paid_total", "num"), ("mean_days", "num"), ("n_breaches", "int"), ("breaches.csv", "file")],
    "pensaudit": [("fair", "arr"), ("n_short", "int"), ("shortfall", "num"), ("worst", "int")],
    "twoway": [("premium", "arr"), ("total", "num")],
    "ratemoves": [("change", "arr"), ("n_up", "int"), ("worst_row", "int"), ("worst_col", "int")],
    "scenarios": [("projected", "arr"), ("totals", "arr"), ("worst", "int")],
    "superlookup": [("pv_contrib", "arr"), ("pv_pension", "arr"), ("funding_gap", "num"), ("worst_member", "int")],
    "bigcover": [("n_ceded", "int"), ("ceded_amount", "num"), ("top10_total", "num")],
    "newcols": [("annual_total", "num"), ("n_review", "int"), ("review_premium", "num")],
    "multiagg": [("n_sales", "series"), ("lapse_rate", "series"), ("worst_broker", "str")],
    "joinrates": [("total_new", "num"), ("n_up", "int"), ("change_by_region", "series")],
    "pdates": [("mean_delay", "num"), ("n_late", "int"), ("by_month", "series")],
    "readcsv": [("n_rows", "int"), ("n_missing", "int"), ("premium_by_product", "series")],
    "pivot": [("mix", "frame"), ("life_share", "series")],
    "superpandas": [("triangle", "frame"), ("factors", "arr"), ("ultimate", "series"), ("reserve", "num")],
    "policyclass": [("Policy", "cls"), ("total_arrears", "num"), ("n_lapsed", "int")],
    "typed1": [("net_claim", "typed"), ("total_paid", "num")],
    "typed2": [("schedule", "typed"), ("last_payments", "arr"), ("n_uneven", "int")],
    "modules1": [("rating", "modfile"), ("total", "num")],
    "modules2": [("checks", "modfile"), ("n_valid", "int"), ("valid_total", "num"), ("n_bad_id", "int")],
    "linechart": [("rate", "arr"), ("worst_month", "int"), ("fig", "fig")],
    "testfix": [("tests", "tests")],
    "superoop": [("catalogue", "family"), ("total_premium", "num"), ("n_refused", "int"), ("by_product", "series")],
    "seedpractice": [("inforce", "arr"), ("retention", "num"), ("premium_kept", "num")],
    "aggregate": [("totals", "arr"), ("mean_total", "num"), ("p_over", "num")],
    "mcci": [("mean_cost", "num"), ("se", "num"), ("ci_low", "num"), ("ci_high", "num"), ("sims_needed", "int")],
    "bootstrap": [("boot_means", "arr"), ("ci_low", "num"), ("ci_high", "num")],
    "fitmom": [("mu", "num"), ("sigma", "num"), ("p_model", "num"), ("p_observed", "num")],
    "trend": [("avg_by_year", "series"), ("inflation", "num"), ("projected", "num")],
    "chisq": [("expected", "arr"), ("stat", "num"), ("p_value", "num"), ("verdict", "str")],
    "supersim": [("net", "arr"), ("mean_net", "arr"), ("var995", "arr"), ("best", "str")],
    "superpy": [("parse_amount", "func"), ("n_active", "int"), ("active_premium", "num"), ("by_product", "series"),
                ("n_rejected", "int"), ("n_reinstated", "int")],
    "closeday": [("parse_line", "func"), ("n_unpaid", "int"), ("outstanding", "num"), ("unknown_total", "num"),
                 ("counts", "series"), ("held_paid", "int")],
    "debitday": [("debit_amount", "func"), ("amount", "arr"), ("n_debited", "int"), ("n_manual", "int"), ("collected", "num"),
                 ("first_week", "num"), ("median_debit", "num"), ("p90_debit", "num"), ("bounce_counts", "series")],
    "schemequote": [("premium", "arr"), ("total", "num"), ("by_cap", "arr"), ("n_over_cap", "int"), ("grade_mean", "arr"),
                    ("smoker_share", "num")],
    "bankclose": [("bank_amount", "func"), ("by_policy", "series"), ("bad_rows", "int"), ("n_weekend", "int"),
                  ("big_payers", "series"), ("unmatched.csv", "file"), ("summary", "str")],
    "recoveries": [("recovery_by_product", "series"), ("total_recovery", "num"), ("by_year", "frame"), ("summary", "str")],
    "bookobject": [("portfolio_tools", "modfile"), ("Portfolio", "portfolio"), ("loss_ratio", "typed"), ("tests", "tests"),
                   ("income_by_region", "series"), ("stressed_income", "num"), ("loss_ratios", "series"), ("fig", "fig")],
    "minprem": [("charged", "arr"), ("n_floored", "int"), ("uplift", "num")],
    "fstrcodes": [("notices", "text"), ("n_up", "int")],
    "fstrtable": [("table", "text"), ("worst", "str")],
    "sortkey": [("queue", "strs"), ("cheapest_late", "str"), ("top_value", "num")],
    "sortbroker": [("top3", "strs"), ("gap", "num"), ("quietest", "str")],
    "sortnames": [("ordered", "strs"), ("index", "strs")],
    "pdquery": [("n_urgent", "int"), ("urgent_total", "num"), ("urgent_ids", "strs")],
    "pdcut": [("band_counts", "series"), ("share_low", "num")],
    "gbtransform": [("share", "arr"), ("n_above_avg", "int"), ("top_share", "series")],
    "pdconcat": [("n_rows", "int"), ("n_policies", "int"), ("premium_by_branch", "series")],
    "fillgroup": [("ages", "arr"), ("n_filled", "int"), ("mean_age", "num")],
    "crosstab": [("counts", "frame"), ("shares", "frame"), ("accident_share", "series")],
    "rolling": [("trend", "arr"), ("best_day", "str"), ("n_above", "int")],
    "resample": [("monthly", "arr"), ("busiest_month", "str"), ("n_months", "int")],
    "fundpeak": [("peak", "arr"), ("drawdown", "arr"), ("worst_drawdown", "num"), ("worst_day", "str")],
    "propclass": [("Policy", "obj"), ("n_high", "int"), ("total_annual", "num")],
    "dunders": [("Claim", "obj"), ("n_unique", "int"), ("biggest", "str")],
    "classfactory": [("Policy", "obj"), ("n_loaded", "int"), ("total", "num")],
    "typed3": [("find_rate", "typedopt"), ("n_missing", "int"), ("total_premium", "num")],
    "dataclass1": [("Quote", "obj"), ("total_premium", "num"), ("n_over", "int")],
    "dataclass2": [("Band", "obj"), ("n_uncovered", "int"), ("total_rate", "num")],
    "dcfield": [("ClaimFile", "obj"), ("n_files", "int"), ("biggest_file", "str")],
    "testparam": [("tests", "tests")],
    "simmix": [("n_by_type", "arr"), ("cost_by_type", "arr"), ("top_type", "str")],
    "nbcounts": [("mean_nb", "num"), ("var_nb", "num"), ("p_over_nb", "num"), ("p_over_po", "num")],
    "propci": [("p_hat", "num"), ("se", "num"), ("ci_low", "num"), ("ci_high", "num"), ("n_needed", "int")],
    "mlefit": [("mu", "num"), ("sigma", "num"), ("rate", "num"), ("aic_lognormal", "num"), ("aic_exponential", "num"), ("best", "str")],
    "permtest": [("diff", "num"), ("sim_diffs", "arr"), ("p_value", "num"), ("verdict", "str")],
    "varback": [("n_exceptions", "int"), ("expected", "num"), ("p_value", "prob"), ("zone", "str")],
    "corrcoef": [("corr", "arr"), ("top_pair", "str"), ("n_strong", "int")],
    "regress": [("coef", "arr"), ("r2", "num"), ("quote", "num")],
    "corrsim": [("realised_corr", "num"), ("var_a", "num"), ("var_b", "num"), ("var_total", "num"), ("benefit", "num")],
    "referrals": [("refer", "arr"), ("n_refer", "int"), ("refer_cover", "num")],
    "riskclass": [("n_preferred", "int"), ("n_standard", "int"), ("n_rated", "int"), ("rated_share", "num")],
    "outliers": [("limit", "num"), ("n_outliers", "int"), ("typical_mean", "num"), ("outlier_share", "num")],
    "taxfn": [("lump_tax", "func"), ("tax", "arr"), ("total_tax", "num"), ("n_free", "int")],
    "topclaims": [("top10", "arr"), ("top10_pos", "arr"), ("top10_share", "num")],
    "brokercodes": [("n_brokers", "int"), ("top5", "arr"), ("top5_share", "num")],
    "paretoclaims": [("running_share", "arr"), ("n_half", "int"), ("share_of_claims", "num")],
    "bandfees": [("band", "arr"), ("commission", "arr"), ("total", "num")],
    "loyaltyidx": [("discount", "arr"), ("new_premium", "arr"), ("saved", "num")],
    "sexrates": [("expected", "num"), ("men_expected", "num"), ("women_share", "num")],
    "claimgrid": [("counts", "arr"), ("busiest_region", "int"), ("busiest_product", "int")],
    "ratereview": [("new_rates", "arr"), ("premium", "arr"), ("extra", "num")],
    "discgrid": [("factors", "arr"), ("pv", "arr"), ("spread", "num")],
    "coveropts": [("premium", "arr"), ("affordable", "arr"), ("best_cover", "arr")],
    "nearest": [("nearest", "arr"), ("per_branch", "arr"), ("farthest", "num")],
    "survcurve": [("survival", "arr"), ("expected_years", "arr"), ("n_likely", "int")],
    "paygrid": [("per_policy", "arr"), ("per_month", "arr"), ("n_missed3", "int"), ("worst_month", "int")],
    "annuityval": [("annuity", "arr"), ("total_cost", "num"), ("share_over_10", "num")],
    "capital": [("lam", "num"), ("mu", "num"), ("sigma", "num"), ("p_value", "num"), ("verdict", "str"),
                ("p_ruin", "num"), ("ruin_ci", "arr"), ("extra_capital", "num")],
}


# ---------------------------------------------------------------- checks for classes, charts and tests

def commission_spec(premium, year):
    """Broker commission on one year's premium: 50% in year 1, 10% in years 2 to 5, nothing after."""
    if premium < 0:
        raise ValueError("a premium can't be negative")
    rate = 0.5 if year == 1 else 0.1 if 2 <= year <= 5 else 0.0
    return round(premium * rate, 2)


def _cm_year6(premium, year):
    if premium < 0:
        raise ValueError("a premium can't be negative")
    rate = 0.5 if year == 1 else 0.1 if 2 <= year <= 6 else 0.0
    return round(premium * rate, 2)


def _cm_year5(premium, year):
    if premium < 0:
        raise ValueError("a premium can't be negative")
    rate = 0.5 if year == 1 else 0.1 if 2 <= year < 5 else 0.0
    return round(premium * rate, 2)


def _cm_first(premium, year):
    if premium < 0:
        raise ValueError("a premium can't be negative")
    rate = 0.1 if 1 <= year <= 5 else 0.0
    return round(premium * rate, 2)


def _cm_noraise(premium, year):
    rate = 0.5 if year == 1 else 0.1 if 2 <= year <= 5 else 0.0
    return round(premium * rate, 2)


def _cm_noround(premium, year):
    if premium < 0:
        raise ValueError("a premium can't be negative")
    rate = 0.5 if year == 1 else 0.1 if 2 <= year <= 5 else 0.0
    return premium * rate


COMMISSION_MUTANTS = [("still pays 10% in year 6", _cm_year6), ("pays nothing in year 5", _cm_year5),
                      ("pays 10% in year 1 instead of 50%", _cm_first), ("accepts a negative premium", _cm_noraise),
                      ("doesn't round to the cent", _cm_noround)]


TEST_TARGETS = {"commission": (commission_spec, COMMISSION_MUTANTS), "instalment": (instalment_spec, MUTANTS), "payout": (payout_spec, PAYOUT_MUTANTS),
                "loss_ratio": (lambda claims, premium: loss_ratio_spec(claims, premium), LR_MUTANTS)}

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
    if "line" in exp:
        want = np.asarray(exp["line"], dtype=float)
        lines = [l for ax in fig.axes for l in ax.lines]
        if not lines:
            return False, "The chart has no line yet. Draw one with `ax.plot(...)`."
        hit = [l for l in lines if np.asarray(l.get_ydata(), dtype=float).shape == want.shape
               and np.allclose(np.asarray(l.get_ydata(), dtype=float), want, rtol=1e-7, atol=1e-9)]
        if not hit:
            return False, f"The chart has a line, but none with the {len(want)} monthly rates. Plot `rate` itself, not the counts."
        ax = hit[0].axes
        if not ax.get_title().strip():
            return False, "The line is right. Give the chart a title with `ax.set_title(...)`."
        if not ax.get_xlabel().strip() or not ax.get_ylabel().strip():
            return False, "Nearly: the board wants both axes labelled, with `ax.set_xlabel(...)` and `ax.set_ylabel(...)`."
        return True, f"The chart has the {len(want)}-month line, a title and both axis labels. It's on the office wall."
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
    target = exp.get("target", "instalment")
    spec, mutants = TEST_TARGETS[target]
    real = ns.get(target)

    def run_all(fn):
        ns[target] = fn
        bad = []
        for k, t in tests:
            try:
                _call_test(t)
            except OutOfTicks:
                bad.append((k, "ran for too long"))
            except AssertionError as e:
                bad.append((k, f"assert failed{': ' + str(e) if str(e) else ''}"))
            except Exception as e:
                bad.append((k, f"{type(e).__name__}: {e}"))
        return bad

    try:
        bad = run_all(spec)
        if bad:
            k, why = bad[0]
            return False, (f"`{k}` fails on the correct version of `{target}` ({why}). "
                           "A test should pass on code that does what the spec says.")
        slipped = [label for label, fn in mutants if not run_all(fn)]
    finally:
        ns[target] = real
    MUTANTS_ = mutants
    caught = len(MUTANTS_) - len(slipped)
    if slipped:
        who = "Your test passes" if len(tests) == 1 else f"Your {len(tests)} tests pass"
        verb = "catches" if len(tests) == 1 else "catch"
        return False, (f"{who} on the correct version and {verb} {caught} of {len(MUTANTS_)} broken ones. "
                       f"One that slipped through {slipped[0]}.")
    return True, f"Your {len(tests)} tests pass on the correct version and catch all {len(MUTANTS_)} broken ones."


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


def _short(x):
    if hasattr(x, "shape") and getattr(x, "size", 0) > 4:
        return f"array of {x.size}"
    r = repr(x.tolist() if hasattr(x, "tolist") else x)
    return r if len(r) < 50 else r[:47] + "..."


def check_func(ns, name, exp):
    """Call the player's function on a few test cases, with a line budget.
    A case's answer can be a number, a string, an array, or {"raises": "ValueError"}."""
    m = _missing(ns, name)
    if m:
        return False, m
    fn = ns[name]
    if not callable(fn):
        return False, f"`{name}` should be a function (made with `def {name}(...):`), but it's a {type(fn).__name__}."
    cases = exp[name]
    for args, want in cases:
        args = [a.copy() if hasattr(a, "copy") else a for a in args]
        call = f"{name}({', '.join(_short(x) for x in args)})"
        raises = want.get("raises") if isinstance(want, dict) else None
        try:
            got = _guard(fn, *args)
        except OutOfTicks:
            return False, f"`{call}` ran too long."
        except Exception as e:
            if raises and type(e).__name__ == raises:
                continue
            if raises:
                return False, f"`{call}` should raise {raises}, but it raised {type(e).__name__}: {e}."
            return False, f"`{call}` failed: {type(e).__name__}: {e}."
        if raises:
            return False, f"`{call}` should raise {raises}, but it gave back {_fmt(got)}."
        if want is None:
            if got is not None:
                return False, f"`{call}` gave {_fmt(got)}, but it should give back None (it can't be read)."
            continue
        if got is None:
            return False, f"`{call}` gave back None, but it should be {want!r}." if isinstance(want, str) else f"`{call}` gave back None, but it should be {_fmt(want)}. Did you forget `return`?"
        if isinstance(want, str):
            if str(got) != want:
                return False, f"`{call}` gave {_fmt(got)}, but it should be {want!r}."
            continue
        if isinstance(want, tuple):   # a pair like (reference, amount)
            if not isinstance(got, (tuple, list)) or len(got) != len(want) or not all(_same(g, w) for g, w in zip(got, want)):
                return False, f"`{call}` gave {_fmt(got)}, but it should give back {want!r}."
            continue
        if isinstance(want, (list, np.ndarray)):
            try:
                g = np.asarray(got, dtype=float)
                w = np.asarray(want, dtype=float)
                ok = g.shape == w.shape and np.allclose(g, w, rtol=1e-7, atol=1e-6)
            except Exception:
                ok = False
            if not ok:
                return False, f"`{call}` should give back an array of {len(want)} values, and they don't all match."
            continue
        try:
            g = float(np.asarray(got).reshape(-1)[0]) if hasattr(got, "shape") else float(got)
        except Exception:
            return False, f"`{call}` should give back a number, but it gave {_fmt(got)}. Did you forget `return`?"
        if not _close(g, float(want)):
            return False, f"`{call}` gave {_fmt(g)}, but it should be {_fmt(want)}."
    return True, f"`{name}` gets all {len(cases)} test cases right."


def _same(got, want):
    if isinstance(want, (bool, np.bool_)):
        return isinstance(got, (bool, np.bool_)) and bool(got) == bool(want)
    if isinstance(want, str):
        return str(got) == want
    try:
        return _close(float(got), float(want))
    except Exception:
        return False


def check_cls(ns, name, exp):
    """A class, tried on a few made-up records: each case makes one and calls its methods."""
    m = _missing(ns, name)
    if m:
        return False, m
    C = ns[name]
    if not isinstance(C, type):
        return False, f"`{name}` should be a class (made with `class {name}:`), but it's a {type(C).__name__}."
    for args, calls in exp[name]:
        make = f"{name}({', '.join(_short(a) for a in args)})"
        try:
            obj = _guard(C, *args)
        except OutOfTicks:
            return False, f"`{make}` ran too long."
        except Exception as e:
            return False, f"`{make}` failed: {type(e).__name__}: {e}."
        for meth, margs, want in calls:
            call = f"{make}.{meth}({', '.join(_short(a) for a in margs)})"
            fn = getattr(obj, meth, None)
            if not callable(fn):
                return False, f"`{name}` has no method `{meth}`."
            try:
                got = _guard(fn, *margs)
            except OutOfTicks:
                return False, f"`{call}` ran too long."
            except Exception as e:
                return False, f"`{call}` failed: {type(e).__name__}: {e}."
            if not _same(got, want):
                return False, f"`{call}` gave {_fmt(got)}, but it should be {want!r}." if isinstance(want, (bool, np.bool_)) else f"`{call}` gave {_fmt(got)}, but it should be {_fmt(want)}."
    k = sum(len(c) for _, c in exp[name])
    return True, f"`{name}` gets all {k} method calls right on {len(exp[name])} test records."


def check_typed(ns, name, exp):
    """A function with type hints on every argument and the return, and a docstring."""
    ok, msg = check_func(ns, name, exp)
    if not ok:
        return ok, msg
    fn = ns[name]
    ann = getattr(fn, "__annotations__", {})
    code = getattr(fn, "__code__", None)
    args = list(code.co_varnames[:code.co_argcount]) if code else []
    miss = [a for a in args if a not in ann]
    if miss:
        return False, f"`{name}` works, but these arguments have no type hint: {', '.join(miss)}. Write them like `age: int`."
    if "return" not in ann:
        return False, f"`{name}` works, but it has no return type. Add `-> float` (or whatever it gives back) before the colon."
    doc = (fn.__doc__ or "").strip()
    if len(doc) < 10:
        return False, f"`{name}` works and has its hints. Now give it a docstring: a line in triple quotes just under the `def`, saying what it does."
    return True, f"`{name}` works, every argument and the return are hinted, and it has a docstring."


def check_modfile(ns, name, exp):
    """The player's own module file, made with a `# file: name.py` line, and used by the main script."""
    mods = ns.get("__modules__") or {}
    if name not in mods:
        return False, (f"I couldn't find a module file called `{name}.py`. Start one with a line that says exactly "
                       f"`# file: {name}.py`, and put the functions under it.")
    mod = (ns.get("__built__") or {}).get(name)
    fns = list(exp[name])
    if mod is None:
        return False, f"`{name}.py` is there, but the main script never imports it. Try `from {name} import ...`."
    missing = [f for f in fns if not callable(getattr(mod, f, None))]
    if missing:
        return False, f"`{name}.py` should define {', '.join('`' + f + '`' for f in missing)}."
    if isinstance(exp[name], dict):   # try each function in the module on test cases
        for f, cases in exp[name].items():
            ok, msg = check_func({f: getattr(mod, f)}, f, {f: cases})
            if not ok:
                return False, f"In `{name}.py`: " + msg.replace(f"`{f}(", f"`{name}.{f}(")
    return True, f"`{name}.py` defines {', '.join('`' + f + '`' for f in fns)}, and the main script uses it."


def check_family(ns, name, exp):
    mods = ns.get("__modules__") or {}
    if name not in mods:
        return False, f"I couldn't find a module file called `{name}.py`. Start it with a line that says exactly `# file: {name}.py`."
    mod = (ns.get("__built__") or {}).get(name)
    if mod is None:
        return False, f"`{name}.py` is there, but the main script never imports it. Try `from {name} import make`."
    cl = {}
    for c in ("Product", "Funeral", "Life", "Disability"):
        cl[c] = getattr(mod, c, None)
        if not isinstance(cl[c], type):
            return False, f"`{name}.py` should define a class `{c}`."
    for kid, mum in (("Funeral", "Product"), ("Life", "Product"), ("Disability", "Life")):
        if not issubclass(cl[kid], cl[mum]):
            return False, f"`{kid}` should inherit from `{mum}`: write `class {kid}({mum}):`."
    if "rate" not in vars(cl["Disability"]):
        return False, "`Disability` should have its own `rate` method that builds on Life's with `super().rate(age)`."
    try:
        _guard(lambda: cl["Product"](1000.0).rate(40))
        return False, "`Product(1000.0).rate(40)` should raise NotImplementedError: only the products below it know their rates."
    except NotImplementedError:
        pass
    except OutOfTicks:
        return False, "`Product(1000.0).rate(40)` ran too long."
    except Exception as e:
        return False, f"`Product(1000.0).rate(40)` should raise NotImplementedError, but it raised {type(e).__name__}: {e}."
    make = getattr(mod, "make", None)
    if not callable(make):
        return False, f"`{name}.py` should define a function `make(code, cover)`."
    ann = getattr(make, "__annotations__", {})
    if not {"code", "cover", "return"} <= set(ann):
        return False, "`make` works with the house style only when `code`, `cover` and the return all have type hints, like `def make(code: str, cover: float) -> Product:`."
    if len((make.__doc__ or "").strip()) < 10:
        return False, "`make` needs a docstring: a line in triple quotes under the `def` saying what it does."
    cases = [(("LIF", 500000.0), 35, 800.0, "Life"), (("DIS", 500000.0), 35, 1120.0, "Disability"),
             (("FUN", 50000.0), 70, 225.0, "Funeral"), (("LIF", 1000000.0), 64, 10800.0, "Life"), (("DIS", 200000.0), 71, 5460.0, "Disability")]
    for args, age, want, kind in cases:
        call = f"make({args[0]!r}, {_fmt(args[1])})"
        try:
            obj = _guard(make, *args)
            got = _guard(obj.premium, age)
        except OutOfTicks:
            return False, f"`{call}.premium({age})` ran too long."
        except Exception as e:
            return False, f"`{call}.premium({age})` failed: {type(e).__name__}: {e}."
        if type(obj).__name__ != kind:
            return False, f"`{call}` should give back a `{kind}`, but it gave a `{type(obj).__name__}`."
        if not _same(got, want):
            return False, f"`{call}.premium({age})` gave {_fmt(got)}, but it should be {_fmt(want)}."
    for args, why in ((("FUN", 150000.0), "Funeral cover over R100 000"), (("XYZ", 1000.0), "an unknown code")):
        try:
            _guard(make, *args)
            return False, f"`make({args[0]!r}, {_fmt(args[1])})` should raise ValueError for {why}."
        except ValueError:
            pass
        except OutOfTicks:
            return False, f"`make({args[0]!r}, ...)` ran too long."
        except Exception as e:
            return False, f"`make({args[0]!r}, {_fmt(args[1])})` should raise ValueError, but it raised {type(e).__name__}."
    return True, f"`{name}.py` holds the whole family: Funeral, Life and Disability inherit properly, and `make` is hinted, documented and right on every test."


def check_file(ns, name, exp):
    """A file the player writes into the office's files with open(..., "w")."""
    files = ns.get("files") or {}
    want = exp[name]
    if name not in files:
        return False, f"There's no file called `{name}` yet. Write it with `with open(\"{name}\", \"w\") as f:`."
    got = [l.rstrip() for l in files[name].strip().splitlines()]
    w = [l.rstrip() for l in want.strip().splitlines()]
    if got[:1] != w[:1]:
        return False, f"`{name}` should start with the header line `{w[0]}`, but it starts with `{(got or [''])[0][:60]}`."
    if len(got) != len(w):
        return False, f"`{name}` should have {len(w)} lines (a header and {len(w) - 1} rows), but it has {len(got)}."
    bad = [i for i, (a, b) in enumerate(zip(got, w)) if a != b]
    if bad:
        return False, f"`{name}` has the right number of lines, but line {bad[0] + 1} should be `{w[bad[0]]}` and it's `{got[bad[0]]}`."
    return True, f"`{name}` is written, all {len(w)} lines exactly right."


def check_text(ns, name, exp):
    """A block of text, like a report: compared line by line, so the message can point at the first wrong line."""
    m = _missing(ns, name)
    if m:
        return False, m
    v = ns[name]
    if not isinstance(v, str):
        return False, f"`{name}` should be one string of text, but it's a {type(v).__name__}. Join the lines with \"\\n\".join(...)."
    got, w = v.rstrip("\n").split("\n"), exp[name].rstrip("\n").split("\n")
    if len(got) != len(w):
        return False, f"`{name}` should have {len(w)} lines, but it has {len(got)}."
    for i, (a, b) in enumerate(zip(got, w)):
        if a != b:
            return False, f"`{name}` line {i + 1} should read `{b}` but it reads `{a}`."
    return True, f"`{name}`: all {len(w)} lines exactly right."


CUSTOM = {"obj": None, "typedopt": None, "frame": check_frame, "cls": check_cls, "family": check_family, "text": check_text, "func": check_func, "typed": check_typed, "modfile": check_modfile, "file": check_file, "portfolio": check_portfolio, "product": check_product, "products": check_products, "office": check_office,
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
TOOLS = ("numpy", "toolkit", "pandas", "matplotlib", "pytest")
# The "toolkit" stage opens Python's own modules for files, dates, text and errors.
TOOLKIT = {"re", "json", "csv", "datetime", "io", "statistics"}
MODULE_HEAD = re.compile(r"^# file: ([A-Za-z_][A-Za-z0-9_]*)\.py[ \t]*$", re.M)


def split_files(code):
    """A script can hold extra module files: a line `# file: name.py` starts one,
    and it runs to the next such line. Everything outside them is the main script.
    Each part keeps the editor's line numbers (other lines are blanked), so ticks
    and errors point at the right line. Returns (main, {name: source})."""
    heads = list(MODULE_HEAD.finditer(code))
    if not heads:
        return code, {}
    lines = code.split("\n")
    starts = [code.count("\n", 0, m.start()) for m in heads]
    owner = [None] * len(lines)
    for i, (m, a) in enumerate(zip(heads, starts)):
        b = starts[i + 1] if i + 1 < len(starts) else len(lines)
        for j in range(a, b):
            owner[j] = m.group(1)
    def part(who):
        return "\n".join(l if owner[j] == who else "" for j, l in enumerate(lines))
    mods = {}
    for m in heads:
        if m.group(1) != "main":
            mods[m.group(1)] = part(m.group(1))
    main = part(None)
    if "main" in [m.group(1) for m in heads]:
        main = "\n".join(l if owner[j] in (None, "main") else "" for j, l in enumerate(lines))
    return main, mods


class _VFile(io.StringIO):
    """An office file: reading gives its text; writing saves it back into the office's files on close."""
    def __init__(self, files, name, mode):
        self._files, self._name, self._mode = files, name, mode
        super().__init__(files.get(name, "") if "a" in mode else ("" if "w" in mode else files[name]))
        if "a" in mode:
            self.seek(0, 2)

    def close(self):
        if not self.closed and ("w" in self._mode or "a" in self._mode):
            self._files[self._name] = self.getvalue()
        super().close()


class _PdFiles:
    """pandas, but read_csv and read_json find the office's files by name."""
    def __init__(self, pd, files):
        self._pd, self._files = pd, files

    def __getattr__(self, k):
        return getattr(self._pd, k)

    def _src(self, f):
        if isinstance(f, str) and "\n" not in f:
            name = f.replace("\\", "/").split("/")[-1]
            if name not in self._files:
                raise FileNotFoundError(f"No file called '{f}' in the office. The files are: {', '.join(sorted(self._files))}.")
            return io.StringIO(self._files[name])
        return f

    def read_csv(self, f, *a, **kw):
        return self._pd.read_csv(self._src(f), *a, **kw)

    def read_json(self, f, *a, **kw):
        return self._pd.read_json(self._src(f), *a, **kw)


def _vopen(files):
    def open(file, mode="r", *args, **kw):
        name = str(file).replace("\\", "/").split("/")[-1]
        if "b" in mode:
            raise ValueError("Office files are text. Open them with mode 'r', 'w' or 'a'.")
        if "w" not in mode and "a" not in mode and name not in files:
            raise FileNotFoundError(f"No file called '{file}' in the office. The files are: {', '.join(sorted(files))}.")
        return _VFile(files, name, mode)
    return open


class _Raises:
    """with pytest.raises(ValueError, match="age"): passes only if the block raises that error, and its message matches."""
    def __init__(self, exc, match=None):
        self.exc, self.match, self.value = exc, match, None

    def __enter__(self):
        return self

    def __exit__(self, t, v, tb):
        if t is None:
            raise AssertionError(f"DID NOT RAISE {getattr(self.exc, '__name__', self.exc)}")
        if issubclass(t, self.exc):
            self.value = v
            if self.match is not None:
                import re as _re
                if not _re.search(self.match, str(v)):
                    raise AssertionError(f"Regex pattern did not match.\n  Regex: {self.match!r}\n  Input: {str(v)!r}")
            return True
        return False


class _Approx:
    """x == pytest.approx(y): equal up to rounding. Works on numbers, lists, tuples, dicts and numpy arrays."""
    __array_ufunc__ = None
    __array_priority__ = 100

    def __init__(self, x, rel=None, abs=None):
        self.x, self.rel, self.abs = x, rel, abs

    def _one(self, a, b):
        rel = 1e-6 if self.rel is None else self.rel
        ab = 1e-12 if self.abs is None else self.abs
        if self.rel is None and self.abs is not None:
            rel = 0
        return _bi.abs(a - b) <= _bi.max(ab, rel * _bi.abs(b))

    def __eq__(self, other):
        x = self.x
        if isinstance(x, dict):
            return isinstance(other, dict) and set(other) == set(x) and _bi.all(self._one(other[k], x[k]) for k in x)
        if hasattr(x, "shape") or hasattr(other, "shape"):
            import numpy as _np
            a, b = _np.asarray(other, dtype=float), _np.asarray(x, dtype=float)
            if a.shape != b.shape and b.shape != ():
                return False
            return bool(_np.all(_bi.abs(1) * _np.abs(a - b) <= _np.maximum(1e-12 if self.abs is None else self.abs,
                        (0 if (self.rel is None and self.abs is not None) else (1e-6 if self.rel is None else self.rel)) * _np.abs(b))))
        if isinstance(x, (list, tuple)):
            return isinstance(other, (list, tuple)) and len(other) == len(x) and _bi.all(self._one(a, b) for a, b in zip(other, x))
        return self._one(other, x)

    def __repr__(self):
        return f"approx({self.x!r})"


def _parametrize(names, values):
    """@pytest.mark.parametrize("a, b", [(1, 2), (3, 4)]): run one test once per row of values."""
    keys = [k.strip() for k in names.split(",")] if isinstance(names, str) else list(names)

    def wrap(fn):
        fn._params = getattr(fn, "_params", []) + [(keys, list(values))]
        return fn
    return wrap


def _skip(reason=""):
    """@pytest.mark.skip(reason="..."): leave this test out."""
    def wrap(fn):
        fn._skip = reason or "skipped"
        return fn
    return wrap


def _skipif(cond, reason=""):
    """@pytest.mark.skipif(cond, reason="..."): leave this test out when cond is true."""
    def wrap(fn):
        if cond:
            fn._skip = reason or "skipped"
        return fn
    return wrap


def _xfail(reason="", raises=None):
    """@pytest.mark.xfail(reason="..."): a known failure. It doesn't break the run while it still fails."""
    def wrap(fn):
        fn._xfail = (reason or "expected to fail", raises)
        return fn
    if callable(reason):
        fn, reason = reason, ""
        return wrap(fn)
    return wrap


def _fixture(fn=None, **kw):
    """@pytest.fixture: a function that builds something tests need. A test that names it as an argument gets what it returns."""
    def wrap(f):
        def made(*a, **k):
            raise TypeError(f"Fixture '{f.__name__}' is handed to tests by name. Don't call it yourself: "
                            f"write def test_x({f.__name__}): and pytest passes it in.")
        made._fixture = f
        made.__name__ = f.__name__
        made.__wrapped__ = f
        made.__doc__ = f.__doc__
        return made
    return wrap(fn) if fn is not None else wrap


def _call_test(t):
    """Run one test function, once per parametrize row if it has any, handing fixtures in by name."""
    if getattr(t, "_skip", None):
        return
    rows = [{}]
    for keys, values in getattr(t, "_params", []):
        new = []
        for r in rows:
            for v in values:
                vals = v if len(keys) > 1 else (v,)
                if len(vals) != len(keys):
                    raise TypeError(f"parametrize gives {len(keys)} names but a row has {len(vals)} values: {v!r}")
                new.append({**r, **dict(zip(keys, vals))})
        rows = new
    code = getattr(t, "__code__", None)
    wanted = code.co_varnames[:code.co_argcount] if code else ()
    g = getattr(t, "__globals__", {})
    for r in rows:
        for name in wanted:
            if name not in r and getattr(g.get(name), "_fixture", None):
                r[name] = _guard(g[name]._fixture)
    xf = getattr(t, "_xfail", None)
    for r in rows:
        try:
            _guard(lambda: t(**r)) if r else _guard(t)
        except AssertionError as e:
            if xf:
                continue
            if r:
                raise AssertionError(f"with {', '.join(f'{k}={v!r}' for k, v in r.items())}{': ' + str(e) if str(e) else ''}")
            raise
        except Exception as e:
            if xf and (xf[1] is None or isinstance(e, xf[1])):
                continue
            raise


def _make_pytest():
    import types
    m = types.ModuleType("pytest")
    m.__doc__ = "A small stand-in for pytest: raises(), approx(), fixture and mark.parametrize / skip / skipif / xfail."
    m.raises = _Raises
    m.approx = _Approx
    m.fixture = _fixture
    m.mark = types.SimpleNamespace(parametrize=_parametrize, skip=_skip, skipif=_skipif, xfail=_xfail)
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


def _namespace(desk, day, n, tools, charging=None, importer_note="", event="", modules=None):
    allowed = {"math", "dataclasses", "typing"} | {t for t in tools.split(",") if t in TOOLS}
    hidden = set()
    if "toolkit" in allowed:
        allowed = (allowed - {"toolkit"}) | TOOLKIT
        hidden = {"time", "_strptime", "locale", "calendar", "_datetime", "_csv", "_json", "sre_compile", "sre_parse", "copyreg", "encodings"}
    real_import = _bi.__import__
    mods, built = modules if modules is not None else {}, {}
    proxies = {}

    def office_import(name, globals=None, locals=None, fromlist=(), level=0):
        root = name.split(".")[0]
        if root in mods:   # one of the player's own module files
            if root not in built:
                import types
                m = types.ModuleType(root)
                m.__dict__["__builtins__"] = bdict
                m.__file__ = root + ".py"
                built[root] = m
                exec(compile(mods[root], FILENAME, "exec"), m.__dict__)
            return built[root]
        if root not in allowed and root not in hidden:   # Python's own helpers (dates need time) may load what they need
            later = " (it opens at stage 4)" if root in TOOLKIT else importer_note
            raise ImportError(f"'{root}' isn't in your office yet{later}. "
                              f"You have: {', '.join(sorted(allowed))}.")
        if root == "pytest":
            return PYTEST
        if name in proxies:
            return proxies[name]
        return real_import(name, globals, locals, fromlist, level)

    bdict = dict(_bi.__dict__)
    if charging:
        for nm in CHARGED:
            bdict[nm] = charging(getattr(_bi, nm))
    bdict["__import__"] = office_import
    bdict.pop("input", None)
    bdict.pop("open", None)
    ns = {"__builtins__": bdict, "__name__": "__office__"}
    data, exp = _get(desk, day, n, event)
    data = _fresh(data)
    if "files" in data:   # this task's inbox is a folder of files: open() reads them
        data["files"] = dict(data["files"])
        bdict["open"] = _vopen(data["files"])
    if "numpy" in allowed:
        ns["np"] = np
    if "pandas" in allowed:
        import pandas as pd
        if "files" in data:   # pd.read_csv("name.csv") reads the office's files too
            pd = _PdFiles(pd, data["files"])
            proxies["pandas"] = pd
        ns["pd"] = pd
    if "matplotlib" in allowed:
        ns["plt"] = _plt()
    if "pytest" in allowed:
        ns["pytest"] = PYTEST
    ns.update(data)
    ns["__built__"] = built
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
        msg += "  (pandas opens at stage 5)"
    if isinstance(e, NameError) and ("'plt'" in msg or "'pytest'" in msg):
        msg += "  (matplotlib and tests open at stage 6)"
    if "ellipsis" in msg:
        msg += "  (there's still a ... in your script to fill in)"
    return msg


def run_day(desk, day, n, code, tools, want_events=True, event=""):
    """Run one desk's script on one day's inbox. Returns JSON."""
    st = {"t": 0}
    hist = {}
    walk = {}    # ticks a line spent on built-ins walking a list (sum, max, sorted, ...)
    events = []

    def add(ln, k, kind):
        st["t"] += k
        hist[ln] = hist.get(ln, 0) + k
        if kind == 1:
            walk[ln] = walk.get(ln, 0) + k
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

    def charge(args, f):
        if len(args) == 1:
            a = args[0]
            if not hasattr(a, "__len__"):
                a = list(a)
                args = (a,)
            try:
                k = len(a)
            except Exception:
                k = 0
            if k and f.f_code.co_filename == FILENAME:
                add(f.f_lineno, k, 1)
        return args

    def charging(fn):
        if isinstance(fn, type):   # list, tuple and set stay types: list[float] and isinstance(x, list) still work
            class Charged(type):
                def __call__(cls, *args, **kw):
                    return fn(*charge(args, sys._getframe(1)), **kw)

                def __instancecheck__(cls, obj):
                    return isinstance(obj, fn)

                def __subclasscheck__(cls, sub):
                    return issubclass(sub, fn)

                def __getitem__(cls, item):
                    return fn[item]

                def __repr__(cls):
                    return repr(fn)
            return Charged(fn.__name__, (), {"__doc__": fn.__doc__})

        def wrapped(*args, **kw):
            return fn(*charge(args, sys._getframe(1)), **kw)
        wrapped.__name__ = fn.__name__
        wrapped.__doc__ = fn.__doc__
        return wrapped

    if "matplotlib" in tools:
        _plt().close("all")
    code, mods = split_files(code)
    ns, exp = _namespace(desk, day, n, tools, charging, event=event, modules=mods)
    ns["__modules__"] = mods
    if event and not _event_hits(event, desk):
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
    res["walk"] = sorted([[k, v] for k, v in walk.items()])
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
    _VOL_ON[0] = slot not in ("lesson", "course")    # lessons and training always use the plain sample inbox
    try:
        return _scratch(desk, day, n, code, tools, fresh, slot, event)
    finally:
        _VOL_ON[0] = True


def _scratch(desk, day, n, code, tools, fresh=False, slot="pad", event=""):
    """Free console: runs code on today's inbox, keeps its variables, costs nothing.
    If the last line is an expression, its value is shown, like a notebook.
    Each slot (the scratchpad, the lesson) keeps its own variables."""
    import ast
    key = (desk, int(day), int(n), tools, event or "", vol_of(desk))
    box = _SCRATCH.setdefault(slot, {})
    code, mods = split_files(code)
    if mods:
        fresh = True
    if fresh or box.get("key") != key:
        ns, _ = _namespace(desk, day, n, tools, event=event or "", modules=mods)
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


# ---------------------------------------------------------------- editor help
# Autocomplete and signature help for the script editor. It looks names up in the task's own inbox
# (and Python's built-ins, numpy and pandas), and guesses the type of the script's own variables from
# how they were made, so `counts.` offers dictionary methods. Nothing here runs the player's code.
_ASSIST = {}
_KEYWORDS = ["and", "as", "assert", "break", "class", "continue", "def", "del", "elif", "else", "except",
             "False", "finally", "for", "from", "if", "import", "in", "is", "lambda", "None", "not", "or",
             "pass", "raise", "return", "True", "try", "while", "with", "yield"]
_NAME = re.compile(r"[A-Za-z_]\w*(?:\.[A-Za-z_]\w*)*$")


def _assist_ns(desk, day, n, tools):
    key = (desk, int(day), int(n), tools)
    if _ASSIST.get("key") != key:
        try:
            ns, _ = _namespace(desk, day, n, tools)
        except Exception:
            ns = {}
        if "numpy" in tools:
            ns.setdefault("np", np)
        if "pandas" in tools:
            try:
                import pandas as pd
                ns.setdefault("pd", pd)
            except Exception:
                pass
        _ASSIST.clear()
        _ASSIST.update(key=key, ns=ns)
    return _ASSIST["ns"]


def _guess(name, code, ns):
    """A stand-in object of the type the script most likely gave `name`."""
    pats = [(r"\{\s*\}|dict\(", {}), (r"\{[^}]*:", {}), (r"\{", set()), (r"set\(", set()), (r"\[", []), (r"list\(|sorted\(", []),
            (r"[\"']|str\(|f[\"']", ""), (r"np\.", np.zeros(1)), (r"pd\.DataFrame\(|pd\.read_", "DF"), (r"pd\.Series\(", "SR"),
            (r"\d+\.\d*|float\(", 0.0), (r"\d|int\(|len\(", 0)]
    for m in reversed(list(re.finditer(rf"(?m)^\s*{re.escape(name)}\s*=\s*(.+)$", code))):
        rhs = m.group(1)
        if re.match(r"[A-Za-z_][\w.]*$", rhs.strip()):
            obj = _resolve(rhs.strip(), code, ns, depth=1)
            if obj is not None:
                return obj
        for pat, obj in pats:
            if re.match(pat, rhs.strip()):
                if obj in ("DF", "SR"):
                    try:
                        import pandas as pd
                        return pd.DataFrame() if obj == "DF" else pd.Series(dtype=float)
                    except Exception:
                        return None
                return obj
    # loop variables: `for p in products:` makes p one item of products
    for m in reversed(list(re.finditer(rf"for\s+(?:[\w\s,]*,\s*)?{re.escape(name)}(?:\s*,[\w\s,]*)?\s+in\s+([A-Za-z_][\w.]*)", code))):
        src = _resolve(m.group(1), code, ns, depth=1)
        try:
            if isinstance(src, dict):
                return next(iter(src))
            return src[0] if len(src) else None
        except Exception:
            return None
    m = re.search(rf"(?m)^\s*def\s+{re.escape(name)}\s*\(", code)
    if m:
        return None
    return None


def _resolve(expr, code, ns, depth=0):
    parts = expr.split(".")
    root = parts[0]
    if root in ns:
        obj = ns[root]
    elif hasattr(_bi, root):
        obj = getattr(_bi, root)
    elif depth == 0:
        obj = _guess(root, code, ns)
    else:
        return None
    for p in parts[1:]:
        if obj is None:
            return None
        try:
            obj = getattr(obj, p)
        except Exception:
            return None
    return obj


def _sig_of(obj, name):
    import inspect
    doc = inspect.getdoc(obj) or ""
    sig = ""
    try:
        sig = name + str(inspect.signature(obj))
    except Exception:
        lines = []
        for ln in doc.splitlines():
            if re.match(rf"\s*{re.escape(name)}\(", ln):
                lines.append(ln.strip())
            elif lines or ln.strip():
                break
        sig = "\n".join(lines)
    if sig:
        sig = sig.replace("/, ", "").replace(", /", "").replace("(/)", "()")
        sig = re.sub(r": '[^']*'", "", sig).replace(" = ", "=")
        sig = re.sub(r"(?m)\s*->\s*[^\n]*$", "", sig)
    body = doc
    if sig and doc.startswith(name + "("):
        body = "\n".join(l for l in doc.splitlines() if not re.match(rf"\s*{re.escape(name)}\(", l))
    body = re.split(r"\n\s*[A-Z][A-Za-z ]+\n\s*-{3,}", body)[0]    # numpy-style docs: stop at "Parameters / ----"
    paras = [re.sub(r"\s+", " ", p.strip()) for p in re.split(r"\n\s*\n", body.strip()) if p.strip() and not p.strip().startswith("..")]
    text = " ".join(paras[:2])
    if len(text) > 420:
        text = text[:417].rsplit(" ", 1)[0] + "..."
    return sig, text


def assist(desk, day, n, tools, code, target, mode):
    """mode "attr": the members of `target` (a dotted name); "name": names starting with `target`;
    "sig": the signature and summary of the function `target`. Returns JSON."""
    try:
        ns = _assist_ns(desk, day, n, tools)
        if mode == "sig":
            if not _NAME.match(target):
                return json.dumps(None)
            obj = _resolve(target, code, ns)
            if obj is None or not callable(obj):
                m = re.search(rf"(?m)^\s*def\s+{re.escape(target)}\s*\(([^)]*)\)", code)
                return json.dumps({"sig": f"{target}({m.group(1)})", "doc": "Your own function."} if m else None)
            sig, doc = _sig_of(obj, target.split(".")[-1])
            return json.dumps({"sig": sig, "doc": doc})
        if mode == "attr":
            if not _NAME.match(target):
                return json.dumps([])
            obj = _resolve(target, code, ns)
            if obj is None:
                return json.dumps([])
            names = [a for a in dir(obj) if not a.startswith("_")]
            out = []
            for a in names[:400]:
                try:
                    v = getattr(obj, a)
                except Exception:
                    continue
                out.append({"t": a, "k": "f" if callable(v) else "v"})
            return json.dumps(out)
        # plain names: the inbox, the script's own names, built-ins and keywords
        own = set(re.findall(r"(?m)^\s*([A-Za-z_]\w*)\s*=(?!=)", code)) | set(re.findall(r"(?m)^\s*def\s+([A-Za-z_]\w*)", code))
        own |= set(re.findall(r"for\s+([A-Za-z_]\w*)", code)) | {x.strip() for m in re.findall(r"for\s+([\w\s,]+?)\s+in\b", code) for x in m.split(",")}
        pool = {}
        for k in ns:
            if not k.startswith("_"):
                pool[k] = "i"
        for k in own:
            pool.setdefault(k, "o")
        for k in dir(_bi):
            if not k.startswith("_") and not (k[0].isupper() and k.endswith(("Error", "Warning", "Exception"))):
                pool.setdefault(k, "b")
        for k in _KEYWORDS:
            pool.setdefault(k, "k")
        pre = target
        return json.dumps([{"t": k, "k": v} for k, v in sorted(pool.items(), key=lambda kv: (kv[1] not in "io", kv[0].lower())) if k.startswith(pre) and k != pre][:60])
    except Exception:
        return json.dumps(None if mode == "sig" else [])


# ---------------------------------------------------------------- "could be shorter" tips
# After a test, look over the player's script for long-hand patterns that a tool they've
# already been taught does in less code. Each pattern names the Reference section that
# teaches the shorter tool; the page only passes in the sections the player has opened,
# so a tip never points at something they haven't met. Tips are hints, never a penalty.
import ast as _ast


def _src(node, code):
    try:
        return _ast.get_source_segment(code, node) or ""
    except Exception:
        return ""


def _name(n):
    return n.id if isinstance(n, _ast.Name) else None


def _is_empty_list(v):
    return isinstance(v, _ast.List) and not v.elts or (isinstance(v, _ast.Call) and _name(v.func) == "list" and not v.args)


def _is_zero(v):
    return isinstance(v, _ast.Constant) and v.value in (0, 0.0) and not isinstance(v.value, bool)


def _is_empty_str(v):
    return isinstance(v, _ast.Constant) and v.value == ""


def _is_empty_dict(v):
    return isinstance(v, _ast.Dict) and not v.keys or (isinstance(v, _ast.Call) and _name(v.func) == "dict" and not v.args)


def _adds_to(stmt, var):
    """var += x  or  var = var + x  ->  x"""
    if isinstance(stmt, _ast.AugAssign) and isinstance(stmt.op, _ast.Add) and _name(stmt.target) == var:
        return stmt.value
    if (isinstance(stmt, _ast.Assign) and len(stmt.targets) == 1 and _name(stmt.targets[0]) == var
            and isinstance(stmt.value, _ast.BinOp) and isinstance(stmt.value.op, _ast.Add) and _name(stmt.value.left) == var):
        return stmt.value.right
    return None


def _uses(node, name):
    return any(isinstance(n, _ast.Name) and n.id == name for n in _ast.walk(node))


def _range_len(it):
    """range(len(xs)) -> 'xs'"""
    if (isinstance(it, _ast.Call) and _name(it.func) == "range" and len(it.args) == 1 and isinstance(it.args[0], _ast.Call)
            and _name(it.args[0].func) == "len" and len(it.args[0].args) == 1):
        return it.args[0].args[0]
    return None


def _only_indexes(body, i, seq_src, code):
    """Every use of i in body is seq[i]."""
    uses = 0
    ok = 0
    for stmt in body:
        for n in _ast.walk(stmt):
            if isinstance(n, _ast.Name) and n.id == i:
                uses += 1
            if isinstance(n, _ast.Subscript) and _name(n.slice) == i and _src(n.value, code) == seq_src and isinstance(n.ctx, _ast.Load):
                ok += 1
    return uses > 0 and uses == ok

# Toy versions of each tip, shown while the task's Efficient star is still to win, so a tip
# points the way without handing over the answer.
_GEN = {
    "npwhere": "a = np.array([55, 62, 40])\nnp.where(a < 60, 1.06, 1.03)",
    "vector": "a = np.array([100, 250, 80])\na * 1.1 + 5",
    "comp": "xs = [5, 3, 8, 3]\n[x * 2 for x in xs if x > 3]",
    "dictzip": "dict(zip([\"a\", \"b\"], [1, 2]))",
    "count": "[\"Life\", \"Funeral\", \"Life\"].count(\"Life\")",
    "masksum": "a = np.array([5, 70, 80, 3])\n(a > 60).sum()",
    "sum": "sum([5, 3, 8])",
    "sumgen": "xs = [5, 3, 8, 3]\nsum(x * 2 for x in xs if x > 3)",
    "maxmin": "max([5, 3, 8]), min([5, 3, 8])",
    "join": "\", \".join([\"Ann\", \"Ben\", \"Cara\"])",
    "direct": "for name in [\"Ann\", \"Ben\"]:\n    print(name)",
    "zip": "for name, age in zip([\"Ann\", \"Ben\"], [34, 51]):\n    print(name, age)",
    "iterrows": "df[\"net\"] = df[\"premium\"] - df[\"commission\"]",
    "ternary": "x = 7\n\"big\" if x > 5 else \"small\"",
    "boolret": "def is_big(x):\n    return x > 5",
    "dictget": "d = {\"Life\": 2}\nd[\"Funeral\"] = d.get(\"Funeral\", 0) + 1",
}


class _Vec(_ast.NodeTransformer):
    """arr[i] -> arr, a if c else b -> np.where(c, a, b), x (the loop name) -> the array."""
    def __init__(self, i, swap=None):
        self.i, self.swap = i, swap or {}
    def visit_Subscript(self, n):
        self.generic_visit(n)
        if _name(n.slice) == self.i and isinstance(n.value, _ast.Name):
            return _ast.Name(id=n.value.id, ctx=_ast.Load())
        return n
    def visit_Name(self, n):
        if n.id in self.swap:
            return _ast.Name(id=self.swap[n.id], ctx=_ast.Load())
        return n
    def visit_IfExp(self, n):
        self.generic_visit(n)
        return _ast.Call(func=_ast.Attribute(value=_ast.Name(id="np", ctx=_ast.Load()), attr="where", ctx=_ast.Load()),
                         args=[n.test, n.body, n.orelse], keywords=[])


def _vec_src(node, i, swap=None):
    import copy
    try:
        return _ast.unparse(_ast.fix_missing_locations(_Vec(i, swap).visit(copy.deepcopy(node))))
    except Exception:
        return ""


def _tip(out, node, key, title, msg, example, sec, end=None):
    out.append({"line": node.lineno, "end": end or getattr(node, "end_lineno", node.lineno), "key": key,
                "title": title, "msg": msg, "ex": example, "gen": _GEN.get(key, example), "sec": sec})


def _block(stmts, code, opened, out, arrays):
    for k, st in enumerate(stmts):
        prev = stmts[k - 1] if k else None
        init = None
        if isinstance(prev, _ast.Assign) and len(prev.targets) == 1 and _name(prev.targets[0]):
            init = (_name(prev.targets[0]), prev.value)

        if isinstance(st, _ast.For):
            body = st.body
            tgt = _src(st.target, code)
            it = _src(st.iter, code)
            seq = _range_len(st.iter)
            one = body[0] if len(body) == 1 else None

            # for i in range(len(arr)): out[i] = f(arr[i])   ->  whole-array maths
            if seq is not None and one is not None and isinstance(one, _ast.Assign) and len(one.targets) == 1 \
                    and isinstance(one.targets[0], _ast.Subscript) and _name(one.targets[0].slice) == _name(st.target) \
                    and "np" in opened and (_name(seq) in arrays or _name(one.targets[0].value) in arrays):
                cond = any(isinstance(n, _ast.IfExp) for n in _ast.walk(one.value))
                rhs = _vec_src(one.value, _name(st.target))
                ex = f"{_src(one.targets[0].value, code)} = {rhs}" if rhs and _name(st.target) not in rhs.split("(")[0].split() else ""
                if cond:
                    _tip(out, st, "npwhere", "One line with np.where",
                         "This loop works out each item on its own with an if inside. np.where makes the same choice for every item at once, for one tick.",
                         ex or "new = np.where(age < 60, premium * 1.06, premium * 1.03)", "np")
                else:
                    _tip(out, st, "vector", "Whole-array maths",
                         "This loop does the same sum to every item of an array. numpy does it to the whole array in one line.",
                         ex or "new = premium * 1.06", "np")
                continue

            # x = []  then  for v in xs: x.append(...)   ->  comprehension
            app = None
            cond = None
            if one is not None:
                inner = one
                if isinstance(one, _ast.If) and len(one.body) == 1 and not one.orelse:
                    cond, inner = one.test, one.body[0]
                if (isinstance(inner, _ast.Expr) and isinstance(inner.value, _ast.Call) and isinstance(inner.value.func, _ast.Attribute)
                        and inner.value.func.attr == "append" and len(inner.value.args) == 1):
                    app = (_name(inner.value.func.value), inner.value.args[0])
            if app and init and init[0] == app[0] and _is_empty_list(init[1]) and "comp" in opened:
                item = _src(app[1], code)
                ex = f"{app[0]} = [{item} for {tgt} in {it}" + (f" if {_src(cond, code)}" if cond is not None else "") + "]"
                if len(ex) > 90:
                    ex = f"{app[0]} = [... for {tgt} in {it}" + (" if ..." if cond is not None else "") + "]"
                _tip(out, prev, "comp", "A list comprehension",
                     "An empty list, then a loop that only appends to it" + (", with an if" if cond is not None else "") + ", is what a list comprehension writes in one line.",
                     ex, "comp", end=st.end_lineno)
                continue

            # d = {}  then  for k, v in zip(a, b): d[k] = v   ->  dict(zip(a, b))
            if (one is not None and isinstance(one, _ast.Assign) and init and _is_empty_dict(init[1]) and len(one.targets) == 1
                    and isinstance(one.targets[0], _ast.Subscript) and _name(one.targets[0].value) == init[0]
                    and isinstance(st.target, _ast.Tuple) and len(st.target.elts) == 2
                    and _src(one.targets[0].slice, code) == _src(st.target.elts[0], code) and _src(one.value, code) == _src(st.target.elts[1], code)
                    and isinstance(st.iter, _ast.Call) and _name(st.iter.func) == "zip" and "dict" in opened):
                _tip(out, prev, "dictzip", "dict(zip(...))",
                     "Pairing keys with values one at a time is what dict(zip(keys, values)) does in one go.",
                     f"{init[0]} = dict({it})", "dict", end=st.end_lineno)
                continue

            # total = 0  then  for v in xs: total += ...   ->  sum(...)
            if one is not None and init and _is_zero(init[1]):
                inner, cond = one, None
                if isinstance(one, _ast.If) and len(one.body) == 1 and not one.orelse:
                    cond, inner = one.test, one.body[0]
                add = _adds_to(inner, init[0])
                if add is not None:
                    var = init[0]
                    counting = isinstance(add, _ast.Constant) and add.value == 1
                    plain = _src(add, code) == tgt and cond is None
                    if counting and cond is not None and isinstance(cond, _ast.Compare) and len(cond.ops) == 1 \
                            and isinstance(cond.ops[0], _ast.Eq) and _src(cond.left, code) == tgt and "list" in opened and _name(st.iter) not in arrays:
                        _tip(out, prev, "count", "list.count",
                             "Counting how often one value turns up is what .count does.",
                             f"{var} = {it}.count({_src(cond.comparators[0], code)})", "list", end=st.end_lineno)
                    elif counting and cond is not None and _name(st.iter) in arrays and "mask" in opened:
                        _tip(out, prev, "masksum", "Count with a mask",
                             "A mask is True where the test holds, and True counts as 1, so .sum() of the mask counts the matches.",
                             f"{var} = ({_vec_src(cond, None, {tgt: it})}).sum()", "mask", end=st.end_lineno)
                    elif plain and "list" in opened:
                        _tip(out, prev, "sum", "sum()",
                             "Adding up every item in a loop is what sum() does.",
                             f"{var} = sum({it})" if _name(st.iter) not in arrays else f"{var} = {it}.sum()", "list", end=st.end_lineno)
                    elif "comp" in opened and _name(st.iter) not in arrays:
                        _tip(out, prev, "sumgen", "sum() over a comprehension",
                             "A running total in a loop" + (" with an if" if cond is not None else "") + " can be sum() over a comprehension.",
                             f"{var} = sum({_src(add, code)} for {tgt} in {it}" + (f" if {_src(cond, code)}" if cond is not None else "") + ")", "comp", end=st.end_lineno)
                    continue

            # best = xs[0]  then  for v in xs: if v > best: best = v   ->  max(xs)
            if (one is not None and init and isinstance(one, _ast.If) and len(one.body) == 1 and not one.orelse
                    and isinstance(one.test, _ast.Compare) and len(one.test.ops) == 1 and isinstance(one.test.ops[0], (_ast.Gt, _ast.Lt, _ast.GtE, _ast.LtE))
                    and _src(one.test.left, code) == tgt and _name(one.test.comparators[0]) == init[0]
                    and isinstance(one.body[0], _ast.Assign) and _name(one.body[0].targets[0]) == init[0] and _src(one.body[0].value, code) == tgt
                    and "list" in opened):
                f = "max" if isinstance(one.test.ops[0], (_ast.Gt, _ast.GtE)) else "min"
                _tip(out, prev, "maxmin", f"{f}()",
                     f"Keeping the {'biggest' if f == 'max' else 'smallest'} so far in a loop is what {f}() does.",
                     f"{init[0]} = {f}({it})" if _name(st.iter) not in arrays else f"{init[0]} = {it}.{f}()", "list", end=st.end_lineno)
                continue

            # s = ""  then  for w in ws: s += w + ", "   ->  ", ".join(ws)
            if one is not None and init and _is_empty_str(init[1]):
                add = _adds_to(one, init[0])
                if add is not None and "str" in opened:
                    _tip(out, prev, "join", "str.join",
                         "Gluing text together in a loop is what \", \".join(items) does, and it doesn't leave a stray comma at the end.",
                         f'{init[0]} = ", ".join({it})', "str", end=st.end_lineno)
                    continue

            # for i in range(len(xs)): ... only xs[i] ...   ->  for x in xs
            if seq is not None and isinstance(st.target, _ast.Name) and "loops" in opened and _name(seq) not in arrays:
                sq = _src(seq, code)
                if _only_indexes(body, st.target.id, sq, code):
                    _tip(out, st, "direct", "Loop over the items",
                         f"The loop only uses i to read {sq}[i]. Looping over the list itself gives you each item straight away.",
                         f"for x in {sq}:", "list", end=st.lineno)
                elif any(isinstance(n, _ast.Subscript) and _name(n.slice) == st.target.id for n in _ast.walk(st)):
                    _tip(out, st, "zip", "zip or enumerate",
                         "range(len(...)) with [i] everywhere reads better with zip (two lists side by side) or enumerate (the item and its position).",
                         "for name, age in zip(names, ages):", "loops", end=st.lineno)

            # pandas: for ... in df.iterrows()
            if isinstance(st.iter, _ast.Call) and isinstance(st.iter.func, _ast.Attribute) and st.iter.func.attr in ("iterrows", "itertuples") and "pd" in opened:
                _tip(out, st, "iterrows", "Work on whole columns",
                     "Going through a DataFrame row by row is slow and long. Columns do maths, masks and np.where all at once.",
                     'df["net"] = df["premium"] - df["commission"]', "pd", end=st.lineno)

        # if c: x = a  else: x = b   ->  x = a if c else b
        if (isinstance(st, _ast.If) and len(st.body) == 1 and len(st.orelse) == 1 and isinstance(st.body[0], _ast.Assign)
                and isinstance(st.orelse[0], _ast.Assign) and len(st.body[0].targets) == 1 and len(st.orelse[0].targets) == 1
                and _src(st.body[0].targets[0], code) == _src(st.orelse[0].targets[0], code) and "comp" in opened):
            t = _src(st.body[0].targets[0], code)
            ex = f"{t} = {_src(st.body[0].value, code)} if {_src(st.test, code)} else {_src(st.orelse[0].value, code)}"
            _tip(out, st, "ternary", "A one-line if",
                 "An if and an else that only set the same name can be one line.", ex if len(ex) <= 90 else f"{t} = a if test else b", "comp")

        # if c: return True  else: return False   ->  return c
        if (isinstance(st, _ast.If) and len(st.body) == 1 and isinstance(st.body[0], _ast.Return)
                and isinstance(st.body[0].value, _ast.Constant) and isinstance(st.body[0].value.value, bool)):
            other = st.orelse[0] if len(st.orelse) == 1 else (stmts[k + 1] if k + 1 < len(stmts) and not st.orelse else None)
            if (isinstance(other, _ast.Return) and isinstance(other.value, _ast.Constant) and isinstance(other.value.value, bool)
                    and other.value.value != st.body[0].value.value and "func" in opened):
                c = _src(st.test, code)
                _tip(out, st, "boolret", "Return the test itself",
                     "A comparison is already True or False, so you can return it directly.",
                     f"return {c}" if st.body[0].value.value else f"return not ({c})", "func", end=getattr(other, "end_lineno", st.end_lineno))

        # if k in d: d[k] += 1  else: d[k] = 1   ->  d[k] = d.get(k, 0) + 1
        if (isinstance(st, _ast.If) and isinstance(st.test, _ast.Compare) and len(st.test.ops) == 1 and isinstance(st.test.ops[0], (_ast.In, _ast.NotIn))
                and len(st.body) == 1 and len(st.orelse) == 1 and "dict" in opened):
            d = _src(st.test.comparators[0], code)
            key = _src(st.test.left, code)
            sides = [st.body[0], st.orelse[0]]
            if all(isinstance(x, (_ast.Assign, _ast.AugAssign)) for x in sides) and all(
                    _src(x.targets[0] if isinstance(x, _ast.Assign) else x.target, code) == f"{d}[{key}]" for x in sides):
                _tip(out, st, "dictget", "dict.get with a default",
                     "Checking whether the key is there before adding one is what .get(key, 0) handles: it gives 0 when the key is missing.",
                     f"{d}[{key}] = {d}.get({key}, 0) + 1", "dict")

        for field in ("body", "orelse", "finalbody"):
            sub = getattr(st, field, None)
            if isinstance(sub, list) and sub and isinstance(sub[0], _ast.stmt):
                _block(sub, code, opened, out, arrays)
        for h in getattr(st, "handlers", []) or []:
            _block(h.body, code, opened, out, arrays)


def shorter(code, opened, arrays=()):
    """Tips for the script `code`. `opened`: Reference section ids the player has opened.
    `arrays`: inbox names that hold numpy arrays."""
    try:
        tree = _ast.parse(code)
    except Exception:
        return json.dumps([])
    opened = set(opened)
    arrays = set(arrays)
    out = []
    try:
        _block(tree.body, code, opened, out, arrays)
    except Exception:
        pass
    seen, keep = set(), []
    for t in sorted(out, key=lambda t: t["line"]):
        if (t["line"], t["key"]) in seen:
            continue
        seen.add((t["line"], t["key"]))
        keep.append(t)
    return json.dumps(keep[:4])


def shorter_for(desk, day, book, code, opened):
    """shorter(), with the names of this task's inbox that hold numpy arrays filled in."""
    try:
        inbox = make(desk, day, 30)[0]
        arrays = [k for k, v in inbox.items() if isinstance(v, np.ndarray)]
    except Exception:
        arrays = []
    return shorter(code, opened, arrays)


# ---------------------------------------------------------------- stage 4 extras: f-strings and sorting
LAST_LONG = ["van Wyk", "du Plessis", "van der Merwe", "de Villiers", "le Roux"]


def check_strs(ns, name, exp):
    """A list of names or codes, in the right order."""
    m = _missing(ns, name)
    if m:
        return False, m
    v, w = ns[name], exp[name]
    if isinstance(v, str) or not hasattr(v, "__len__"):
        return False, f"`{name}` should be a list of text, but it's a {type(v).__name__}."
    v = [str(x) for x in v]
    if len(v) != len(w):
        return False, f"`{name}` should have {num(len(w))} items, but it has {num(len(v))}."
    for i, (a, b) in enumerate(zip(v, w)):
        if a != b:
            return False, f"`{name}` item {i} should be {b!r}, but it's {a!r}." + (" The same items are there, in another order." if sorted(v) == sorted(w) else "")
    return True, f"`{name}`: all {num(len(w))} items in the right order."


CUSTOM["strs"] = check_strs


def _sort_key_parts(name):
    first, last = name.split(" ", 1)
    return (last.lower(), first.lower())


def _dense_toolkit(desk, rng, m, q):
    if desk == "fstrcodes":
        pol = [int(x) for x in rng.choice(np.arange(1, 1_000_000), m, replace=False)]
        old = np.round(rng.lognormal(np.log(450), 0.7, m) + 60, 2)
        chg = rng.choice([-0.05, 0.0, 0.04, 0.06, 0.08, 0.12, 0.15], m, p=[0.08, 0.12, 0.2, 0.25, 0.2, 0.1, 0.05])
        new = np.round(old * (1 + chg), 2)
        old, new = [float(x) for x in old], [float(x) for x in new]
        lines = [f"POL-{p:06d}  R{n:,.2f}  {(n - o) / o:+.1%}" for p, o, n in zip(pol, old, new)]
        return ({"policy_no": pol, "old": old, "new": new},
                {"notices": "\n".join(lines), "n_up": sum(1 for o, n in zip(old, new) if n > o)})
    if desk == "fstrtable":
        names = PRODUCTS + ["Credit life"]
        w = rng.dirichlet(np.ones(len(names)) * 3)
        prod = [names[int(i)] for i in rng.choice(len(names), m, p=w)]
        base = {nm: float(rng.uniform(0.04, 0.22)) for nm in names}
        lap = [bool(rng.random() < base[p]) for p in prod]
        cnt, lc = {}, {}
        for p, l in zip(prod, lap):
            cnt[p] = cnt.get(p, 0) + 1
            lc[p] = lc.get(p, 0) + (1 if l else 0)
        rows = [f"{'Product':<14}{'Policies':>10}{'Lapsed':>8}{'Rate':>8}"]
        for p in sorted(cnt):
            rows.append(f"{p:<14}{cnt[p]:>10,}{lc[p]:>8,}{lc[p] / cnt[p]:>8.1%}")
        n, l = len(prod), sum(lc.values())
        rows.append(f"{'All':<14}{n:>10,}{l:>8,}{l / n:>8.1%}")
        worst = max(sorted(cnt), key=lambda p: lc[p] / cnt[p])
        return {"product": prod, "lapsed": lap}, {"table": "\n".join(rows), "worst": worst}
    if desk == "sortkey":
        ids = [f"P{int(x):05d}" for x in rng.choice(np.arange(10_000, 100_000), m, replace=False)]
        late = [int(x) for x in rng.choice(np.arange(0, 121), m)]
        prem = [float(x) / 100 for x in rng.choice(np.arange(5_000, 2_000_000), m, replace=False)]
        rows = list(zip(ids, late, prem))
        queue = sorted(rows, key=lambda r: (r[1], r[2]), reverse=True)
        cheap = min([r for r in rows if r[1] > 30], key=lambda r: r[2])
        return ({"policy_ids": ids, "days_late": late, "premium": prem},
                {"queue": [r[0] for r in queue], "cheapest_late": cheap[0], "top_value": float(sum(r[2] for r in queue[:10]))})
    if desk == "sortbroker":
        w = rng.dirichlet(np.ones(len(BROKERS)) * 2)
        br = [BROKERS[int(i)] for i in rng.choice(len(BROKERS), m, p=w)]
        prem = [float(x) for x in np.round(rng.lognormal(np.log(3500), 0.8, m), 2)]
        tot = {}
        for b, p in zip(br, prem):
            tot[b] = tot.get(b, 0) + p
        league = sorted(tot.items(), key=lambda kv: kv[1], reverse=True)
        return ({"broker": br, "premium": prem},
                {"top3": [k for k, _ in league[:3]], "gap": float(league[0][1] - league[1][1]),
                 "quietest": min(tot.items(), key=lambda kv: kv[1])[0]})
    if desk == "sortnames":
        lasts = LAST + LAST_LONG
        names = [f"{FIRST[int(i)]} {lasts[int(j)]}" for i, j in zip(rng.integers(0, len(FIRST), m), rng.integers(0, len(lasts), m))]
        ordered = sorted(names, key=_sort_key_parts)
        index = [f"{nm.split(' ', 1)[1]}, {nm.split(' ', 1)[0]}" for nm in ordered]
        return {"clients": names}, {"ordered": ordered, "index": index}
    return None


# ---------------------------------------------------------------- stage 5 extras: pandas
PANDAS_DENSE = ("pdquery", "pdcut", "gbtransform", "pdconcat", "fillgroup", "crosstab", "rolling", "resample", "fundpeak")
BAND_EDGES = [0.0, 200.0, 500.0, 1000.0, 2500.0, float("inf")]
BAND_LABELS = ["under 200", "200 to 499", "500 to 999", "1000 to 2499", "2500 and up"]
CAUSES = ["Natural", "Illness", "Accident", "Other"]
BRANCHES = ["Sandton", "Durban", "Bellville", "Gqeberha", "Polokwane"]


def _unique_cents(x):
    """Round to cents, then nudge any repeats up a cent so every amount is different (no ties when sorting)."""
    x = np.round(np.asarray(x, dtype=float), 2)
    seen = set()
    for i, v in enumerate(x):
        c = int(round(v * 100))
        while c in seen:
            c += 1
        seen.add(c)
        x[i] = c / 100
    return x


def _dense_pandas(desk, rng, m, q):
    if desk not in PANDAS_DENSE:
        return None
    import pandas as pd
    today = TODAY0
    if desk == "pdquery":
        amt = _unique_cents(rng.lognormal(np.log(30_000), 1.0, m))
        df = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, m + 1)], "product": rng.choice(PRODUCTS, m),
                           "region": rng.choice(REGIONS, m), "amount": amt, "days_open": rng.integers(0, 181, m)})
        focus = [str(x) for x in rng.choice(PRODUCTS, 2, replace=False)]
        edge = rng.choice(m, min(m, 6), replace=False)        # some claims sit right on the 30 and 90 day edges
        df.loc[edge, "product"] = [focus[i % 2] for i in range(len(edge))]
        df.loc[edge, "days_open"] = [30, 90, 29, 91, 30, 90][:len(edge)]
        u = df[df["product"].isin(focus) & df["days_open"].between(30, 90)]
        return ({"claims": df, "focus": focus},
                {"n_urgent": int(len(u)), "urgent_total": float(u["amount"].sum()),
                 "urgent_ids": u.sort_values("amount", ascending=False)["claim_id"].tolist()})
    if desk == "pdcut":
        prem = np.round(rng.lognormal(np.log(650), 0.9, m), 2)
        prem[:5] = [200.0, 500.0, 1000.0, 2500.0, 199.99]   # some land exactly on an edge
        prem = prem[rng.permutation(m)]
        df = pd.DataFrame({"policy_id": _ids(m), "premium": prem})
        band = pd.cut(df["premium"], BAND_EDGES, labels=BAND_LABELS, right=False)
        counts = band.value_counts().reindex(BAND_LABELS).astype(float)
        return ({"policies": df, "edges": list(BAND_EDGES), "labels": list(BAND_LABELS)},
                {"band_counts": counts, "share_low": float(counts.iloc[:2].sum() / m)})
    if desk == "gbtransform":
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        prem = np.round(rng.lognormal(np.log(420), 0.6, m), 2)
        df = pd.DataFrame({"policy_id": _ids(m), "region": reg, "premium": prem})
        g = df.groupby("region")["premium"]
        share = df["premium"] / g.transform("sum")
        above = df["premium"] > g.transform("mean")
        return ({"policies": df},
                {"share": share.to_numpy(), "n_above_avg": int(above.sum()), "top_share": share.groupby(df["region"]).max()})
    if desk == "pdconcat":
        k = int(rng.integers(3, 6))
        brs = BRANCHES[:k]
        ids = _ids(m)
        branch = rng.choice(brs, m)
        prem = np.round(rng.lognormal(np.log(380), 0.6, m), 2)
        base = pd.DataFrame({"policy_id": ids, "branch": branch, "premium": prem})
        # files come in upload order: the first ones split the book, the last one also carries corrections
        moved = np.sort(rng.choice(m, max(2, m // 20), replace=False))
        later = base.iloc[moved].copy()
        later["branch"] = [str(rng.choice([b for b in brs if b != x])) for x in later["branch"]]
        later["premium"] = np.round(later["premium"] * rng.uniform(0.95, 1.1, len(later)), 2)
        nfiles = int(rng.integers(3, 5))
        part = rng.integers(0, nfiles, m)
        part[moved] = rng.integers(0, nfiles - 1, len(moved))   # a corrected policy first lands in an earlier file
        files = [base[part == i].reset_index(drop=True) for i in range(nfiles)]
        files[-1] = pd.concat([files[-1], later], ignore_index=True)
        allrows = pd.concat(files, ignore_index=True)
        last = allrows.drop_duplicates("policy_id", keep="last")
        return ({"uploads": files},
                {"n_rows": int(len(allrows)), "n_policies": int(len(last)),
                 "premium_by_branch": last.groupby("branch")["premium"].sum()})
    if desk == "fillgroup":
        prod = rng.choice(PRODUCTS, m, p=[0.4, 0.3, 0.2, 0.1])
        mid = {"Funeral": 52, "Life": 41, "Disability": 38, "Dread disease": 46}
        age = np.array([float(int(np.clip(rng.normal(mid[p], 9), 18, 85))) for p in prod])
        gap = rng.random(m) < 0.08
        gap[:4] = True
        for p in set(prod):                 # every product keeps at least one known age
            idx = np.flatnonzero(prod == p)
            if gap[idx].all():
                gap[idx[0]] = False
        age[gap] = np.nan
        df = pd.DataFrame({"policy_id": _ids(m), "product": prod, "age": age})
        filled = df["age"].fillna(df.groupby("product")["age"].transform("median"))
        return ({"policies": df},
                {"ages": filled.to_numpy(), "n_filled": int(gap.sum()), "mean_age": float(filled.mean())})
    if desk == "crosstab":
        reg = rng.choice(REGIONS, m, p=[0.36, 0.22, 0.2, 0.12, 0.1])
        mix = {r: rng.dirichlet([6, 4, 3, 1]) for r in REGIONS}
        cause = np.array([CAUSES[int(rng.choice(4, p=mix[r]))] for r in reg])
        cause[:4] = CAUSES   # every cause turns up at least once
        df = pd.DataFrame({"claim_id": [f"C{i:05d}" for i in range(1, m + 1)], "region": reg, "cause": cause})
        counts = pd.crosstab(df["region"], df["cause"]).astype(float)
        shares = pd.crosstab(df["region"], df["cause"], normalize="index")
        return {"claims": df}, {"counts": counts, "shares": shares, "accident_share": shares["Accident"]}
    if desk == "rolling":
        days = [today - _dt.timedelta(days=int(k)) for k in range(m - 1, -1, -1)]
        week = np.array([1.15, 1.1, 1.05, 1.0, 1.2, 0.6, 0.4])
        level = 2500 * np.exp(np.cumsum(rng.normal(0, 0.01, m)))
        prem = np.round(level * week[[d.weekday() for d in days]] * rng.uniform(0.7, 1.3, m), 2)
        df = pd.DataFrame({"date": [d.isoformat() for d in days], "premium": prem})
        tr = df["premium"].rolling(7).mean()
        ok = tr.notna()
        best = df.loc[tr.idxmax(), "date"]
        return ({"sales": df},
                {"trend": tr[ok].to_numpy(), "best_day": str(best), "n_above": int((df["premium"][ok] > tr[ok]).sum())})
    if desk == "resample":
        span = int(rng.integers(300, 560))
        start = today - _dt.timedelta(days=span)
        dts = [start + _dt.timedelta(days=int(k)) for k in rng.integers(0, span + 1, m)]
        amt = np.round(rng.lognormal(np.log(18_000), 0.9, m), 2)
        df = pd.DataFrame({"date": [d.isoformat() for d in dts], "amount": amt})
        s = df.assign(date=pd.to_datetime(df["date"])).set_index("date")["amount"].resample("MS").sum()
        return ({"payments": df},
                {"monthly": s.to_numpy(), "busiest_month": s.idxmax().strftime("%Y-%m"), "n_months": int(len(s))})
    if desk == "fundpeak":
        days = [today - _dt.timedelta(days=int(k)) for k in range(m - 1, -1, -1)]
        val = np.round(100 * np.exp(np.cumsum(rng.normal(0.0003, 0.011, m))), 4)
        df = pd.DataFrame({"date": [d.isoformat() for d in days], "unit_price": val})
        peak = df["unit_price"].cummax()
        dd = df["unit_price"] / peak - 1
        return ({"fund": df},
                {"peak": peak.to_numpy(), "drawdown": dd.to_numpy(), "worst_drawdown": float(dd.min()),
                 "worst_day": str(df.loc[dd.idxmin(), "date"])})
    return None


# ---------------------------------------------------------------- stage 6 extras: properties, dunders, dataclasses
OOP_DENSE = ("propclass", "dunders", "classfactory", "typed3", "dataclass1", "dataclass2", "dcfield", "testparam")
DC_RATES = {20: 1.1, 30: 1.6, 40: 2.9, 50: 5.6, 60: 10.8}


def quote_premium_spec(code, age, cover, smoker=False):
    band = min(max(int(age) // 10 * 10, 20), 60)
    return DC_RATES[band] * cover / 1000 * (1.25 if smoker else 1.0)


def _dense_oop(desk, rng, m, q):
    if desk not in OOP_DENSE:
        return None
    import pandas as pd
    if desk == "propclass":
        mp = np.round(rng.lognormal(np.log(350), 0.6, m), 2)
        sa = _sa(rng, m).astype(float)
        book = pd.DataFrame({"policy_id": _ids(m), "monthly_premium": mp, "sum_assured": sa})
        limit = float(rng.choice([6.0, 8.0, 10.0]))
        rate = mp * 12 / sa * 1000
        cases = [((450.0, 500000.0), [("prop", "annual", 5400.0), ("prop", "rate", 10.8)]),
                 ((100.0, 1200000.0), [("prop", "annual", 1200.0), ("prop", "rate", 1.0)]),
                 ((300.0, 360000.0), [("set", "monthly", 450.0), ("prop", "annual", 5400.0), ("prop", "rate", 15.0)]),
                 ((250.0, 100000.0), [("raises", "monthly", -10.0, "ValueError"), ("prop", "annual", 3000.0)])]
        return ({"book": book, "limit": limit},
                {"Policy": cases, "n_high": int((rate > limit).sum()), "total_annual": float((mp * 12).sum())})
    if desk == "dunders":
        k = max(2, m // 8)
        ids = [f"C{int(x):05d}" for x in rng.choice(np.arange(1, 100_000), m - k, replace=False)]
        amt = list(_unique_cents(rng.lognormal(np.log(20_000), 1.0, m - k)))
        resend = rng.choice(m - k, k)                    # the feed resends some claims, same id and amount
        ids += [ids[i] for i in resend]
        amt += [amt[i] for i in resend]
        order = rng.permutation(m)
        ids = [ids[i] for i in order]
        amt = [float(amt[i]) for i in order]
        top = int(np.argmax(amt))
        cases = [(("C00001", 1250.0), [("repr", "Claim('C00001', 1250.00)"), ("eq", ("C00001", 99.0), True), ("eq", ("C00002", 1250.0), False),
                                        ("lt", ("C00009", 2000.0), True), ("lt", ("C00009", 300.5), False)]),
                 (("C00042", 80000.5), [("repr", "Claim('C00042', 80000.50)"),
                                        ("setlen", [("C00042", 80000.5), ("C00007", 10.0), ("C00007", 10.0)], 2),
                                        ("max", [("C00007", 10.0), ("C00008", 90000.0)], "Claim('C00008', 90000.00)")])]
        return ({"claim_ids": ids, "amounts": amt},
                {"Claim": cases, "n_unique": len(set(ids)), "biggest": f"Claim('{ids[top]}', {amt[top]:.2f})"})
    if desk == "classfactory":
        lines, nl, tot = [], 0, 0.0
        for _ in range(m):
            pid = f"POL-{int(rng.integers(0, 1_000_000)):06d}"
            r = rng.random()
            if r < 0.04:
                pid = pid.replace("POL-", "POL")
            elif r < 0.07:
                pid = pid[:-1]
            elif r < 0.1:
                pid = "pol" + pid[3:]
            elif r < 0.13:
                pid = pid + str(int(rng.integers(0, 10)))
            elif r < 0.15:
                pid = "X" + pid
            prod = str(rng.choice(PRODUCTS))
            prem = float(np.round(rng.lognormal(np.log(320), 0.6), 2))
            lines.append(f"{pid};{prod};{prem:.2f}")
            if valid_policy_code(pid):
                nl += 1
                tot += prem
        cases = [({"via": "from_line", "args": ["POL-000123;Life;350.50"]},
                  [("attr", "policy_id", "POL-000123"), ("attr", "product", "Life"), ("attr", "premium", 350.5), ("kind", "from_line", "classmethod")]),
                 ({"via": "from_line", "args": ["POL-999999;Dread disease;1200"]}, [("attr", "product", "Dread disease"), ("attr", "premium", 1200.0)]),
                 (("POL-000001", "Funeral", 99.0), [("attr", "premium", 99.0), ("static", "valid_code", ["POL-123456"], True),
                                                    ("static", "valid_code", ["POL-12345"], False), ("static", "valid_code", ["pol-123456"], False),
                                                    ("static", "valid_code", ["POL123456"], False), ("kind", "valid_code", "staticmethod")])]
        return {"lines": lines}, {"Policy": cases, "n_loaded": nl, "total": tot}
    if desk == "typed3":
        codes_all = ["LIF", "FUN", "DIS", "DRD", "CRL", "EDU"]
        table = {c: float(np.round(rng.uniform(0.8, 6.0), 2)) for c in codes_all[:4]}
        codes = [str(c) for c in rng.choice(codes_all, m, p=[0.3, 0.25, 0.2, 0.15, 0.06, 0.04])]
        cover = [float(c) for c in _sa(rng, m)]
        tot = sum(table[c] * v / 1000 for c, v in zip(codes, cover) if c in table)
        cases = [([{"LIF": 1.6, "FUN": 4.0}, "LIF"], 1.6), ([{"LIF": 1.6, "FUN": 4.0}, "FUN"], 4.0),
                 ([{"LIF": 1.6}, "XYZ"], None), ([{}, "LIF"], None)]
        return ({"table": table, "codes": codes, "cover": cover},
                {"find_rate": cases, "n_missing": sum(c not in table for c in codes), "total_premium": float(tot)})
    if desk == "dataclass1":
        code = rng.choice(["LIF", "DIS", "FUN"], m)
        age = rng.integers(20, 70, m)
        cover = _sa(rng, m).astype(float)
        smoker = rng.random(m) < 0.2
        apps = pd.DataFrame({"code": code, "age": age, "cover": cover, "smoker": smoker})
        prem = np.array([quote_premium_spec(c, a, v, s) for c, a, v, s in zip(code, age, cover, smoker)])
        cases = [(("LIF", 35, 500000.0), [("dataclass", ["code", "age", "cover", "smoker"], False, False), ("attr", "smoker", False),
                                          ("call", "premium", [], 800.0), ("eq", ("LIF", 35, 500000.0), True),
                                          ("repr", "Quote(code='LIF', age=35, cover=500000.0, smoker=False)")]),
                 (("DIS", 62, 1000000.0, True), [("call", "premium", [], 13500.0), ("eq", ("DIS", 62, 1000000.0), False)]),
                 (("FUN", 19, 50000.0), [("call", "premium", [], 55.0)])]
        return ({"applications": apps, "rates": dict(DC_RATES)},
                {"Quote": cases, "total_premium": float(prem.sum()), "n_over": int((prem > 1000).sum())})
    if desk == "dataclass2":
        cuts = [18, 30, 40, 50, 60, 66]
        bands = [(cuts[i], cuts[i + 1], float(np.round(rng.uniform(0.8, 12.0), 2))) for i in range(len(cuts) - 1)]
        drop = int(rng.integers(1, len(bands) - 1))      # one band is missing from today's table
        bands = [b for i, b in enumerate(bands) if i != drop]
        bands = [bands[i] for i in rng.permutation(len(bands))]
        ages = [int(a) for a in rng.integers(16, 72, m)]
        cov = [next((b[2] for b in bands if b[0] <= a < b[1]), None) for a in ages]
        cases = [((20, 30, 1.1), [("dataclass", ["lo", "hi", "rate"], True, True), ("call", "covers", [20], True), ("call", "covers", [30], False),
                                  ("call", "covers", [29], True), ("lt", (30, 40, 0.5), True), ("raises", "rate", 2.0, "FrozenInstanceError")]),
                 ((40, 50, 2.9), [("lt", (40, 60, 1.0), True), ("lt", (20, 30, 9.0), False), ("call", "covers", [55], False)])]
        return ({"bands": bands, "ages": ages},
                {"Band": cases, "n_uncovered": sum(c is None for c in cov), "total_rate": float(sum(c for c in cov if c is not None))})
    if desk == "dcfield":
        k = max(3, m // 6)
        ids = [f"C{int(x):05d}" for x in rng.choice(np.arange(1, 100_000), k, replace=False)]
        pay_ids = [str(x) for x in rng.choice(ids, m)]
        pay_amt = [float(x) for x in np.round(rng.lognormal(np.log(4000), 0.9, m), 2)]
        tot = {}
        for c, a in zip(pay_ids, pay_amt):
            tot[c] = tot.get(c, 0.0) + a
        best = max(tot, key=lambda c: (tot[c], c))
        cases = [(("C00001",), [("dataclass", ["claim_id", "payments"], False, False), ("attr", "payments", []), ("call", "total", [], 0.0),
                                ("call", "add", [500.0], None), ("call", "add", [250.5], None), ("call", "total", [], 750.5)]),
                 (("C00002",), [("attr", "payments", []), ("call", "total", [], 0.0)]),
                 (("C00003", [100.0, 50.0]), [("call", "total", [], 150.0)]),
                 (("",), [("init_raises", "ValueError")])]
        return ({"pay_ids": pay_ids, "pay_amounts": pay_amt},
                {"ClaimFile": cases, "n_files": len(tot), "biggest_file": best})
    if desk == "testparam":
        k = int(rng.integers(0, len(COMMISSION_MUTANTS)))
        return ({"commission": COMMISSION_MUTANTS[k][1]}, {"today_bug": COMMISSION_MUTANTS[k][0], "target": "commission"})
    return None


def valid_policy_code(code):
    import re as _re
    return bool(_re.fullmatch(r"POL-\d{6}", code))


def _obj_args(a):
    return a if isinstance(a, (tuple, list)) else (a,)


def check_obj(ns, name, exp):
    """A class tried on made-up records: properties, dunder methods, class and static methods, dataclasses."""
    import dataclasses
    m = _missing(ns, name)
    if m:
        return False, m
    C = ns[name]
    if not isinstance(C, type):
        return False, f"`{name}` should be a class (made with `class {name}:`), but it's a {type(C).__name__}."
    n_ops = 0
    for args, ops in exp[name]:
        if isinstance(args, dict):
            make = f"{name}.{args['via']}({', '.join(_short(a) for a in args['args'])})"
            maker = getattr(C, args["via"], None)
            if not callable(maker):
                return False, f"`{name}` has no `{args['via']}`."
            margs = args["args"]
        else:
            make = f"{name}({', '.join(_short(a) for a in args)})"
            maker, margs = C, list(args)
        if ops and ops[0][0] == "init_raises":
            want = ops[0][1]
            try:
                _guard(maker, *margs)
            except OutOfTicks:
                return False, f"`{make}` ran too long."
            except Exception as e:
                if type(e).__name__ != want:
                    return False, f"`{make}` should raise {want}, but it raised {type(e).__name__}: {e}."
                n_ops += 1
                continue
            return False, f"`{make}` should raise {want}, but it made a {name} without complaint."
        try:
            obj = _guard(maker, *margs)
        except OutOfTicks:
            return False, f"`{make}` ran too long."
        except Exception as e:
            return False, f"`{make}` failed: {type(e).__name__}: {e}."
        if not isinstance(obj, C):
            return False, f"`{make}` should give back a {name}, but it gave {_fmt(obj)}."
        for op in ops:
            n_ops += 1
            kind = op[0]
            try:
                if kind == "dataclass":
                    fields, frozen, order = op[1], op[2], op[3]
                    if not dataclasses.is_dataclass(C):
                        return False, f"`{name}` works like a class, but it should be a dataclass: put `@dataclass` on the line above `class {name}`."
                    got = [f.name for f in dataclasses.fields(C)]
                    if got != fields:
                        return False, f"`{name}`'s fields should be {', '.join(fields)}, in that order, but they are {', '.join(got) or 'none'}."
                    params = getattr(C, "__dataclass_params__", None)
                    if frozen and not getattr(params, "frozen", False):
                        return False, f"`{name}` should be frozen, so nobody can change a band after it's made: `@dataclass(frozen=True, ...)`."
                    if order and not getattr(params, "order", False):
                        return False, f"`{name}` should sort by its fields: add `order=True` to `@dataclass(...)`."
                elif kind == "prop":
                    if not isinstance(getattr(C, op[1], None), property):
                        return False, f"`{name}.{op[1]}` should be a property: put `@property` above `def {op[1]}(self):`, so it's read as `p.{op[1]}` with no brackets."
                    got = _guard(lambda: getattr(obj, op[1]))
                    if not _same(got, op[2]):
                        return False, f"`{make}.{op[1]}` gave {_fmt(got)}, but it should be {_fmt(op[2])}."
                elif kind == "attr":
                    if not hasattr(obj, op[1]):
                        return False, f"`{make}` has no `{op[1]}`."
                    got = getattr(obj, op[1])
                    ok = got == op[2] if isinstance(op[2], list) else _same(got, op[2])
                    if not ok:
                        return False, f"`{make}.{op[1]}` is {_fmt(got)}, but it should be {op[2]!r}."
                elif kind == "set":
                    _guard(lambda: setattr(obj, op[1], op[2]))
                    make = f"{make} (after .{op[1]} = {_short(op[2])})"
                elif kind == "raises":
                    try:
                        _guard(lambda: setattr(obj, op[1], op[2]))
                    except OutOfTicks:
                        raise
                    except Exception as e:
                        if type(e).__name__ != op[3]:
                            return False, f"`{make}.{op[1]} = {_short(op[2])}` should raise {op[3]}, but it raised {type(e).__name__}: {e}."
                        continue
                    return False, f"`{make}.{op[1]} = {_short(op[2])}` should raise {op[3]}, but it went through."
                elif kind == "call":
                    fn = getattr(obj, op[1], None)
                    if not callable(fn):
                        return False, f"`{name}` has no method `{op[1]}`."
                    got = _guard(fn, *op[2])
                    call = f"{make}.{op[1]}({', '.join(_short(a) for a in op[2])})"
                    if op[3] is None:
                        continue
                    if not _same(got, op[3]):
                        return False, f"`{call}` gave {_fmt(got)}, but it should be {op[3]!r}." if isinstance(op[3], bool) else f"`{call}` gave {_fmt(got)}, but it should be {_fmt(op[3])}."
                elif kind == "static":
                    fn = getattr(C, op[1], None)
                    if not callable(fn):
                        return False, f"`{name}` has no `{op[1]}`."
                    got = _guard(fn, *op[2])
                    if not _same(got, op[3]):
                        return False, f"`{name}.{op[1]}({', '.join(_short(a) for a in op[2])})` gave {_fmt(got)}, but it should be {op[3]!r}."
                elif kind == "kind":
                    raw = C.__dict__.get(op[1])
                    want = {"classmethod": classmethod, "staticmethod": staticmethod}[op[2]]
                    if not isinstance(raw, want):
                        return False, f"`{name}.{op[1]}` works, but it should be a {op[2]}: put `@{op[2]}` on the line above its `def`."
                elif kind == "repr":
                    got = _guard(lambda: repr(obj))
                    if got != op[1]:
                        return False, f"`repr({make})` gave {got!r}, but it should be {op[1]!r}."
                elif kind == "eq":
                    other = _guard(C, *op[1])
                    got = _guard(lambda: obj == other)
                    if bool(got) != op[2]:
                        return False, f"`{make} == {name}({', '.join(_short(a) for a in op[1])})` gave {got!r}, but it should be {op[2]!r}."
                elif kind == "lt":
                    other = _guard(C, *op[1])
                    got = _guard(lambda: obj < other)
                    if bool(got) != op[2]:
                        return False, f"`{make} < {name}({', '.join(_short(a) for a in op[1])})` gave {got!r}, but it should be {op[2]!r}."
                elif kind == "setlen":
                    objs = [_guard(C, *a) for a in op[1]]
                    got = _guard(lambda: len(set(objs)))
                    if got != op[2]:
                        return False, f"A set of {len(objs)} claims where two share an id should hold {op[2]}, but it held {got}. A set needs `__hash__` as well as `__eq__`."
                elif kind == "max":
                    objs = [obj] + [_guard(C, *a) for a in op[1]]
                    got = _guard(lambda: repr(max(objs)))
                    if got != op[2]:
                        return False, f"`max()` of {len(objs)} claims gave {got}, but it should be {op[2]}."
            except OutOfTicks:
                return False, f"`{make}` ran too long."
            except TypeError as e:
                return False, f"Trying `{make}` with `{kind}` failed: TypeError: {e}."
            except Exception as e:
                return False, f"Trying `{make}` failed: {type(e).__name__}: {e}."
    return True, f"`{name}` passes all {n_ops} checks on {len(exp[name])} test records."


def check_typedopt(ns, name, exp):
    """A typed function that may give back None: the return hint has to say so."""
    ok, msg = check_typed(ns, name, exp)
    if not ok:
        return ok, msg
    ret = ns[name].__annotations__.get("return")
    if "None" not in str(ret) and "Optional" not in str(ret):
        return False, f"`{name}` works, but it can give back None, and its return hint doesn't say so. Write `-> float | None`."
    return True, f"`{name}` works, is fully hinted (None included) and has a docstring."


CUSTOM["obj"] = check_obj
CUSTOM["typedopt"] = check_typedopt


# ---- stage 7 top-up: simulation and statistics
SIM_DENSE = ("simmix", "nbcounts", "propci", "mlefit", "permtest", "varback", "corrcoef", "regress", "corrsim")
CLAIM_TYPES = ["Theft", "Fire", "Water", "Storm", "Liability"]
LINES5 = ["Motor", "Home", "Crop", "Travel", "Liability"]


def binom_tail(k, n, p):
    """P(X >= k) for X ~ Binomial(n, p)."""
    import math
    return float(sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1)))


def _dense_sim(desk, rng, m, q):
    if desk not in SIM_DENSE:
        return None
    from statistics import NormalDist
    if desk == "simmix":
        probs = np.round(rng.dirichlet(np.full(5, 3.0)) * 0.95 + 0.01, 3)
        probs[-1] = np.round(1 - probs[:-1].sum(), 3)
        mean_size = np.round(rng.uniform(4_000, 60_000, 5), -2)
        seed = int(rng.integers(1000, 10_000))
        r = np.random.default_rng(seed)
        kind = r.choice(5, m, p=probs)
        size = r.exponential(1.0, m) * mean_size[kind]
        nb = np.bincount(kind, minlength=5).astype(float)
        cb = np.bincount(kind, weights=size, minlength=5)
        return ({"types": list(CLAIM_TYPES), "probs": probs, "mean_size": mean_size, "seed": seed, "n_claims": m},
                {"n_by_type": nb, "cost_by_type": cb, "top_type": CLAIM_TYPES[int(cb.argmax())]})
    if desk == "nbcounts":
        lam = float(np.round(rng.uniform(15, 40), 1))
        rr = float(rng.choice([2.0, 3.0, 5.0, 8.0]))
        p = rr / (rr + lam)                      # same mean as the Poisson: r(1 - p)/p = lam
        thr = int(np.ceil(lam * rng.uniform(1.3, 1.7)))
        seed = int(rng.integers(1000, 10_000))
        sims = 10_000
        r = np.random.default_rng(seed)
        nb = r.negative_binomial(rr, p, sims)
        po = r.poisson(lam, sims)
        return ({"r": rr, "p": p, "lam": lam, "threshold": thr, "seed": seed, "sims": sims},
                {"mean_nb": float(nb.mean()), "var_nb": float(nb.var(ddof=1)),
                 "p_over_nb": float((nb > thr).mean()), "p_over_po": float((po > thr).mean())})
    if desk == "propci":
        rate = rng.uniform(0.04, 0.2)
        lapsed = (rng.random(m) < rate).astype(np.int64)
        if lapsed.sum() == 0:
            lapsed[0] = 1
        margin = float(rng.choice([0.005, 0.01, 0.02]))
        ph = lapsed.mean()
        se = np.sqrt(ph * (1 - ph) / m)
        z = NormalDist().inv_cdf(0.975)
        return ({"lapsed": lapsed, "margin": margin},
                {"p_hat": float(ph), "se": float(se), "ci_low": float(ph - z * se), "ci_high": float(ph + z * se),
                 "n_needed": int(np.ceil(z ** 2 * ph * (1 - ph) / margin ** 2))})
    if desk == "mlefit":
        if rng.random() < 0.5:
            x = rng.lognormal(np.log(rng.uniform(8_000, 25_000)), rng.uniform(0.6, 1.2), m)
        else:
            x = rng.exponential(rng.uniform(8_000, 25_000), m)
        x = np.round(np.maximum(x, 1.0), 2)
        lx = np.log(x)
        mu, sg = lx.mean(), lx.std()
        rate = 1 / x.mean()
        ll_ln = float((-lx - np.log(sg) - 0.5 * np.log(2 * np.pi) - (lx - mu) ** 2 / (2 * sg ** 2)).sum())
        ll_ex = float(m * np.log(rate) - rate * x.sum())
        a_ln, a_ex = 4 - 2 * ll_ln, 2 - 2 * ll_ex
        return ({"claims": x},
                {"mu": float(mu), "sigma": float(sg), "rate": float(rate), "aic_lognormal": a_ln, "aic_exponential": a_ex,
                 "best": "lognormal" if a_ln < a_ex else "exponential"})
    if desk == "permtest":
        k = max(30, min(m // 2, 300))
        base = rng.uniform(20, 40)
        eff = 0.0 if rng.random() < 0.5 else rng.uniform(0.12, 0.25) * base
        old = np.round(rng.gamma(4.0, base / 4, k), 1)
        new = np.round(rng.gamma(4.0, (base - eff) / 4, k), 1)
        seed = int(rng.integers(1000, 10_000))
        sims = 2000
        diff = new.mean() - old.mean()
        pooled = np.concatenate([old, new])
        idx = np.random.default_rng(seed).random((sims, 2 * k)).argsort(axis=1)
        sh = pooled[idx]
        d = sh[:, k:].mean(axis=1) - sh[:, :k].mean(axis=1)
        p = float((np.abs(d) >= abs(diff)).mean())
        return ({"old": old, "new": new, "seed": seed, "sims": sims},
                {"diff": float(diff), "sim_diffs": d, "p_value": p, "verdict": "real" if p < 0.05 else "chance"})
    if desk == "varback":
        n = 250
        sd = np.round(rng.uniform(1.0, 3.0, n), 2)          # the model's daily standard deviation, R million
        var99 = np.round(2.326 * sd, 3)
        f = float(rng.choice([1.0, 1.0, 1.1, 1.2, 1.35]))
        loss = np.round(rng.normal(0, sd * f), 3)
        k = int((loss > var99).sum())
        zone = "green" if k <= 4 else ("amber" if k <= 9 else "red")
        return ({"loss": loss, "var99": var99},
                {"n_exceptions": k, "expected": 2.5, "p_value": binom_tail(k, n, 0.01), "zone": zone})
    if desk == "corrcoef":
        months = 60
        common = rng.normal(0, 1, months)
        load = rng.choice([0.0, 0.3, 0.6], 5)
        load[rng.choice(5, 2, replace=False)] = [0.9, 0.85]
        base = rng.uniform(200, 900, 5)
        raw = load * common[:, None] + np.sqrt(1 - load ** 2) * rng.normal(0, 1, (months, 5))
        data = np.round(base * (1 + 0.15 * raw), 1)
        import pandas as pd
        df = pd.DataFrame(data, columns=LINES5)
        c = np.corrcoef(data.T)
        iu = np.triu_indices(5, 1)
        j = int(c[iu].argmax())
        a, b = iu[0][j], iu[1][j]
        return ({"monthly": df}, {"corr": c, "top_pair": f"{LINES5[a]} & {LINES5[b]}", "n_strong": int((c[iu] > 0.5).sum())})
    if desk == "regress":
        import pandas as pd
        age = rng.integers(18, 75, m).astype(float)
        value = np.round(rng.lognormal(np.log(250), 0.5, m), 1)
        km = np.round(rng.uniform(5, 40, m), 1)
        b = np.array([rng.uniform(2000, 4000), -rng.uniform(15, 35), rng.uniform(4, 9), rng.uniform(40, 90)])
        cost = np.round(b[0] + b[1] * age + b[2] * value + b[3] * km + rng.normal(0, 900, m), 2)
        new = {"age": float(rng.integers(19, 30)), "value": float(np.round(rng.uniform(150, 450), -1)), "km": float(rng.integers(10, 35))}
        X = np.column_stack([np.ones(m), age, value, km])
        coef = np.linalg.lstsq(X, cost, rcond=None)[0]
        res = cost - X @ coef
        r2 = 1 - (res ** 2).sum() / ((cost - cost.mean()) ** 2).sum()
        quote = coef @ np.array([1.0, new["age"], new["value"], new["km"]])
        return ({"policies": pd.DataFrame({"age": age, "car_value": value, "km": km, "claim_cost": cost}), "new_driver": new},
                {"coef": coef, "r2": float(r2), "quote": float(quote)})
    if desk == "corrsim":
        rho = float(rng.choice([0.0, 0.25, 0.5, 0.75]))
        mu_a, s_a = float(np.round(np.log(rng.uniform(20, 60)), 3)), float(np.round(rng.uniform(0.3, 0.6), 2))
        mu_b, s_b = float(np.round(np.log(rng.uniform(10, 40)), 3)), float(np.round(rng.uniform(0.4, 0.8), 2))
        seed = int(rng.integers(1000, 10_000))
        sims = 20_000
        L = np.linalg.cholesky(np.array([[1.0, rho], [rho, 1.0]]))
        z = np.random.default_rng(seed).standard_normal((sims, 2)) @ L.T
        a = np.exp(mu_a + s_a * z[:, 0])
        b = np.exp(mu_b + s_b * z[:, 1])
        va, vb, vt = (float(np.quantile(v, 0.995)) for v in (a, b, a + b))
        return ({"rho": rho, "mu_a": mu_a, "sigma_a": s_a, "mu_b": mu_b, "sigma_b": s_b, "seed": seed, "sims": sims},
                {"realised_corr": float(np.corrcoef(z[:, 0], z[:, 1])[0, 1]), "var_a": va, "var_b": vb, "var_total": vt,
                 "benefit": va + vb - vt})


def check_prob(ns, name, exp):
    """A small probability: compared by its relative size, so 1e-9 and 7e-9 don't count as the same."""
    exp = exp[name]
    ok, msg = check_num(ns, name, exp)
    if not ok:
        return ok, msg
    f = float(np.asarray(ns[name]).reshape(-1)[0])
    if abs(f - float(exp)) <= 1e-12 + 1e-6 * abs(float(exp)):
        return True, msg
    return False, f"`{name}` came out as {_fmt(f)}, which is close to the books but not the same: check where the sum starts and stops."


CUSTOM["prob"] = check_prob
