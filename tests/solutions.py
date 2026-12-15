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
    for run in h.replace("P", " ").split():
        if len(run) > longest:
            longest = len(run)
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


def _add(id, loop, fast, wrong, plain=None):
    """One task's answers: a slow loop, a fast one, a wrong one, and (stage 1) a plain-Python one."""
    LOOP[id], FAST[id], WRONG[id] = loop, fast, wrong
    if plain is not None:
        PLAIN[id] = plain


# ---- stage 1: comprehensions
_add("compfilter",
loop="""big = []
with_vat = []
for p in premiums:
    if p > 5000:
        big.append(p)
    with_vat.append(p * 1.15)
""",
plain="""big = [p for p in premiums if p > 5000]
with_vat = [p * 1.15 for p in premiums]
""",
fast="""p = np.array(premiums)
big = p[p > 5000]
with_vat = p * 1.15
""",
wrong="""big = [p for p in premiums if p >= 500]
with_vat = [p * 1.15 for p in premiums]
""")

_add("dictcomp",
loop="""monthly = {}
annual_big = {}
for i, p in zip(policy_ids, premiums):
    monthly[i] = p
    if p >= 1000:
        annual_big[i] = 12 * p
""",
plain="""monthly = {i: p for i, p in zip(policy_ids, premiums)}
annual_big = {i: 12 * p for i, p in zip(policy_ids, premiums) if p >= 1000}
""",
fast="""monthly = dict(zip(policy_ids, premiums))
p = np.array(premiums)
k = p >= 1000
annual_big = dict(zip(np.array(policy_ids)[k], 12 * p[k]))
""",
wrong="""monthly = {i: p for i, p in zip(policy_ids, premiums)}
annual_big = {i: 12 * p for i, p in zip(policy_ids, premiums)}
""")

_add("compnest",
loop="""rates = []
total = 0
per_band = {}
for a, s, c in zip(ages, smoker, covers):
    if s:
        r = 6.0
    elif a >= 50:
        r = 2.5
    else:
        r = 1.2
    rates.append(r)
    total = total + r * c / 1000
    b = a // 10 * 10
    per_band[b] = per_band.get(b, 0) + 1
""",
plain="""rates = [6.0 if s else 2.5 if a >= 50 else 1.2 for a, s in zip(ages, smoker)]
total = sum([r * c / 1000 for r, c in zip(rates, covers)])
bands = [a // 10 * 10 for a in ages]
per_band = {b: bands.count(b) for b in set(bands)}
""",
fast="""a = np.array(ages)
rates = np.where(np.array(smoker), 6.0, np.where(a >= 50, 2.5, 1.2))
total = (rates * np.array(covers) / 1000).sum()
u, c = np.unique(a // 10 * 10, return_counts=True)
per_band = dict(zip(u.tolist(), c.tolist()))
""",
wrong="""rates = [2.5 if a >= 50 else 6.0 if s else 1.2 for a, s in zip(ages, smoker)]
total = sum([r * c / 1000 for r, c in zip(rates, covers)])
bands = [a // 10 * 10 for a in ages]
per_band = {b: bands.count(b) for b in set(bands)}
""")

_SUPERPY = """def parse_amount(text):
    t = text.strip().upper().replace("R", "").replace(" ", "").replace(",", ".")
    return float(t)

policies = {}
n_rejected = 0
n_reinstated = 0
for line in ledger:
    parts = [x.strip() for x in line.split("|")]
    kind, pid = parts[1].upper(), parts[2].upper()
    p = policies.get(pid)
    if kind == "NEW" and p is None:
        policies[pid] = {"product": parts[3].upper(), "cover": parse_amount(parts[4]),
                         "premium": parse_amount(parts[5]), "active": True}
    elif kind == "LAPSE" and p and p["active"]:
        p["active"] = False
    elif kind == "REINSTATE" and p and not p["active"]:
        p["active"] = True
        n_reinstated += 1
    elif kind == "COVER" and p and p["active"]:
        new = parse_amount(parts[3])
        p["premium"] = round(p["premium"] * new / p["cover"], 2)
        p["cover"] = new
    elif kind == "PREM" and p and p["active"]:
        p["premium"] = parse_amount(parts[3])
    else:
        n_rejected += 1

active = [p for p in policies.values() if p["active"]]
n_active = len(active)
active_premium = sum([p["premium"] for p in active])
by_product = {}
for p in active:
    by_product[p["product"]] = by_product.get(p["product"], 0) + 1
"""
_add("superpy", loop=_SUPERPY, fast=_SUPERPY, plain=_SUPERPY,
     wrong=_SUPERPY.replace('kind, pid = parts[1].upper(), parts[2].upper()', 'kind, pid = parts[1], parts[2]'))


# ---- stage 2: numpy practice, statistics and functions on arrays
_add("fraudflags",
loop="""flagged = []
for i in range(len(claim)):
    f = claim[i] > 3 * avg_claim[i] or (days_since_start[i] < 60 and not hospital[i])
    flagged.append(f)
n_flagged = sum(flagged)
flagged_value = 0
for i in range(len(claim)):
    if flagged[i]:
        flagged_value = flagged_value + claim[i]
""",
fast="""flagged = (claim > 3 * avg_claim) | ((days_since_start < 60) & ~hospital)
n_flagged = flagged.sum()
flagged_value = claim[flagged].sum()
""",
wrong="""flagged = (claim > 3 * avg_claim) | (days_since_start < 60) & hospital
n_flagged = flagged.sum()
flagged_value = claim[flagged].sum()
""")

_add("unclaimed",
loop="""n_unclaimed = 0
unclaimed_total = 0
oldest = 0
urgent = 0
for i in range(len(died)):
    if died[i] and not paid[i]:
        n_unclaimed += 1
        unclaimed_total += benefit[i]
        oldest = max(oldest, days_since_death[i])
        urgent += days_since_death[i] > 365
""",
fast="""u = died & ~paid
n_unclaimed = u.sum()
unclaimed_total = benefit[u].sum()
oldest = days_since_death[u].max()
urgent = (u & (days_since_death > 365)).sum()
""",
wrong="""u = died
n_unclaimed = u.sum()
unclaimed_total = benefit[u].sum()
oldest = days_since_death[u].max()
urgent = (u & (days_since_death > 365)).sum()
""")

_add("discounts",
loop="""new_premium = []
total_discount = 0
for y, p in zip(years, premium):
    if y >= 10:
        r = 0.15
    elif y >= 5:
        r = 0.10
    elif y >= 2:
        r = 0.05
    else:
        r = 0.0
    new_premium.append(p * (1 - r))
    total_discount = total_discount + p - p * (1 - r)
""",
fast="""rate = np.select([years >= 10, years >= 5, years >= 2], [0.15, 0.10, 0.05], 0.0)
new_premium = premium * (1 - rate)
total_discount = (premium - new_premium).sum()
""",
wrong="""rate = np.select([years >= 2, years >= 5, years >= 10], [0.05, 0.10, 0.15], 0.0)
new_premium = premium * (1 - rate)
total_discount = (premium - new_premium).sum()
""")

_add("describe",
loop="""s = sorted(claims)
n = len(s)
mean = sum(s) / n
median = (s[n // 2] + s[(n - 1) // 2]) / 2
var = 0
for c in s:
    var = var + (c - mean) ** 2
std = (var / n) ** 0.5
def pct(q):
    k = (n - 1) * q / 100
    lo = int(k)
    return s[lo] + (s[min(lo + 1, n - 1)] - s[lo]) * (k - lo)
p90 = pct(90)
p99 = pct(99)
big = 0
for c in s:
    big = big + (c > 100000)
share_big = big / n
""",
fast="""mean = claims.mean()
median = np.median(claims)
std = claims.std()
p90, p99 = np.percentile(claims, [90, 99])
share_big = (claims > 100_000).mean()
""",
wrong="""mean = claims.mean()
median = np.median(claims)
std = claims.std(ddof=1)
p90, p99 = np.percentile(claims, [90, 99])
share_big = (claims > 100_000).mean()
""")

_add("zscores",
loop="""n = len(sales)
mean = 0
for x in sales:
    mean = mean + x / n
var = 0
for x in sales:
    var = var + (x - mean) ** 2 / n
sd = var ** 0.5
z = []
stars = 0
concerns = 0
for x in sales:
    v = (x - mean) / sd
    z.append(v)
    stars = stars + (v > 2)
    concerns = concerns + (v < -2)
""",
fast="""z = (sales - sales.mean()) / sales.std()
stars = (z > 2).sum()
concerns = (z < -2).sum()
""",
wrong="""z = (sales - sales.mean()) / sales.std()
stars = (z > 1).sum()
concerns = (z < -1).sum()
""")

_add("vecfn",
loop="""def net_premium(premium, commission):
    return premium * (1 - np.minimum(commission, 0.35))

net = []
for p, c in zip(premiums, commission):
    net.append(net_premium(p, c))
net_total = sum(net)
""",
fast="""def net_premium(premium, commission):
    return premium * (1 - np.minimum(commission, 0.35))

net = net_premium(premiums, commission)
net_total = net.sum()
""",
wrong="""def net_premium(premium, commission):
    return premium * (1 - commission)

net = net_premium(premiums, commission)
net_total = net.sum()
""")

_add("clipfn",
loop="""def capped_benefit(claim, excess, limit):
    return np.clip(claim - excess, 0, limit)

paid = []
for c, e in zip(claim, excess):
    p = c - e
    if p < 0:
        p = 0
    if p > limit:
        p = limit
    paid.append(p)
total = sum(paid)
""",
fast="""def capped_benefit(claim, excess, limit):
    return np.clip(claim - excess, 0, limit)

paid = capped_benefit(claim, excess, limit)
total = paid.sum()
""",
wrong="""def capped_benefit(claim, excess, limit):
    return np.minimum(claim - excess, limit)

paid = capped_benefit(claim, excess, limit)
total = paid.sum()
""")

_add("supernumpy",
loop="""def payout_for(claim, insured, excess, hours, photos, prior):
    if hours > 168:
        return 0.0
    if claim > 0.6 * insured:
        return insured - excess
    if claim <= 15000 and photos >= 2 and prior == 0 and hours <= 72:
        return max(min(claim, insured) - excess, 0)
    return max(0.9 * claim - excess, 0)

decision = []
payout = []
region_total = [0.0] * 5
n_assess = 0
for i in range(len(claim)):
    if hours[i] > 168:
        d = 0
    elif claim[i] > 0.6 * sum_insured[i]:
        d = 3
    elif claim[i] <= 15000 and photos[i] >= 2 and prior_claims[i] == 0 and hours[i] <= 72:
        d = 1
    else:
        d = 2
    p = payout_for(claim[i], sum_insured[i], excess[i], hours[i], photos[i], prior_claims[i])
    decision.append(d)
    payout.append(p)
    region_total[region[i]] += p
    n_assess += d == 2
paid = sorted([p for p in payout if p > 0])
k = (len(paid) - 1) * 0.95
p95 = paid[int(k)] + (paid[min(int(k) + 1, len(paid) - 1)] - paid[int(k)]) * (k - int(k))
assessor_days = -(-n_assess // 240)
""",
fast="""def payout_for(claim, insured, excess, hours, photos, prior):
    claim, insured, excess, hours, photos, prior = map(np.asarray, (claim, insured, excess, hours, photos, prior))
    refuse = hours > 168
    wo = ~refuse & (claim > 0.6 * insured)
    auto = ~refuse & ~wo & (claim <= 15000) & (photos >= 2) & (prior == 0) & (hours <= 72)
    return np.select([refuse, wo, auto], [0.0, insured - excess, np.maximum(np.minimum(claim, insured) - excess, 0)],
                     np.maximum(0.9 * claim - excess, 0))

refuse = hours > 168
wo = ~refuse & (claim > 0.6 * sum_insured)
auto = ~refuse & ~wo & (claim <= 15000) & (photos >= 2) & (prior_claims == 0) & (hours <= 72)
decision = np.select([refuse, wo, auto], [0, 3, 1], 2)
payout = payout_for(claim, sum_insured, excess, hours, photos, prior_claims)
p95 = np.percentile(payout[payout > 0], 95)
region_total = np.bincount(region, weights=payout, minlength=5)
assessor_days = np.ceil((decision == 2).sum() / 240)
""",
wrong="""def payout_for(claim, insured, excess, hours, photos, prior):
    claim, insured, excess, hours, photos, prior = map(np.asarray, (claim, insured, excess, hours, photos, prior))
    refuse = hours > 168
    wo = ~refuse & (claim > 0.6 * insured)
    auto = ~refuse & ~wo & (claim <= 15000) & (photos >= 2) & (prior == 0) & (hours <= 72)
    return np.select([refuse, wo, auto], [0.0, insured - excess, np.maximum(np.minimum(claim, insured) - excess, 0)],
                     np.maximum(0.9 * claim - excess, 0))

auto = (claim <= 15000) & (photos >= 2) & (prior_claims == 0) & (hours <= 72)
refuse = hours > 168
wo = ~refuse & ~auto & (claim > 0.6 * sum_insured)
decision = np.select([refuse, auto, wo], [0, 1, 3], 2)
payout = payout_for(claim, sum_insured, excess, hours, photos, prior_claims)
p95 = np.percentile(payout, 95)
region_total = np.bincount(region, weights=payout, minlength=5)
assessor_days = np.ceil((decision == 2).sum() / 240)
""")

# ---- stage 3: lookups practice and super boss
_add("annuity",
loop="""reserve = []
for i in range(len(age)):
    reserve.append(pension[i] * ax[age[i]])
total = sum(reserve)
over_1m = 0
for r in reserve:
    if r > 1_000_000:
        over_1m += 1
""",
fast="""reserve = pension * ax[age]
total = reserve.sum()
over_1m = (reserve > 1_000_000).sum()
""",
wrong="""reserve = pension * ax[age + 1]
total = reserve.sum()
over_1m = (reserve > 1_000_000).sum()
""")

_add("twoway",
loop="""premium = []
for i in range(len(age)):
    row = (age[i] - 20) // 10
    col = term[i] // 5 - 1
    premium.append(rates[row, col] * cover[i] / 1000)
total = sum(premium)
""",
fast="""premium = rates[(age - 20) // 10, term // 5 - 1] * cover / 1000
total = premium.sum()
""",
wrong="""premium = rates[(age - 20) // 10, term // 5 - 1] * cover / 100
total = premium.sum()
""")

_add("smokerrates",
loop="""expected = []
for i in range(len(age)):
    row = 1 if smoker[i] else 0
    expected.append(qx2[row, age[i]] * cover[i])
total = sum(expected)
s = 0
for i in range(len(age)):
    if smoker[i]:
        s += expected[i]
smoker_share = s / total
""",
fast="""expected = qx2[smoker.astype(int), age] * cover
total = expected.sum()
smoker_share = expected[smoker].sum() / total
""",
wrong="""expected = qx2[0, age] * cover
total = expected.sum()
smoker_share = expected[smoker].sum() / total
""")

_add("scenarios",
loop="""projected = []
for p in premium:
    row = []
    for s in range(4):
        row.append(p * ((1 + growth[s]) * (1 - lapse[s])) ** 5)
    projected.append(row)
totals = [0.0] * 4
for row in projected:
    for s in range(4):
        totals[s] += row[s]
worst = 0
for s in range(4):
    if totals[s] < totals[worst]:
        worst = s
""",
fast="""projected = premium[:, None] * ((1 + growth) * (1 - lapse)) ** 5
totals = projected.sum(axis=0)
worst = np.argmin(totals)
""",
wrong="""projected = premium[:, None] * ((1 + growth) * (1 - lapse)) ** 5
totals = projected.sum(axis=1)
worst = np.argmax(projected.sum(axis=0))
""")

_add("superlookup",
loop="""pv_contrib = []
pv_pension = []
for i in range(len(age)):
    alive = 1.0
    c = 0.0
    years = 65 - age[i]
    for t in range(45):
        if t == years:
            alive65 = alive
        if age[i] + t < 65:
            c += alive * 0.15 * salary[i] * 1.05 ** t * 1.07 ** -t
        alive = alive * (1 - qx[sex[i], min(age[i] + t, 120)])
    pension = 0.025 * years * salary[i] * 1.05 ** (years - 1)
    pv_contrib.append(c)
    pv_pension.append(pension * annuity[sex[i], 65] * alive65 * 1.07 ** -years)
funding_gap = sum(pv_pension) - sum(pv_contrib)
worst_member = 0
for i in range(len(age)):
    if pv_pension[i] - pv_contrib[i] > pv_pension[worst_member] - pv_contrib[worst_member]:
        worst_member = i
""",
fast="""t = np.arange(45)
q = qx[sex[:, None], np.minimum(age[:, None] + t, 120)]
surv = np.hstack([np.ones((len(age), 1)), np.cumprod(1 - q, axis=1)[:, :-1]])
v = 1.07 ** -t
contrib = 0.15 * salary[:, None] * 1.05 ** t * (age[:, None] + t < 65)
pv_contrib = (surv * contrib * v).sum(axis=1)
years = 65 - age
pension = 0.025 * years * salary * 1.05 ** (years - 1)
pv_pension = pension * annuity[sex, 65] * surv[np.arange(len(age)), years] * 1.07 ** -years
funding_gap = pv_pension.sum() - pv_contrib.sum()
worst_member = np.argmax(pv_pension - pv_contrib)
""",
wrong="""t = np.arange(45)
q = qx[sex[:, None], np.minimum(age[:, None] + t, 120)]
surv = np.cumprod(1 - q, axis=1)
v = 1.07 ** -t
contrib = 0.15 * salary[:, None] * 1.05 ** t * (age[:, None] + t < 65)
pv_contrib = (surv * contrib * v).sum(axis=1)
years = 65 - age
pension = 0.025 * years * salary * 1.05 ** (years - 1)
pv_pension = pension * annuity[sex, 65] * surv[np.arange(len(age)), years] * 1.07 ** -years
funding_gap = pv_pension.sum() - pv_contrib.sum()
worst_member = np.argmax(pv_pension - pv_contrib)
""")

# ---- stage 4: files, dates, text and errors
_SAFE = """def to_amount(text):
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return None

vals = [to_amount(a) for a in amounts]
good = [v for v in vals if v is not None]
total = sum(good)
n_bad = len(vals) - len(good)
"""
_add("safeparse", loop="""def to_amount(text):
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return None

total = 0
n_bad = 0
for a in amounts:
    v = to_amount(a)
    if v is None:
        n_bad += 1
    else:
        total += v
""", fast=_SAFE, wrong=_SAFE.replace('text.replace(",", "")', "text"))

_RAISE = """def quote(age, cover):
    if age < 18 or age > 70:
        raise ValueError("age out of range")
    if cover <= 0:
        raise ValueError("no cover")
    return cover * rate_per_1000[age // 10] / 1000

total = 0
n_refused = 0
for a, c in zip(age, cover):
    try:
        total += quote(a, c)
    except ValueError:
        n_refused += 1
"""
_add("raisefn", loop=_RAISE, fast=_RAISE, wrong=_RAISE.replace("age > 70", "age >= 70"))

_FIX = """paid = {}
for p in payments:
    paid[p["policy"]] = paid.get(p["policy"], 0) + float(p["amount"])
n_short = 0
short_total = 0
for pol in policies:
    gap = 3 * due[pol] - paid.get(pol, 0)
    if gap > 1e-9:
        n_short += 1
        short_total += gap
"""
_add("fixscript", loop=_FIX, fast=_FIX, wrong=_FIX.replace("for pol in policies:", "for pol in paid:"))

_CSV = """import csv
collected = 0
n_failed = 0
failed_amount = 0
with open("debits.csv") as f:
    for row in csv.DictReader(f):
        a = float(row["amount"])
        if row["status"] == "paid":
            collected += a
        elif row["status"] == "failed":
            n_failed += 1
            failed_amount += a
"""
_add("csvread", loop=_CSV, fast="""import csv
with open("debits.csv") as f:
    rows = list(csv.DictReader(f))
st = np.array([r["status"] for r in rows])
amt = np.array([r["amount"] for r in rows], dtype=float)
collected = amt[st == "paid"].sum()
n_failed = (st == "failed").sum()
failed_amount = amt[st == "failed"].sum()
""", wrong=_CSV.replace('elif row["status"] == "failed"', 'elif row["status"] != "paid"'))

_JSON = """import json
with open("claims.json") as f:
    claims = json.load(f)
n_open = 0
paid_total = 0
by_status = {}
for c in claims:
    by_status[c["status"]] = by_status.get(c["status"], 0) + 1
    if c["status"] == "open":
        n_open += 1
    paid_total += c["amounts"]["paid"]
"""
_add("jsonread", loop=_JSON, fast=_JSON, wrong=_JSON.replace('c["amounts"]["paid"]', 'c["amounts"]["claimed"]'))

_WCSV = """tot = {}
cnt = {}
for r, p in zip(region, premium):
    tot[r] = tot.get(r, 0) + p
    cnt[r] = cnt.get(r, 0) + 1
with open("summary.csv", "w") as f:
    f.write("region,policies,premium\\n")
    for r in sorted(tot):
        f.write(f"{r},{cnt[r]},{tot[r]:.2f}\\n")
"""
_add("writecsv", loop=_WCSV, fast="""reg = np.array(region)
prem = np.array(premium)
names = sorted(set(region))
with open("summary.csv", "w") as f:
    f.write("region,policies,premium\\n")
    for r in names:
        f.write(f"{r},{(reg == r).sum()},{prem[reg == r].sum():.2f}\\n")
""", wrong=_WCSV.replace(":.2f", ":.1f"))

_DATES = """from datetime import date
t = date.fromisoformat(today)
days_open = [(t - date.fromisoformat(d)).days for d in notified]
n_over_30 = len([d for d in days_open if d > 30])
oldest = max(days_open)
"""
_add("datesdue", loop="""from datetime import date
t = date.fromisoformat(today)
days_open = []
n_over_30 = 0
for d in notified:
    k = (t - date.fromisoformat(d)).days
    days_open.append(k)
    if k > 30:
        n_over_30 += 1
oldest = max(days_open)
""", fast="""days_open = (np.datetime64(today) - np.array(notified, dtype="datetime64[D]")).astype(int)
n_over_30 = (days_open > 30).sum()
oldest = days_open.max()
""", wrong=_DATES.replace("(t - date.fromisoformat(d)).days", "(date.fromisoformat(d) - t).days"))

_AGES = """from datetime import date
v = date.fromisoformat(valuation_date)
ages = []
for s in dob:
    b = date.fromisoformat(s)
    ages.append(v.year - b.year - ((v.month, v.day) < (b.month, b.day)))
mean_age = sum(ages) / len(ages)
n_65_plus = len([a for a in ages if a >= 65])
"""
_add("agecalc", loop=_AGES, fast=_AGES, wrong=_AGES.replace(" - ((v.month, v.day) < (b.month, b.day))", ""))

_GRACE = """from datetime import date, timedelta
t = date.fromisoformat(today)
n_lapsed = 0
n_in_grace = 0
for d, p in zip(due, paid_on):
    d = date.fromisoformat(d)
    limit = d + timedelta(days=30)
    if p == "":
        if t > limit:
            n_lapsed += 1
    else:
        p = date.fromisoformat(p)
        if p > limit:
            n_lapsed += 1
        elif p > d:
            n_in_grace += 1
"""
_add("graceperiod", loop=_GRACE, fast=_GRACE, wrong=_GRACE.replace("timedelta(days=30)", "timedelta(days=31)"))

_RE = """import re

def find_policy(text):
    m = re.search(r"POL[- ]?(\\d{6})", text, re.I)
    if m:
        return "POL-" + m.group(1)
    return ""

pols = [find_policy(t) for t in narrative]
n_matched = len([p for p in pols if p])
matched_total = sum([a for p, a in zip(pols, amount) if p])
"""
_add("regexids", loop=_RE, fast=_RE, wrong=_RE.replace(", re.I)", ")"))

_PHONE = """import re

def clean_phone(text):
    t = re.sub(r"[\\s\\-()]", "", text)
    if t.startswith("+27"):
        t = "0" + t[3:]
    elif t.startswith("27") and len(t) == 11:
        t = "0" + t[2:]
    if re.fullmatch(r"0[6-8]\\d{8}", t):
        return t
    return ""

n_valid = len([p for p in phones if clean_phone(p)])
"""
_add("regexphone", loop=_PHONE, fast=_PHONE, wrong=_PHONE.replace("0[6-8]", "0\\\\d"))

_FS = """lines = []
for name, p in zip(branches, premium):
    lines.append(f"{name:<12}{p:>14,.2f}")
lines.append(f"{'Total':<12}{sum(premium):>14,.2f}")
report = "\\n".join(lines)
"""
_add("fstring", loop=_FS, fast=_FS, wrong=_FS.replace(">14,.2f}\")\nlines.append", ">14.2f}\")\nlines.append"))

_ST = """from datetime import date

def statement_line(name, amount, due):
    d = date.fromisoformat(due)
    return f"{name}: R{amount:,.2f} due {d:%d %B %Y}"

letters = "\\n".join([statement_line(n, a, d) for n, a, d in zip(names, amounts, due_dates)])
"""
_add("statement", loop=_ST, fast=_ST, wrong=_ST.replace("%d %B %Y", "%d %b %Y"))

_CLOSE = """import csv, re

def to_amount(text):
    try:
        return float(text.replace(",", ""))
    except ValueError:
        return None

by_policy = {}
unmatched = 0
bad_rows = 0
k = 0
with open("bank.csv") as f:
    for row in csv.DictReader(f):
        if not row["date"].startswith(month):
            continue
        a = to_amount(row["amount"])
        if a is None:
            bad_rows += 1
            continue
        k += 1
        m = re.search(r"POL[- ]?(\\d{6})", row["narrative"], re.I)
        if m:
            p = "POL-" + m.group(1)
            by_policy[p] = by_policy.get(p, 0) + a
        else:
            unmatched += a
summary = f"{month}: {k} payments, R{sum(by_policy.values()):,.2f} matched, R{unmatched:,.2f} unmatched, {bad_rows} unreadable"
"""
_add("monthclose", loop=_CLOSE, fast=_CLOSE, wrong=_CLOSE.replace("bad_rows += 1\n            continue", "bad_rows += 1\n            a = 0"))

_AUDIT = """import json
from datetime import datetime

seen = set()
events = []
bad_lines = 0
with open("events.jsonl") as f:
    for line in f:
        line = line.rstrip("\\n")
        if line == "" or line in seen:
            continue
        seen.add(line)
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            bad_lines += 1
first = {}
last = {}
paid_total = 0
for e in events:
    at = datetime.strptime(e["at"], "%Y-%m-%d %H:%M")
    c = e["claim"]
    if e["type"] == "notified":
        first[c] = min(first.get(c, at), at)
    elif e["type"] == "paid":
        last[c] = max(last.get(c, at), at)
        paid_total += float(e["amount"].replace("R", "").replace(",", ""))
days = {c: (last[c] - first[c]).days for c in last if c in first}
mean_days = sum(days.values()) / len(days)
br = sorted([(c, d) for c, d in days.items() if d > 30], key=lambda x: (-x[1], x[0]))
n_breaches = len(br)
with open("breaches.csv", "w") as f:
    f.write("claim,days\\n")
    for c, d in br:
        f.write(f"{c},{d}\\n")
"""
_add("supertoolkit", loop=_AUDIT, fast=_AUDIT, wrong=_AUDIT.replace('        if line == "" or line in seen:\n            continue\n        seen.add(line)\n', '        if line == "":\n            continue\n'))

# ---- stage 5: pandas practice
_add("bigcover",
loop="""n_ceded = 0
ceded_amount = 0
for sa in policies["sum_assured"]:
    if sa > retention:
        n_ceded += 1
        ceded_amount += sa - retention
top10_total = policies["sum_assured"].sort_values(ascending=False).head(10).sum()
""",
fast="""over = policies.loc[policies["sum_assured"] > retention, "sum_assured"]
n_ceded = len(over)
ceded_amount = (over - retention).sum()
top10_total = policies["sum_assured"].nlargest(10).sum()
""",
wrong="""over = policies.loc[policies["sum_assured"] >= retention, "sum_assured"]
n_ceded = len(over)
ceded_amount = over.sum()
top10_total = policies["sum_assured"].nlargest(10).sum()
""")
_add("newcols",
loop="""annual_total = 0
n_review = 0
review_premium = 0
for row in policies.itertuples():
    a = row.monthly_premium * 12 * (1.25 if row.smoker else 1.0)
    annual_total += a
    if a / row.sum_assured * 1000 > limit:
        n_review += 1
        review_premium += a
""",
fast="""df = policies.assign(annual=policies["monthly_premium"] * 12 * np.where(policies["smoker"], 1.25, 1.0))
df["rate"] = df["annual"] / df["sum_assured"] * 1000
review = df[df["rate"] > limit]
annual_total = df["annual"].sum()
n_review = len(review)
review_premium = review["annual"].sum()
""",
wrong="""df = policies.assign(annual=policies["monthly_premium"] * 12)
df["rate"] = df["annual"] / df["sum_assured"] * 1000
review = df[df["rate"] > limit]
annual_total = df["annual"].sum()
n_review = len(review)
review_premium = review["annual"].sum()
""")
_add("multiagg",
loop="""cnt = {}
lap = {}
for b, l in zip(sales["broker"], sales["lapsed"]):
    cnt[b] = cnt.get(b, 0) + 1
    lap[b] = lap.get(b, 0) + l
n_sales = pd.Series(cnt)
lapse_rate = pd.Series(lap) / n_sales
worst_broker = lapse_rate[n_sales >= min_sales].idxmax()
""",
fast="""card = sales.groupby("broker").agg(n=("sale_id", "count"), rate=("lapsed", "mean"))
n_sales = card["n"]
lapse_rate = card["rate"]
worst_broker = card.loc[card["n"] >= min_sales, "rate"].idxmax()
""",
wrong="""card = sales.groupby("broker").agg(n=("sale_id", "count"), rate=("lapsed", "mean"))
n_sales = card["n"]
lapse_rate = card["rate"]
worst_broker = card["rate"].idxmax()
""")
_add("joinrates",
loop="""rt = {}
for b, s, r in zip(rates["band"], rates["smoker"], rates["rate"]):
    rt[(b, s)] = r
total_new = 0
n_up = 0
ch = {}
for row in policies.itertuples():
    new = rt[(row.age // 10 * 10, row.smoker)] * row.sum_assured / 1000
    total_new += new
    n_up += new > row.premium
    ch[row.region] = ch.get(row.region, 0) + new - row.premium
change_by_region = pd.Series(ch)
""",
fast="""df = policies.assign(band=policies["age"] // 10 * 10).merge(rates, on=["band", "smoker"])
df["new"] = df["rate"] * df["sum_assured"] / 1000
total_new = df["new"].sum()
n_up = (df["new"] > df["premium"]).sum()
change_by_region = (df["new"] - df["premium"]).groupby(df["region"]).sum()
""",
wrong="""df = policies.assign(band=policies["age"] // 10 * 10).merge(rates[rates["smoker"] == "N"], on="band")
df["new"] = df["rate"] * df["sum_assured"] / 1000
total_new = df["new"].sum()
n_up = (df["new"] > df["premium"]).sum()
change_by_region = (df["new"] - df["premium"]).groupby(df["region"]).sum()
""")
_add("pdates",
loop="""from datetime import date, datetime
delays = []
months = {}
for e, r in zip(claims["event_date"], claims["reported"]):
    rd = datetime.strptime(r, "%d %b %Y").date()
    delays.append((rd - date.fromisoformat(e)).days)
    months[rd.month] = months.get(rd.month, 0) + 1
mean_delay = sum(delays) / len(delays)
n_late = len([d for d in delays if d > 90])
by_month = pd.Series(months)
""",
fast="""rep = pd.to_datetime(claims["reported"], format="%d %b %Y")
delay = (rep - pd.to_datetime(claims["event_date"])).dt.days
mean_delay = delay.mean()
n_late = (delay > 90).sum()
by_month = rep.dt.month.value_counts()
""",
wrong="""rep = pd.to_datetime(claims["reported"], format="%d %b %Y")
delay = (rep - pd.to_datetime(claims["event_date"])).dt.days
mean_delay = delay.mean()
n_late = (delay >= 90).sum()
by_month = pd.to_datetime(claims["event_date"]).dt.month.value_counts()
""")
_add("readcsv",
loop="""import csv
n_rows = 0
n_missing = 0
by = {}
with open("upload.csv") as f:
    for row in csv.DictReader(f):
        n_rows += 1
        if row["premium"] == "":
            n_missing += 1
            by[row["product"]] = by.get(row["product"], 0)
        else:
            by[row["product"]] = by.get(row["product"], 0) + float(row["premium"])
premium_by_product = pd.Series(by)
""",
fast="""df = pd.read_csv("upload.csv")
n_rows = len(df)
n_missing = df["premium"].isna().sum()
premium_by_product = df.groupby("product")["premium"].sum()
""",
wrong="""df = pd.read_csv("upload.csv").dropna()
n_rows = len(df)
n_missing = df["premium"].isna().sum()
premium_by_product = df.groupby("product")["premium"].sum()
""")
_add("pivot",
loop="""mix = pd.DataFrame(0.0, index=sorted(set(policies["region"])), columns=sorted(set(policies["product"])))
for r, p, x in zip(policies["region"], policies["product"], policies["premium"]):
    mix.loc[r, p] += x
life_share = mix["Life"] / mix.sum(axis=1)
""",
fast="""mix = policies.pivot_table(index="region", columns="product", values="premium", aggfunc="sum", fill_value=0)
life_share = mix["Life"] / mix.sum(axis=1)
""",
wrong="""mix = policies.pivot_table(index="region", columns="product", values="premium", aggfunc="mean", fill_value=0)
life_share = mix["Life"] / mix.sum(axis=1)
""")
_TRI = """p = payments.drop_duplicates()
p = p.assign(ay=pd.to_datetime(p["accident_date"]).dt.year, py=pd.to_datetime(p["paid_date"]).dt.year)
p = p[p["py"] <= valuation_year]
p["dev"] = p["py"] - p["ay"]
inc = p.pivot_table(index="ay", columns="dev", values="amount", aggfunc="sum", fill_value=0)
cum = inc.reindex(columns=range(6), fill_value=0).cumsum(axis=1)
known = np.add.outer(cum.index.values, np.arange(6)) <= valuation_year
triangle = cum.where(known)
factors = np.array([cum.loc[known[:, j + 1], j + 1].sum() / cum.loc[known[:, j + 1], j].sum() for j in range(5)])
last = valuation_year - cum.index.values
latest = np.array([cum.iloc[i, k] for i, k in enumerate(last)])
ultimate = pd.Series(latest * np.array([np.prod(factors[k:]) for k in last]), index=cum.index)
reserve = (ultimate - latest).sum()
"""
_add("superpandas", loop=_TRI, fast=_TRI, wrong=_TRI.replace("p = payments.drop_duplicates()", "p = payments"))

# ---- stage 6: classes, modules, charts and tests
_POL = """class Policy:
    def __init__(self, policy_id, monthly_premium, paid_to):
        self.policy_id = policy_id
        self.monthly_premium = monthly_premium
        self.paid_to = paid_to

    def arrears(self, month):
        return max(0, month - self.paid_to) * self.monthly_premium

    def is_lapsed(self, month):
        return month - self.paid_to >= 3

policies = [Policy(*r) for r in book.itertuples(index=False)]
total_arrears = sum([p.arrears(this_month) for p in policies])
n_lapsed = sum([p.is_lapsed(this_month) for p in policies])
"""
_add("policyclass", loop=_POL, fast=_POL, wrong=_POL.replace("month - self.paid_to >= 3", "month - self.paid_to > 3"))
_add("typed1",
loop="""def net_claim(amount: float, excess: float, limit: float) -> float:
    \"\"\"What we pay on one claim: less the excess, never below 0, never above the limit.\"\"\"
    return min(max(amount - excess, 0), limit)

total_paid = 0
for c in claims:
    total_paid += net_claim(c, excess, limit)
""",
fast="""def net_claim(amount: float, excess: float, limit: float) -> float:
    \"\"\"What we pay on one claim: less the excess, never below 0, never above the limit.\"\"\"
    return np.minimum(np.maximum(amount - excess, 0), limit)

total_paid = net_claim(claims, excess, limit).sum()
""",
wrong="""def net_claim(amount, excess, limit):
    return np.minimum(np.maximum(amount - excess, 0), limit)

total_paid = net_claim(claims, excess, limit).sum()
""")
_SCH = """def schedule(annual: float, payments: int = 12) -> list[float]:
    \"\"\"Split an annual premium into equal payments; the last one takes the rounding.\"\"\"
    first = round(annual / payments, 2)
    return [first] * (payments - 1) + [round(annual - first * (payments - 1), 2)]

plans = [schedule(a, f) for a, f in zip(annual, payments)]
last_payments = [p[-1] for p in plans]
n_uneven = len([p for p in plans if abs(p[-1] - p[0]) > 0.001])
"""
_add("typed2", loop=_SCH, fast=_SCH, wrong=_SCH.replace("[round(annual - first * (payments - 1), 2)]", "[first]"))
_RAT = """# file: rating.py
RATES = {20: 1.1, 30: 1.6, 40: 2.9, 50: 5.6, 60: 10.8}

def rate_for(age):
    return RATES[age // 10 * 10]

def premium(age, cover):
    return rate_for(age) * cover / 1000

# file: main.py
from rating import premium
total = sum([premium(a, c) for a, c in zip(age, cover)])
"""
_add("modules1", loop=_RAT, fast=_RAT, wrong=_RAT.replace("50: 5.6", "50: 5.0"))
_CHK = """# file: checks.py
import re

def valid_id(code):
    return re.fullmatch(r"POL-\\d{6}", code.strip()) is not None

def valid_amount(text):
    try:
        return float(text) > 0
    except ValueError:
        return False

# file: main.py
import checks
ok_id = [checks.valid_id(c) for c in ids]
ok = [i and checks.valid_amount(a) for i, a in zip(ok_id, amounts)]
n_valid = sum(ok)
valid_total = sum([float(a) for a, k in zip(amounts, ok) if k])
n_bad_id = len(ids) - sum(ok_id)
"""
_add("modules2", loop=_CHK, fast=_CHK, wrong=_CHK.replace("code.strip()", "code"))
_add("linechart",
loop="""rate = []
for i in range(len(inforce)):
    rate.append(lapses[i] / inforce[i])
worst_month = rate.index(max(rate)) + 1
fig, ax = plt.subplots()
ax.plot(range(1, 25), rate)
ax.set_title("Monthly lapse rate")
ax.set_xlabel("Month")
ax.set_ylabel("Lapse rate")
""",
fast="""rate = lapses / inforce
worst_month = rate.argmax() + 1
fig, ax = plt.subplots()
ax.plot(np.arange(1, 25), rate)
ax.set(title="Monthly lapse rate", xlabel="Month", ylabel="Lapse rate")
""",
wrong="""rate = lapses / inforce
worst_month = rate.argmax() + 1
fig, ax = plt.subplots()
ax.plot(np.arange(1, 25), rate)
ax.set_title("Monthly lapse rate")
""")
_PT = """import pytest

def test_basic():
    assert payout(12000, 1000, 50000) == 11000

def test_limit():
    assert payout(90000, 1000, 50000) == 50000

def test_under_excess():
    assert payout(500, 1000, 50000) == 0

def test_order():
    assert payout(50500, 1000, 50000) == 49500

def test_negative():
    with pytest.raises(ValueError):
        payout(-1, 1000, 50000)
"""
_add("testfix", loop=_PT, fast=_PT, wrong=_PT.replace("def test_negative():\n    with pytest.raises(ValueError):\n        payout(-1, 1000, 50000)\n", ""))
_FAM = """# file: catalogue.py
RATES = [0.0, 0.9, 1.1, 1.6, 2.9, 5.6, 10.8, 19.5]

class Product:
    def __init__(self, cover):
        self.cover = cover

    def rate(self, age):
        raise NotImplementedError

    def premium(self, age):
        return self.rate(age) * self.cover / 1000

class Funeral(Product):
    def __init__(self, cover):
        if cover > 100_000:
            raise ValueError("funeral cover is at most R100 000")
        super().__init__(cover)

    def rate(self, age):
        return 4.5

class Life(Product):
    def rate(self, age):
        return RATES[age // 10]

class Disability(Life):
    def rate(self, age):
        return super().rate(age) * 1.4

def make(code: str, cover: float) -> Product:
    \"\"\"Build the right product for a code: FUN, LIF or DIS.\"\"\"
    kinds = {"FUN": Funeral, "LIF": Life, "DIS": Disability}
    if code not in kinds:
        raise ValueError(f"unknown product code {code}")
    return kinds[code](cover)

# file: main.py
from catalogue import make
by = {}
n_refused = 0
for code, age, cover in zip(applications["code"], applications["age"], applications["cover"]):
    try:
        p = make(code, cover).premium(age)
    except ValueError:
        n_refused += 1
        continue
    by[code] = by.get(code, 0) + p
by_product = pd.Series(by)
total_premium = by_product.sum()
"""
_add("superoop", loop=_FAM, fast=_FAM, wrong=_FAM.replace("return super().rate(age) * 1.4", "return RATES[age // 10] * 1.5"))

# ---- stage 7: simulation and statistics
_add("seedpractice",
loop="""rng = np.random.default_rng(seed)
draws = rng.random((12, len(lapse_prob))) < lapse_prob
alive = np.ones(len(lapse_prob), dtype=bool)
inforce = []
for t in range(12):
    alive = alive & ~draws[t]
    inforce.append(alive.sum())
retention = inforce[-1] / len(lapse_prob)
premium_kept = premium[alive].sum()
""",
fast="""gone = np.logical_or.accumulate(np.random.default_rng(seed).random((12, len(lapse_prob))) < lapse_prob, axis=0)
inforce = len(lapse_prob) - gone.sum(axis=1)
retention = inforce[-1] / len(lapse_prob)
premium_kept = premium[~gone[-1]].sum()
""",
wrong="""gone = np.random.default_rng(seed).random((12, len(lapse_prob))) < lapse_prob
inforce = len(lapse_prob) - gone.sum(axis=1)
retention = inforce[-1] / len(lapse_prob)
premium_kept = premium[~gone[-1]].sum()
""")
_add("aggregate",
loop="""rng = np.random.default_rng(seed)
counts = rng.poisson(expected_claims, sims)
sizes = rng.lognormal(mu, sigma, counts.sum())
totals = np.zeros(sims)
k = 0
for i in range(sims):
    totals[i] = sizes[k:k + counts[i]].sum()
    k += counts[i]
mean_total = totals.mean()
p_over = (totals > budget).mean()
""",
fast="""rng = np.random.default_rng(seed)
counts = rng.poisson(expected_claims, sims)
sizes = rng.lognormal(mu, sigma, counts.sum())
totals = np.bincount(np.repeat(np.arange(sims), counts), weights=sizes, minlength=sims)
mean_total = totals.mean()
p_over = (totals > budget).mean()
""",
wrong="""rng = np.random.default_rng(seed)
counts = rng.poisson(expected_claims, sims)
sizes = rng.lognormal(mu, sigma, sims)
totals = counts * sizes
mean_total = totals.mean()
p_over = (totals > budget).mean()
""")
_add("mcci",
loop="""import math
costs = np.random.default_rng(seed).lognormal(mu, sigma, sims)
mean_cost = costs.mean()
sd = costs.std(ddof=1)
se = sd / math.sqrt(sims)
ci_low = mean_cost - 1.96 * se
ci_high = mean_cost + 1.96 * se
sims_needed = math.ceil((1.96 * sd / target) ** 2)
""",
fast="""costs = np.random.default_rng(seed).lognormal(mu, sigma, sims)
mean_cost, sd = costs.mean(), costs.std(ddof=1)
se = sd / np.sqrt(sims)
ci_low, ci_high = mean_cost - 1.96 * se, mean_cost + 1.96 * se
sims_needed = int(np.ceil((1.96 * sd / target) ** 2))
""",
wrong="""costs = np.random.default_rng(seed).lognormal(mu, sigma, sims)
mean_cost, sd = costs.mean(), costs.std(ddof=1)
se = sd
ci_low, ci_high = mean_cost - 1.96 * se, mean_cost + 1.96 * se
sims_needed = int(np.ceil((1.96 * sd / target) ** 2))
""")
_add("bootstrap",
loop="""rng = np.random.default_rng(seed)
picks = rng.choice(claims, (B, len(claims)))
boot_means = []
for row in picks:
    boot_means.append(row.mean())
ci_low = np.percentile(boot_means, 2.5)
ci_high = np.percentile(boot_means, 97.5)
""",
fast="""boot_means = np.random.default_rng(seed).choice(claims, (B, len(claims))).mean(axis=1)
ci_low, ci_high = np.percentile(boot_means, [2.5, 97.5])
""",
wrong="""boot_means = np.random.default_rng(seed).choice(claims, (B, len(claims)), replace=False).mean(axis=1) if False else np.random.default_rng(seed).choice(claims, (B, len(claims))).mean(axis=1)
ci_low, ci_high = np.percentile(boot_means, [5, 95])
""")
_add("fitmom",
loop="""import math
from statistics import NormalDist
n = len(claims)
mean = sum(claims) / n
var = sum([(c - mean) ** 2 for c in claims]) / n
s2 = math.log(1 + var / mean ** 2)
mu = math.log(mean) - s2 / 2
sigma = math.sqrt(s2)
p_model = 1 - NormalDist().cdf((math.log(limit) - mu) / sigma)
p_observed = len([c for c in claims if c > limit]) / n
""",
fast="""from statistics import NormalDist
s2 = np.log(1 + claims.var() / claims.mean() ** 2)
mu, sigma = np.log(claims.mean()) - s2 / 2, np.sqrt(s2)
p_model = 1 - NormalDist(mu, sigma).cdf(np.log(limit))
p_observed = (claims > limit).mean()
""",
wrong="""from statistics import NormalDist
s2 = np.log(1 + claims.var() / claims.mean() ** 2)
mu, sigma = np.log(claims.mean()), np.sqrt(s2)
p_model = 1 - NormalDist(mu, sigma).cdf(np.log(limit))
p_observed = (claims > limit).mean()
""")
_add("trend",
loop="""tot = {}
cnt = {}
for y, a in zip(claims["year"], claims["amount"]):
    tot[y] = tot.get(y, 0) + a
    cnt[y] = cnt.get(y, 0) + 1
avg_by_year = pd.Series({y: tot[y] / cnt[y] for y in tot}).sort_index()
b, a = np.polyfit(avg_by_year.index, np.log(avg_by_year.values), 1)
inflation = np.exp(b) - 1
projected = np.exp(a + b * 2026)
""",
fast="""avg_by_year = claims.groupby("year")["amount"].mean()
b, a = np.polyfit(avg_by_year.index, np.log(avg_by_year), 1)
inflation, projected = np.exp(b) - 1, np.exp(a + b * 2026)
""",
wrong="""avg_by_year = claims.groupby("year")["amount"].mean()
b, a = np.polyfit(avg_by_year.index, avg_by_year, 1)
inflation, projected = b / avg_by_year.mean(), a + b * 2026
""")
_add("chisq",
loop="""expected = lives * qx
stat = 0
for a, e in zip(deaths, expected):
    stat += (a - e) ** 2 / e
sims_d = np.random.default_rng(seed).binomial(lives, qx, (sims, len(lives)))
sim_stats = ((sims_d - expected) ** 2 / expected).sum(axis=1)
p_value = (sim_stats >= stat).mean()
verdict = "review" if p_value < 0.05 else "keep"
""",
fast="""expected = lives * qx
stat = ((deaths - expected) ** 2 / expected).sum()
D = np.random.default_rng(seed).binomial(lives, qx, (sims, len(lives)))
p_value = (((D - expected) ** 2 / expected).sum(axis=1) >= stat).mean()
verdict = "review" if p_value < 0.05 else "keep"
""",
wrong="""expected = lives * qx
stat = ((deaths - expected) ** 2 / expected).sum()
D = np.random.default_rng(seed).binomial(lives, qx, (sims, len(lives)))
p_value = (((D - expected) ** 2 / expected).sum(axis=1) <= stat).mean()
verdict = "review" if p_value < 0.05 else "keep"
""")
_TREATY = """rng = np.random.default_rng(seed)
counts = rng.poisson(expected_claims, sims)
x = rng.lognormal(mu, sigma, counts.sum())
year = np.repeat(np.arange(sims), counts)
rec = np.minimum(np.maximum(x - retention, 0), xl_limit)
gross = np.bincount(year, weights=x, minlength=sims)
xl = gross - np.bincount(year, weights=rec, minlength=sims) + xl_premium
quota = gross * (1 - qs_share) + qs_premium
net = np.column_stack([gross, xl, quota])
mean_net = net.mean(axis=0)
var995 = np.quantile(net, 0.995, axis=0)
best = ["none", "xl", "quota"][np.argmin(mean_net + cost_of_capital * (var995 - mean_net))]
"""
_add("supersim", loop=_TREATY, fast=_TREATY, wrong=_TREATY.replace("np.minimum(np.maximum(x - retention, 0), xl_limit)", "np.maximum(x - retention, 0)"))

# ---- varied practice (Dec 15): tasks that used to repeat another task's operation were replaced
for _old in ("avgprem", "commfn", "lapsefn", "crosssell", "outliers", "clipfn", "annuity", "smokerrates"):
    for _d in (LOOP, FAST, WRONG, PLAIN):
        _d.pop(_old, None)

_add("abovavg",
loop="""total = 0
for p in premiums:
    total = total + p
average = total / len(premiums)
n_above = 0
for p in premiums:
    if p > average:
        n_above = n_above + 1
""",
plain="""average = sum(premiums) / len(premiums)
n_above = len([p for p in premiums if p > average])
""",
fast="""a = np.array(premiums)
average = a.mean()
n_above = (a > average).sum()
""",
wrong="""average = sum(premiums) / len(premiums)
n_above = len([p for p in premiums if p > premiums[len(premiums) // 2]])
""")

_add("trimfn",
loop="""def trimmed_mean(values, cut=1):
    s = sorted(values)
    total = 0
    count = 0
    for v in s[cut:len(s) - cut]:
        total = total + v
        count = count + 1
    return total / count

by_branch = {}
for name in sales:
    by_branch[name] = trimmed_mean(sales[name])
best_branch = None
for name in by_branch:
    if best_branch is None or by_branch[name] > by_branch[best_branch]:
        best_branch = name
""",
plain="""def trimmed_mean(values, cut=1):
    s = sorted(values)[cut:len(values) - cut]
    return sum(s) / len(s)

by_branch = {k: trimmed_mean(v) for k, v in sales.items()}
best_branch = max(by_branch, key=by_branch.get)
""",
fast="""def trimmed_mean(values, cut=1):
    return np.sort(values)[cut:len(values) - cut].mean()

by_branch = pd.DataFrame(sales).apply(np.sort).iloc[1:-1].mean()
best_branch = by_branch.idxmax()
""",
wrong="""def trimmed_mean(values, cut=1):
    s = sorted(values)[cut:]
    return sum(s) / len(s)

by_branch = {k: trimmed_mean(v) for k, v in sales.items()}
best_branch = max(by_branch, key=by_branch.get)
""")

_add("behindfn",
loop="""def months_behind(history):
    n = 0
    for letter in reversed(history):
        if letter == "M":
            n = n + 1
        else:
            break
    return n

n_behind = 0
owed = 0
for h, p in zip(history, premiums):
    b = months_behind(h)
    if b > 0:
        n_behind = n_behind + 1
    owed = owed + b * p
""",
plain="""def months_behind(history):
    return len(history) - len(history.rstrip("M"))

b = [months_behind(h) for h in history]
n_behind = len([x for x in b if x > 0])
owed = sum([x * p for x, p in zip(b, premiums)])
""",
fast="""def months_behind(history):
    return len(history) - len(history.rstrip("M"))

s = pd.Series(history)
b = s.str.len() - s.str.rstrip("M").str.len()
n_behind = (b > 0).sum()
owed = (b * np.array(premiums)).sum()
""",
wrong="""def months_behind(history):
    return history.count("M")

b = [months_behind(h) for h in history]
n_behind = len([x for x in b if x > 0])
owed = sum([x * p for x, p in zip(b, premiums)])
""")

_add("territory",
loop="""covered = set()
shared = set()
for agent in areas:
    for code in areas[agent]:
        if code in covered:
            shared.add(code)
        covered.add(code)
gaps = set()
for code in leads:
    if code not in covered:
        gaps.add(code)
n_uncovered = len(gaps)
n_shared = len(shared)
""",
plain="""counts = {}
for codes in areas.values():
    for c in codes:
        counts[c] = counts.get(c, 0) + 1
n_uncovered = len(set(leads) - set(counts))
n_shared = len([c for c in counts if counts[c] >= 2])
""",
fast="""counts = pd.Series(areas).explode().value_counts()
n_uncovered = (~pd.Series(leads).drop_duplicates().isin(counts.index)).sum()
n_shared = (counts >= 2).sum()
""",
wrong="""covered = set().union(*areas.values())
n_uncovered = len([c for c in leads if c not in covered])
n_shared = 0
""")

_add("worstweek",
loop="""weekly = []
for i in range(len(daily) - 6):
    t = 0
    for d in daily[i:i + 7]:
        t = t + d
    weekly.append(t)
worst_start = 0
for i in range(len(weekly)):
    if weekly[i] > weekly[worst_start]:
        worst_start = i
worst_total = weekly[worst_start]
""",
fast="""c = np.concatenate([[0], np.cumsum(daily)])
weekly = c[7:] - c[:-7]
worst_start = weekly.argmax()
worst_total = weekly[worst_start]
""",
wrong="""weekly = daily[:-6] * 7
worst_start = weekly.argmax()
worst_total = weekly[worst_start]
""")

_add("pvfn",
loop="""def pv(amount, rate, years):
    return amount / (1 + rate) ** years

values = []
for a, y in zip(amount, years):
    values.append(pv(a, rate, y))
saving = 0
for a, v in zip(amount, values):
    saving = saving + a - v
""",
fast="""def pv(amount, rate, years):
    return amount / (1 + rate) ** years

values = pv(amount, rate, years)
saving = (amount - values).sum()
""",
wrong="""def pv(amount, rate, years):
    return amount * (1 - rate) ** years

values = pv(amount, rate, years)
saving = (amount - values).sum()
""")

_add("pensaudit",
loop="""fair = []
n_short = 0
shortfall = 0
worst = 0
biggest = None
for i in range(len(age)):
    f = pension[i] * ax[age[i]]
    fair.append(f)
    gap = f - quoted[i]
    if quoted[i] < f * 0.98:
        n_short = n_short + 1
        shortfall = shortfall + gap
    if biggest is None or gap > biggest:
        biggest = gap
        worst = i
""",
fast="""fair = pension * ax[age]
gap = fair - quoted
short = quoted < fair * 0.98
n_short = short.sum()
shortfall = gap[short].sum()
worst = gap.argmax()
""",
wrong="""fair = pension * ax[age]
gap = fair - quoted
n_short = (gap > 0).sum()
shortfall = gap[gap > 0].sum()
worst = gap.argmax()
""")

_add("ratemoves",
loop="""change = []
for a, t in zip(age, term):
    r = (a - 20) // 10
    c = t // 5 - 1
    change.append(new_rates[r, c] - old_rates[r, c])
n_up = 0
for x in change:
    if x > 0:
        n_up = n_up + 1
worst_row, worst_col, best = 0, 0, None
for r in range(new_rates.shape[0]):
    for c in range(new_rates.shape[1]):
        d = new_rates[r, c] - old_rates[r, c]
        if best is None or d > best:
            best, worst_row, worst_col = d, r, c
""",
fast="""diff = new_rates - old_rates
change = diff[(age - 20) // 10, term // 5 - 1]
n_up = (change > 0).sum()
worst_row, worst_col = np.unravel_index(diff.argmax(), diff.shape)
""",
wrong="""diff = new_rates - old_rates
change = diff[(age - 20) // 10, term // 5 - 1]
n_up = (change > 0).sum()
worst_row = diff.argmax()
worst_col = 0
""")


# ---- the bosses as they are now: every idea in the stage, plus older ones
_CLOSEDAY = '''def parse_line(line):
    parts = line.strip().upper().replace(",", " ").replace("R", "").split()
    if not parts:
        return None
    return (parts[0], float(parts[1]))

received = {}
unknown_total = 0
seen = set()
for line in statement:
    got = parse_line(line)
    if got is None:
        continue
    ref, amount = got
    seen.add(ref)
    if ref in billed:
        received[ref] = received.get(ref, 0) + amount
    else:
        unknown_total += amount

counts = {"paid": 0, "short": 0, "over": 0, "unpaid": 0}
outstanding = 0
for ref, due in billed.items():
    got = round(received.get(ref, 0), 2)
    if got == 0:
        counts["unpaid"] += 1
    elif got < due:
        counts["short"] += 1
    elif got > due:
        counts["over"] += 1
    else:
        counts["paid"] += 1
    outstanding += max(due - received.get(ref, 0), 0)
n_unpaid = counts["unpaid"]
held_paid = len(set(on_hold) & seen)
'''
_CLOSEDAY_FAST = '''def parse_line(line):
    parts = line.strip().upper().replace(",", " ").replace("R", "").split()
    if not parts:
        return None
    return (parts[0], float(parts[1]))

s = pd.Series(statement).str.upper().str.replace(",", " ").str.replace("R", "").str.split()
s = s[s.str.len() == 2]
refs = s.str[0]
got = s.str[1].astype(float).groupby(refs).sum()
due = pd.Series(billed)
unknown_total = got[~got.index.isin(due.index)].sum()
rec = got.reindex(due.index, fill_value=0)
r = rec.round(2)
status = np.select([r == 0, r < due, r > due], ["unpaid", "short", "over"], "paid")
counts = {k: (status == k).sum() for k in ["paid", "short", "over", "unpaid"]}
n_unpaid = counts["unpaid"]
outstanding = (due - rec).clip(lower=0).sum()
held_paid = pd.Series(on_hold).drop_duplicates().isin(refs).sum()
'''
_add("closeday", loop=_CLOSEDAY, fast=_CLOSEDAY_FAST, plain=_CLOSEDAY,
     wrong=_CLOSEDAY.replace("held_paid = len(set(on_hold) & seen)", "held_paid = len([r for r in on_hold if r in seen])"))

_DEBITDAY_FAST = '''def debit_amount(premium, arrears):
    return np.minimum(premium + arrears, 2 * premium)

ok = ~np.isnan(premium)
manual = ok & (bounced >= 2)
go = ok & ~manual
amount = np.where(go, debit_amount(premium, arrears), 0.0)
paid = amount[go]
n_debited = go.sum()
n_manual = manual.sum()
collected = paid.sum()
first_week = amount[go & (debit_day <= 7)].sum()
median_debit = np.median(paid)
p90_debit = np.percentile(paid, 90)
bounce_counts = {k: (bounced[ok] == k).sum() for k in range(4)}
'''
_add("debitday", fast=_DEBITDAY_FAST, wrong=_DEBITDAY_FAST.replace("np.percentile(paid, 90)", "np.percentile(amount, 90)"),
     loop='''def debit_amount(premium, arrears):
    return np.minimum(premium + arrears, 2 * premium)

amount = np.zeros(len(premium))
n_debited = n_manual = 0
collected = first_week = 0.0
bounce_counts = {0: 0, 1: 0, 2: 0, 3: 0}
for i in range(len(premium)):
    if np.isnan(premium[i]):
        continue
    bounce_counts[int(bounced[i])] += 1
    if bounced[i] >= 2:
        n_manual += 1
        continue
    a = min(premium[i] + arrears[i], 2 * premium[i])
    amount[i] = a
    n_debited += 1
    collected += a
    if debit_day[i] <= 7:
        first_week += a
paid = amount[~np.isnan(premium) & (bounced < 2)]
median_debit = np.median(paid)
p90_debit = np.percentile(paid, 90)
''')

_SCHEME_FAST = '''band = np.minimum(age // 10 - 1, 5)
r = rate[band, smoker.astype(int)]
cover = salary * multiple[grade]
premium = r * cover / 1000
total = premium.sum()
by_cap = (r[:, None] * np.minimum(cover[:, None], caps) / 1000).sum(axis=0)
n_over_cap = (cover > caps.max()).sum()
grade_mean = np.bincount(grade, weights=premium, minlength=4) / np.maximum(np.bincount(grade, minlength=4), 1)
smoker_share = premium[smoker].sum() / total
'''
_add("schemequote", fast=_SCHEME_FAST, wrong=_SCHEME_FAST.replace("cover > caps.max()", "cover >= caps.min()"),
     loop='''premium = np.zeros(len(age))
by_cap = np.zeros(len(caps))
n_over_cap = 0
sums, ns = np.zeros(4), np.zeros(4)
for i in range(len(age)):
    r = rate[min(age[i] // 10 - 1, 5), int(smoker[i])]
    cover = salary[i] * multiple[grade[i]]
    premium[i] = r * cover / 1000
    for j in range(len(caps)):
        by_cap[j] += r * min(cover, caps[j]) / 1000
    if cover > caps.max():
        n_over_cap += 1
    sums[grade[i]] += premium[i]
    ns[grade[i]] += 1
total = premium.sum()
grade_mean = sums / np.maximum(ns, 1)
smoker_share = premium[smoker].sum() / total
''')

_BANKCLOSE = '''import csv, re
from datetime import date

def bank_amount(text):
    try:
        return float(text.strip().replace(",", ""))
    except ValueError:
        raise ValueError(f"can't read {text!r}")

by_policy = {}
unmatched, bad_rows, k, n_weekend = [], 0, 0, 0
with open("bank.csv") as f:
    for row in csv.DictReader(f):
        if not row["date"].startswith(month):
            continue
        try:
            a = bank_amount(row["amount"])
        except ValueError:
            bad_rows += 1
            continue
        k += 1
        if date.fromisoformat(row["date"]).weekday() >= 5:
            n_weekend += 1
        m = re.search(r"POL[- ]?(\\d{6})", row["narrative"], re.I)
        if m:
            p = "POL-" + m.group(1)
            by_policy[p] = by_policy.get(p, 0) + a
        else:
            unmatched.append((row["date"], a))
with open("unmatched.csv", "w") as f:
    f.write("date,amount\\n")
    for d, a in unmatched:
        f.write(f"{d},{a:.2f}\\n")
big_payers = {p: v for p, v in by_policy.items() if v > 2000}
summary = f"{month}: {k} payments, R{sum(by_policy.values()):,.2f} matched, R{sum(a for _, a in unmatched):,.2f} unmatched, {bad_rows} unreadable"
'''
_add("bankclose", loop=_BANKCLOSE, fast=_BANKCLOSE, wrong=_BANKCLOSE.replace("weekday() >= 5", "weekday() >= 6"))

_RECOV = '''pol = pd.read_csv("policies.csv")
cl = claims.drop_duplicates()
cl = cl.assign(policy_id=cl["policy_id"].str.strip().str.upper(),
               amount=cl["amount"].str.replace("R", "").str.replace(" ", "").astype(float),
               year=pd.to_datetime(cl["loss_date"], format="mixed").dt.year)
df = cl.merge(pol, on="policy_id")
df["recovery"] = 0.6 * (df["amount"] - 50_000).clip(lower=0)
recovery_by_product = df.groupby("product")["recovery"].sum().reindex(pol["product"].unique(), fill_value=0)
total_recovery = df["recovery"].sum()
by_year = df.pivot_table(index="year", columns="product", values="recovery", aggfunc="sum", fill_value=0)
summary = f"{(df['amount'] > 50_000).sum()} claims over R50 000, R{total_recovery:,.2f} to recover"
'''
_add("recoveries", fast=_RECOV, wrong=_RECOV.replace('.str.strip().str.upper()', '.str.upper()'),
     loop=_RECOV.replace('df["recovery"] = 0.6 * (df["amount"] - 50_000).clip(lower=0)',
                         'df["recovery"] = [0.6 * max(a - 50_000, 0) for a in df["amount"]]'))

_BOOKOBJ = '''# file: portfolio_tools.py
import pandas as pd

def loss_ratio(claims: float, premium: float) -> float:
    """Claims over premium for one book. A premium of 0 or less can't be right."""
    if premium <= 0:
        raise ValueError("premium must be above 0")
    return claims / premium

class Portfolio:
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

# file: main.py
import pytest
from portfolio_tools import Portfolio, loss_ratio

def test_basic():
    assert loss_ratio(50, 100) == 0.5
    assert loss_ratio(300, 200) == 1.5

def test_bad_premium():
    with pytest.raises(ValueError):
        loss_ratio(10, 0)
    with pytest.raises(ValueError):
        loss_ratio(10, -5)

book = Portfolio(policies)
income_by_region = book.by("region")
stressed_income = book.stressed(stress).income()
c = claims.set_index("region")["claims"]
loss_ratios = {r: loss_ratio(c[r], income_by_region[r]) for r in income_by_region.index}
fig, ax = plt.subplots()
ax.bar(income_by_region.index, income_by_region.values)
ax.set_title("Premium income by region")
'''
_add("bookobject", loop=_BOOKOBJ, fast=_BOOKOBJ, wrong=_BOOKOBJ.replace("    with pytest.raises(ValueError):\n        loss_ratio(10, -5)\n", ""))

_CAPITAL = '''lam = history.mean()
logs = np.log(past_sizes)
mu, sigma = logs.mean(), logs.std()

stat = ((history - lam) ** 2).sum() / lam
H = np.random.default_rng(test_seed).poisson(lam, (sims, len(history)))
hm = H.mean(axis=1)
sim_stat = ((H - hm[:, None]) ** 2).sum(axis=1) / np.where(hm > 0, hm, 1)
p_value = (sim_stat >= stat).mean()
verdict = "Poisson fits" if p_value >= 0.05 else "too spread out"

rng = np.random.default_rng(seed)
counts = rng.poisson(lam, (sims, 12))
sizes = rng.lognormal(mu, sigma, counts.sum())
month = np.repeat(np.arange(sims * 12), counts.ravel())
claims = np.bincount(month, weights=sizes, minlength=sims * 12).reshape(sims, 12)
cash = start_capital + np.cumsum(monthly_premium - claims, axis=1)
low = cash.min(axis=1)
p_ruin = (low < 0).mean()
half = 1.96 * np.sqrt(p_ruin * (1 - p_ruin) / sims)
ruin_ci = np.array([p_ruin - half, p_ruin + half])
extra_capital = max(0, -np.quantile(low, 0.005))
'''
_add("capital", loop=_CAPITAL, fast=_CAPITAL, wrong=_CAPITAL.replace("logs.std()", "logs.std(ddof=1)"))

# Stage 1's plain answers use only what stage 1 teaches: loops, if, functions, dictionaries, sets and
# string methods. Comprehensions wait for stage 4, so none of these use one.
PLAIN.update({
"overdue": """n_overdue = 0
for d in days_late:
    if d > 30:
        n_overdue = n_overdue + 1
worst = max(days_late)
""",
"abovavg": """average = sum(premiums) / len(premiums)
n_above = 0
for p in premiums:
    if p > average:
        n_above = n_above + 1
""",
"agebands": """n_young = 0
n_older = 0
for a in ages:
    if a < 30:
        n_young = n_young + 1
    elif a >= 60:
        n_older = n_older + 1
n_middle = len(ages) - n_young - n_older
""",
"premfn": """def premium(age, cover):
    if age < 40:
        return cover / 1000 * 1.2
    if age < 60:
        return cover / 1000 * 2.5
    return cover / 1000 * 6.0

total = 0
for a, c in zip(ages, covers):
    total = total + premium(a, c)
""",
"instalfn": """def instalment(annual, frequency=12, fee=0):
    return annual / frequency + fee

instalments = []
for a, f in zip(annual, frequency):
    instalments.append(instalment(a, f))
monthly_total = sum(annual) / 12
""",
"trimfn": """def trimmed_mean(values, cut=1):
    s = sorted(values)[cut:len(values) - cut]
    return sum(s) / len(s)

by_branch = {}
for k, v in sales.items():
    by_branch[k] = trimmed_mean(v)
best_branch = max(by_branch, key=by_branch.get)
""",
"behindfn": """def months_behind(history):
    return len(history) - len(history.rstrip("M"))

n_behind = 0
owed = 0
for h, p in zip(history, premiums):
    b = months_behind(h)
    if b > 0:
        n_behind = n_behind + 1
        owed = owed + b * p
""",
"territory": """counts = {}
for codes in areas.values():
    for c in codes:
        counts[c] = counts.get(c, 0) + 1
n_uncovered = len(set(leads) - set(counts))
n_shared = 0
for n in counts.values():
    if n >= 2:
        n_shared = n_shared + 1
""",
"streaks": """n_clean = 0
n_lapsed = 0
longest = 0
for h in history:
    if "M" not in h:
        n_clean = n_clean + 1
    if "MMM" in h:
        n_lapsed = n_lapsed + 1
    for run in h.replace("P", " ").split():
        if len(run) > longest:
            longest = len(run)
""",
})
PLAIN["superpy"] = PLAIN["superpy"].replace(
    'parts = [x.strip() for x in line.split("|")]',
    'parts = []\n    for x in line.split("|"):\n        parts.append(x.strip())').replace(
    'active = [p for p in policies.values() if p["active"]]\nn_active = len(active)\nactive_premium = sum([p["premium"] for p in active])\nby_product = {}\nfor p in active:\n    by_product[p["product"]] = by_product.get(p["product"], 0) + 1',
    'n_active = 0\nactive_premium = 0\nby_product = {}\nfor p in policies.values():\n    if p["active"]:\n        n_active = n_active + 1\n        active_premium = active_premium + p["premium"]\n        by_product[p["product"]] = by_product.get(p["product"], 0) + 1')
assert " for x in " not in PLAIN["superpy"].split("parse_amount")[0] and "active = [" not in PLAIN["superpy"]
PLAIN["ratecard"] = """premiums = []
total = 0
for p, c in zip(product, cover):
    premium = rates[p] * c / 1000
    premiums.append(premium)
    total = total + premium
"""

# Extra practice added later lives in its own file, to keep this one readable.
import os as _os
exec(compile(open(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), "solutions_dense.py")).read(), "solutions_dense.py", "exec"))
