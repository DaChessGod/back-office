"""Reference scripts for every desk: a slow loop version and a fast one."""
LOOP = {
"billing": """total = 0
for p in premiums:
    total = total + p
""",
"underwriting": """accept = []
for i in range(len(age)):
    ok = True
    if age[i] > 65:
        ok = False
    if smoker[i] and sum_assured[i] > 2_000_000:
        ok = False
    if sum_assured[i] > 8_000_000:
        ok = False
    accept.append(ok)
""",
"claims": """pay = []
total_paid = 0
for i in range(len(claim_amount)):
    ok = months_in_force[i] >= 6 and claim_amount[i] <= sum_assured[i]
    pay.append(ok)
    if ok:
        total_paid = total_paid + claim_amount[i]
""",
"valuation": """expected_claims = 0
for i in range(len(age)):
    expected_claims = expected_claims + qx[age[i]] * sum_assured[i]
""",
"quotes": """p10 = []
for a in age:
    p = 1.0
    for k in range(10):
        p = p * (1 - qx[a + k])
    p10.append(p)
""",
"reports": """totals = {}
for i in range(len(policies)):
    r = policies["region"].iloc[i]
    totals[r] = totals.get(r, 0) + policies["premium"].iloc[i]
premium_by_region = totals
top_region = max(totals, key=totals.get)
""",
"experience": """died = {}
expd = {}
tot_d = 0
tot_e = 0
for i in range(len(policies)):
    a = policies["age"].iloc[i]
    b = a // 10 * 10
    e = policies["exposure"].iloc[i] * table["qx"].iloc[a]
    died[b] = died.get(b, 0) + policies["died"].iloc[i]
    expd[b] = expd.get(b, 0) + e
    tot_d = tot_d + policies["died"].iloc[i]
    tot_e = tot_e + e
ae = {b: died[b] / expd[b] for b in died}
overall_ae = tot_d / tot_e
""",
"cleanup": """seen = set()
n_clean = 0
smoker_sa = 0
years = []
for i in range(len(raw)):
    row = tuple(raw.iloc[i])
    if row in seen:
        continue
    seen.add(row)
    d = row[1]
    if d is None or d == "":
        continue
    n_clean = n_clean + 1
    sa = float(row[2].replace("R", "").replace(" ", ""))
    if row[3].upper().startswith("Y"):
        smoker_sa = smoker_sa + sa
    years.append(int(d[:4]) if "-" in d else int(d[-4:]))
mean_birth_year = sum(years) / len(years)
""",
"risk": """rng = np.random.default_rng(seed)
died = rng.random((sims, len(age))) < qx[age]
claims = []
for s in range(sims):
    t = 0
    for i in range(len(age)):
        if died[s, i]:
            t = t + sum_assured[i]
    claims.append(t)
claims = np.array(claims)
var995 = np.quantile(claims, 0.995)
""",
}

FAST = {
"billing": "total = np.sum(premiums)\n",
"underwriting": """too_old = age > 65
risky_smoker = smoker & (sum_assured > 2_000_000)
too_big = sum_assured > 8_000_000
accept = ~too_old & ~risky_smoker & ~too_big
""",
"claims": """pay = (months_in_force >= 6) & (claim_amount <= sum_assured)
total_paid = claim_amount[pay].sum()
""",
"valuation": "expected_claims = (qx[age] * sum_assured).sum()\n",
"quotes": """ages = age[:, None] + np.arange(10)
p10 = (1 - qx[ages]).prod(axis=1)
""",
"reports": """premium_by_region = policies.groupby("region")["premium"].sum()
top_region = premium_by_region.idxmax()
""",
"experience": """df = policies.merge(table, on="age")
df["expected"] = df["exposure"] * df["qx"]
df["band"] = df["age"] // 10 * 10
g = df.groupby("band")[["died", "expected"]].sum()
ae = g["died"] / g["expected"]
overall_ae = df["died"].sum() / df["expected"].sum()
""",
"cleanup": """df = raw.drop_duplicates()
df = df[df["birth_date"].fillna("") != ""]
sa = df["sum_assured"].str.replace("R", "").str.replace(" ", "").astype(float)
is_smoker = df["smoker"].str.upper().str.startswith("Y")
n_clean = len(df)
smoker_sa = sa[is_smoker].sum()
mean_birth_year = df["birth_date"].str.extract(r"(\\d{4})")[0].astype(int).mean()
""",
"risk": """rng = np.random.default_rng(seed)
died = rng.random((sims, len(age))) < qx[age]
claims = (died * sum_assured).sum(axis=1)
var995 = np.quantile(claims, 0.995)
""",
}

WRONG = {
"billing": "total = np.sum(premiums) * 1.01\n",
"underwriting": "accept = age <= 65\n",
"claims": "pay = claim_amount <= sum_assured\ntotal_paid = claim_amount[pay].sum()\n",
"valuation": "expected_claims = qx[age].sum() * sum_assured.mean() * 1.1\n",
"quotes": "p10 = (1 - qx[age]) ** 10\n",
"reports": "premium_by_region = policies.groupby('region')['premium'].mean()\ntop_region = premium_by_region.idxmax()\n",
"experience": "df = policies.merge(table, on='age')\nae = df.groupby(df['age'] // 10 * 10)['died'].sum()\noverall_ae = 1.0\n",
"cleanup": "n_clean = len(raw)\nsmoker_sa = 0\nmean_birth_year = 1970\n",
"risk": "rng = np.random.default_rng(1)\ndied = rng.random((sims, len(age))) < qx[age]\nclaims = (died * sum_assured).sum(axis=1)\nvar995 = np.quantile(claims, 0.995)\n",
}

# ---------------------------------------------------------------- tasks added in v3
LOOP.update({
"overdue": """n_overdue = 0
worst = 0
for d in days_late:
    if d > 30:
        n_overdue = n_overdue + 1
    if d > worst:
        worst = d
""",
"biggest": """top_premium = premiums[0]
top_index = 0
for i in range(len(premiums)):
    if premiums[i] > top_premium:
        top_premium = premiums[i]
        top_index = i
""",
"commission": """commission = 0
for p in premiums:
    if p <= 5000:
        commission = commission + 0.10 * p
    else:
        commission = commission + 500 + 0.05 * (p - 5000)
""",
"indexation": """new_premium = []
extra_income = 0
for i in range(len(age)):
    if age[i] < 60:
        new = premium[i] * 1.06
    else:
        new = premium[i] * 1.03
    new_premium.append(new)
    extra_income = extra_income + new - premium[i]
""",
"lapses": """n_lapsed = 0
lost_premium = 0
for i in range(len(months_unpaid)):
    if months_unpaid[i] >= 3:
        n_lapsed = n_lapsed + 1
        lost_premium = lost_premium + premium[i]
lapse_rate = n_lapsed / len(months_unpaid)
""",
"rating": """premium = []
for i in range(len(age)):
    band = age[i] // 10
    premium.append(rate_per_1000[band] * sum_assured[i] / 1000)
total_premium = 0
for p in premium:
    total_premium = total_premium + p
""",
"agents": """counts = {}
totals = {}
for i in range(len(sales)):
    p = sales["product"].iloc[i]
    a = sales["agent"].iloc[i]
    counts[p] = counts.get(p, 0) + 1
    totals[a] = totals.get(a, 0) + sales["premium"].iloc[i]
sales_by_product = counts
top_agent = max(totals, key=totals.get)
""",
"catastrophe": """rng = np.random.default_rng(seed)
counts = []
over = 0
for s in range(sims):
    c = rng.poisson(expected_claims)
    counts.append(c)
    if c > threshold:
        over = over + 1
p_over = over / sims
""",
})

FAST.update({
"overdue": """d = np.array(days_late)
n_overdue = (d > 30).sum()
worst = d.max()
""",
"biggest": """a = np.array(premiums)
top_index = a.argmax()
top_premium = a[top_index]
""",
"commission": """a = np.array(premiums)
commission = (0.10 * np.minimum(a, 5000) + 0.05 * np.maximum(a - 5000, 0)).sum()
""",
"indexation": """new_premium = premium * np.where(age < 60, 1.06, 1.03)
extra_income = (new_premium - premium).sum()
""",
"lapses": """lapsed = months_unpaid >= 3
n_lapsed = lapsed.sum()
lapse_rate = lapsed.mean()
lost_premium = premium[lapsed].sum()
""",
"rating": """premium = rate_per_1000[age // 10] * sum_assured / 1000
total_premium = premium.sum()
""",
"agents": """sales_by_product = sales["product"].value_counts()
top_agent = sales.groupby("agent")["premium"].sum().idxmax()
""",
"catastrophe": """counts = np.random.default_rng(seed).poisson(expected_claims, sims)
p_over = (counts > threshold).mean()
""",
})

# The short plain-Python way for stage 1, before numpy is open.
PLAIN = {
"billing": "total = sum(premiums)\n",
"overdue": "n_overdue = len([d for d in days_late if d > 30])\nworst = max(days_late)\n",
"biggest": "top_premium = max(premiums)\ntop_index = premiums.index(top_premium)\n",
"commission": """commission = 0
for p in premiums:
    commission = commission + 0.10 * min(p, 5000) + 0.05 * max(p - 5000, 0)
""",
}

WRONG.update({
"overdue": "n_overdue = len([d for d in days_late if d > 3])\nworst = max(days_late)\n",
"biggest": "top_premium = max(premiums)\ntop_index = premiums.index(top_premium) + 1\n",
"commission": "commission = 0.10 * sum(premiums)\n",
"indexation": "new_premium = premium * 1.06\nextra_income = (new_premium - premium).sum()\n",
"lapses": "lapsed = months_unpaid > 3\nn_lapsed = lapsed.sum()\nlapse_rate = lapsed.mean()\nlost_premium = premium[lapsed].sum()\n",
"rating": "premium = rate_per_1000[age // 10] * sum_assured\ntotal_premium = premium.sum()\n",
"agents": "sales_by_product = sales.groupby('product')['premium'].sum()\ntop_agent = sales.groupby('agent')['premium'].sum().idxmax()\n",
"catastrophe": "counts = np.random.default_rng(seed).poisson(expected_claims * 1.1, sims)\np_over = (counts > threshold).mean()\n",
})

# ---- bosses and stage 5 (classes, charts and tests)
_PRODUCT = '''from dataclasses import dataclass

@dataclass
class Product:
    name: str
    rate: float

    def premium(self, sum_assured):
        return self.rate * sum_assured / 1000

products = {name: Product(name, rate) for name, rate in rates.items()}
'''
_OFFICE = '''class Office:
    def __init__(self, cash):
        self.cash = cash
        self.history = []

    def step(self, income, claims):
        self.cash = self.cash + income - claims
        self.history.append(self.cash)
        return self.cash

'''
_TESTS = '''def test_monthly():
    assert instalment(1200, 12) == 100

def test_rounds_to_cents():
    assert instalment(1000, 12) == 83.33

def test_quarterly():
    assert instalment(1000, 4) == 250

def test_bad_frequency():
    with pytest.raises(ValueError):
        instalment(1000, 3)
'''

LOOP.update({
"monthend": """total_billed = 0
n_overdue = 0
overdue_premium = 0
for p, d in zip(premiums, days_late):
    total_billed = total_billed + p
    if d > 30:
        n_overdue = n_overdue + 1
        overdue_premium = overdue_premium + p
""",
"renewals": """n_renewed = 0
renewal_premium = 0
for i in range(len(age)):
    if months_unpaid[i] >= 3:
        continue
    p = premium[i] * (1.06 if age[i] < 60 else 1.03)
    if smoker[i]:
        p = p * 1.10
    n_renewed = n_renewed + 1
    renewal_premium = renewal_premium + p
""",
"fullval": """by_year = [0.0] * 5
for i in range(len(age)):
    alive = 1.0
    for t in range(5):
        q = qx[age[i] + t]
        by_year[t] = by_year[t] + alive * q * sum_assured[i]
        alive = alive * (1 - q)
total = sum(by_year)
""",
"boardpack": """region_of = {}
prem = {}
for pid, reg, p in zip(policies['policy_id'], policies['region'], policies['premium']):
    region_of[pid] = reg
    prem[reg] = prem.get(reg, 0) + p
paid = {r: 0 for r in prem}
for pid, a in zip(claims['policy_id'], claims['amount']):
    paid[region_of[pid]] = paid[region_of[pid]] + a
loss_ratio = pd.Series({r: paid[r] / prem[r] for r in prem})
worst_region = loss_ratio.idxmax()
""",
"products": _PRODUCT + """total_premium = 0
for name, sa in zip(sale_product, sale_sa):
    total_premium = total_premium + products[name].premium(sa)
""",
"office": _OFFICE + """office = Office(start_cash)
for i in range(len(daily_income)):
    office.step(daily_income[i], daily_claims[i])
final_cash = office.cash
lowest = min(office.history)
""",
"wallchart": """monthly = [0.0] * 12
for m, a in zip(claim_month, claim_amount):
    monthly[m - 1] = monthly[m - 1] + a
fig, ax = plt.subplots()
ax.bar(range(1, 13), monthly)
ax.set_title("Claims by month")
""",
"codereview": _TESTS,
"launch": _PRODUCT + """income = {}
for name, sa in zip(sales['product'], sales['sum_assured']):
    income[name] = income.get(name, 0) + products[name].premium(sa)
income_by_product = pd.Series(income)
fig, ax = plt.subplots()
ax.bar(income_by_product.index, income_by_product.values)
ax.set_title("Income by product")
""",
})

FAST.update({
"monthend": """p = np.array(premiums)
d = np.array(days_late)
total_billed = p.sum()
n_overdue = (d > 30).sum()
overdue_premium = p[d > 30].sum()
""",
"renewals": """keep = months_unpaid < 3
new = premium * np.where(age < 60, 1.06, 1.03) * np.where(smoker, 1.10, 1.0)
n_renewed = keep.sum()
renewal_premium = new[keep].sum()
""",
"fullval": """q = qx[age[:, None] + np.arange(5)]
alive = np.cumprod(1 - q, axis=1) / (1 - q)
by_year = (alive * q * sum_assured[:, None]).sum(axis=0)
total = by_year.sum()
""",
"boardpack": """df = claims.merge(policies, on="policy_id")
paid = df.groupby("region")["amount"].sum()
prem = policies.groupby("region")["premium"].sum()
loss_ratio = paid / prem
worst_region = loss_ratio.idxmax()
""",
"products": _PRODUCT + """rate = pd.Series(rates)[sale_product].values
total_premium = (rate * sale_sa / 1000).sum()
""",
"office": _OFFICE + """office = Office(start_cash)
for inc, cl in zip(daily_income, daily_claims):
    office.step(inc, cl)
final_cash = office.cash
lowest = min(office.history)
""",
"wallchart": """monthly = np.bincount(claim_month, weights=claim_amount, minlength=13)[1:]
fig, ax = plt.subplots()
ax.bar(np.arange(1, 13), monthly)
ax.set_title("Claims by month")
""",
"codereview": _TESTS,
"launch": _PRODUCT + """sales["premium"] = sales["product"].map(rates) * sales["sum_assured"] / 1000
income_by_product = sales.groupby("product")["premium"].sum()
fig, ax = plt.subplots()
ax.bar(income_by_product.index, income_by_product.values)
ax.set_title("Income by product")
""",
"orsa": """rng = np.random.default_rng(seed)
died = rng.random((sims, len(age))) < qx[age]
cats = rng.poisson(cat_rate, sims)
losses = (died * sum_assured).sum(axis=1) + cats * cat_size
mean_loss = losses.mean()
var995 = np.quantile(losses, 0.995)
capital = var995 - mean_loss
""",
})
LOOP["orsa"] = FAST["orsa"]

WRONG.update({
"monthend": "total_billed = sum(premiums)\nn_overdue = len([d for d in days_late if d > 30])\noverdue_premium = 0\n",
"renewals": "keep = months_unpaid < 3\nn_renewed = keep.sum()\nrenewal_premium = (premium[keep] * 1.06).sum()\n",
"fullval": "by_year = np.array([(qx[age + t] * sum_assured).sum() for t in range(5)])\ntotal = by_year.sum()\n",
"boardpack": "df = claims.merge(policies, on='policy_id')\nloss_ratio = df.groupby('region')['amount'].sum() / df.groupby('region')['premium'].sum()\nworst_region = loss_ratio.idxmax()\n",
"products": _PRODUCT.replace("/ 1000", "/ 100") + "total_premium = 0\n",
"office": _OFFICE.replace("+ income - claims", "+ income") + "office = Office(start_cash)\nfor inc, cl in zip(daily_income, daily_claims):\n    office.step(inc, cl)\nfinal_cash = office.cash\nlowest = min(office.history)\n",
"wallchart": "monthly = np.bincount(claim_month, weights=claim_amount)[1:]\nfig, ax = plt.subplots()\nax.bar(np.arange(1, 13), monthly)\n",
"codereview": "def test_monthly():\n    assert instalment(1200, 12) == 100\n",
"launch": "",
"orsa": "rng = np.random.default_rng(seed)\ncats = rng.poisson(cat_rate, sims)\ndied = rng.random((sims, len(age))) < qx[age]\nlosses = (died * sum_assured).sum(axis=1) + cats * cat_size\nmean_loss = losses.mean()\nvar995 = np.quantile(losses, 0.995)\ncapital = var995 - mean_loss\n",
})
WRONG["launch"] = FAST["launch"].replace('ax.set_title("Income by product")\n', "")

PLAIN["monthend"] = LOOP["monthend"]


# ---- harder optional tasks and the new bosses
LOOP.update({
"brokers": """by_broker = {}
for b, p in zip(broker, premiums):
    if b in by_broker:
        by_broker[b] = by_broker[b] + p
    else:
        by_broker[b] = p
top_broker = None
for b in by_broker:
    if top_broker is None or by_broker[b] > by_broker[top_broker]:
        top_broker = b
""",
"doublepay": """seen = set()
paid_twice = set()
refund = 0
for r, a in zip(refs, amounts):
    if r in seen:
        refund = refund + a
        paid_twice.add(r)
    seen.add(r)
n_double = len(paid_twice)
""",
"streaks": """n_clean = 0
n_lapsed = 0
longest = 0
for h in history:
    if "M" not in h:
        n_clean = n_clean + 1
    if "MMM" in h:
        n_lapsed = n_lapsed + 1
    longest = max(longest, max(map(len, h.replace("P", " ").split()), default=0))
""",
"reconcile": """received = {}
unknown_total = 0
for line in statement:
    parts = line.strip().upper().replace(",", " ").replace("R", "").split()
    if not parts:
        continue
    ref = parts[0]
    amount = float(parts[1])
    if ref in billed:
        received[ref] = received.get(ref, 0) + amount
    else:
        unknown_total = unknown_total + amount
n_unpaid = 0
outstanding = 0
for ref in billed:
    got = received.get(ref, 0)
    if got == 0:
        n_unpaid = n_unpaid + 1
    if got < billed[ref]:
        outstanding = outstanding + billed[ref] - got
""",
"outliers": """real = [a for a in amount if a > 0]
mean = sum(real) / len(real)
var = 0
for a in real:
    var = var + (a - mean) ** 2
cutoff = mean + 3 * (var / len(real)) ** 0.5
n_flagged = 0
flagged_total = 0
for a in amount:
    if a > cutoff:
        n_flagged = n_flagged + 1
        flagged_total = flagged_total + a
""",
"debitrun": """n_debited = 0
n_manual = 0
collected = 0
first_week = 0
for i in range(len(premium)):
    if np.isnan(premium[i]):
        continue
    if bounced[i] >= 2:
        n_manual = n_manual + 1
        continue
    amt = min(premium[i] + arrears[i], 2 * premium[i])
    n_debited = n_debited + 1
    collected = collected + amt
    if debit_day[i] <= 7:
        first_week = first_week + amt
""",
"groupcover": """premium = []
by_cap = [0, 0, 0, 0]
for i in range(len(age)):
    band = min(age[i] // 10 - 1, 5)
    r = rate[band, int(smoker[i])]
    cover = salary[i] * multiple[grade[i]]
    premium.append(r * cover / 1000)
    for j in range(len(caps)):
        by_cap[j] = by_cap[j] + r * min(cover, caps[j]) / 1000
total = sum(premium)
""",
"bordereau": """claims = claims.drop_duplicates()
prod = dict(zip(policies["policy_id"], policies["product"]))
recovery_by_product = {p: 0.0 for p in sorted(set(policies["product"]))}
total_recovery = 0
for pid, amt in zip(claims["policy_id"], claims["amount"]):
    a = float(amt.replace("R", "").replace(" ", ""))
    r = 0.6 * max(a - 50000, 0)
    recovery_by_product[prod[pid.strip().upper()]] += r
    total_recovery = total_recovery + r
""",
})
FAST.update({
"brokers": "by_broker = pd.Series(premiums).groupby(broker).sum()\ntop_broker = by_broker.idxmax()\n",
"doublepay": "df = pd.DataFrame({'ref': refs, 'amount': amounts})\nagain = df.duplicated('ref')\nn_double = df.loc[again, 'ref'].nunique()\nrefund = df.loc[again, 'amount'].sum()\n",
"streaks": "s = pd.Series(history)\nn_clean = (~s.str.contains('M')).sum()\nn_lapsed = s.str.contains('MMM').sum()\nlongest = s.str.findall('M+').explode().str.len().fillna(0).max()\n",
"reconcile": """parts = pd.Series(statement).str.upper().str.replace(',', ' ').str.replace('R', '').str.split().dropna()
parts = parts[parts.str.len() == 2]
got = parts.str[1].astype(float).groupby(parts.str[0]).sum()
due = pd.Series(billed)
paid = got.reindex(due.index, fill_value=0)
n_unpaid = (paid == 0).sum()
outstanding = (due - paid).clip(lower=0).sum()
unknown_total = got[~got.index.isin(due.index)].sum()
""",
"outliers": "real = amount[amount > 0]\ncutoff = real.mean() + 3 * real.std()\nflag = amount > cutoff\nn_flagged = flag.sum()\nflagged_total = amount[flag].sum()\n",
"debitrun": """ok = ~np.isnan(premium)
manual = ok & (bounced >= 2)
go = ok & ~manual
amt = np.minimum(premium + arrears, 2 * premium)
n_debited = go.sum()
n_manual = manual.sum()
collected = amt[go].sum()
first_week = amt[go & (debit_day <= 7)].sum()
""",
"groupcover": """band = np.minimum(age // 10 - 1, 5)
r = rate[band, smoker.astype(int)]
cover = salary * multiple[grade]
premium = r * cover / 1000
total = premium.sum()
by_cap = (r[:, None] * np.minimum(cover[:, None], caps) / 1000).sum(axis=0)
""",
"bordereau": """cl = claims.drop_duplicates()
cl = cl.assign(policy_id=cl["policy_id"].str.strip().str.upper(), amount=cl["amount"].str.replace("R", "").str.replace(" ", "").astype(float))
df = cl.merge(policies, on="policy_id")
df["recovery"] = 0.6 * (df["amount"] - 50_000).clip(lower=0)
recovery_by_product = df.groupby("product")["recovery"].sum().reindex(policies["product"].unique(), fill_value=0)
total_recovery = df["recovery"].sum()
""",
})
WRONG.update({
"brokers": "by_broker = {}\nfor b, p in zip(broker, premiums):\n    by_broker[b] = p\ntop_broker = broker[0]\n",
"doublepay": "n_double = len(refs) - len(set(refs))\nrefund = 0\n",
"streaks": "n_clean = 0\nn_lapsed = len([h for h in history if h.count('M') >= 3])\nlongest = max(h.count('M') for h in history)\n",
"reconcile": "n_unpaid = 0\noutstanding = 0\nunknown_total = 0\n",
"outliers": "cutoff = amount.mean() + 3 * amount.std()\nflag = amount > cutoff\nn_flagged = flag.sum()\nflagged_total = amount[flag].sum()\n",
"debitrun": "n_debited = len(premium)\nn_manual = 0\ncollected = np.nansum(premium)\nfirst_week = 0\n",
"groupcover": "premium = rate[age // 10 - 1, 0] * salary / 1000\ntotal = premium.sum()\nby_cap = np.zeros(4)\n",
"bordereau": "recovery_by_product = {}\ntotal_recovery = 0\n",
})
PLAIN.update({
"brokers": """by_broker = {}
for b, p in zip(broker, premiums):
    by_broker[b] = by_broker.get(b, 0) + p
top_broker = max(by_broker, key=by_broker.get)
""",
"doublepay": """seen = set()
paid_twice = set()
refund = 0
for r, a in zip(refs, amounts):
    if r in seen:
        refund = refund + a
        paid_twice.add(r)
    seen.add(r)
n_double = len(paid_twice)
""",
"streaks": LOOP["streaks"],
"reconcile": LOOP["reconcile"],
})

LOOP.update({
"portfolio": """class Portfolio:
    def __init__(self, df):
        self.df = df

    def income(self):
        total = 0
        for p in self.df["premium"]:
            total = total + p
        return total

    def by(self, col):
        out = {}
        for k, p in zip(self.df[col], self.df["premium"]):
            out[k] = out.get(k, 0) + p
        return out

    def stressed(self, factor):
        if factor <= 0:
            raise ValueError("stress factor must be above 0")
        new = self.df.copy()
        new["premium"] = new["premium"] * factor
        return Portfolio(new)

book = Portfolio(policies)
income_by_region = book.by("region")
stressed_income = book.stressed(stress).income()
fig, ax = plt.subplots()
ax.bar(list(income_by_region.keys()), list(income_by_region.values()))
ax.set_title("Premium income by region")
""",
"solvency": """rng = np.random.default_rng(seed)
counts = rng.poisson(claims_per_month, (sims, 12))
cash = []
for s in range(sims):
    c = start_capital
    row = []
    for t in range(12):
        c = c + monthly_premium - counts[s, t] * claim_size
        row.append(c)
    cash.append(row)
cash = np.array(cash)
p_ruin = (cash.min(axis=1) < 0).mean()
extra_capital = max(0, -np.quantile(cash.min(axis=1), 0.005))
""",
})
FAST.update({
"portfolio": """class Portfolio:
    def __init__(self, df):
        self.df = df

    def income(self):
        return self.df["premium"].sum()

    def by(self, col):
        return self.df.groupby(col)["premium"].sum()

    def stressed(self, factor):
        if factor <= 0:
            raise ValueError("stress factor must be above 0")
        return Portfolio(self.df.assign(premium=self.df["premium"] * factor))

book = Portfolio(policies)
income_by_region = book.by("region")
stressed_income = book.stressed(stress).income()
fig, ax = plt.subplots()
ax.bar(income_by_region.index, income_by_region.values)
ax.set_title("Premium income by region")
""",
"solvency": """rng = np.random.default_rng(seed)
counts = rng.poisson(claims_per_month, (sims, 12))
cash = start_capital + np.cumsum(monthly_premium - counts * claim_size, axis=1)
low = cash.min(axis=1)
p_ruin = (low < 0).mean()
extra_capital = max(0, -np.quantile(low, 0.005))
""",
})
WRONG.update({
"portfolio": FAST["portfolio"].replace("        return Portfolio(self.df.assign(premium=self.df[\"premium\"] * factor))", "        self.df[\"premium\"] = self.df[\"premium\"] * factor\n        return self"),
"solvency": "rng = np.random.default_rng(seed)\ncounts = rng.poisson(claims_per_month, (sims, 12))\ncash = start_capital + monthly_premium - counts * claim_size\nlow = cash.min(axis=1)\np_ruin = (low < 0).mean()\nextra_capital = 0\n",
})

# Event-proof versions: what a patched script looks like during each office crisis.
FIXED = {
"glitch": {
 "billing": "total = np.sum([p for p in premiums if p is not None])\n",
 "biggest": "ok = [p for p in premiums if p is not None]\ntop_premium = max(ok)\ntop_index = premiums.index(top_premium)\n",
 "commission": "a = np.array([p for p in premiums if p is not None])\ncommission = (0.10 * np.minimum(a, 5000) + 0.05 * np.maximum(a - 5000, 0)).sum()\n",
 "overdue": "d = np.array([x for x in days_late if x is not None])\nn_overdue = (d > 30).sum()\nworst = d.max()\n",
 "monthend": "p = np.array([x if x is not None else 0 for x in premiums])\nd = np.array([x if x is not None else 0 for x in days_late])\ntotal_billed = p.sum()\nn_overdue = (d > 30).sum()\noverdue_premium = p[d > 30].sum()\n",
},
"pandemic": {
 "valuation": "q = np.minimum(qx * shock, 1)\nexpected_claims = (q[age] * sum_assured).sum()\n",
 "quotes": "q = np.minimum(qx * shock, 1)\np10 = (1 - q[age[:, None] + np.arange(10)]).prod(axis=1)\n",
 "risk": "rng = np.random.default_rng(seed)\nq = np.minimum(qx * shock, 1)\ndied = rng.random((sims, len(age))) < q[age]\nclaims = (died * sum_assured).sum(axis=1)\nvar995 = np.quantile(claims, 0.995)\n",
 "fullval": "qx = np.minimum(qx * shock, 1)\n" + FAST["fullval"],
 "orsa": "rng = np.random.default_rng(seed)\nq = np.minimum(qx * shock, 1)\ndied = rng.random((sims, len(age))) < q[age]\ncats = rng.poisson(cat_rate, sims)\nlosses = (died * sum_assured).sum(axis=1) + cats * cat_size\nmean_loss = losses.mean()\nvar995 = np.quantile(losses, 0.995)\ncapital = var995 - mean_loss\n",
},
"duplicates": {
 "reports": "policies = policies.drop_duplicates()\n" + FAST["reports"],
 "agents": "sales = sales.drop_duplicates()\n" + FAST["agents"],
 "boardpack": "claims = claims.drop_duplicates()\n" + FAST["boardpack"],
},
}

# ---- practice tasks: more goes at each stage 1 idea
LOOP.update({
"avgprem": """total = 0
count = 0
smallest = premiums[0]
for p in premiums:
    total = total + p
    count = count + 1
    if p < smallest:
        smallest = p
average = total / count
""",
"bankbal": """balance = opening
lowest = opening
days_negative = 0
first = True
for f in flows:
    balance = balance + f
    if first or balance < lowest:
        lowest = balance
        first = False
    if balance < 0:
        days_negative = days_negative + 1
closing = balance
""",
"agebands": """n_young = 0
n_middle = 0
n_older = 0
for a in ages:
    if a < 30:
        n_young = n_young + 1
    elif a < 60:
        n_middle = n_middle + 1
    else:
        n_older = n_older + 1
""",
"excess": """total_paid = 0
n_paid = 0
for c in claims:
    if c <= 1000:
        pay = 0
    elif c - 1000 > 50000:
        pay = 50000
    else:
        pay = c - 1000
    if c > 1000:
        n_paid = n_paid + 1
    total_paid = total_paid + pay
""",
"loyalty": """bonus_total = 0
n_bonus = 0
for y, c, p in zip(years, claims_made, premiums):
    if y >= 5 and c == 0:
        bonus_total = bonus_total + 0.10 * p
        n_bonus = n_bonus + 1
    elif y >= 3 and c <= 1:
        bonus_total = bonus_total + 0.05 * p
        n_bonus = n_bonus + 1
""",
"claimq": """left = reserve
n_paid = 0
i = 0
while i < len(queue) and queue[i] <= left:
    left = left - queue[i]
    n_paid = n_paid + 1
    i = i + 1
""",
"premfn": """def premium(age, cover):
    if age < 40:
        rate = 1.2
    elif age < 60:
        rate = 2.5
    else:
        rate = 6.0
    return cover / 1000 * rate

total = 0
for a, c in zip(ages, covers):
    total = total + premium(a, c)
""",
"commfn": """def commission_on(p):
    if p <= 5000:
        return 0.10 * p
    return 500 + 0.05 * (p - 5000)

commissions = []
for p in premiums:
    commissions.append(commission_on(p))
top = max(commissions)
""",
"prodcount": """counts = {}
for p in products:
    counts[p] = counts.get(p, 0) + 1
most_common = max(counts, key=counts.get)
""",
"ratecard": """premiums = []
total = 0
for p, c in zip(product, cover):
    x = rates[p] * c / 1000
    premiums.append(x)
    total = total + x
""",
"newclients": """old = set(yesterday)
new = set(today)
n_new = 0
for t in today:
    if t not in old:
        n_new = n_new + 1
n_lost = 0
n_stayed = 0
for y in yesterday:
    if y in new:
        n_stayed = n_stayed + 1
    else:
        n_lost = n_lost + 1
""",
"crosssell": """f = set(funeral)
n_both = 0
for c in life:
    if c in f:
        n_both = n_both + 1
only_life = len(life) - n_both
n_any = len(life) + len(funeral) - n_both
""",
"polcodes": """n_funeral = 0
by_region = {}
for c in codes:
    region, product, number = c.split("-")
    if product == "FUN":
        n_funeral = n_funeral + 1
    by_region[region] = by_region.get(region, 0) + 1
""",
"names": """counts = {}
for n in names:
    clean = " ".join(n.split()).title()
    counts[clean] = counts.get(clean, 0) + 1
n_unique = len(counts)
most_common = max(counts, key=counts.get)
""",
})

PLAIN.update({
"avgprem": "average = sum(premiums) / len(premiums)\nsmallest = min(premiums)\n",
"bankbal": LOOP["bankbal"],
"agebands": "n_young = len([a for a in ages if a < 30])\nn_older = len([a for a in ages if a >= 60])\nn_middle = len(ages) - n_young - n_older\n",
"excess": "total_paid = 0\nn_paid = 0\nfor c in claims:\n    total_paid = total_paid + min(max(c - 1000, 0), 50000)\n    n_paid = n_paid + (c > 1000)\n",
"loyalty": LOOP["loyalty"],
"claimq": """left = reserve
n_paid = 0
for c in queue:
    if c > left:
        break
    left = left - c
    n_paid = n_paid + 1
""",
"premfn": """def premium(age, cover):
    if age < 40:
        return cover / 1000 * 1.2
    if age < 60:
        return cover / 1000 * 2.5
    return cover / 1000 * 6.0

total = sum([premium(a, c) for a, c in zip(ages, covers)])
""",
"commfn": """def commission_on(p):
    return 0.10 * min(p, 5000) + 0.05 * max(p - 5000, 0)

commissions = [commission_on(p) for p in premiums]
top = max(commissions)
""",
"prodcount": LOOP["prodcount"],
"ratecard": "premiums = [rates[p] * c / 1000 for p, c in zip(product, cover)]\ntotal = sum(premiums)\n",
"newclients": "old = set(yesterday)\nnew = set(today)\nn_new = len(new - old)\nn_lost = len(old - new)\nn_stayed = len(old & new)\n",
"crosssell": "l = set(life)\nf = set(funeral)\nn_both = len(l & f)\nn_any = len(l | f)\nonly_life = len(l - f)\n",
"polcodes": LOOP["polcodes"],
"names": LOOP["names"],
})

FAST.update({
"avgprem": "a = np.array(premiums)\naverage = a.mean()\nsmallest = a.min()\n",
"bankbal": "b = opening + np.cumsum(flows)\nclosing = b[-1]\nlowest = b.min()\ndays_negative = (b < 0).sum()\n",
"agebands": "a = np.array(ages)\nn_young = (a < 30).sum()\nn_older = (a >= 60).sum()\nn_middle = len(a) - n_young - n_older\n",
"excess": "c = np.array(claims)\ntotal_paid = np.clip(c - 1000, 0, 50000).sum()\nn_paid = (c > 1000).sum()\n",
"loyalty": """y, c, p = np.array(years), np.array(claims_made), np.array(premiums)
b = np.where((y >= 5) & (c == 0), 0.10, np.where((y >= 3) & (c <= 1), 0.05, 0.0)) * p
bonus_total = b.sum()
n_bonus = (b > 0).sum()
""",
"claimq": "c = np.cumsum(queue)\nn_paid = (c <= reserve).sum()\nleft = reserve - (c[n_paid - 1] if n_paid else 0)\n",
"premfn": """def premium(age, cover):
    return np.asarray(cover) / 1000 * np.where(np.asarray(age) < 40, 1.2, np.where(np.asarray(age) < 60, 2.5, 6.0))

total = premium(np.array(ages), np.array(covers)).sum()
""",
"commfn": """def commission_on(p):
    return 0.10 * np.minimum(p, 5000) + 0.05 * np.maximum(np.asarray(p) - 5000, 0)

commissions = commission_on(np.array(premiums))
top = commissions.max()
""",
"prodcount": "counts = pd.Series(products).value_counts()\nmost_common = counts.idxmax()\n",
"ratecard": "premiums = pd.Series(product).map(rates).to_numpy() * np.array(cover) / 1000\ntotal = premiums.sum()\n",
"newclients": """y, t = np.array(yesterday), np.array(today)
stays = np.isin(y, t)
n_stayed = stays.sum()
n_lost = len(y) - n_stayed
n_new = len(t) - n_stayed
""",
"crosssell": "n_both = np.isin(life, funeral).sum()\nonly_life = len(life) - n_both\nn_any = len(life) + len(funeral) - n_both\n",
"polcodes": "parts = pd.Series(codes).str.split(\"-\", expand=True)\nn_funeral = (parts[1] == \"FUN\").sum()\nby_region = parts[0].value_counts()\n",
"names": "s = pd.Series(names).str.split().str.join(\" \").str.title()\nn_unique = s.nunique()\nmost_common = s.value_counts().idxmax()\n",
})

WRONG.update({
"avgprem": "average = sum(premiums) / (len(premiums) - 1)\nsmallest = min(premiums)\n",
"bankbal": "closing = opening + sum(flows)\nlowest = opening + min(flows)\ndays_negative = len([f for f in flows if f < 0])\n",
"agebands": "n_young = len([a for a in ages if a <= 30])\nn_older = len([a for a in ages if a > 60])\nn_middle = len(ages) - n_young - n_older\n",
"excess": "total_paid = sum([max(c - 1000, 0) for c in claims])\nn_paid = len([c for c in claims if c > 1000])\n",
"loyalty": LOOP["loyalty"].replace("y >= 5 and c == 0", "y >= 5 or c == 0"),
"claimq": "left = reserve\nn_paid = 0\nfor c in queue:\n    if c <= left:\n        left = left - c\n        n_paid = n_paid + 1\n",
"premfn": LOOP["premfn"].replace("age < 40", "age <= 40"),
"commfn": "def commission_on(p):\n    return 0.10 * p\n\ncommissions = [commission_on(p) for p in premiums]\ntop = max(commissions)\n",
"prodcount": "counts = {p: 1 for p in products}\nmost_common = products[0]\n",
"ratecard": "premiums = [rates[p] * c for p, c in zip(product, cover)]\ntotal = sum(premiums)\n",
"newclients": "n_new = len(today) - len(yesterday)\nn_lost = 0\nn_stayed = len(yesterday)\n",
"crosssell": "n_both = len(set(life) & set(funeral))\nn_any = len(life) + len(funeral)\nonly_life = len(life)\n",
"polcodes": "n_funeral = len([c for c in codes if 'FUN' in c[:3]])\nby_region = {}\n",
"names": "n_unique = len(set(names))\nmost_common = names[0]\n",
})

# ---- more functions in stage 1
LOOP.update({
"instalfn": """def instalment(annual, frequency=12, fee=0):
    return annual / frequency + fee

instalments = []
monthly_total = 0
for a, f in zip(annual, frequency):
    instalments.append(instalment(a, f))
    monthly_total = monthly_total + instalment(a)
""",
"lapsefn": """def is_lapsed(history):
    return "MMM" in history

n_lapsed = 0
lost_premium = 0
for h, p in zip(history, premiums):
    if is_lapsed(h):
        n_lapsed = n_lapsed + 1
        lost_premium = lost_premium + p
""",
"helpers": """def bmi(weight, height):
    return weight / height ** 2

def loading(b):
    if b < 30:
        return 0
    elif b < 35:
        return 0.25
    else:
        return 0.5

def risk_premium(base, weight, height):
    return base * (1 + loading(bmi(weight, height)))

total = 0
for b, w, h in zip(base, weight, height):
    total = total + risk_premium(b, w, h)
""",
})
PLAIN.update({k: LOOP[k] for k in ("instalfn", "lapsefn", "helpers")})
PLAIN["instalfn"] = """def instalment(annual, frequency=12, fee=0):
    return annual / frequency + fee

instalments = [instalment(a, f) for a, f in zip(annual, frequency)]
monthly_total = sum([instalment(a) for a in annual])
"""
FAST.update({
"instalfn": """def instalment(annual, frequency=12, fee=0):
    return np.asarray(annual) / frequency + fee

instalments = instalment(np.array(annual), np.array(frequency))
monthly_total = instalment(np.array(annual)).sum()
""",
"lapsefn": """def is_lapsed(history):
    return pd.Series(history).str.contains("MMM").to_numpy()

lapsed = is_lapsed(history)
n_lapsed = lapsed.sum()
lost_premium = np.array(premiums)[lapsed].sum()
""",
"helpers": """def bmi(weight, height):
    return np.asarray(weight) / np.asarray(height) ** 2

def risk_premium(base, weight, height):
    b = bmi(weight, height)
    return np.asarray(base) * (1 + np.where(b < 30, 0, np.where(b < 35, 0.25, 0.5)))

total = risk_premium(base, weight, height).sum()
""",
})
WRONG.update({
"instalfn": LOOP["instalfn"].replace("frequency=12", "frequency=1"),
"lapsefn": LOOP["lapsefn"].replace('"MMM" in history', 'history.count("M") >= 3'),
"helpers": LOOP["helpers"].replace("if b < 30:", "if b <= 30:"),
})
