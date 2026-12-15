"""Answers for the extra practice tasks added to the later stages. Run inside solutions.py, which defines _add."""

# ---- stage 3: lookups and broadcasting
_add("bandfees",
loop="""band = []
commission = []
total = 0
for p in premium:
    b = 0
    for k in range(len(edges)):
        if p >= edges[k]:
            b = k
    band.append(b)
    c = p * rates[b]
    commission.append(c)
    total = total + c
""",
fast="""band = np.searchsorted(edges, premium, side="right") - 1
commission = premium * rates[band]
total = commission.sum()
""",
wrong="""band = np.searchsorted(edges, premium) - 1
commission = premium * rates[band]
total = commission.sum()
""")

_add("loyaltyidx",
loop="""discount = []
new_premium = []
saved = 0
for y, p in zip(years, premium):
    d = discount_by_year[min(y, 10)]
    discount.append(d)
    new_premium.append(p * (1 - d))
    saved = saved + p * d
""",
fast="""discount = discount_by_year[np.minimum(years, 10)]
new_premium = premium * (1 - discount)
saved = (premium - new_premium).sum()
""",
wrong="""discount = discount_by_year[np.minimum(years, 9)]
new_premium = premium * (1 - discount)
saved = (premium - new_premium).sum()
""")

_add("sexrates",
loop="""expected = 0
men_expected = 0
for a, s, c in zip(age, sex, sum_assured):
    e = qx[s, a] * c
    expected = expected + e
    if s == 0:
        men_expected = men_expected + e
women_share = (expected - men_expected) / expected
""",
fast="""e = qx[sex, age] * sum_assured
expected = e.sum()
men_expected = e[sex == 0].sum()
women_share = e[sex == 1].sum() / expected
""",
wrong="""e = qx[0, age] * sum_assured
expected = e.sum()
men_expected = e[sex == 0].sum()
women_share = e[sex == 1].sum() / expected
""")

_add("claimgrid",
loop="""counts = []
for r in range(5):
    counts.append([0, 0, 0, 0])
for r, p in zip(region, product):
    counts[r][p] = counts[r][p] + 1
row_totals = [sum(row) for row in counts]
busiest_region = row_totals.index(max(row_totals))
col_totals = [sum(counts[r][p] for r in range(5)) for p in range(4)]
busiest_product = col_totals.index(max(col_totals))
""",
fast="""counts = np.bincount(region * 4 + product, minlength=20).reshape(5, 4)
busiest_region = counts.sum(axis=1).argmax()
busiest_product = counts.sum(axis=0).argmax()
""",
wrong="""counts = np.bincount(region * 5 + product, minlength=25)[:20].reshape(5, 4)
busiest_region = counts.sum(axis=1).argmax()
busiest_product = counts.sum(axis=0).argmax()
""")

_add("ratereview",
loop="""new_rates = rates.copy()
for r in range(3, 5):
    for c in range(4):
        new_rates[r, c] = min(rates[r, c] * increase, cap)
premium = []
extra = 0
for a, t, c in zip(age, term, cover):
    row = (a - 20) // 10
    col = t // 5 - 1
    p = new_rates[row, col] * c / 1000
    premium.append(p)
    extra = extra + p - rates[row, col] * c / 1000
""",
fast="""new_rates = rates.copy()
new_rates[3:, :] = new_rates[3:, :] * increase
new_rates = np.minimum(new_rates, cap)
row, col = (age - 20) // 10, term // 5 - 1
premium = new_rates[row, col] * cover / 1000
extra = (premium - rates[row, col] * cover / 1000).sum()
""",
wrong="""new_rates = rates.copy()
new_rates[3:, :] = new_rates[3:, :] * increase
row, col = (age - 20) // 10, term // 5 - 1
premium = new_rates[row, col] * cover / 1000
extra = (premium - rates[row, col] * cover / 1000).sum()
""")

_add("discgrid",
loop="""factors = np.zeros((5, 31))
for r in range(5):
    for t in range(1, 31):
        factors[r, t] = factors[r, t - 1] + (1 + rates[r]) ** -t
pv = np.zeros((len(payment), 5))
totals = [0, 0, 0, 0, 0]
for i in range(len(payment)):
    for r in range(5):
        pv[i, r] = payment[i] * factors[r, term[i]]
        totals[r] = totals[r] + pv[i, r]
spread = totals[0] - totals[4]
""",
fast="""factors = np.cumsum((1 + rates[:, None]) ** -np.arange(31), axis=1) - 1
pv = payment[:, None] * factors[:, term].T
totals = pv.sum(axis=0)
spread = totals[0] - totals[-1]
""",
wrong="""factors = np.cumsum((1 + rates[:, None]) ** -np.arange(31), axis=1)
pv = payment[:, None] * factors[:, term].T
totals = pv.sum(axis=0)
spread = totals[0] - totals[-1]
""")

_add("coveropts",
loop="""premium = np.zeros((len(age), 4))
affordable = [0, 0, 0, 0]
best_cover = []
for i in range(len(age)):
    best = 0
    for j in range(4):
        premium[i, j] = qx[age[i]] * covers[j] * loading
        if premium[i, j] <= budget[i]:
            affordable[j] = affordable[j] + 1
            best = covers[j]
    best_cover.append(best)
""",
fast="""premium = qx[age][:, None] * covers * loading
ok = premium <= budget[:, None]
affordable = ok.sum(axis=0)
best_cover = np.where(ok, covers, 0).max(axis=1)
""",
wrong="""premium = qx[age][:, None] * covers * loading
ok = premium < budget[:, None]
affordable = ok.sum(axis=1)
best_cover = np.where(ok, covers, 0).max(axis=1)
""")

_add("nearest",
loop="""nearest = []
per_branch = [0] * 8
farthest = 0
for x, y in zip(client_x, client_y):
    best, best_d = 0, None
    for b in range(8):
        d = ((x - branch_x[b]) ** 2 + (y - branch_y[b]) ** 2) ** 0.5
        if best_d is None or d < best_d:
            best, best_d = b, d
    nearest.append(best)
    per_branch[best] = per_branch[best] + 1
    farthest = max(farthest, best_d)
""",
fast="""d = np.sqrt((client_x[:, None] - branch_x) ** 2 + (client_y[:, None] - branch_y) ** 2)
nearest = d.argmin(axis=1)
per_branch = np.bincount(nearest, minlength=8)
farthest = d.min(axis=1).max()
""",
wrong="""d = np.sqrt((client_x[:, None] - branch_x) ** 2 + (client_y[:, None] - branch_y) ** 2)
nearest = d.argmin(axis=1)
per_branch = np.bincount(nearest, minlength=8)
farthest = d.max()
""")

_add("survcurve",
loop="""survival = []
expected_years = []
n_likely = 0
for a in age:
    row = np.cumprod(1 - qx[a + np.arange(20)])
    survival.append(row)
    expected_years.append(row.sum())
    if row[-1] > 0.9:
        n_likely = n_likely + 1
""",
fast="""survival = np.cumprod(1 - qx[age[:, None] + np.arange(20)], axis=1)
expected_years = survival.sum(axis=1)
n_likely = (survival[:, -1] > 0.9).sum()
""",
wrong="""survival = np.cumprod(1 - qx[age[:, None] + np.arange(20)], axis=0)
expected_years = survival.sum(axis=1)
n_likely = (survival[:, -1] > 0.9).sum()
""")

_add("paygrid",
loop="""per_policy = []
per_month = np.zeros(12)
n_missed3 = 0
for row in paid:
    per_policy.append(row.sum())
    per_month = per_month + row
    if (row == 0).sum() >= 3:
        n_missed3 = n_missed3 + 1
worst_month = per_month.argmin()
""",
fast="""per_policy = paid.sum(axis=1)
per_month = paid.sum(axis=0)
n_missed3 = ((paid == 0).sum(axis=1) >= 3).sum()
worst_month = per_month.argmin()
""",
wrong="""per_policy = paid.sum(axis=1)
per_month = paid.sum(axis=0)
n_missed3 = ((paid == 0).sum(axis=0) >= 3).sum()
worst_month = per_month.argmin()
""")

_add("annuityval",
loop="""annuity = []
total_cost = 0
n_over = 0
v = (1 + interest) ** -np.arange(1, 31)
for a, p in zip(age, pension):
    value = (np.cumprod(1 - qx[a + np.arange(30)]) * v).sum()
    annuity.append(value)
    total_cost = total_cost + p * value
    if value > 10:
        n_over = n_over + 1
share_over_10 = n_over / len(age)
""",
fast="""survival = np.cumprod(1 - qx[age[:, None] + np.arange(30)], axis=1)
annuity = (survival * (1 + interest) ** -np.arange(1, 31)).sum(axis=1)
total_cost = (pension * annuity).sum()
share_over_10 = (annuity > 10).mean()
""",
wrong="""survival = np.cumprod(1 - qx[age[:, None] + np.arange(30)], axis=1)
annuity = (survival * (1 + interest) ** -np.arange(30)).sum(axis=1)
total_cost = (pension * annuity).sum()
share_over_10 = (annuity > 10).mean()
""")

# ---- stage 2: numpy arrays and masks
_add("minprem",
loop="""charged = []
n_floored = 0
uplift = 0
for p in premium:
    c = round(max(p, minimum))
    charged.append(c)
    if p < minimum:
        n_floored = n_floored + 1
    uplift = uplift + c - p
""",
fast="""charged = np.round(np.maximum(premium, minimum))
n_floored = (premium < minimum).sum()
uplift = (charged - premium).sum()
""",
wrong="""charged = np.round(np.maximum(premium, minimum))
n_floored = (premium < minimum).sum()
uplift = (np.maximum(premium, minimum) - premium).sum()
""")

_add("referrals",
loop="""refer = []
n_refer = 0
refer_cover = 0
for i in range(len(age)):
    r = (age[i] >= 50 and sum_assured[i] > 1_500_000) or bmi[i] >= 38 or (diabetic[i] and age[i] >= 30)
    refer.append(r)
    if r:
        n_refer = n_refer + 1
        refer_cover = refer_cover + sum_assured[i]
""",
fast="""refer = ((age >= 50) & (sum_assured > 1_500_000)) | (bmi >= 38) | (diabetic & ~(age < 30))
n_refer = refer.sum()
refer_cover = sum_assured[refer].sum()
""",
wrong="""refer = (age >= 50) & (sum_assured > 1_500_000) | (bmi >= 38) | diabetic
n_refer = refer.sum()
refer_cover = sum_assured[refer].sum()
""")

_add("riskclass",
loop="""n_preferred = 0
n_standard = 0
n_rated = 0
for a, s, b in zip(age, smoker, bmi):
    if s or b >= 35:
        n_rated = n_rated + 1
    elif a < 40 and b < 30:
        n_preferred = n_preferred + 1
    else:
        n_standard = n_standard + 1
rated_share = n_rated / len(age)
""",
fast="""rated = smoker | (bmi >= 35)
preferred = ~smoker & (age < 40) & (bmi < 30)
n_rated = rated.sum()
n_preferred = preferred.sum()
n_standard = len(age) - n_rated - n_preferred
rated_share = rated.mean()
""",
wrong="""rated = smoker | (bmi > 35)
preferred = ~smoker & (age < 40) & (bmi < 30)
n_rated = rated.sum()
n_preferred = preferred.sum()
n_standard = len(age) - n_rated - n_preferred
rated_share = rated.mean()
""")

_add("outliers",
loop="""q1, q3 = np.percentile(claims, [25, 75])
limit = q3 + 1.5 * (q3 - q1)
n_outliers = 0
out_total = 0
typical_total = 0
for c in claims:
    if c > limit:
        n_outliers = n_outliers + 1
        out_total = out_total + c
    else:
        typical_total = typical_total + c
typical_mean = typical_total / (len(claims) - n_outliers)
outlier_share = out_total / (out_total + typical_total)
""",
fast="""q1, q3 = np.percentile(claims, [25, 75])
limit = q3 + 1.5 * (q3 - q1)
out = claims > limit
n_outliers = out.sum()
typical_mean = claims[~out].mean()
outlier_share = claims[out].sum() / claims.sum()
""",
wrong="""q1, q3 = np.percentile(claims, [25, 75])
limit = q3 + 1.5 * q3
out = claims > limit
n_outliers = out.sum()
typical_mean = claims[~out].mean()
outlier_share = claims[out].sum() / claims.sum()
""")

_add("taxfn",
loop="""def lump_tax(amount):
    return (0.18 * np.clip(amount - 550_000, 0, 220_000) + 0.27 * np.clip(amount - 770_000, 0, 385_000)
            + 0.36 * np.maximum(amount - 1_155_000, 0))

tax = []
total_tax = 0
n_free = 0
for a in amount:
    t = lump_tax(a)
    tax.append(t)
    total_tax = total_tax + t
    if a <= 550_000:
        n_free = n_free + 1
""",
fast="""def lump_tax(amount):
    return (0.18 * np.clip(amount - 550_000, 0, 220_000) + 0.27 * np.clip(amount - 770_000, 0, 385_000)
            + 0.36 * np.maximum(amount - 1_155_000, 0))

tax = lump_tax(amount)
total_tax = tax.sum()
n_free = (amount <= 550_000).sum()
""",
wrong="""def lump_tax(amount):
    return 0.18 * np.maximum(amount - 550_000, 0)

tax = lump_tax(amount)
total_tax = tax.sum()
n_free = (amount <= 550_000).sum()
""")

_add("topclaims",
loop="""top = []
for i in range(len(claims)):
    c = claims[i]
    if len(top) < 10 or c > top[-1][0]:
        top.append((c, i))
        top.sort(reverse=True)
        top = top[:10]
top10 = [c for c, i in top]
top10_pos = [i for c, i in top]
top10_share = sum(top10) / claims.sum()
""",
fast="""top10_pos = np.argsort(claims)[::-1][:10]
top10 = claims[top10_pos]
top10_share = top10.sum() / claims.sum()
""",
wrong="""top10_pos = np.argsort(claims)[:10]
top10 = claims[top10_pos]
top10_share = top10.sum() / claims.sum()
""")

_add("brokercodes",
loop="""totals = {}
for b, p in zip(broker, premium):
    totals[b] = totals.get(b, 0) + p
n_brokers = len(totals)
ranked = sorted(totals, key=totals.get, reverse=True)
top5 = ranked[:5]
top5_share = sum(totals[b] for b in top5) / premium.sum()
""",
fast="""codes, where = np.unique(broker, return_inverse=True)
totals = np.bincount(where, weights=premium)
n_brokers = len(codes)
order = np.argsort(totals)[::-1][:5]
top5 = codes[order]
top5_share = totals[order].sum() / premium.sum()
""",
wrong="""codes, where = np.unique(broker, return_inverse=True)
totals = np.bincount(where, weights=premium)
n_brokers = len(codes)
order = np.argsort(totals)[:5]
top5 = codes[order]
top5_share = totals[order].sum() / premium.sum()
""")

_add("paretoclaims",
loop="""big = sorted(claims, reverse=True)
total = claims.sum()
running_share = []
run = 0
n_half = 0
for c in big:
    run = run + c
    running_share.append(run / total)
    if run / total < 0.5:
        n_half = n_half + 1
n_half = n_half + 1
share_of_claims = n_half / len(claims)
""",
fast="""big = np.sort(claims)[::-1]
running_share = np.cumsum(big) / big.sum()
n_half = (running_share < 0.5).sum() + 1
share_of_claims = n_half / len(claims)
""",
wrong="""big = np.sort(claims)
running_share = np.cumsum(big) / big.sum()
n_half = (running_share < 0.5).sum() + 1
share_of_claims = n_half / len(claims)
""")

# ---- stage 4: f-strings and sorting
_add("fstrcodes",
loop="""lines = []
n_up = 0
for p, o, n in zip(policy_no, old, new):
    change = (n - o) / o
    lines.append(f"POL-{p:06d}  R{n:,.2f}  {change:+.1%}")
    if n > o:
        n_up = n_up + 1
notices = "\\n".join(lines)
""",
fast="""notices = "\\n".join([f"POL-{p:06d}  R{n:,.2f}  {(n - o) / o:+.1%}" for p, o, n in zip(policy_no, old, new)])
n_up = len([1 for o, n in zip(old, new) if n > o])
""",
wrong="""notices = "\\n".join([f"POL-{p:6d}  R{n:,.2f}  {(n - o) / o:+.1%}" for p, o, n in zip(policy_no, old, new)])
n_up = len([1 for o, n in zip(old, new) if n > o])
""")

_add("fstrtable",
loop="""policies = {}
lapses = {}
for p, l in zip(product, lapsed):
    if p in policies:
        policies[p] = policies[p] + 1
    else:
        policies[p] = 1
        lapses[p] = 0
    if l:
        lapses[p] = lapses[p] + 1
rows = [f"{'Product':<14}{'Policies':>10}{'Lapsed':>8}{'Rate':>8}"]
worst = ""
best_rate = -1
for p in sorted(policies):
    rate = lapses[p] / policies[p]
    rows.append(f"{p:<14}{policies[p]:>10,}{lapses[p]:>8,}{rate:>8.1%}")
    if rate > best_rate:
        best_rate = rate
        worst = p
n = len(product)
l = sum(lapses.values())
rows.append(f"{'All':<14}{n:>10,}{l:>8,}{l / n:>8.1%}")
table = "\\n".join(rows)
""",
fast="""policies = {}
lapses = {}
for p, l in zip(product, lapsed):
    policies[p] = policies.get(p, 0) + 1
    lapses[p] = lapses.get(p, 0) + l
rows = [f"{'Product':<14}{'Policies':>10}{'Lapsed':>8}{'Rate':>8}"]
rows += [f"{p:<14}{policies[p]:>10,}{lapses[p]:>8,}{lapses[p] / policies[p]:>8.1%}" for p in sorted(policies)]
n, l = len(product), sum(lapses.values())
rows.append(f"{'All':<14}{n:>10,}{l:>8,}{l / n:>8.1%}")
table = "\\n".join(rows)
worst = max(policies, key=lambda p: lapses[p] / policies[p])
""",
wrong="""policies = {}
lapses = {}
for p, l in zip(product, lapsed):
    policies[p] = policies.get(p, 0) + 1
    lapses[p] = lapses.get(p, 0) + l
rows = [f"{'Product':<14}{'Policies':>10}{'Lapsed':>8}{'Rate':>8}"]
rows += [f"{p:<14}{policies[p]:>10,}{lapses[p]:>8,}{lapses[p] / policies[p]:>8.1%}" for p in policies]
n, l = len(product), sum(lapses.values())
rows.append(f"{'All':<14}{n:>10,}{l:>8,}{l / n:>8.1%}")
table = "\\n".join(rows)
worst = max(policies, key=lambda p: lapses[p])
""")

_add("sortkey",
loop="""rows = []
for i in range(len(policy_ids)):
    rows.append((days_late[i], premium[i], policy_ids[i]))
rows = sorted(rows, reverse=True)
queue = []
for r in rows:
    queue.append(r[2])
cheapest_late = ""
low = None
for p, d, m in zip(policy_ids, days_late, premium):
    if d > 30 and (low is None or m < low):
        low = m
        cheapest_late = p
top_value = 0
for r in rows[:10]:
    top_value = top_value + r[1]
""",
fast="""rows = list(zip(policy_ids, days_late, premium))
q = sorted(rows, key=lambda r: (r[1], r[2]), reverse=True)
queue = [r[0] for r in q]
cheapest_late = min([r for r in rows if r[1] > 30], key=lambda r: r[2])[0]
top_value = sum([r[2] for r in q[:10]])
""",
wrong="""rows = list(zip(policy_ids, days_late, premium))
q = sorted(rows, key=lambda r: r[1], reverse=True)
queue = [r[0] for r in q]
cheapest_late = min([r for r in rows if r[1] > 30], key=lambda r: r[2])[0]
top_value = sum([r[2] for r in q[:10]])
""")

_add("sortbroker",
loop="""totals = {}
for b, p in zip(broker, premium):
    if b in totals:
        totals[b] = totals[b] + p
    else:
        totals[b] = p
pairs = []
for b in totals:
    pairs.append((totals[b], b))
pairs = sorted(pairs, reverse=True)
top3 = [pairs[0][1], pairs[1][1], pairs[2][1]]
gap = pairs[0][0] - pairs[1][0]
quietest = pairs[-1][1]
""",
fast="""totals = {}
for b, p in zip(broker, premium):
    totals[b] = totals.get(b, 0) + p
league = sorted(totals.items(), key=lambda kv: kv[1], reverse=True)
top3 = [k for k, v in league[:3]]
gap = league[0][1] - league[1][1]
quietest = league[-1][0]
""",
wrong="""totals = {}
for b, p in zip(broker, premium):
    totals[b] = totals.get(b, 0) + p
league = sorted(totals.items(), key=lambda kv: kv[0], reverse=True)
top3 = [k for k, v in league[:3]]
gap = league[0][1] - league[1][1]
quietest = league[-1][0]
""")

_add("sortnames",
loop="""keyed = []
for name in clients:
    first, last = name.split(" ", 1)
    keyed.append((last.lower(), first.lower(), name))
keyed = sorted(keyed)
ordered = []
index = []
for k in keyed:
    ordered.append(k[2])
    first, last = k[2].split(" ", 1)
    index.append(last + ", " + first)
""",
fast="""def index_key(name):
    first, last = name.split(" ", 1)
    return (last.lower(), first.lower())

ordered = sorted(clients, key=index_key)
index = [f"{n.split(' ', 1)[1]}, {n.split(' ', 1)[0]}" for n in ordered]
""",
wrong="""def index_key(name):
    first, last = name.split(" ", 1)
    return (last, first)

ordered = sorted(clients, key=index_key)
index = [f"{n.split(' ', 1)[1]}, {n.split(' ', 1)[0]}" for n in ordered]
""")

# ---------------------------------------------------------------- pandas extras
_add("pdquery",
loop="""rows = []
for r in claims.itertuples():
    if r.product in focus and 30 <= r.days_open <= 90:
        rows.append((r.amount, r.claim_id))
rows = sorted(rows, reverse=True)
n_urgent = len(rows)
urgent_total = 0
for a, c in rows:
    urgent_total += a
urgent_ids = [c for a, c in rows]
""",
fast="""u = claims[claims["product"].isin(focus) & claims["days_open"].between(30, 90)]
n_urgent = len(u)
urgent_total = u["amount"].sum()
urgent_ids = u.sort_values("amount", ascending=False)["claim_id"].tolist()
""",
wrong="""u = claims[claims["product"].isin(focus) & (claims["days_open"] > 30) & (claims["days_open"] < 90)]
n_urgent = len(u)
urgent_total = u["amount"].sum()
urgent_ids = u.sort_values("amount", ascending=False)["claim_id"].tolist()
""")

_add("pdcut",
loop="""counts = {lab: 0 for lab in labels}
for p in policies["premium"]:
    for i in range(len(labels)):
        if edges[i] <= p < edges[i + 1]:
            counts[labels[i]] += 1
band_counts = pd.Series(counts)
share_low = (counts[labels[0]] + counts[labels[1]]) / len(policies)
""",
fast="""band = pd.cut(policies["premium"], edges, labels=labels, right=False)
band_counts = band.value_counts(sort=False)
share_low = band_counts.iloc[:2].sum() / len(policies)
""",
wrong="""band = pd.cut(policies["premium"], edges, labels=labels)
band_counts = band.value_counts(sort=False)
share_low = band_counts.iloc[:2].sum() / len(policies)
""")

_add("gbtransform",
loop="""tot = {}
cnt = {}
for r, p in zip(policies["region"], policies["premium"]):
    tot[r] = tot.get(r, 0) + p
    cnt[r] = cnt.get(r, 0) + 1
share = []
n_above_avg = 0
best = {}
for r, p in zip(policies["region"], policies["premium"]):
    s = p / tot[r]
    share.append(s)
    if p > tot[r] / cnt[r]:
        n_above_avg += 1
    best[r] = max(best.get(r, 0), s)
share = np.array(share)
top_share = pd.Series(best)
""",
fast="""g = policies.groupby("region")["premium"]
s = policies["premium"] / g.transform("sum")
share = s.to_numpy()
n_above_avg = (policies["premium"] > g.transform("mean")).sum()
top_share = s.groupby(policies["region"]).max()
""",
wrong="""g = policies.groupby("region")["premium"]
s = policies["premium"] / policies["premium"].sum()
share = s.to_numpy()
n_above_avg = (policies["premium"] > g.transform("mean")).sum()
top_share = s.groupby(policies["region"]).max()
""")

_add("pdconcat",
loop="""latest = {}
n_rows = 0
for f in uploads:
    for r in f.itertuples():
        n_rows += 1
        latest[r.policy_id] = (r.branch, r.premium)
n_policies = len(latest)
tot = {}
for b, p in latest.values():
    tot[b] = tot.get(b, 0) + p
premium_by_branch = pd.Series(tot)
""",
fast="""allrows = pd.concat(uploads, ignore_index=True)
n_rows = len(allrows)
latest = allrows.drop_duplicates("policy_id", keep="last")
n_policies = len(latest)
premium_by_branch = latest.groupby("branch")["premium"].sum()
""",
wrong="""allrows = pd.concat(uploads, ignore_index=True)
n_rows = len(allrows)
latest = allrows.drop_duplicates("policy_id", keep="first")
n_policies = len(latest)
premium_by_branch = latest.groupby("branch")["premium"].sum()
""")

_add("fillgroup",
loop="""known = {}
for p, a in zip(policies["product"], policies["age"]):
    if a == a:
        known.setdefault(p, []).append(a)
med = {p: float(np.median(v)) for p, v in known.items()}
ages = []
n_filled = 0
for p, a in zip(policies["product"], policies["age"]):
    if a != a:
        a = med[p]
        n_filled += 1
    ages.append(a)
ages = np.array(ages)
mean_age = ages.mean()
""",
fast="""med = policies.groupby("product")["age"].transform("median")
filled = policies["age"].fillna(med)
ages = filled.to_numpy()
n_filled = policies["age"].isna().sum()
mean_age = filled.mean()
""",
wrong="""filled = policies["age"].fillna(policies["age"].median())
ages = filled.to_numpy()
n_filled = policies["age"].isna().sum()
mean_age = filled.mean()
""")

_add("crosstab",
loop="""c = {}
for r, k in zip(claims["region"], claims["cause"]):
    c[(r, k)] = c.get((r, k), 0) + 1
regions = sorted(set(claims["region"]))
causes = sorted(set(claims["cause"]))
counts = pd.DataFrame([[c.get((r, k), 0) for k in causes] for r in regions], index=regions, columns=causes)
shares = counts.div(counts.sum(axis=1), axis=0)
accident_share = shares["Accident"]
""",
fast="""counts = pd.crosstab(claims["region"], claims["cause"])
shares = pd.crosstab(claims["region"], claims["cause"], normalize="index")
accident_share = shares["Accident"]
""",
wrong="""counts = pd.crosstab(claims["region"], claims["cause"])
shares = pd.crosstab(claims["region"], claims["cause"], normalize="columns")
accident_share = shares["Accident"]
""")

_add("rolling",
loop="""prem = list(sales["premium"])
dates = list(sales["date"])
trend = []
n_above = 0
best = None
for i in range(6, len(prem)):
    t = sum(prem[i - 6:i + 1]) / 7
    trend.append(t)
    if prem[i] > t:
        n_above += 1
    if best is None or t > best[0]:
        best = (t, dates[i])
trend = np.array(trend)
best_day = best[1]
""",
fast="""tr = sales["premium"].rolling(7).mean()
trend = tr.dropna().to_numpy()
best_day = sales.loc[tr.idxmax(), "date"]
n_above = (sales["premium"] > tr).sum()
""",
wrong="""tr = sales["premium"].rolling(7, min_periods=1).mean()
trend = tr.to_numpy()
best_day = sales.loc[tr.idxmax(), "date"]
n_above = (sales["premium"] > tr).sum()
""")

_add("resample",
loop="""tot = {}
for d, a in zip(payments["date"], payments["amount"]):
    tot[d[:7]] = tot.get(d[:7], 0) + a
first, last = min(tot), max(tot)
y, mo = int(first[:4]), int(first[5:])
monthly = []
months = []
while True:
    key = f"{y}-{mo:02d}"
    months.append(key)
    monthly.append(tot.get(key, 0))
    if key == last:
        break
    mo += 1
    if mo == 13:
        y, mo = y + 1, 1
monthly = np.array(monthly)
busiest_month = months[int(np.argmax(monthly))]
n_months = len(months)
""",
fast="""p = payments.copy()
p["date"] = pd.to_datetime(p["date"])
m = p.set_index("date")["amount"].resample("MS").sum()
monthly = m.to_numpy()
busiest_month = m.idxmax().strftime("%Y-%m")
n_months = len(m)
""",
wrong="""p = payments.copy()
p["date"] = pd.to_datetime(p["date"])
m = p.groupby(p["date"].dt.month)["amount"].sum()
monthly = m.to_numpy()
busiest_month = str(m.idxmax())
n_months = len(m)
""")

_add("fundpeak",
loop="""peak = []
drawdown = []
best = None
worst = (0.0, None)
for d, v in zip(fund["date"], fund["unit_price"]):
    best = v if best is None else max(best, v)
    peak.append(best)
    dd = v / best - 1
    drawdown.append(dd)
    if worst[1] is None or dd < worst[0]:
        worst = (dd, d)
peak = np.array(peak)
drawdown = np.array(drawdown)
worst_drawdown, worst_day = worst
""",
fast="""peak_s = fund["unit_price"].cummax()
dd = fund["unit_price"] / peak_s - 1
peak = peak_s.to_numpy()
drawdown = dd.to_numpy()
worst_drawdown = dd.min()
worst_day = fund.loc[dd.idxmin(), "date"]
""",
wrong="""peak_s = fund["unit_price"].max()
dd = fund["unit_price"] / peak_s - 1
peak = np.full(len(fund), peak_s)
drawdown = dd.to_numpy()
worst_drawdown = dd.min()
worst_day = fund.loc[dd.idxmin(), "date"]
""")

# ---------------------------------------------------------------- classes, hints, dataclasses, tests
_PROP = """class Policy:
    def __init__(self, monthly, sum_assured):
        self.monthly = monthly
        self.sum_assured = sum_assured

    @property
    def monthly(self):
        return self._monthly

    @monthly.setter
    def monthly(self, value):
        if value < 0:
            raise ValueError("a premium can't be negative")
        self._monthly = value

    @property
    def annual(self):
        return self.monthly * 12

    @property
    def rate(self):
        return self.annual / self.sum_assured * 1000

"""
_add("propclass",
loop=_PROP + """ps = [Policy(m, s) for m, s in zip(book["monthly_premium"], book["sum_assured"])]
n_high = 0
total_annual = 0
for p in ps:
    total_annual += p.annual
    if p.rate > limit:
        n_high += 1
""",
fast=_PROP + """rate = book["monthly_premium"] * 12 / book["sum_assured"] * 1000
n_high = (rate > limit).sum()
total_annual = book["monthly_premium"].sum() * 12
""",
wrong=_PROP.replace("        if value < 0:\n            raise ValueError(\"a premium can't be negative\")\n", "") + """rate = book["monthly_premium"] * 12 / book["sum_assured"] * 1000
n_high = (rate > limit).sum()
total_annual = book["monthly_premium"].sum() * 12
""")

_CLM = """class Claim:
    def __init__(self, claim_id, amount):
        self.claim_id = claim_id
        self.amount = amount

    def __repr__(self):
        return f"Claim({self.claim_id!r}, {self.amount:.2f})"

    def __eq__(self, other):
        return self.claim_id == other.claim_id

    def __hash__(self):
        return hash(self.claim_id)

    def __lt__(self, other):
        return self.amount < other.amount

"""
_add("dunders",
loop=_CLM + """claims = []
for c, a in zip(claim_ids, amounts):
    claims.append(Claim(c, a))
seen = []
for c in claims:
    if c.claim_id not in seen:
        seen.append(c.claim_id)
n_unique = len(seen)
best = claims[0]
for c in claims:
    if best < c:
        best = c
biggest = repr(best)
""",
fast=_CLM + """claims = [Claim(c, a) for c, a in zip(claim_ids, amounts)]
n_unique = len(set(claims))
biggest = repr(max(claims))
""",
wrong=_CLM.replace("    def __hash__(self):\n        return hash(self.claim_id)\n\n", "") + """claims = [Claim(c, a) for c, a in zip(claim_ids, amounts)]
n_unique = len(set(claim_ids))
biggest = repr(max(claims))
""")

_FAC = """import re

class Policy:
    def __init__(self, policy_id, product, premium):
        self.policy_id = policy_id
        self.product = product
        self.premium = premium

    @classmethod
    def from_line(cls, line):
        pid, product, premium = line.split(";")
        return cls(pid, product, float(premium))

    @staticmethod
    def valid_code(code):
        return re.fullmatch(r"POL-\\d{6}", code) is not None

"""
_add("classfactory",
loop=_FAC + """n_loaded = 0
total = 0
for line in lines:
    p = Policy.from_line(line)
    if Policy.valid_code(p.policy_id):
        n_loaded += 1
        total += p.premium
""",
fast=_FAC + """ok = [p for p in map(Policy.from_line, lines) if Policy.valid_code(p.policy_id)]
n_loaded = len(ok)
total = sum(p.premium for p in ok)
""",
wrong=_FAC.replace("re.fullmatch", "re.search") + """ok = [p for p in map(Policy.from_line, lines) if Policy.valid_code(p.policy_id)]
n_loaded = len(ok)
total = sum(p.premium for p in ok)
""")

_FR = '''def find_rate(table: dict[str, float], code: str) -> float | None:
    """The rate per R1 000 for a product code, or None if the table doesn't have it."""
    return table.get(code)

'''
_add("typed3",
loop=_FR + """n_missing = 0
total_premium = 0
for c, v in zip(codes, cover):
    r = find_rate(table, c)
    if r is None:
        n_missing += 1
    else:
        total_premium += r * v / 1000
""",
fast=_FR + """rates = [find_rate(table, c) for c in codes]
n_missing = rates.count(None)
total_premium = sum(r * v for r, v in zip(rates, cover) if r is not None) / 1000
""",
wrong=_FR.replace("-> float | None:", "-> float:") + """rates = [find_rate(table, c) for c in codes]
n_missing = rates.count(None)
total_premium = sum(r * v for r, v in zip(rates, cover) if r is not None) / 1000
""")

_QT = """from dataclasses import dataclass

@dataclass
class Quote:
    code: str
    age: int
    cover: float
    smoker: bool = False

    def premium(self):
        band = min(max(self.age // 10 * 10, 20), 60)
        return rates[band] * self.cover / 1000 * (1.25 if self.smoker else 1.0)

"""
_add("dataclass1",
loop=_QT + """total_premium = 0
n_over = 0
for r in applications.itertuples():
    p = Quote(r.code, r.age, r.cover, r.smoker).premium()
    total_premium += p
    if p > 1000:
        n_over += 1
""",
fast=_QT + """prem = [Quote(*r).premium() for r in applications.itertuples(index=False)]
total_premium = sum(prem)
n_over = len([p for p in prem if p > 1000])
""",
wrong=_QT.replace("    smoker: bool = False\n", "    smoker: bool = True\n") + """prem = [Quote(*r).premium() for r in applications.itertuples(index=False)]
total_premium = sum(prem)
n_over = len([p for p in prem if p > 1000])
""")

_BD = """from dataclasses import dataclass

@dataclass(frozen=True, order=True)
class Band:
    lo: int
    hi: int
    rate: float

    def covers(self, age):
        return self.lo <= age < self.hi

table = sorted(Band(*b) for b in bands)
"""
_add("dataclass2",
loop=_BD + """n_uncovered = 0
total_rate = 0
for a in ages:
    found = None
    for b in table:
        if b.covers(a):
            found = b
    if found is None:
        n_uncovered += 1
    else:
        total_rate += found.rate
""",
fast=_BD + """hits = [next((b.rate for b in table if b.covers(a)), None) for a in ages]
n_uncovered = hits.count(None)
total_rate = sum(h for h in hits if h is not None)
""",
wrong=_BD.replace("frozen=True, order=True", "order=True") + """hits = [next((b.rate for b in table if b.covers(a)), None) for a in ages]
n_uncovered = hits.count(None)
total_rate = sum(h for h in hits if h is not None)
""")

_CF = """from dataclasses import dataclass, field

@dataclass
class ClaimFile:
    claim_id: str
    payments: list[float] = field(default_factory=list)

    def __post_init__(self):
        if not self.claim_id:
            raise ValueError("a claim file needs a claim id")

    def add(self, amount):
        self.payments.append(amount)

    def total(self):
        return sum(self.payments)

"""
_add("dcfield",
loop=_CF + """files = {}
for c, a in zip(pay_ids, pay_amounts):
    if c not in files:
        files[c] = ClaimFile(c)
    files[c].add(a)
n_files = len(files)
best = None
for f in files.values():
    if best is None or f.total() > best.total():
        best = f
biggest_file = best.claim_id
""",
fast=_CF + """files = {}
for c, a in zip(pay_ids, pay_amounts):
    files.setdefault(c, ClaimFile(c)).add(a)
n_files = len(files)
biggest_file = max(files.values(), key=lambda f: f.total()).claim_id
""",
wrong=_CF.replace("    def __post_init__(self):\n        if not self.claim_id:\n            raise ValueError(\"a claim file needs a claim id\")\n\n", "") + """files = {}
for c, a in zip(pay_ids, pay_amounts):
    files.setdefault(c, ClaimFile(c)).add(a)
n_files = len(files)
biggest_file = max(files.values(), key=lambda f: f.total()).claim_id
""")

_TP = """import pytest

@pytest.mark.parametrize("year, rate", [(1, 0.5), (2, 0.1), (5, 0.1), (6, 0.0), (10, 0.0)])
def test_rates(year, rate):
    assert commission(1000, year) == 1000 * rate

def test_rounds_to_the_cent():
    assert commission(333.33, 2) == 33.33

def test_negative():
    with pytest.raises(ValueError):
        commission(-1, 1)
"""
_add("testparam", loop=_TP, fast=_TP, wrong=_TP.replace("(5, 0.1), ", ""))

# ---- stage 7: simulation and statistics
_add("simmix",
loop="""rng = np.random.default_rng(seed)
kind = rng.choice(5, n_claims, p=probs)
size = rng.exponential(1.0, n_claims)
n_by_type = [0, 0, 0, 0, 0]
cost_by_type = [0, 0, 0, 0, 0]
for i in range(n_claims):
    k = kind[i]
    n_by_type[k] += 1
    cost_by_type[k] += size[i] * mean_size[k]
best = 0
for k in range(5):
    if cost_by_type[k] > cost_by_type[best]:
        best = k
top_type = types[best]
""",
fast="""rng = np.random.default_rng(seed)
kind = rng.choice(5, n_claims, p=probs)
size = rng.exponential(1.0, n_claims) * mean_size[kind]
n_by_type = np.bincount(kind, minlength=5)
cost_by_type = np.bincount(kind, weights=size, minlength=5)
top_type = types[cost_by_type.argmax()]
""",
wrong="""rng = np.random.default_rng(seed)
size = rng.exponential(1.0, n_claims)
kind = rng.choice(5, n_claims, p=probs)
size = size * mean_size[kind]
n_by_type = np.bincount(kind, minlength=5)
cost_by_type = np.bincount(kind, weights=size, minlength=5)
top_type = types[cost_by_type.argmax()]
""")

_add("nbcounts",
loop="""rng = np.random.default_rng(seed)
nb = rng.negative_binomial(r, p, sims)
po = rng.poisson(lam, sims)
over_nb = 0
over_po = 0
for i in range(sims):
    if nb[i] > threshold:
        over_nb += 1
    if po[i] > threshold:
        over_po += 1
mean_nb = nb.mean()
var_nb = nb.var(ddof=1)
p_over_nb = over_nb / sims
p_over_po = over_po / sims
""",
fast="""rng = np.random.default_rng(seed)
nb = rng.negative_binomial(r, p, sims)
po = rng.poisson(lam, sims)
mean_nb, var_nb = nb.mean(), nb.var(ddof=1)
p_over_nb = (nb > threshold).mean()
p_over_po = (po > threshold).mean()
""",
wrong="""rng = np.random.default_rng(seed)
nb = rng.negative_binomial(r, p, sims)
po = rng.poisson(lam, sims)
mean_nb, var_nb = nb.mean(), nb.var(ddof=1)
p_over_nb = (nb >= threshold).mean()
p_over_po = (po >= threshold).mean()
""")

_add("propci",
loop="""from statistics import NormalDist
import math

z = NormalDist().inv_cdf(0.975)
n = 0
k = 0
for x in lapsed:
    n += 1
    k += x
p_hat = k / n
se = math.sqrt(p_hat * (1 - p_hat) / n)
ci_low = p_hat - z * se
ci_high = p_hat + z * se
n_needed = math.ceil(z ** 2 * p_hat * (1 - p_hat) / margin ** 2)
""",
fast="""from statistics import NormalDist

z = NormalDist().inv_cdf(0.975)
p_hat = lapsed.mean()
se = np.sqrt(p_hat * (1 - p_hat) / len(lapsed))
ci_low, ci_high = p_hat - z * se, p_hat + z * se
n_needed = int(np.ceil(z ** 2 * p_hat * (1 - p_hat) / margin ** 2))
""",
wrong="""p_hat = lapsed.mean()
se = np.sqrt(p_hat * (1 - p_hat) / len(lapsed))
ci_low, ci_high = p_hat - 2 * se, p_hat + 2 * se
n_needed = int(np.ceil(4 * p_hat * (1 - p_hat) / margin ** 2))
""")

_add("mlefit",
loop="""import math

n = len(claims)
s = 0
sl = 0
for x in claims:
    s += x
    sl += math.log(x)
mu = sl / n
ss = 0
for x in claims:
    ss += (math.log(x) - mu) ** 2
sigma = math.sqrt(ss / n)
rate = n / s
ll = 0
for x in claims:
    lx = math.log(x)
    ll += -lx - math.log(sigma) - 0.5 * math.log(2 * math.pi) - (lx - mu) ** 2 / (2 * sigma ** 2)
aic_lognormal = 4 - 2 * ll
aic_exponential = 2 - 2 * (n * math.log(rate) - rate * s)
if aic_lognormal < aic_exponential:
    best = "lognormal"
else:
    best = "exponential"
""",
fast="""lx = np.log(claims)
mu, sigma, rate = lx.mean(), lx.std(), 1 / claims.mean()
ll = (-lx - np.log(sigma) - 0.5 * np.log(2 * np.pi) - (lx - mu) ** 2 / (2 * sigma ** 2)).sum()
aic_lognormal = 4 - 2 * ll
aic_exponential = 2 - 2 * (len(claims) * np.log(rate) - rate * claims.sum())
best = "lognormal" if aic_lognormal < aic_exponential else "exponential"
""",
wrong="""lx = np.log(claims)
mu, sigma, rate = lx.mean(), lx.std(ddof=1), 1 / claims.mean()
ll = (-lx - np.log(sigma) - 0.5 * np.log(2 * np.pi) - (lx - mu) ** 2 / (2 * sigma ** 2)).sum()
aic_lognormal = 4 - 2 * ll
aic_exponential = 2 - 2 * (len(claims) * np.log(rate) - rate * claims.sum())
best = "lognormal" if aic_lognormal < aic_exponential else "exponential"
""")

_add("permtest",
loop="""pooled = np.concatenate([old, new])
k = len(old)
keys = np.random.default_rng(seed).random((sims, len(pooled)))
diff = new.mean() - old.mean()
sim_diffs = []
extreme = 0
for i in range(sims):
    sh = pooled[keys[i].argsort()]
    d = sh[k:].mean() - sh[:k].mean()
    sim_diffs.append(d)
    if abs(d) >= abs(diff):
        extreme += 1
p_value = extreme / sims
if p_value < 0.05:
    verdict = "real"
else:
    verdict = "chance"
""",
fast="""pooled = np.concatenate([old, new])
k = len(old)
sh = pooled[np.random.default_rng(seed).random((sims, len(pooled))).argsort(axis=1)]
diff = new.mean() - old.mean()
sim_diffs = sh[:, k:].mean(axis=1) - sh[:, :k].mean(axis=1)
p_value = (np.abs(sim_diffs) >= abs(diff)).mean()
verdict = "real" if p_value < 0.05 else "chance"
""",
wrong="""pooled = np.concatenate([old, new])
k = len(old)
sh = pooled[np.random.default_rng(seed).random((sims, len(pooled))).argsort(axis=1)]
diff = new.mean() - old.mean()
sim_diffs = sh[:, k:].mean(axis=1) - sh[:, :k].mean(axis=1)
p_value = (sim_diffs >= diff).mean()
verdict = "real" if p_value < 0.05 else "chance"
""")

_add("varback",
loop="""import math

n = len(loss)
n_exceptions = 0
for i in range(n):
    if loss[i] > var99[i]:
        n_exceptions += 1
expected = n * 0.01
p_value = 0
for i in range(n_exceptions, n + 1):
    p_value += math.comb(n, i) * 0.01 ** i * 0.99 ** (n - i)
if n_exceptions <= 4:
    zone = "green"
elif n_exceptions <= 9:
    zone = "amber"
else:
    zone = "red"
""",
fast="""import math

n = len(loss)
n_exceptions = int((loss > var99).sum())
expected = n * 0.01
p_value = 1 - sum(math.comb(n, i) * 0.01 ** i * 0.99 ** (n - i) for i in range(n_exceptions))
zone = "green" if n_exceptions <= 4 else "amber" if n_exceptions <= 9 else "red"
""",
wrong="""import math

n = len(loss)
n_exceptions = int((loss > var99).sum())
expected = n * 0.01
p_value = 1 - sum(math.comb(n, i) * 0.01 ** i * 0.99 ** (n - i) for i in range(n_exceptions + 1))
zone = "green" if n_exceptions <= 4 else "amber" if n_exceptions <= 9 else "red"
""")

_add("corrcoef",
loop="""corr = np.corrcoef(monthly.values.T)
names = list(monthly.columns)
best = -2
top_pair = ""
n_strong = 0
for i in range(5):
    for j in range(i + 1, 5):
        if corr[i, j] > best:
            best = corr[i, j]
            top_pair = names[i] + " & " + names[j]
        if corr[i, j] > 0.5:
            n_strong += 1
""",
fast="""corr = np.corrcoef(monthly.values.T)
iu = np.triu_indices(5, 1)
j = corr[iu].argmax()
top_pair = f"{monthly.columns[iu[0][j]]} & {monthly.columns[iu[1][j]]}"
n_strong = int((corr[iu] > 0.5).sum())
""",
wrong="""corr = np.corrcoef(monthly.values.T)
iu = np.triu_indices(5, 1)
j = corr[iu].argmax()
top_pair = f"{monthly.columns[iu[0][j]]} & {monthly.columns[iu[1][j]]}"
n_strong = int((corr > 0.5).sum())
""")

_add("regress",
loop="""y = policies["claim_cost"].values
rows = []
for a, v, k in zip(policies["age"], policies["car_value"], policies["km"]):
    rows.append([1.0, a, v, k])
X = np.array(rows)
coef = np.linalg.lstsq(X, y, rcond=None)[0]
sse = 0
sst = 0
ybar = y.mean()
for i in range(len(y)):
    fit = coef[0] + coef[1] * X[i, 1] + coef[2] * X[i, 2] + coef[3] * X[i, 3]
    sse += (y[i] - fit) ** 2
    sst += (y[i] - ybar) ** 2
r2 = 1 - sse / sst
quote = coef[0] + coef[1] * new_driver["age"] + coef[2] * new_driver["value"] + coef[3] * new_driver["km"]
""",
fast="""y = policies["claim_cost"].values
X = np.column_stack([np.ones(len(y)), policies["age"], policies["car_value"], policies["km"]])
coef = np.linalg.lstsq(X, y, rcond=None)[0]
r2 = 1 - ((y - X @ coef) ** 2).sum() / ((y - y.mean()) ** 2).sum()
quote = coef @ [1, new_driver["age"], new_driver["value"], new_driver["km"]]
""",
wrong="""y = policies["claim_cost"].values
X = np.column_stack([policies["age"], policies["car_value"], policies["km"]])
coef = np.linalg.lstsq(X, y, rcond=None)[0]
r2 = 1 - ((y - X @ coef) ** 2).sum() / ((y - y.mean()) ** 2).sum()
quote = coef @ [new_driver["age"], new_driver["value"], new_driver["km"]]
""")

_add("corrsim",
loop="""rng = np.random.default_rng(seed)
L = np.linalg.cholesky([[1, rho], [rho, 1]])
z = rng.standard_normal((sims, 2)) @ L.T
a = np.exp(mu_a + sigma_a * z[:, 0])
b = np.exp(mu_b + sigma_b * z[:, 1])
var_a = np.quantile(a, 0.995)
var_b = np.quantile(b, 0.995)
var_total = np.quantile(a + b, 0.995)
benefit = var_a + var_b - var_total
realised_corr = np.corrcoef(z[:, 0], z[:, 1])[0, 1]
""",
fast="""rng = np.random.default_rng(seed)
z = rng.standard_normal((sims, 2)) @ np.linalg.cholesky([[1, rho], [rho, 1]]).T
a, b = np.exp(mu_a + sigma_a * z[:, 0]), np.exp(mu_b + sigma_b * z[:, 1])
var_a, var_b, var_total = np.quantile(a, 0.995), np.quantile(b, 0.995), np.quantile(a + b, 0.995)
benefit = var_a + var_b - var_total
realised_corr = np.corrcoef(z[:, 0], z[:, 1])[0, 1]
""",
wrong="""rng = np.random.default_rng(seed)
z = rng.standard_normal((sims, 2)) @ np.linalg.cholesky([[1, rho], [rho, 1]]).T
a, b = np.exp(mu_a + sigma_a * z[:, 0]), np.exp(mu_b + sigma_b * z[:, 1])
var_a, var_b, var_total = np.percentile(a, 0.995), np.percentile(b, 0.995), np.percentile(a + b, 0.995)
benefit = var_a + var_b - var_total
realised_corr = np.corrcoef(z[:, 0], z[:, 1])[0, 1]
""")
