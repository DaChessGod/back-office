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
