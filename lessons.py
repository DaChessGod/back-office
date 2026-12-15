"""Short lessons that come before each desk's job.

Each step explains one idea, shows a small example the player can run on the
desk's real inbox, then (usually) asks for one small thing, checked by `check`,
a Python expression that must be True in the scratchpad's namespace.
`answer` is what "Show me" reveals; the tests run it to prove the check works.
Steps with tool="numpy" only show once numpy is bought.
"""

def step(title, body, example, task=None, check=None, answer=None, tool=None):
    s = dict(title=title, body=body, example=example)
    if task:
        s.update(task=task, check=check, answer=answer)
    if tool:
        s["tool"] = tool
    return s


LESSONS = {
"bigcover": [
 step(".loc: rows and a column at once",
  "<p><code>df.loc[mask, \"col\"]</code> picks the rows where the mask is True <i>and</i> one column, in one step. It's the tidy way to say \"the sum assured of the big policies\".</p>",
  "big = policies.loc[policies[\"sum_assured\"] > retention, \"sum_assured\"]\nprint(len(big))\nbig.head()\n",
  "<p>Put the total sum assured of policies in the <code>\"Gauteng\"</code> region in <code>gp</code>.</p>",
  "abs(gp - policies.loc[policies['region'] == 'Gauteng', 'sum_assured'].sum()) < 0.01",
  "gp = policies.loc[policies[\"region\"] == \"Gauteng\", \"sum_assured\"].sum()"),
 step("The biggest few",
  "<p><code>.nlargest(k)</code> gives the k biggest values of a column; <code>.nsmallest(k)</code> the smallest. Both are shortcuts for sorting and taking the head.</p>",
  "policies[\"sum_assured\"].nlargest(3)\n",
  "<p>Put the total of the five <i>smallest</i> sums assured in <code>small5</code>.</p>",
  "abs(small5 - policies['sum_assured'].nsmallest(5).sum()) < 0.01",
  "small5 = policies[\"sum_assured\"].nsmallest(5).sum()"),
],
"newcols": [
 step("np.where in a column",
  "<p><code>np.where(condition, a, b)</code> works on a column like on any array: <code>a</code> where the condition is True, <code>b</code> elsewhere. Assign it and it's a new column.</p>",
  "df = policies.copy()\ndf[\"loading\"] = np.where(df[\"smoker\"], 1.25, 1.0)\ndf.head()\n",
  "<p>Make <code>older</code>: True for every policy with age 50 or over, as a column of <code>df</code> called <code>\"older\"</code>. Then put how many there are in <code>n_older</code>.</p>",
  "'older' in df.columns and n_older == int((policies['age'] >= 50).sum())",
  "df[\"older\"] = df[\"age\"] >= 50\nn_older = df[\"older\"].sum()"),
],
"multiagg": [
 step("Several answers per group",
  "<p><code>.agg(name=(column, how), ...)</code> builds a table with one row per group and one column per answer you name. <code>how</code> is <code>\"count\"</code>, <code>\"sum\"</code>, <code>\"mean\"</code>, <code>\"max\"</code> and so on.</p>",
  "sales.groupby(\"broker\").agg(n=(\"sale_id\", \"count\"), total=(\"premium\", \"sum\")).head()\n",
  "<p>Make <code>card</code> with a column <code>avg</code>: each broker's average premium.</p>",
  "abs(card['avg'] - sales.groupby('broker')['premium'].mean()).max() < 0.01",
  "card = sales.groupby(\"broker\").agg(avg=(\"premium\", \"mean\"))"),
],
"joinrates": [
 step("Merging on two keys",
  "<p>Give <code>on=</code> a list and the merge only matches rows where every one of those columns agrees. The rate for a 40-year-old smoker and a 40-year-old non-smoker are different rows of the table.</p>",
  "df = policies.copy()\ndf[\"band\"] = df[\"age\"] // 10 * 10\ndf.merge(rates, on=[\"band\", \"smoker\"]).head()\n",
  "<p>Put the number of rows of <code>rates</code> for smokers (<code>\"Y\"</code>) in <code>n_smoker_rates</code>.</p>",
  "n_smoker_rates == int((rates['smoker'] == 'Y').sum())",
  "n_smoker_rates = (rates[\"smoker\"] == \"Y\").sum()"),
],
"pdates": [
 step("Dates in a column",
  "<p><code>pd.to_datetime(col)</code> turns text into dates. If the text isn't written year-month-day, tell it how with <code>format=</code>: <code>\"%d %b %Y\"</code> means day, short month name, year.</p>"
  "<p><code>.dt</code> opens up the date parts: <code>.dt.year</code>, <code>.dt.month</code>, <code>.dt.day_name()</code>.</p>",
  "rep = pd.to_datetime(claims[\"reported\"], format=\"%d %b %Y\")\nrep.dt.month.head()\n",
  "<p>Put how many claims had their <i>event</i> in 2025 in <code>n_2025</code>.</p>",
  "n_2025 == int((pd.to_datetime(claims['event_date']).dt.year == 2025).sum())",
  "n_2025 = (pd.to_datetime(claims[\"event_date\"]).dt.year == 2025).sum()"),
],
"readcsv": [
 step("read_csv",
  "<p><code>pd.read_csv(\"upload.csv\")</code> reads the file into a DataFrame: the first line is the header, empty cells become <code>NaN</code>. The csv module did this a row at a time; pandas does the whole file in one call.</p>",
  "df = pd.read_csv(\"upload.csv\")\nprint(df.shape)\ndf.head()\n",
  "<p>Put how many rows are missing a <code>start_date</code> in <code>no_start</code>.</p>",
  "no_start == int(pd.read_csv('upload.csv')['start_date'].isna().sum())",
  "no_start = pd.read_csv(\"upload.csv\")[\"start_date\"].isna().sum()"),
],
"pivot": [
 step("Pivot tables",
  "<p><code>pivot_table(index=..., columns=..., values=..., aggfunc=...)</code> lays a two-way groupby out as a grid. <code>fill_value=0</code> puts 0 where a combination never happened.</p>",
  "policies.pivot_table(index=\"region\", columns=\"product\", values=\"premium\", aggfunc=\"count\", fill_value=0)\n",
  "<p>Make <code>avg_grid</code>: the <i>average</i> premium for every region and product.</p>",
  "abs(avg_grid.values - policies.pivot_table(index='region', columns='product', values='premium', aggfunc='mean').values).max() < 0.01",
  "avg_grid = policies.pivot_table(index=\"region\", columns=\"product\", values=\"premium\", aggfunc=\"mean\")"),
],
"superpandas": [
 step("Running totals along a row",
  "<p><code>.cumsum(axis=1)</code> adds across each row as it goes, so a row of yearly payments becomes cumulative paid to date. That's every row of a run-off triangle.</p>",
  "grid = pd.DataFrame([[10, 5, 2], [12, 6, 0]], columns=[0, 1, 2])\ngrid.cumsum(axis=1)\n",
  "<p>Make <code>first_year</code>: the accident year (the year of <code>accident_date</code>) of every payment, as numbers.</p>",
  "(first_year.values == pd.to_datetime(payments['accident_date']).dt.year.values).all()",
  "first_year = pd.to_datetime(payments[\"accident_date\"]).dt.year"),
 step("A grid of known cells",
  "<p><code>np.add.outer(a, b)</code> adds every item of <code>a</code> to every item of <code>b</code> and gives a grid. Accident years down the side plus development years across is the calendar year of each cell, so comparing it with the valuation year marks the cells we already know.</p>",
  "years = np.arange(valuation_year - 5, valuation_year + 1)\nknown = np.add.outer(years, np.arange(6)) <= valuation_year\nknown\n",
  "<p>Put the number of known cells in <code>n_known</code>.</p>",
  "n_known == 21",
  "n_known = known.sum()"),
],
"policyclass": [
 step("Methods that use each other",
  "<p>A method can call another method on <code>self</code>. Write the arrears rule once, and the lapse rule can lean on it.</p>",
  "class Loan:\n    def __init__(self, balance):\n        self.balance = balance\n\n    def interest(self, rate):\n        return self.balance * rate\n\n    def is_costly(self, rate):\n        return self.interest(rate) > 1000\n\nLoan(50_000).is_costly(0.03)\n",
  "<p>Make <code>first</code>: a tuple of the first row of <code>book</code>, from <code>book.itertuples(index=False)</code>.</p>",
  "tuple(first) == tuple(book.iloc[0])",
  "first = next(book.itertuples(index=False))"),
],
"typed1": [
 step("Hints and docstrings",
  "<p>A <b>type hint</b> says what a function expects and gives back: <code>def f(x: float) -&gt; float:</code>. A <b>docstring</b> is a string on the first line of the body; <code>help(f)</code> and editors show it.</p>"
  "<p>Python doesn't enforce hints: they're notes for the next person, and tools like editors use them to spot mistakes.</p>",
  "def gross_up(net: float, tax: float = 0.15) -> float:\n    \"\"\"Amount before tax that leaves `net` after tax.\"\"\"\n    return net / (1 - tax)\n\nprint(gross_up.__annotations__)\nprint(gross_up.__doc__)\ngross_up(850)\n",
  "<p>Write <code>double(x: float) -&gt; float</code> with a docstring, that gives back twice <code>x</code>.</p>",
  "double(4) == 8 and bool(double.__doc__) and double.__annotations__.get('return') is float",
  "def double(x: float) -> float:\n    \"\"\"Twice x.\"\"\"\n    return 2 * x"),
],
"typed2": [
 step("Hints for lists, and defaults",
  "<p><code>list[float]</code> is the hint for a list of floats, <code>dict[str, int]</code> for a dict of text to whole numbers. A default goes after the hint: <code>payments: int = 12</code>.</p>",
  "def spread(total: float, parts: int = 4) -> list[float]:\n    \"\"\"Split total into equal parts.\"\"\"\n    return [total / parts] * parts\n\nspread(1000), spread(1000, 2)\n",
  "<p>Put <code>round(100 / 3, 2)</code> in <code>third</code>, then put what's left of 100 after two of them in <code>rest</code>, rounded to the cent.</p>",
  "third == 33.33 and rest == 33.34",
  "third = round(100 / 3, 2)\nrest = round(100 - 2 * third, 2)"),
],
"modules1": [
 step("Module files",
  "<p>A <b>module</b> is a .py file of functions and values that other scripts import. In the editor, a line <code># file: rating.py</code> starts a new file, and <code># file: main.py</code> goes back to the main script.</p>"
  "<p>The module only sees what's inside it (and what it imports itself), so give it its own table.</p>",
  "RATES = {20: 1.1, 30: 1.6, 40: 2.9, 50: 5.6, 60: 10.8}\nRATES[37 // 10 * 10]\n",
  "<p>Put the rate for a 45-year-old from the table in <code>r45</code>.</p>",
  "r45 == 2.9",
  "r45 = RATES[45 // 10 * 10]"),
],
"modules2": [
 step("import module vs from module import",
  "<p><code>from checks import valid_id</code> brings one name in. <code>import checks</code> brings in the whole module, and you call <code>checks.valid_id(...)</code>. The second makes it obvious where a function lives.</p>"
  "<p>A whole-string pattern needs <code>re.fullmatch</code>: <code>re.match</code> would accept <code>POL-1234567</code> because its start fits.</p>",
  "import re\nprint(re.fullmatch(r\"POL-\\d{6}\", \"POL-123456\"))\nprint(re.fullmatch(r\"POL-\\d{6}\", \"POL-1234567\"))\nre.match(r\"POL-\\d{6}\", \"POL-1234567\")\n",
  "<p>Put how many <code>ids</code> have spaces round them (they change when stripped) in <code>n_spaced</code>.</p>",
  "n_spaced == sum(1 for i in ids if i != i.strip())",
  "n_spaced = sum(1 for i in ids if i != i.strip())"),
],
"linechart": [
 step("Line charts",
  "<p><code>ax.plot(x, y)</code> draws a line through the points. <code>ax.set_title</code>, <code>ax.set_xlabel</code> and <code>ax.set_ylabel</code> say what it shows: a chart without them gets sent back.</p>",
  "fig, ax = plt.subplots()\nax.plot(np.arange(1, 25), inforce)\nax.set_title(\"Policies in force\")\nax.set_xlabel(\"Month\")\nax.set_ylabel(\"Policies\")\nfig\n",
  "<p>Put the month (counting from 1) with the most lapses in <code>busiest</code>.</p>",
  "busiest == int(lapses.argmax()) + 1",
  "busiest = lapses.argmax() + 1"),
],
"testfix": [
 step("Edge cases",
  "<p>A good test sits right where a broken function would go wrong: at 0, at a limit, just over it. Ordinary numbers in the middle rarely catch anything.</p>"
  "<p>Try today's build on a few edge cases before writing tests.</p>",
  "print(payout(12000, 1000, 50000))\nprint(payout(500, 1000, 50000))\nprint(payout(50500, 1000, 50000))\n",
  "<p>Put what a <i>correct</i> build should give for <code>payout(500, 1000, 50000)</code> in <code>under_excess</code>.</p>",
  "under_excess == 0",
  "under_excess = 0"),
],
"superoop": [
 step("Inheritance and super()",
  "<p><code>class Life(Product):</code> makes Life a kind of Product: it has every method Product has, and can replace any of them. Inside a replaced method, <code>super().rate(age)</code> calls the parent's version.</p>",
  "class Account:\n    def fee(self):\n        return 50\n\nclass Premium(Account):\n    def fee(self):\n        return super().fee() * 2\n\nPremium().fee(), isinstance(Premium(), Account)\n",
  "<p>Write a class <code>Gold(Premium)</code> whose fee is Premium's fee plus 25, and put <code>Gold().fee()</code> in <code>g</code>.</p>",
  "g == 125 and issubclass(Gold, Premium)",
  "class Gold(Premium):\n    def fee(self):\n        return super().fee() + 25\n\ng = Gold().fee()"),
 step("Raising errors on purpose",
  "<p>A base class can raise <code>NotImplementedError</code> to say \"every subclass must fill this in\". A constructor can raise <code>ValueError</code> to refuse bad input before the object exists.</p>",
  "applications.groupby(\"code\").size()\n",
  "<p>Put how many applications have a code other than FUN, LIF or DIS in <code>n_unknown</code>.</p>",
  "n_unknown == int((~applications['code'].isin(['FUN', 'LIF', 'DIS'])).sum())",
  "n_unknown = (~applications[\"code\"].isin([\"FUN\", \"LIF\", \"DIS\"])).sum()"),
],
"seedpractice": [
 step("A grid of draws",
  "<p><code>rng.random((12, n))</code> gives a grid: 12 rows, one per month, and a column per policy. Comparing it with <code>lapse_prob</code> broadcasts each policy's chance down its column.</p>",
  "rng = np.random.default_rng(seed)\nlapse_now = rng.random((12, len(lapse_prob))) < lapse_prob\nlapse_now.sum(axis=1)\n",
  "<p>Put how many policies lapse in the first month in <code>first_month</code>.</p>",
  "first_month == int((np.random.default_rng(seed).random((12, len(lapse_prob))) < lapse_prob)[0].sum())",
  "first_month = (np.random.default_rng(seed).random((12, len(lapse_prob))) < lapse_prob)[0].sum()"),
 step("Once gone, always gone",
  "<p><code>np.logical_or.accumulate(a, axis=0)</code> runs down each column: a True stays True in every row after it. That turns \"lapsed this month\" into \"lapsed by now\".</p>",
  "np.logical_or.accumulate(np.array([[False, True], [True, False], [False, False]]), axis=0)\n"),
],
"aggregate": [
 step("Poisson and lognormal",
  "<p><code>rng.poisson(lam, n)</code> draws counts that average <code>lam</code>. <code>rng.lognormal(mu, sigma, n)</code> draws sizes whose log is normal: mostly modest, with a long tail of big ones, like real claims.</p>",
  "rng = np.random.default_rng(seed)\ncounts = rng.poisson(expected_claims, sims)\nprint(counts[:10], counts.mean())\n",
  "<p>Put the share of seasons with no claims at all in <code>p_zero</code>, from <code>counts</code>.</p>",
  "abs(p_zero - (np.random.default_rng(seed).poisson(expected_claims, sims) == 0).mean()) < 1e-12",
  "p_zero = (counts == 0).mean()"),
 step("Adding up by label",
  "<p><code>np.repeat(labels, counts)</code> repeats each label its count's times. <code>np.bincount(labels, weights=w, minlength=k)</code> adds up <code>w</code> for each label, giving 0 for labels with nothing.</p>",
  "lab = np.repeat(np.arange(3), [2, 0, 1])\nprint(lab)\nnp.bincount(lab, weights=[5.0, 7.0, 4.0], minlength=3)\n"),
],
"mcci": [
 step("Standard error",
  "<p>A simulated average wobbles: run it with a new seed and you get a slightly different number. The <b>standard error</b>, sd / &radic;n, measures how much. About 95% of the time the true value is within 1.96 standard errors.</p>",
  "costs = np.random.default_rng(seed).lognormal(mu, sigma, sims)\ncosts.mean(), costs.std(ddof=1) / np.sqrt(sims)\n",
  "<p>Put the standard error you'd get from only the first 100 simulations in <code>se100</code>.</p>",
  "abs(se100 - np.random.default_rng(seed).lognormal(mu, sigma, sims)[:100].std(ddof=1) / 10) < 1e-9",
  "se100 = costs[:100].std(ddof=1) / np.sqrt(100)"),
],
"bootstrap": [
 step("Resampling",
  "<p><code>rng.choice(data, size)</code> picks items from <code>data</code> at random, <i>with replacement</i>: the same claim can come up twice. Give <code>size</code> as a pair and you get a grid of picks, one resample per row.</p>",
  "rng = np.random.default_rng(seed)\nrng.choice(claims, (3, 5))\n",
  "<p>Put the median of <code>claims</code> in <code>med</code>.</p>",
  "abs(med - np.median(claims)) < 1e-9",
  "med = np.median(claims)"),
],
"fitmom": [
 step("Matching moments",
  "<p>The <b>method of moments</b> picks a model's parameters so its mean and variance match the data's. For the lognormal the formulas are short: &sigma;&sup2; = ln(1 + var/mean&sup2;) and &mu; = ln(mean) &minus; &sigma;&sup2;/2.</p>"
  "<p><code>statistics.NormalDist</code> gives normal probabilities: <code>NormalDist(0, 1).cdf(1.96)</code> is about 0.975.</p>",
  "from statistics import NormalDist\nNormalDist(0, 1).cdf(1.96)\n",
  "<p>Put the coefficient of variation of <code>claims</code> (sd over mean, with <code>.std()</code>) in <code>cv</code>.</p>",
  "abs(cv - claims.std() / claims.mean()) < 1e-12",
  "cv = claims.std() / claims.mean()"),
],
"trend": [
 step("np.polyfit",
  "<p><code>np.polyfit(x, y, 1)</code> fits the straight line y = slope &times; x + intercept that best fits the points, and gives back <code>[slope, intercept]</code>. Fit it to log values and the slope is a growth rate.</p>",
  "x = np.array([2020, 2021, 2022])\nnp.polyfit(x, np.log([100, 105, 110.25]), 1)\n",
  "<p>Put the number of claims each year in <code>n_by_year</code> (a Series).</p>",
  "(n_by_year.sort_index().values == claims.groupby('year').size().sort_index().values).all()",
  "n_by_year = claims.groupby(\"year\").size()"),
],
"chisq": [
 step("Actual against expected",
  "<p>The <b>chi-square statistic</b> adds up (actual &minus; expected)&sup2; / expected over the groups. Zero means a perfect match; the bigger it is, the worse the fit. To say whether it's too big, compare it with years where the table is right.</p>",
  "expected = lives * qx\nprint(expected)\ndeaths\n",
  "<p>Put the actual over expected ratio for all bands together, deaths over expected deaths, in <code>ae</code>.</p>",
  "abs(ae - deaths.sum() / (lives * qx).sum()) < 1e-12",
  "ae = deaths.sum() / expected.sum()"),
],
"supersim": [
 step("Treaties per claim",
  "<p>Excess of loss works on <i>each claim</i>: the reinsurer pays the slice of every claim between the retention and retention + limit. <code>np.minimum(np.maximum(x - retention, 0), xl_limit)</code> is that slice for a whole array of claims.</p>",
  "x = np.array([20_000.0, 300_000.0, 5_000_000.0])\nnp.minimum(np.maximum(x - retention, 0), xl_limit)\n",
  "<p>Put the 99th percentile of the array <code>np.arange(1, 101)</code> in <code>p99</code>, using <code>np.quantile</code>.</p>",
  "abs(p99 - np.quantile(np.arange(1, 101), 0.99)) < 1e-12",
  "p99 = np.quantile(np.arange(1, 101), 0.99)"),
],
"describe": [
 step("Centre: mean and median",
  "<p>The <b>mean</b> is the total over the count. The <b>median</b> is the middle value once they're sorted. Claims are skewed: a few huge claims drag the mean up, while the median doesn't care how big the biggest is.</p>",
  "print(claims.mean())\nprint(np.median(claims))\nclaims.max()\n",
  "<p>Put the gap between the mean and the median in <code>gap</code>.</p>",
  "abs(gap - (claims.mean() - np.median(claims))) < 0.01",
  "gap = claims.mean() - np.median(claims)"),
 step("Spread: standard deviation",
  "<p>The <b>standard deviation</b> says how far claims typically sit from the mean. <code>claims.std()</code> divides by n; <code>claims.std(ddof=1)</code> divides by n - 1, the sample version. The dashboard uses the first.</p>",
  "claims.std(), claims.std(ddof=1)\n",
  "<p>Put the <b>coefficient of variation</b>, the standard deviation over the mean, in <code>cv</code>.</p>",
  "abs(cv - claims.std() / claims.mean()) < 1e-9",
  "cv = claims.std() / claims.mean()"),
 step("Percentiles",
  "<p>The 90th <b>percentile</b> is the value 90% of claims are below. <code>np.percentile(claims, 90)</code> finds it; give it a list to get several at once.</p>",
  "np.percentile(claims, [25, 50, 75])\n",
  "<p>Put the 75th percentile in <code>q3</code>.</p>",
  "abs(q3 - np.percentile(claims, 75)) < 0.01",
  "q3 = np.percentile(claims, 75)"),
 step("The share that passes a test",
  "<p>A mask is True and False, which numpy counts as 1 and 0. So <code>mask.sum()</code> counts the Trues and <code>mask.mean()</code> is the share of items that pass.</p>",
  "big = claims > claims.mean()\nprint(big[:6])\nbig.sum(), big.mean()\n",
  "<p>Put the share of claims over R50 000 in <code>share_big</code>.</p>",
  "abs(share_big - (claims > 50000).mean()) < 1e-9",
  "share_big = (claims > 50000).mean()"),
],
"csvread": [
 step("A file is lines of text",
  "<p>The office's files open with <code>open(name)</code>. Inside a <code>with</code> block, <code>f.read()</code> gives the whole text, and looping over <code>f</code> gives one line at a time.</p>",
  "with open(\"debits.csv\") as f:\n    text = f.read()\nprint(text[:200])\n"),
 step("csv.DictReader",
  "<p>Splitting on commas yourself works until a name has a comma in it. <code>csv.DictReader</code> does it properly and gives each line as a dict keyed by the header.</p>",
  "import csv\nwith open(\"debits.csv\") as f:\n    rows = list(csv.DictReader(f))\nrows[0]\n",
  "<p>Make <code>n_rows</code>: how many debits are in the file (the header doesn't count).</p>",
  "n_rows == len(open('debits.csv').read().strip().splitlines()) - 1",
  "import csv\nwith open(\"debits.csv\") as f:\n    n_rows = len(list(csv.DictReader(f)))"),
],
"datesdue": [
 step("Text into dates",
  "<p><code>date.fromisoformat(\"2026-02-14\")</code> turns text into a date. Dates subtract, and the gap has <code>.days</code>.</p>",
  "from datetime import date\nt = date.fromisoformat(today)\nd = date.fromisoformat(notified[0])\nt - d, (t - d).days\n",
  "<p>Make <code>gap0</code>: the days between <code>notified[0]</code> and <code>today</code>, as a whole number.</p>",
  "gap0 == (date.fromisoformat(today) - date.fromisoformat(notified[0])).days",
  "gap0 = (date.fromisoformat(today) - date.fromisoformat(notified[0])).days"),
 step("Dates in numpy",
  "<p>numpy keeps dates in arrays too, with the type <code>datetime64[D]</code> (D for days). Subtracting gives every gap at once.</p>",
  "nd = np.array(notified, dtype=\"datetime64[D]\")\ngaps = (np.datetime64(today) - nd).astype(int)\ngaps[:5]\n"),
],
"regexids": [
 step("Patterns",
  "<p>A <b>regular expression</b> describes text by its shape. <code>\\d</code> is a digit, <code>{6}</code> means six of the thing before it, <code>?</code> makes the thing before it optional.</p>"
  "<p><code>re.search(pattern, text)</code> finds the first match anywhere in the text, or gives <code>None</code>.</p>",
  "import re\nm = re.search(r\"\\d{6}\", \"Ref: POL123456 debit\")\nm, m.group(0)\n",
  "<p>Make <code>first_digits</code>: the first run of exactly 6 digits in <code>narrative[0]</code>, as text, or <code>None</code> if there isn't one.</p>",
  "first_digits == (re.search(r'\\d{6}', narrative[0]).group(0) if re.search(r'\\d{6}', narrative[0]) else None)",
  "m = re.search(r\"\\d{6}\", narrative[0])\nfirst_digits = m.group(0) if m else None"),
 step("Groups and case",
  "<p>Brackets capture part of the match: <code>m.group(1)</code> is what the first brackets matched. <code>re.I</code> ignores upper and lower case.</p>",
  "m = re.search(r\"POL[- ]?(\\d{6})\", \"paid pol 123456 thanks\", re.I)\nm.group(0), m.group(1)\n"),
],
"fstring": [
 step("Formatting inside an f-string",
  "<p>An f-string puts values into text: <code>f\"{name} paid {p}\"</code>. After a colon you say how the value should look.</p>"
  "<p><code>:,.2f</code> is commas and 2 decimals. <code>:&gt;14</code> pads to 14 characters, pushed right; <code>:&lt;12</code> pads to 12, pushed left.</p>",
  "p = 1234567.891\nprint(f\"[{p:,.2f}]\")\nprint(f\"[{p:>14,.2f}]\")\nprint(f\"[{'Durban':<12}]\")\n",
  "<p>Make <code>line0</code>: the first branch's name in 12 characters on the left, then its premium in 14 on the right with commas and 2 decimals.</p>",
  "line0 == f\"{branches[0]:<12}{premium[0]:>14,.2f}\"",
  "line0 = f\"{branches[0]:<12}{premium[0]:>14,.2f}\""),
],
"twoway": [
 step("Two indexes at once",
  "<p>A 2D array is a grid. <code>rates[2, 1]</code> is row 2, column 1: one cell.</p>"
  "<p>Give it two arrays of the same length instead and it picks one cell for each pair: <code>rates[[0, 4], [3, 0]]</code> is the cells at (0, 3) and (4, 0).</p>",
  "print(rates)\nrates[[0, 4], [3, 0]]\n",
  "<p>Make <code>corners</code>: the four corner cells of <code>rates</code> in one indexing, top left, top right, bottom left, bottom right.</p>",
  "list(corners) == [rates[0, 0], rates[0, 3], rates[4, 0], rates[4, 3]]",
  "corners = rates[[0, 0, 4, 4], [0, 3, 0, 3]]"),
 step("Working out the row and column",
  "<p>The row and column numbers come from the data. <code>(age - 20) // 10</code> turns every age into its row at once, and <code>term // 5 - 1</code> does the same for the column.</p>",
  "rows = (age - 20) // 10\ncols = term // 5 - 1\nprint(age[:5], rows[:5])\nprint(term[:5], cols[:5])\nrates[rows, cols][:5]\n"),
],
"vecfn": [
 step("One function, any size",
  "<p>A function built from numpy operations works on one number and on a whole array, because numpy does the same thing to every item.</p>"
  "<p>Python's own <code>min()</code>, <code>max()</code> and <code>if</code> only handle single values. Give them an array and they raise an error.</p>",
  "def with_vat(x):\n    return x * 1.15\n\nprint(with_vat(100))\nwith_vat(premiums[:3])\n",
  "<p>Write <code>floor_at(x, low)</code> that gives back <code>x</code>, but never less than <code>low</code>, for numbers and arrays. Look at <code>np.maximum</code>.</p>",
  "floor_at(5, 10) == 10 and list(floor_at(np.array([1.0, 20.0]), 10)) == [10.0, 20.0]",
  "def floor_at(x, low):\n    return np.maximum(x, low)"),
 step("Now the task",
  "<p><code>net_premium</code> caps the commission rate with <code>np.minimum</code>, then takes it off the premium. Call it once on the whole arrays.</p>",
  "print(premiums[:4])\nprint(commission[:4])\n"),
],
"compfilter": [
 step("A list in one line",
  "<p>A <b>list comprehension</b> is a loop that builds a list, written inside square brackets: what to keep, then the <code>for</code>.</p>"
  "<p><code>[p * 2 for p in premiums]</code> reads as: p times 2, for every p in premiums.</p>",
  "doubled = [p * 2 for p in premiums[:5]]\nprint(premiums[:5])\ndoubled\n",
  "<p>Make <code>halves</code>: every premium divided by 2.</p>",
  "halves == [p / 2 for p in premiums]",
  "halves = [p / 2 for p in premiums]"),
 step("Keeping only some",
  "<p>Add an <code>if</code> at the end and only the items that pass go in: <code>[p for p in premiums if p &lt; 1000]</code>.</p>",
  "small = [p for p in premiums if p < 1000]\nlen(small), len(premiums)\n",
  "<p>Make <code>over_2000</code>: just the premiums above 2 000.</p>",
  "over_2000 == [p for p in premiums if p > 2000]",
  "over_2000 = [p for p in premiums if p > 2000]"),
 step("Now the task",
  "<p>The task needs one comprehension with an <code>if</code>, and one without. Each still costs a tick per premium, because it's a loop underneath.</p>",
  "print(premiums[:5])\n"),
],
"instalfn": [
 step("Default values",
  "<p>An argument can have a <b>default</b>: a value it takes when the caller leaves it out. Put it in the <code>def</code> line with <code>=</code>.</p>"
  "<p>Arguments with defaults go after the ones without. You can still pass them by name to be clear: <code>instalment(1000, fee=5)</code>.</p>",
  "def per(cover, unit=1000):\n    return cover / unit\n\nprint(per(250_000))\nprint(per(250_000, 100))\nper(250_000, unit=1_000_000)\n",
  "<p>Write <code>yearly(monthly, months=12)</code> that gives back <code>monthly * months</code>.</p>",
  "yearly(100) == 1200 and yearly(100, 6) == 600",
  "def yearly(monthly, months=12):\n    return monthly * months"),
 step("Now the task",
  "<p><code>instalment</code> has two defaults: <code>frequency=12</code> and <code>fee=0</code>. The office calls it with one, two and three arguments, so all three must work.</p>",
  "print(annual[:4])\nprint(frequency[:4])\n"),
],
"helpers": [
 step("Functions that use functions",
  "<p>Big rules are easier to get right as small functions that each do one job. One function can call another, and you can test each piece on its own.</p>",
  "def per_thousand(cover):\n    return cover / 1000\n\ndef funeral_premium(cover):\n    return per_thousand(cover) * 4.5\n\nfuneral_premium(20_000)\n",
  "<p>Write <code>square(x)</code>, then <code>area(side)</code> that uses <code>square</code> and adds 1 (so <code>area(3)</code> is 10).</p>",
  "square(4) == 16 and area(3) == 10",
  "def square(x):\n    return x * x\n\ndef area(side):\n    return square(side) + 1"),
 step("Now the task",
  "<p>Write <code>bmi</code> and a <code>loading</code> helper first, and check each in the scratchpad (<code>bmi(80, 2.0)</code> should be 20). Then <code>risk_premium</code> just puts them together.</p>",
  "print(weight[:3])\nprint(height[:3])\n"),
],
"premfn": [
 step("def and return",
  "<p>A <b>function</b> is a recipe with a name. <code>def</code> starts it, the inputs go in brackets, and the indented lines are the recipe. "
  "<code>return</code> hands the answer back to whoever called it.</p>"
  "<p>Write a rule once as a function and every desk can call it, so nobody copies the rule by hand and gets it slightly wrong.</p>",
  "def per_thousand(cover):\n    return cover / 1000\n\nprint(covers[0], per_thousand(covers[0]))\nper_thousand(250_000)\n",
  "<p>Write a function <code>double(x)</code> that gives back twice <code>x</code>.</p>",
  "double(21) == 42 and double(2.5) == 5.0",
  "def double(x):\n    return 2 * x"),
 step("Decisions inside a function",
  "<p>A function can hold an <code>if</code>. Each branch can <code>return</code> straight away: once Python hits a <code>return</code>, the function is done.</p>",
  "def band(age):\n    if age < 40:\n        return \"under 40\"\n    return \"40 or older\"\n\nfor a in ages[:5]:\n    print(a, band(a))\n",
  "<p>Write <code>rate_for(age)</code>: 1.2 for anyone under 40, otherwise 2.5.</p>",
  "rate_for(39) == 1.2 and rate_for(40) == 2.5 and rate_for(70) == 2.5",
  "def rate_for(age):\n    if age < 40:\n        return 1.2\n    return 2.5"),
 step("Giving back two things, or nothing",
  "<p>A function can hand back two answers at once: <code>return a, b</code>. The caller unpacks them with <code>x, y = f(...)</code>. "
  "When there's no sensible answer, <code>return None</code> says so, and the caller can check <code>if result is None:</code>.</p>",
  "def low_high(values):\n    if len(values) == 0:\n        return None\n    return min(values), max(values)\n\nlo, hi = low_high(covers[:5])\nprint(covers[:5])\nprint(lo, hi)\nprint(low_high([]))\n"),
 step("Now the task",
  "<p>The task's <code>premium(age, cover)</code> needs three rates, so it's an <code>if</code>, an <code>elif</code> and an <code>else</code>. "
  "The office then calls your function on test cases of its own, so a function that only works on today's inbox won't pass.</p>",
  "print(ages[:5])\nprint(covers[:5])\n"),
],
"underwriting": [
 step("Comparisons make masks",
  "<p>Compare a whole array with a number and you get a whole array of True and False, one per item. "
  "That True/False array is called a <b>mask</b>.</p>"
  "<p>True counts as 1 and False as 0, so <code>.sum()</code> on a mask counts the Trues.</p>",
  "print(age[:8])\nprint(age[:8] > 65)\n(age > 65).sum()\n",
  "<p>Make a mask called <code>young</code> that's True for applicants under 30.</p>",
  "np.array_equal(young, age < 30)",
  "young = age < 30"),
 step("Combining masks",
  "<p>Join masks with <code>&amp;</code> (and), <code>|</code> (or), and flip one with <code>~</code> (not). "
  "Python's words <code>and</code>, <code>or</code>, <code>not</code> don't work on arrays; they raise an error.</p>"
  "<p>Always wrap each comparison in brackets: <code>&amp;</code> is applied before <code>&gt;</code>, so <code>smoker &amp; age &gt; 50</code> means something else.</p>",
  "old_smokers = smoker & (age > 50)\nold_smokers.sum()\n",
  "<p>Make <code>risky</code>: True for anyone who smokes <i>or</i> asks for more than R5 million.</p>",
  "np.array_equal(risky, smoker | (sum_assured > 5_000_000))",
  "risky = smoker | (sum_assured > 5_000_000)"),
 step("Not",
  "<p><code>~</code> flips every True to False and back. It's handy when a rule says who to <i>decline</i> but the desk wants who to <i>accept</i>: build the decline mask, then flip it.</p>",
  "decline = age > 65\naccept_so_far = ~decline\naccept_so_far[:8]\n",
  "<p>Make <code>ok</code>: True for everyone who is <i>not</i> a smoker asking for more than R2 million.</p>",
  "np.array_equal(ok, ~(smoker & (sum_assured > 2_000_000)))",
  "ok = ~(smoker & (sum_assured > 2_000_000))"),
 step("Now the task",
  "<p>The desk wants <code>accept</code>: one mask with all three rules. You can build it in steps, or join three masks with <code>&amp;</code> in one line.</p>"
  "<p>A loop with an <code>if</code> for each rule would work, but try it with masks instead.</p>",
  "(age <= 65)[:5]\n"),
],

"claims": [
 step("Masks as filters",
  "<p>Put a mask inside square brackets and you keep only the items where it's True. "
  "<code>claim_amount[big]</code> is a shorter array: just the big claims.</p>",
  "big = claim_amount > 500_000\nprint(len(claim_amount), len(claim_amount[big]))\nclaim_amount[big][:5]\n",
  "<p>Put the total of all claims <i>under</i> R100 000 in <code>small_total</code>.</p>",
  "abs(small_total - claim_amount[claim_amount < 100_000].sum()) < 0.01",
  "small_total = claim_amount[claim_amount < 100_000].sum()"),
 step("Comparing two arrays",
  "<p>You can compare an array with another array of the same length. Each item is compared with the item in the same position, "
  "so <code>claim_amount &lt;= sum_assured</code> checks every claim against its own policy's cover.</p>",
  "fits = claim_amount <= sum_assured\nfits[:8], (~fits).sum()\n",
  "<p>Make <code>settled_long</code>: True for claims on policies in force for 12 months or more.</p>",
  "np.array_equal(settled_long, months_in_force >= 12)",
  "settled_long = months_in_force >= 12"),
 step("Now the task",
  "<p>The desk wants two things: the <code>pay</code> mask (both rules joined with <code>&amp;</code>), and <code>total_paid</code>, which is the filter trick from step 1 with <code>pay</code> as the mask.</p>",
  "(months_in_force >= 6)[:5]\n"),
],

"valuation": [
 step("Indexing with an array",
  "<p><code>qx</code> is the mortality table: <code>qx[40]</code> is the chance a 40-year-old dies this year. "
  "You can index with a list or array of positions too, and you get back one value for each.</p>",
  "print(qx[40])\nprint(qx[[20, 40, 60, 80]])\nprint(age[:5])\nqx[age][:5]\n",
  "<p>Make <code>rates</code>: each policyholder's chance of dying this year, in the same order as <code>age</code>.</p>",
  "np.allclose(rates, qx[age]) and len(rates) == len(age)",
  "rates = qx[age]"),
 step("Arrays times arrays",
  "<p>Two arrays of the same length multiply item by item. So <code>qx[age] * sum_assured</code> is each policy's expected claim.</p>",
  "(qx[age] * sum_assured)[:5]\n",
  "<p>Expected number of deaths in the book is just the death chances added up. Put it in <code>expected_deaths</code>.</p>",
  "abs(expected_deaths - qx[age].sum()) < 0.01",
  "expected_deaths = qx[age].sum()"),
 step("Now the task",
  "<p>The desk wants <code>expected_claims</code>: each policy's death chance times its cover, all added up. That's step 1 and step 2 in one line.</p>",
  "qx[age].mean()\n"),
],

"quotes": [
 step("Shapes",
  "<p>Arrays can have more than one dimension. <code>.shape</code> tells you: <code>(5,)</code> is a row of 5, <code>(5, 1)</code> is a column of 5, <code>(5, 10)</code> is a table.</p>"
  "<p><code>age[:, None]</code> means: keep every item, and add a new direction of length 1. It turns the ages into a column.</p>",
  "print(age.shape)\nprint(age[:, None].shape)\nprint(np.arange(10))\nage[:3, None]\n",
  "<p>Make <code>col</code>: the ages as a column.</p>",
  "col.shape == (len(age), 1) and np.array_equal(col[:, 0], age)",
  "col = age[:, None]"),
 step("Broadcasting",
  "<p>Add a column to a row and numpy stretches both into a table: every row of the column paired with every item of the row. That's <b>broadcasting</b>.</p>"
  "<p>Here three ages become a table of the ages each person reaches over the next four years.</p>",
  "np.array([20, 30, 40])[:, None] + np.arange(4)\n",
  "<p>Make <code>grid</code>: one row per applicant, ten columns, holding their age now and in each of the next nine years.</p>",
  "grid.shape == (len(age), 10) and np.array_equal(grid, age[:, None] + np.arange(10))",
  "grid = age[:, None] + np.arange(10)"),
 step("Along rows: axis=1",
  "<p>Lookups work on tables too: <code>qx[grid]</code> is a table of death chances. Then <code>.sum(axis=1)</code> or <code>.prod(axis=1)</code> works along each row, giving one number per row. "
  "(<code>axis=0</code> would go down each column instead.)</p>",
  "t = np.array([[1, 2, 3], [4, 5, 6]])\nprint(t.sum(axis=1))\nt.prod(axis=1)\n",
  "<p>Make <code>survive_1</code>: each applicant's chance of surviving just the next year, <code>1 - qx</code> at their age.</p>",
  "np.allclose(survive_1, 1 - qx[age])",
  "survive_1 = 1 - qx[age]"),
 step("Now the task",
  "<p><code>p10</code> is the chance of surviving all ten years: look the grid up in <code>qx</code>, take <code>1 -</code> that, and multiply along each row.</p>",
  "(1 - qx[age[:3, None] + np.arange(10)]).round(4)\n"),
],

"reports": [
 step("groupby",
  "<p><code>groupby</code> splits the rows into groups, then works out something for each group. "
  "Read <code>policies.groupby(\"smoker\")[\"premium\"].mean()</code> as: split by smoker, take the premium column, average each group.</p>"
  "<p>The answer is a Series with one value per group. <code>.idxmax()</code> gives the label of the biggest.</p>",
  "by_smoker = policies.groupby(\"smoker\")[\"premium\"].mean()\nprint(by_smoker)\nby_smoker.idxmax()\n",
  "<p>Make <code>count_by_region</code>: how many policies each region has. <code>.count()</code> counts rows in each group.</p>",
  "count_by_region.sort_index().tolist() == policies.groupby('region')['policy_id'].count().sort_index().tolist()",
  "count_by_region = policies.groupby(\"region\")[\"policy_id\"].count()"),
 step("Now the task",
  "<p>The desk wants <code>premium_by_region</code> (the example above with <code>.sum()</code>) and <code>top_region</code>, the name of the biggest one.</p>",
  "policies[\"region\"].unique()\n"),
],

"experience": [
 step("merge",
  "<p><code>merge</code> joins two tables on a shared column, like a VLOOKUP. Every row of the left table gets the matching columns from the right one.</p>",
  "a = pd.DataFrame({\"age\": [30, 40, 30], \"name\": [\"Ann\", \"Ben\", \"Cara\"]})\nb = pd.DataFrame({\"age\": [30, 40], \"qx\": [0.001, 0.002]})\na.merge(b, on=\"age\")\n",
  "<p>Make <code>df</code>: <code>policies</code> with each policy's <code>qx</code> brought across from <code>table</code>.</p>",
  "len(df) == len(policies) and 'qx' in df.columns and 'exposure' in df.columns",
  "df = policies.merge(table, on=\"age\")"),
 step("New columns",
  "<p>Make a new column by assigning to it. The right side works on whole columns at once, so there's no loop.</p>"
  "<p><code>//</code> is whole-number division, so <code>age // 10 * 10</code> rounds down to the decade: 47 becomes 40.</p>",
  "df = policies.merge(table, on=\"age\")\ndf[\"band\"] = df[\"age\"] // 10 * 10\ndf[[\"age\", \"band\"]].head()\n",
  "<p>Add a column <code>expected</code> to <code>df</code>: exposure times qx.</p>",
  "np.allclose(df['expected'], df['exposure'] * df['qx'])",
  "df[\"expected\"] = df[\"exposure\"] * df[\"qx\"]"),
 step("Group several columns",
  "<p>Give <code>groupby</code> a list of columns and you get a small table back, one row per group. Then divide one column by another to get a ratio per group.</p>",
  "df = policies.merge(table, on=\"age\")\ndf[\"band\"] = df[\"age\"] // 10 * 10\ndf[\"expected\"] = df[\"exposure\"] * df[\"qx\"]\nt = df.groupby(\"band\")[[\"died\", \"expected\"]].sum()\nt\n",
  "<p>Put the total number of deaths in the whole study in <code>deaths</code>.</p>",
  "deaths == policies['died'].sum()",
  "deaths = df[\"died\"].sum()"),
 step("Now the task",
  "<p>The desk wants <code>ae</code>: deaths over expected deaths for each band, and <code>overall_ae</code> for the whole book. You've built every piece already.</p>",
  "policies.columns.tolist(), table.columns.tolist()\n"),
],

"cleanup": [
 step("Duplicates and gaps",
  "<p>Real data is messy. <code>.duplicated()</code> marks rows that already appeared, <code>.drop_duplicates()</code> removes them. "
  "<code>.isna()</code> marks missing values (None), but an empty string <code>\"\"</code> isn't missing to pandas, so check for both.</p>",
  "print(raw.duplicated().sum(), \"repeated rows\")\nprint(raw[\"birth_date\"].isna().sum(), \"None dates\")\n(raw[\"birth_date\"] == \"\").sum()\n",
  "<p>Make <code>no_dupes</code>: <code>raw</code> without repeated rows.</p>",
  "len(no_dupes) == len(raw.drop_duplicates())",
  "no_dupes = raw.drop_duplicates()"),
 step("Text tools: .str",
  "<p>A text column has a <code>.str</code> toolkit that works on every row at once: <code>.str.upper()</code>, <code>.str.replace(\"R\", \"\")</code>, <code>.str[0]</code> for the first letter. "
  "<code>.astype(float)</code> turns clean text into numbers.</p>",
  "s = pd.Series([\"R1 250 000\", \"900000.0\"])\ns.str.replace(\"R\", \"\").str.replace(\" \", \"\").astype(float)\n",
  "<p>Make <code>first</code>: the first letter of each smoker answer, in capitals, so every answer becomes Y or N.</p>",
  "first.tolist() == raw['smoker'].str.upper().str[0].tolist()",
  "first = raw[\"smoker\"].str.upper().str[0]"),
 step("Pulling out a pattern",
  "<p><code>.str.extract</code> pulls out the part of each row that matches a pattern. <code>r\"(\\d{4})\"</code> means four digits in a row, so it finds the year in either date style.</p>",
  "d = pd.Series([\"1980-04-17\", \"17/04/1980\"])\nd.str.extract(r\"(\\d{4})\")[0].astype(int)\n",
  "<p>Make <code>years</code>: the birth year of each row of <code>raw</code> as text (rows with no date can be missing).</p>",
  "years.fillna('').tolist() == raw['birth_date'].str.extract(r'(\\d{4})')[0].fillna('').tolist()",
  "years = raw[\"birth_date\"].str.extract(r\"(\\d{4})\")[0]"),
 step("Now the task",
  "<p>Drop repeats, drop rows with no birth date, then work out the three answers from what's left. Clean each column you need, one line at a time, and check it in the scratchpad.</p>",
  "raw.sample(5, random_state=1)\n"),
],

"risk": [
 step("A table of draws",
  "<p>Give <code>.random</code> a shape and you get a whole table at once. Compare it with probabilities and each cell becomes True with that chance. "
  "Comparing with <code>qx[age]</code> broadcasts each life's death chance down its column.</p>",
  "rng = np.random.default_rng(seed)\ndied = rng.random((3, 5)) < 0.3\ndied\n",
  "<p>Make <code>draws</code>: a table from a fresh <code>default_rng(seed)</code> with <code>sims</code> rows and one column per life.</p>",
  "draws.shape == (sims, len(age)) and np.array_equal(draws, np.random.default_rng(seed).random((sims, len(age))))",
  "draws = np.random.default_rng(seed).random((sims, len(age)))"),
 step("Percentiles",
  "<p><code>np.quantile(x, 0.995)</code> is the value that 99.5% of <code>x</code> falls below: the 1-in-200 outcome. On the numbers 1 to 200 it lands just under 200.</p>",
  "np.quantile(np.arange(1, 201), 0.995)\n",
  "<p>Put the 90th percentile of <code>sum_assured</code> in <code>p90</code>.</p>",
  "abs(p90 - np.quantile(sum_assured, 0.9)) < 0.01",
  "p90 = np.quantile(sum_assured, 0.9)"),
 step("Now the task",
  "<p>Each row of <code>died</code> is one simulated year. Multiply by <code>sum_assured</code>, add along each row for that year's claims, then take the 99.5th percentile.</p>",
  "seed, sims, len(age)\n"),
],
}
LESSONS.update({
"overdue": [
 step("if, elif and else",
  "<p><code>if</code> runs its lines only when its condition is True. <code>elif</code> (short for \"else if\") is only checked when everything above it was False, and <code>else</code> catches whatever is left. For each item, exactly one branch runs.</p>",
  "for d in days_late[:6]:\n    if d == 0:\n        print(d, \"on time\")\n    elif d <= 30:\n        print(d, \"a bit late\")\n    else:\n        print(d, \"over a month late\")\n",
  "<p>In one loop, count the policies paid on time into <code>n_on_time</code> and the ones 1 to 30 days late into <code>n_bit_late</code>.</p>",
  "n_on_time == days_late.count(0) and n_bit_late == len([d for d in days_late if 0 < d <= 30])",
  "n_on_time = 0\nn_bit_late = 0\nfor d in days_late:\n    if d == 0:\n        n_on_time = n_on_time + 1\n    elif d <= 30:\n        n_bit_late = n_bit_late + 1"),
 step("Keeping the best so far",
  "<p>To find the biggest number with a loop, keep a variable for the biggest seen so far, and replace it whenever something bigger comes along.</p>",
  "late = days_late[:8]\nprint(late)\nworst_so_far = 0\nfor d in late:\n    if d > worst_so_far:\n        worst_so_far = d\nworst_so_far\n",
  "<p>Do the opposite on the whole list: put the smallest number of days late in <code>smallest</code>. Start it at <code>days_late[0]</code>.</p>",
  "smallest == min(days_late)",
  "smallest = days_late[0]\nfor d in days_late:\n    if d < smallest:\n        smallest = d"),
 step("Now the task",
  "<p>The task wants two answers from one loop: a count (add 1 when <code>d &gt; 30</code>) and a running maximum.</p>",
  "days_late[:10]\n"),
],
"biggest": [
 step("Positions",
  "<p><code>range(len(premiums))</code> gives the positions 0, 1, 2, &hellip; up to the last one. Looping over positions lets you use <code>premiums[i]</code> and still know where you are.</p>",
  "for i in range(3):\n    print(i, premiums[i])\n",
  "<p>Put the position of the <i>last</i> premium in <code>last_pos</code>.</p>",
  "last_pos == len(premiums) - 1",
  "last_pos = len(premiums) - 1"),
 step("Now the task",
  "<p>Walk the positions and remember both the biggest premium and where you found it. Or use <code>max</code> and <code>.index</code>.</p>",
  "premiums.index(premiums[3])\n"),
],
"commission": [
 step("if and else",
  "<p><code>else</code> catches everything the <code>if</code> didn't. Exactly one of the two blocks runs for each item.</p>",
  "small = 0\nbig = 0\nfor p in premiums:\n    if p <= 5000:\n        small = small + 1\n    else:\n        big = big + 1\nsmall, big\n",
  "<p>Put the total of the premiums over R5 000 in <code>big_total</code>.</p>",
  "abs(big_total - sum(p for p in premiums if p > 5000)) < 0.01",
  "big_total = 0\nfor p in premiums:\n    if p > 5000:\n        big_total = big_total + p"),
 step("Now the task",
  "<p>Same shape: an <code>if</code> for premiums up to R5 000 and an <code>else</code> for the rest, each adding its commission to the total.</p>",
  "p = 9000\n500 + 0.05 * (p - 5000)\n"),
],
"indexation": [
 step("np.where",
  "<p><code>np.where(mask, a, b)</code> builds a new array: <code>a</code> where the mask is True, <code>b</code> where it's False. It's an if/else for a whole array.</p>",
  "print(age[:6])\nnp.where(age[:6] >= 60, \"older\", \"younger\")\n",
  "<p>Make <code>factor</code>: 1.1 for anyone under 40 and 1.0 for everyone else.</p>",
  "np.allclose(factor, np.where(age < 40, 1.1, 1.0))",
  "factor = np.where(age < 40, 1.1, 1.0)"),
 step("Now the task",
  "<p>Build the increase factor with <code>np.where</code>, multiply it into <code>premium</code>, then add up the difference.</p>",
  "premium[:5]\n"),
],
"lapses": [
 step("The mean of a mask",
  "<p>True is 1 and False is 0, so the <code>.mean()</code> of a mask is the fraction that are True.</p>",
  "(premium > 1000).mean()\n",
  "<p>Put the fraction of policies that owe anything at all in <code>share_owing</code>.</p>",
  "abs(share_owing - (months_unpaid > 0).mean()) < 1e-9",
  "share_owing = (months_unpaid > 0).mean()"),
 step("Now the task",
  "<p>One mask, three answers: count it, average it, and use it as a filter on <code>premium</code>.</p>",
  "months_unpaid[:20]\n"),
],
"rating": [
 step("Working out an index",
  "<p>An index can be worked out from data. <code>age // 10</code> is whole-number division, so it turns every age into its decade: 47 becomes 4, 63 becomes 6.</p>",
  "print(age[:6])\nprint(age[:6] // 10)\nrate_per_1000\n",
  "<p>Make <code>bands</code>: the decade number for every applicant.</p>",
  "np.array_equal(bands, age // 10)",
  "bands = age // 10"),
 step("Now the task",
  "<p>Look the bands up in <code>rate_per_1000</code> in one go, then multiply by the cover and divide by 1 000.</p>",
  "rate_per_1000[[2, 4, 6]]\n"),
],
"agents": [
 step("Counting values",
  "<p><code>.value_counts()</code> counts how often each value appears in a column, biggest first. <code>.nunique()</code> counts how many different values there are.</p>",
  "sales[\"agent\"].value_counts().head()\n",
  "<p>Put the number of different agents in <code>n_agents</code>.</p>",
  "n_agents == sales['agent'].nunique()",
  "n_agents = sales[\"agent\"].nunique()"),
 step("Now the task",
  "<p>Products: count them. Agents: group by agent, add up premium, and take the label of the biggest.</p>",
  "sales.head()\n"),
],
"catastrophe": [
 step("Poisson draws",
  "<p>A Poisson draw is a random whole number that averages to the number you give it. It's the standard model for how many claims arrive in a year.</p>",
  "rng = np.random.default_rng(1)\nd = rng.poisson(4, 10)\nprint(d)\nd.mean()\n",
  "<p>Make <code>first10</code>: the first ten years from a fresh <code>default_rng(seed)</code>, averaging <code>expected_claims</code>.</p>",
  "np.array_equal(first10, np.random.default_rng(seed).poisson(expected_claims, 10))",
  "first10 = np.random.default_rng(seed).poisson(expected_claims, 10)"),
 step("Now the task",
  "<p>Draw all <code>sims</code> years in one call, then the share of years over <code>threshold</code> is a mask's mean.</p>",
  "expected_claims, threshold, seed, sims\n"),
],
})

# Each stage opens with an intro lesson, run on one of its tasks' data.
LESSONS.update({
"products": [
 step("Now the task",
  "<p>The task wants the <code>Product</code> class with a <code>premium</code> method, a <code>products</code> dict built from <code>rates</code>, and today's <code>total_premium</code>.</p>"
  "<p>A dict comprehension is the quickest way to build the dict: <code>{name: ... for name, rate in rates.items()}</code>.</p>",
  "for name, rate in rates.items():\n    print(name, rate)\n"),
],
"office": [
 step("Objects that change",
  "<p>A method can change the object it belongs to. Each call to <code>add</code> below updates <code>self.total</code>, and the object remembers it for next time. "
  "That's the idea behind a simulation engine: one object holds the state, and a <code>step</code> method moves it on a day.</p>",
  "class Tally:\n    def __init__(self):\n        self.total = 0\n\n    def add(self, x):\n        self.total = self.total + x\n        return self.total\n\nt = Tally()\nt.add(5)\nt.add(2)\n",
  "<p>Make a class <code>Log</code> whose <code>__init__</code> sets <code>self.items = []</code> and whose <code>note(x)</code> appends <code>x</code> to <code>self.items</code>.</p>",
  "(lambda g: (g.note(1), g.note(2), g.items)[2] == [1, 2])(Log())",
  "class Log:\n    def __init__(self):\n        self.items = []\n\n    def note(self, x):\n        self.items.append(x)"),
 step("Now the task",
  "<p><code>Office</code> is <code>Tally</code> and <code>Log</code> in one: <code>step</code> changes <code>self.cash</code> and appends it to <code>self.history</code>. Then make one office and step it through every day.</p>",
  "print(start_cash)\nlist(zip(daily_income[:3], daily_claims[:3]))\n"),
],
"wallchart": [
 step("Charts with matplotlib",
  "<p><code>plt.subplots()</code> gives you a figure (the whole picture) and an axes (the chart area). You draw on the axes: <code>ax.bar</code>, <code>ax.plot</code>, <code>ax.set_title</code>. "
  "Leave <code>fig</code> on the last line and the picture shows below.</p>",
  "fig, ax = plt.subplots(figsize=(4, 2.5))\nax.bar([\"Jan\", \"Feb\", \"Mar\"], [3, 5, 2])\nax.set_title(\"A tiny chart\")\nfig\n",
  "<p>Count today's claims in each month: make <code>counts</code> with <code>np.bincount(claim_month, minlength=13)[1:]</code>, so position 0 is January.</p>",
  "np.array_equal(counts, np.bincount(claim_month, minlength=13)[1:])",
  "counts = np.bincount(claim_month, minlength=13)[1:]"),
 step("Now the task",
  "<p><code>np.bincount</code> can add up amounts too, not just count: give it <code>weights=claim_amount</code>. Then draw twelve bars and add a title.</p>",
  "np.bincount([1, 1, 3], weights=[10.0, 5.0, 2.0])\n"),
],
"codereview": [
 step("Tests with assert",
  "<p>A test is a small function that checks one thing with <code>assert</code>. If the condition is True nothing happens; if it's False, Python raises <code>AssertionError</code>. "
  "Tools like pytest find every function whose name starts with <code>test_</code> and run it.</p>",
  "def add_vat(x):\n    return round(x * 1.15, 2)\n\ndef test_add_vat():\n    assert add_vat(100) == 115\n\ntest_add_vat()   # silence means it passed\n\"passed\"\n",
  "<p>Write <code>test_zero()</code> that checks <code>add_vat(0)</code> is 0.</p>",
  "test_zero() is None",
  "def test_zero():\n    assert add_vat(0) == 0"),
 step("Checking for errors",
  "<p>Sometimes the right behaviour is an error. <code>with pytest.raises(ValueError):</code> passes only if the indented code raises that error, and fails if it doesn't.</p>",
  "with pytest.raises(ValueError):\n    int(\"abc\")\n\"int('abc') raised ValueError, as expected\"\n",
  "<p>Write <code>test_bad_number()</code> that checks <code>float(\"ten\")</code> raises <code>ValueError</code>.</p>",
  "test_bad_number() is None",
  "def test_bad_number():\n    with pytest.raises(ValueError):\n        float(\"ten\")"),
 step("Now the task",
  "<p>Write one test per rule in the spec. Today's <code>instalment</code> is probably broken, so try calling it here to see how, but the reviewer runs your tests on a correct version and several broken ones.</p>",
  "instalment(1000, 12), instalment(1000, 4)\n"),
],
})

LESSONS.update({
"loyalty": [
 step("and, or and not",
  "<p>Join two conditions with <code>and</code> when both must be True, and with <code>or</code> when either will do. <code>not</code> flips True and False. Brackets make a long condition easier to read.</p>",
  "y, c = 6, 0\nprint(y >= 5 and c == 0)\nprint(y >= 10 or c == 0)\nprint(not (c > 1))\n(y >= 3) and (c <= 1)\n",
  "<p>Set <code>long_clean</code> to True or False for the first client: with us 5 years or more <i>and</i> no claims. Their numbers are <code>years[0]</code> and <code>claims_made[0]</code>.</p>",
  "long_clean == (years[0] >= 5 and claims_made[0] == 0)",
  "long_clean = years[0] >= 5 and claims_made[0] == 0"),
 step("Walking lists side by side",
  "<p>When lists line up (item 0 of each is the same client), <code>zip</code> walks them together and hands you one item from each on every turn.</p>",
  "for y, c in zip(years[:4], claims_made[:4]):\n    print(y, c)\n",
  "<p>Count the clients with us 5 years or more who made no claims into <code>n_long_clean</code>.</p>",
  "n_long_clean == sum(1 for y, c in zip(years, claims_made) if y >= 5 and c == 0)",
  "n_long_clean = 0\nfor y, c in zip(years, claims_made):\n    if y >= 5 and c == 0:\n        n_long_clean = n_long_clean + 1"),
 step("Now the task",
  "<p>Zip all three lists. For each client, an <code>if</code> with <code>and</code> for the 10% rule, an <code>elif</code> for the 5% rule, and nothing otherwise. Add each bonus to the total and count the clients who got one.</p>",
  "print(years[:5])\nprint(claims_made[:5])\nprint(premiums[:5])\n"),
],
"prodcount": [
 step("Dictionaries",
  "<p>A <b>dictionary</b> maps keys to values, like a two-column table you look things up in: <code>{\"Funeral\": 12, \"Life\": 7}</code>. "
  "Read a value with <code>d[key]</code>. <code>d[key] = value</code> changes it, or adds the key if it isn't there yet.</p>",
  "stock = {\"Funeral\": 12, \"Life\": 7}\nprint(stock[\"Funeral\"])\nstock[\"Life\"] = 8\nstock[\"Credit\"] = 3\nstock\n",
  "<p>Make a dictionary <code>cover</code> with Funeral mapped to 30000 and Life to 500000. Then change Funeral to 50000 on a line of its own.</p>",
  "cover == {'Funeral': 50000, 'Life': 500000}",
  "cover = {\"Funeral\": 30000, \"Life\": 500000}\ncover[\"Funeral\"] = 50000"),
 step("Counting with .get",
  "<p><code>d.get(key, 0)</code> is like <code>d[key]</code>, but gives 0 instead of an error when the key isn't there yet. So one line counts anything: get the old count (0 the first time) and add 1.</p>",
  "d = {}\nfor p in products[:6]:\n    d[p] = d.get(p, 0) + 1\nprint(products[:6])\nd\n",
  "<p>Count each product in just the first 20 sales, into a dictionary called <code>first20</code>.</p>",
  "first20 == {p: products[:20].count(p) for p in set(products[:20])}",
  "first20 = {}\nfor p in products[:20]:\n    first20[p] = first20.get(p, 0) + 1"),
 step("Looping over a dictionary",
  "<p><code>for k in d</code> walks the keys. <code>d.items()</code> gives key and value together, and <code>d.values()</code> just the values. "
  "<code>max(d)</code> compares the <i>keys</i> (alphabetically, for names); <code>max(d, key=d.get)</code> compares their values and gives the key with the biggest.</p>",
  "d = {\"Funeral\": 12, \"Life\": 7, \"Credit\": 9}\nfor name, n in d.items():\n    print(name, n)\nprint(sum(d.values()))\nmax(d), max(d, key=d.get)\n",
  "<p>Make <code>ranked</code>: the products in <code>first20</code> (from the last step) sorted by their count, biggest first. <code>sorted(d, key=d.get, reverse=True)</code> does it. The Reference tab has more dictionary tools, like <code>.setdefault</code> and <code>.update</code>.</p>",
  "ranked == sorted(first20, key=first20.get, reverse=True)",
  "ranked = sorted(first20, key=first20.get, reverse=True)"),
 step("Now the task",
  "<p><code>counts</code> is the counting loop on every sale, and <code>most_common</code> is the product with the biggest count.</p>",
  "products[:10]\n"),
],
"newclients": [
 step("Sets",
  "<p>A <b>set</b> is a bag of values with no repeats and no order: <code>{\"A1\", \"B2\"}</code>. <code>s.add(x)</code> puts a value in (adding one that's already there changes nothing), and <code>x in s</code> asks if it's there, fast however big the set gets. <code>set(a_list)</code> turns a list into a set.</p>",
  "s = {\"A1\", \"B2\"}\ns.add(\"C3\")\ns.add(\"A1\")\nprint(s, len(s))\n\"B2\" in s, \"Z9\" in s\n",
  "<p>How many <i>different</i> ids are in the first 30 of today's list together with the first 30 of yesterday's? Put it in <code>n_seen</code>.</p>",
  "n_seen == len(set(today[:30]) | set(yesterday[:30]))",
  "seen = set(today[:30])\nfor c in yesterday[:30]:\n    seen.add(c)\nn_seen = len(seen)"),
 step("Comparing two sets",
  "<p>Sets do whole comparisons in one go. <code>a - b</code> is what's in a but not b, <code>a &amp; b</code> is what's in both, and <code>a | b</code> is everything in either.</p>",
  "old = {\"A1\", \"B2\", \"C3\"}\nnew = {\"B2\", \"C3\", \"D4\"}\nprint(new - old)\nprint(old - new)\nprint(old & new)\nold | new\n",
  "<p>Put how many ids appear in <i>exactly one</i> of yesterday's and today's lists in <code>n_changed</code>. <code>a ^ b</code> gives those; the Reference tab lists every set tool.</p>",
  "n_changed == len(set(yesterday) ^ set(today))",
  "n_changed = len(set(yesterday) ^ set(today))"),
 step("Now the task",
  "<p>Turn both lists into sets, then each answer is the size of one comparison.</p>",
  "print(len(yesterday), len(today))\ntoday[:5]\n"),
],
"polcodes": [
 step("Strings",
  "<p>Text is a <b>string</b>, written in quotes. It's a sequence of characters, so <code>c[0]</code> is the first one, <code>c[-6:]</code> the last six and <code>len(c)</code> its length. "
  "<code>\"FUN\" in c</code> asks whether it's in there, and <code>c.startswith(\"KZN\")</code> checks the start.</p>",
  "c = codes[0]\nprint(c)\nc[0], c[-6:], len(c), \"FUN\" in c, c.startswith(\"GP\")\n",
  "<p>Count the codes that start with <code>KZN</code> into <code>n_kzn</code>.</p>",
  "n_kzn == sum(1 for c in codes if c.startswith('KZN'))",
  "n_kzn = 0\nfor c in codes:\n    if c.startswith(\"KZN\"):\n        n_kzn = n_kzn + 1"),
 step("Splitting text",
  "<p><code>.split(\"-\")</code> cuts a string at every dash and gives back a list of the pieces. When you know how many pieces there are, unpack them straight into names.</p>",
  "c = codes[0]\nprint(c.split(\"-\"))\nregion, product, number = c.split(\"-\")\nregion, product, number\n"),
 step("Tidying text",
  "<p>Messy text gets tidied with string methods, each giving back a new string: <code>.strip()</code> drops spaces at the ends, <code>.upper()</code>, <code>.lower()</code> and <code>.title()</code> change case, and <code>.replace(a, b)</code> swaps every <code>a</code> for <code>b</code>. "
  "<code>\"-\".join(pieces)</code> glues a list back together, and <code>float(text)</code> or <code>int(text)</code> turn text into a number. The Reference tab has the full list of text tools.</p>",
  "raw = \"  botha, j  \"\nprint(raw.strip().title())\nprint(\"R1 250\".replace(\" \", \"\").replace(\"R\", \"\"))\nprint(float(\"1250.50\") + 1)\nprint(int(\"004211\"))\n\"-\".join([\"GP\", \"FUN\", \"000123\"])\n"),
 step("Skipping an item with continue",
  "<p>Inside a loop, <code>continue</code> jumps straight to the next item, so the lines below it don't run for this one. It's a tidy way to skip rows you can't use.</p>",
  "for line in [\"GP-FUN-000001\", \"\", \"WC-LIF-000002\"]:\n    if line == \"\":\n        continue\n    print(line.split(\"-\")[0])\n"),
 step("Now the task",
  "<p>Split each code into its three pieces. Count the funeral ones, and count the regions in a dictionary, the same way as Product counts.</p>",
  "codes[:5]\n"),
],
"brokers": [
 step("A running total per key",
  "<p>Counting adds 1 each time. A total adds the amount instead: <code>d[b] = d.get(b, 0) + amount</code>. Zip the names and amounts so each name arrives with its own amount.</p>",
  "d = {}\nfor b, p in zip(broker[:6], premiums[:6]):\n    d[b] = d.get(b, 0) + p\nprint(broker[:6])\nd\n"),
],
"doublepay": [
 step("Seen it before?",
  "<p>The trick for repeats: check first, then add. If the reference is already in <code>seen</code> when it arrives, this payment is a repeat.</p>",
  "seen = set()\nrepeats = 0\nfor r in refs:\n    if r in seen:\n        repeats = repeats + 1\n    seen.add(r)\nrepeats\n"),
],
"streaks": [
 step("Runs of one letter",
  "<p><code>h.count(\"M\")</code> counts the misses in a history. To find runs of misses in a row, swap every P for a space and split: what's left is the runs.</p>",
  "h = \"PPMMPPPMMMPM\"\nprint(h.count(\"M\"))\nruns = h.replace(\"P\", \" \").split()\nprint(runs)\nlongest = 0\nfor r in runs:\n    if len(r) > longest:\n        longest = len(r)\nlongest\n"),
],
})

INTROS = {
"python": {"desk": "billing", "steps": [
 step("Lists",
  "<p>Your inbox <code>premiums</code> is a plain Python <b>list</b>: numbers in square brackets, in order. "
  "You read one item with its position (counting from 0), and a slice like <code>premiums[:5]</code> gives the first five.</p>"
  "<p>Run the example. Then try your own lines in the box underneath; nothing here costs money.</p>",
  "premiums[:5]\n",
  "<p>How many premiums came in today? Store the answer in <code>n</code>. <code>len(...)</code> counts the items in a list.</p>",
  "n == len(premiums)",
  "n = len(premiums)"),
 step("Built-in helpers",
  "<p>Python has helpers that work on a whole list: <code>len</code>, <code>sum</code>, <code>max</code>, <code>min</code>, <code>sorted</code>.</p>"
  "<p>They save typing, but in this office they still walk the list one item at a time, so they still cost one tick per item.</p>",
  "biggest = max(premiums)\nsmallest = min(premiums)\nbiggest, smallest\n",
  "<p>Put the average premium in <code>avg</code>. There's no <code>mean</code> helper for lists, so divide the sum by the count.</p>",
  "abs(avg - sum(premiums) / len(premiums)) < 0.01",
  "avg = sum(premiums) / len(premiums)"),
 step("Handy list tools",
  "<p>A list also has its own <b>methods</b>, written after a dot: <code>premiums.count(x)</code> counts how often <code>x</code> appears, <code>premiums.index(x)</code> finds where it first is, and <code>premiums.append(x)</code> adds one to the end. "
  "<code>x in premiums</code> asks whether it's there at all, and <code>sorted(premiums, reverse=True)</code> gives a new list, biggest first.</p>"
  "<p>The <b>Reference</b> tab above lists these and more, each with an example you can try. It grows as you learn new types.</p>",
  "top = max(premiums)\nprint(premiums.count(top), premiums.index(top))\nprint(top in premiums)\nsorted(premiums, reverse=True)[:3]\n",
  "<p>Make <code>bottom3</code>: the three smallest premiums, smallest first.</p>",
  "bottom3 == sorted(premiums)[:3]",
  "bottom3 = sorted(premiums)[:3]"),
 step("Loops",
  "<p>A <code>for</code> loop runs the same lines once for every item. Inside the loop, <code>p</code> is the current premium.</p>"
  "<p>The <code>if</code> line only lets some items through. Indentation (four spaces) is how Python knows which lines belong to the loop.</p>",
  "count = 0\nfor p in premiums:\n    if p > 10_000:\n        count = count + 1\ncount\n",
  "<p>Write a loop that adds up only the premiums over R10 000, into <code>big_total</code>. Start it at 0 like <code>count</code> above.</p>",
  "abs(big_total - sum(p for p in premiums if p > 10_000)) < 0.01",
  "big_total = 0\nfor p in premiums:\n    if p > 10_000:\n        big_total = big_total + p"),
 step("How the office works",
  "<p>Pick a task on the left. Write a script that sets what the task asks for, and press <b>Test</b>. A correct script goes onto the floor and earns its fee every day of the shift, minus a wage for every tick it takes.</p>"
  "<p>Each idea has one main task, listed under <b>Required to progress</b>: get all of them working and the stage boss opens; beat it to open the next stage. Under <b>Extra practice</b> are more tasks on the same ideas, and tasks marked <b>harder</b> stretch you further and pay more. Tasks come in the order you learn things, and one that mixes ideas stays locked until the tasks for each of those ideas work. Billing is the easiest start: its script already works.</p>",
  "running = 0\nfor p in premiums:\n    running = running + p\nrunning\n"),
]},
"numpy": {"desk": "indexation", "steps": [
 step("numpy arrays",
  "<p>numpy's <b>array</b> is like a list, but every item is the same type and the maths runs in fast compiled code. "
  "This stage's inboxes are already arrays. An array knows its size and type: <code>.shape</code> and <code>.dtype</code>. <code>np.array(a_list)</code> turns a list into one.</p>",
  "print(premium[:5])\npremium.shape, premium.dtype\n",
  "<p>Arrays come with methods: <code>.sum()</code>, <code>.mean()</code>, <code>.max()</code>. Put the mean premium in <code>mean_premium</code> using one of them.</p>",
  "abs(mean_premium - premium.mean()) < 0.01",
  "mean_premium = premium.mean()"),
 step("Maths on a whole array",
  "<p>Arithmetic on an array happens to every item at once. <code>premium * 1.1</code> is every premium up 10%, no loop needed. "
  "That's called <b>vectorising</b>, and it's the whole trick of this game: one line costs one tick, however long the array.</p>",
  "(premium * 1.1)[:3]\n",
  "<p>Put next year's total premium in <code>next_total</code> if every premium went up 5%, in one line.</p>",
  "abs(next_total - (premium * 1.05).sum()) < 0.01",
  "next_total = (premium * 1.05).sum()"),
 step("Comparisons make masks",
  "<p>Compare an array with a number and you get an array of True and False, one per item: a <b>mask</b>. True counts as 1, so <code>.sum()</code> counts the Trues.</p>"
  "<p>Every stage 2 task leans on this. Stage 1 tasks can use numpy now too: turn the list into an array and their ticks drop to almost nothing.</p>",
  "print(age[:8] >= 60)\n(age >= 60).sum()\n",
  "<p>Make a mask called <code>young</code> that's True for anyone under 30.</p>",
  "np.array_equal(young, age < 30)",
  "young = age < 30"),
]},
"toolkit": {"desk": "safeparse", "steps": [
 step("Python's own toolbox",
  "<p>This stage opens the modules that come with Python itself: <code>csv</code> and <code>json</code> for files, <code>datetime</code> for dates, <code>re</code> for finding patterns in text. Import them like numpy: <code>import re</code>, <code>from datetime import date</code>.</p>"
  "<p>It starts with errors, because real files are full of things that break scripts.</p>",
  "float(\"1250.00\")\n"),
 step("When a line breaks",
  "<p><code>float(\"n/a\")</code> raises a <b>ValueError</b>, and an error stops the script there and then. Type it in the box below to see the full message.</p>"
  "<p>The last line of the message names the kind of error; the line number tells you where. That's most of what you need to fix anything. This example catches the error so it can print its name and message.</p>",
  "try:\n    float(\"n/a\")\nexcept Exception as e:\n    print(type(e).__name__, \"-\", e)\n"),
 step("try and except",
  "<p>Put the risky line in a <code>try:</code> block. If it raises the error named after <code>except</code>, Python runs that block instead and carries on.</p>",
  "try:\n    x = float(\"n/a\")\nexcept ValueError:\n    x = None\nprint(x)\n",
  "<p>Make <code>readable</code>: how many of the first 20 <code>amounts</code> can be turned into a float as they are (commas and all). Use try/except in a loop.</p>",
  "readable == sum(1 for a in amounts[:20] if __import__('re').fullmatch(r'\\s*-?\\d+(\\.\\d+)?\\s*', a))",
  "readable = 0\nfor a in amounts[:20]:\n    try:\n        float(a)\n        readable += 1\n    except ValueError:\n        pass"),
]},
"pandas": {"desk": "bigcover", "steps": [
 step("DataFrames",
  "<p>pandas gives you the <b>DataFrame</b>: a table with named columns, like a sheet in Excel. "
  "<code>.head()</code> shows the first rows, <code>.shape</code> gives rows and columns.</p>"
  "<p>One column, <code>policies[\"sum_assured\"]</code>, is a <b>Series</b>: a labelled array with the same maths as numpy.</p>",
  "print(policies.shape)\npolicies.head()\n",
  "<p>Put the total sum assured of all policies in <code>all_cover</code>.</p>",
  "abs(all_cover - policies['sum_assured'].sum()) < 0.01",
  "all_cover = policies[\"sum_assured\"].sum()"),
 step("Picking rows",
  "<p>Masks work on DataFrames too: <code>policies[mask]</code> keeps the rows where the mask is True. Build the mask from a column, exactly like with numpy.</p>",
  "big = policies[policies[\"sum_assured\"] > retention]\nprint(len(big))\nbig.head()\n",
  "<p>Put how many policies are in the <code>\"Western Cape\"</code> region in <code>n_wc</code>.</p>",
  "n_wc == int((policies['region'] == 'Western Cape').sum())",
  "n_wc = len(policies[policies[\"region\"] == \"Western Cape\"])"),
]},
"oop": {"desk": "products", "steps": [
 step("Classes",
  "<p>A <b>class</b> bundles some data with the functions that work on it. "
  "<code>__init__</code> runs when you make one, and stores things on <code>self</code>. Any other function inside the class is a <b>method</b>: it gets <code>self</code> first, so it can use that data.</p>"
  "<p>This is how a simulator keeps its policies, funds and offices tidy.</p>",
  "class Policy:\n    def __init__(self, holder, premium):\n        self.holder = holder\n        self.premium = premium\n\n    def yearly(self):\n        return self.premium * 12\n\np = Policy(\"Thandi\", 450.0)\np.yearly()\n",
  "<p>Make <code>q</code>, a <code>Policy</code> for Sipho paying 300 a month, and put its yearly premium in <code>y</code>. (Run the example first, so <code>Policy</code> exists.)</p>",
  "q.holder == 'Sipho' and y == 3600.0",
  "q = Policy(\"Sipho\", 300.0)\ny = q.yearly()"),
 step("dataclasses",
  "<p>Writing <code>__init__</code> that only copies arguments onto <code>self</code> gets boring. "
  "Put <code>@dataclass</code> above the class, list the fields with their types, and Python writes <code>__init__</code> (and a readable printout) for you. Methods work as before.</p>",
  "from dataclasses import dataclass\n\n@dataclass\nclass Fund:\n    name: str\n    balance: float\n\n    def grow(self, rate):\n        return self.balance * (1 + rate)\n\nf = Fund(\"Reserve\", 1_000_000.0)\nprint(f)\nf.grow(0.08)\n",
  "<p>Make a dataclass <code>Benefit</code> with fields <code>name</code> and <code>amount</code>, and <code>b = Benefit(\"Funeral\", 15000.0)</code>.</p>",
  "b.name == 'Funeral' and b.amount == 15000.0 and hasattr(Benefit, '__dataclass_fields__')",
  "from dataclasses import dataclass\n\n@dataclass\nclass Benefit:\n    name: str\n    amount: float\n\nb = Benefit(\"Funeral\", 15000.0)"),
 step("What this stage is about",
  "<p>This stage's groups: classes, type hints and docstrings, your own module files, charts, and tests that catch bugs. "
  "Get the first task of every group working, then beat the boss to open the last stage. Ticks still count, but here the point is tidy, trustworthy code.</p>",
  "rates\n"),
]},
"sim": {"desk": "risk", "steps": [
 step("Seeded random numbers",
  "<p><code>np.random.default_rng(seed)</code> makes a random number generator. The same seed always gives the same numbers, which is how two people can check each other's simulations.</p>",
  "rng = np.random.default_rng(1)\nprint(rng.random(3))\nrng = np.random.default_rng(1)\nrng.random(3)\n",
  "<p>Make <code>u</code>: the first five random numbers from today's <code>seed</code>.</p>",
  "np.array_equal(u, np.random.default_rng(seed).random(5))",
  "u = np.random.default_rng(seed).random(5)"),
 step("The last stage",
  "<p>The tasks here simulate thousands of possible years and ask how bad a bad one gets. The groups cover seeded simulation, claim distributions, confidence intervals, fitting a model and testing one. Get the first task of every group working to open the last boss, then beat it for the corner office.</p>",
  "np.random.default_rng(seed).integers(1, 7, 10)\n"),
]},
}

# The Reference tab: handy methods and properties of each type, opened with the task that teaches it.
# Each item is [code, what it does]. The code is self-contained, so "Try it" works on any task's scratchpad.
def _sec(sid, name, after, intro, items):
    return {"id": sid, "name": name, "after": after, "intro": intro, "items": [list(x) for x in items]}

REFERENCE = [
 _sec("list", "Lists", "billing", "An ordered row of values in square brackets. Positions count from 0.", [
  ("xs = [5, 3, 8, 3]\nlen(xs)", "How many items."),
  ("xs = [5, 3, 8, 3]\nxs[0], xs[-1]", "First item, and last item: negative positions count from the end."),
  ("xs = [5, 3, 8, 3, 9]\nxs[1:4], xs[:2], xs[2:]", "Slices: items 1 to 3 (the stop isn't included), the first two, and from position 2 on."),
  ("xs = [5, 3, 8, 3]\n8 in xs, 7 in xs", "Is this value in the list?"),
  ("xs = [5, 3, 8, 3]\nxs.count(3)", "How many times a value appears."),
  ("xs = [5, 3, 8, 3]\nxs.index(3)", "Position of the first match. It's an error if the value isn't there, so check with in first."),
  ("xs = [5, 3, 8, 3]\nsum(xs), max(xs), min(xs)", "Total, biggest and smallest."),
  ("xs = [5, 3, 8, 3]\nsorted(xs), sorted(xs, reverse=True)", "A new sorted list, smallest first or biggest first. The original stays as it was."),
  ("xs = [5, 3, 8, 3]\nxs.sort()\nxs", "Sorts the list itself. It gives back None, so don't write xs = xs.sort()."),
  ("xs = [5, 3]\nxs.append(8)\nxs", "Adds one item to the end."),
  ("xs = [5, 3]\nxs.extend([8, 1])\nxs, [1, 2] + [3]", "Adds every item of another list. + joins two lists into a new one."),
  ("xs = [5, 3, 8]\nlast = xs.pop()\nlast, xs", "Takes the last item off and gives it back."),
  ("xs = [5, 3, 8]\nxs[::-1]", "The list backwards."),
  ("list(range(5)), list(range(2, 10, 3))", "Whole numbers from 0 up to (not including) 5, and from 2 in steps of 3."),
 ]),
 _sec("loops", "Loop helpers", "loyalty", "Ways to walk lists that line up, or to know where you are.", [
  ("names = [\"Ann\", \"Ben\"]\nages = [31, 47]\nfor n, a in zip(names, ages):\n    print(n, a)", "zip walks two or more lists together, one item from each per turn."),
  ("names = [\"Ann\", \"Ben\", \"Cara\"]\nfor i, n in enumerate(names):\n    print(i, n)", "enumerate gives each item's position along with it."),
  ("x = 7\nx > 5 and x < 10, x < 0 or x > 5, not x == 7", "and needs both, or needs either, not flips True and False."),
  ("x = 7\n5 < x <= 10", "Two comparisons in one: is x between 5 and 10?"),
  ("for d in [0, 12, 45]:\n    if d == 0:\n        print(\"on time\")\n    elif d <= 30:\n        print(\"late\")\n    else:\n        print(\"very late\")", "if, elif and else: exactly one branch runs."),
 ]),
 _sec("func", "Functions", "premfn", "A named recipe: inputs in brackets, return hands the answer back.", [
  ("def double(x):\n    return 2 * x\ndouble(21)", "def makes a function, return gives back the answer."),
  ("def low_high(xs):\n    return min(xs), max(xs)\nlo, hi = low_high([4, 9, 2])\nlo, hi", "Return two things, and unpack them into two names."),
  ("def first_big(xs):\n    for x in xs:\n        if x > 100:\n            return x\n    return None\nfirst_big([5, 20]) is None", "Return None when there's no answer, and check with is None."),
  ("def instalment(annual, n=12):\n    return round(annual / n, 2)\ninstalment(1200), instalment(1200, 4)", "A default: leave n out and it's 12. round(x, 2) rounds to cents."),
 ]),
 _sec("dict", "Dictionaries", "prodcount", "Keys mapped to values, like a lookup table. Keys are unique.", [
  ("d = {\"Funeral\": 12, \"Life\": 7}\nd[\"Life\"]", "Look up a value by its key. It's an error if the key isn't there."),
  ("d = {\"Funeral\": 12}\nd[\"Life\"] = 7\nd[\"Funeral\"] = 13\nd", "Add a key, or replace its value."),
  ("d = {\"Funeral\": 12}\nd.get(\"Life\", 0), d.get(\"Funeral\", 0)", "Look up with a fallback when the key is missing."),
  ("d = {}\nfor p in [\"Life\", \"Funeral\", \"Life\"]:\n    d[p] = d.get(p, 0) + 1\nd", "The counting pattern."),
  ("d = {\"Funeral\": 12, \"Life\": 7}\n\"Life\" in d, len(d)", "Is this key there? How many keys?"),
  ("d = {\"Funeral\": 12, \"Life\": 7}\nlist(d.keys()), list(d.values()), list(d.items())", "Just the keys, just the values, or (key, value) pairs."),
  ("d = {\"Funeral\": 12, \"Life\": 7}\nfor k, v in d.items():\n    print(k, v)", "Loop over keys and values together."),
  ("d = {\"Funeral\": 12, \"Life\": 7, \"Credit\": 9}\nmax(d, key=d.get), sorted(d, key=d.get, reverse=True)", "The key with the biggest value, and the keys sorted by value."),
  ("d = {}\nd.setdefault(\"Gauteng\", []).append(\"P1\")\nd.setdefault(\"Gauteng\", []).append(\"P2\")\nd", "Gives the value, first setting it to a default if the key is new. Handy for lists per key."),
  ("d = {\"Funeral\": 12}\nd.update({\"Life\": 7, \"Funeral\": 13})\nd", "Copies in another dictionary's keys and values."),
  ("d = {\"Funeral\": 12, \"Life\": 7}\ngone = d.pop(\"Life\")\ngone, d", "Removes a key and gives back its value."),
  ("dict(zip([\"a\", \"b\"], [1, 2]))", "Builds a dictionary from a list of keys and a list of values."),
 ]),
 _sec("set", "Sets", "newclients", "A bag of values with no repeats and no order. Checking in is fast however big it gets.", [
  ("xs = [3, 1, 3, 2, 1]\nset(xs), len(set(xs))", "Drop the repeats, and count the different values."),
  ("s = {1, 2}\ns.add(3)\ns.add(1)\ns", "Add a value. Adding one that's already there changes nothing."),
  ("s = {1, 2, 3}\ns.discard(2)\ns.discard(9)\ns", "Remove a value if it's there (no error if it isn't)."),
  ("s = {1, 2, 3}\n2 in s, 9 in s", "Is it in the set?"),
  ("a = {1, 2, 3}\nb = {2, 3, 4}\na | b, a & b, a - b, a ^ b", "Union (either), intersection (both), difference (in a, not b), and in exactly one."),
  ("a = {1, 2}\nb = {1, 2, 3}\na <= b, a.union(b), a.intersection(b)", "Is a inside b? The same operations as methods."),
  ("sorted({3, 1, 2})", "A set has no order, so sort it to get a list."),
 ]),
 _sec("str", "Text (strings)", "polcodes", "Text in quotes. A sequence of characters, so slicing works like a list.", [
  ("s = \"KZN-FUN-004211\"\nlen(s), s[0], s[-6:]", "Length, first character, last six."),
  ("s = \"KZN-FUN-004211\"\n\"FUN\" in s, s.startswith(\"KZN\"), s.endswith(\"11\")", "Contains, starts with, ends with."),
  ("s = \"KZN-FUN-004211\"\ns.split(\"-\")", "Cut at every dash into a list of pieces."),
  ("\"  two   words \".split()", "With no argument, split cuts at runs of spaces and drops the empty bits."),
  ("region, product, number = \"KZN-FUN-004211\".split(\"-\")\nproduct", "Unpack the pieces straight into names."),
  ("\"-\".join([\"GP\", \"FUN\", \"000123\"])", "Glue a list of strings together with a separator."),
  ("s = \"  botha, j \"\ns.strip(), s.strip().upper(), s.strip().title()", "Trim the spaces at the ends, and change case (also .lower())."),
  ("\"R1 250 000\".replace(\" \", \"\").replace(\"R\", \"\")", "Swap every match for something else; \"\" deletes it."),
  ("\"PPMMPM\".count(\"M\"), \"PPMMPM\".find(\"M\")", "Count a letter, and find where it first appears (-1 if it doesn't)."),
  ("\"004211\".isdigit(), int(\"004211\"), float(\"12.50\"), str(42)", "Is it all digits? Text to a number, and a number to text."),
 ]),
 _sec("np", "numpy arrays", "indexation", "Like a list, but one type throughout, and maths works on every item at once.", [
  ("a = np.array([5, 3, 8, 3])\na * 2, a + a", "Maths on every item, or item by item between two arrays."),
  ("a = np.array([5, 3, 8, 3])\nlen(a), a.shape, a.dtype", "Length, shape and the type of every item."),
  ("a = np.array([5, 3, 8, 3])\na.sum(), a.mean(), a.max(), a.min()", "Totals and averages in one call."),
  ("a = np.array([5, 3, 8, 3])\na.argmax(), a.argmin()", "The position of the biggest and the smallest."),
  ("a = np.array([5.256, 3.1])\nnp.round(a, 2), a.astype(int)", "Round every item, or change their type."),
  ("a = np.array([5, 3, 8, 3])\nnp.sort(a), np.cumsum(a)", "A sorted copy, and running totals."),
  ("np.unique(np.array([3, 1, 3, 2]), return_counts=True)", "The different values, and how often each appears."),
  ("np.arange(5), np.zeros(3), np.ones(2)", "Ready-made arrays."),
  ("a = np.array([5, 3, 8, 3])\nnp.where(a > 4, a, 0)", "Pick from two choices item by item."),
  ("a = np.array([5, 3, 8, 3])\nnp.minimum(a, 4), np.maximum(a, 4)", "Cap every item at 4, or lift every item to at least 4."),
 ]),
 _sec("mask", "Masks", "underwriting", "An array of True and False from a comparison, used to pick or count items.", [
  ("a = np.array([5, 3, 8, 3])\na > 4", "A comparison gives a mask."),
  ("a = np.array([5, 3, 8, 3])\na[a > 4]", "Keep the items where the mask is True."),
  ("a = np.array([5, 3, 8, 3])\n(a > 4).sum(), (a > 4).mean()", "Count the Trues, and the share that are True."),
  ("a = np.array([5, 3, 8, 3])\n(a > 3) & (a < 8), (a < 4) | (a > 7), ~(a > 4)", "and, or and not for masks. Brackets around each comparison."),
  ("a = np.array([5, 3, 8, 3])\nb = a.copy()\nb[b > 4] = 0\nb", "Change just the masked items."),
 ]),
 _sec("pd", "pandas tables", "bigcover", "A DataFrame is a table with named columns. One column is a Series.", [
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.shape, list(df.columns)", "Rows and columns, and the column names."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.head(2)", "The first rows."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf[\"premium\"].sum(), df[\"premium\"].mean()", "A column works like a numpy array."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf[df[\"region\"] == \"GP\"]", "Keep the rows where a mask is True."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.loc[df[\"premium\"] > 90, \"region\"]", "Rows and one column in one step."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf[\"region\"].value_counts(), df[\"region\"].nunique()", "How often each value appears, and how many different values."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.sort_values(\"premium\", ascending=False)", "Sort the rows by a column."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf[\"premium\"].nlargest(2)", "The biggest few values."),
  ("df = pd.DataFrame({\"premium\": [100, 250, 80]})\ndf[\"vat\"] = df[\"premium\"] * 0.15\ndf", "Make a new column from old ones."),
 ]),
 _sec("gb", "groupby", "reports", "Split the rows into groups and work something out for each.", [
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.groupby(\"region\")[\"premium\"].sum()", "A total per group."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.groupby(\"region\")[\"premium\"].agg([\"sum\", \"mean\", \"count\"])", "Several answers per group at once."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf.groupby(\"region\")[\"premium\"].sum().idxmax()", "The label of the biggest group."),
 ]),
]

REFERENCE += [
 _sec("err", "Errors: try, except and raise", "safeparse", "Catch an error you expect, so one bad row doesn't stop the whole script.", [
  ("try:\n    x = float(\"ten\")\nexcept ValueError:\n    x = None\nx", "If a line in try raises ValueError, the except block runs instead."),
  ("for t in [\"12.5\", \"\", \"abc\", \"3\"]:\n    try:\n        print(float(t))\n    except ValueError:\n        print(\"skipped\", repr(t))", "Skip the rows you can't read and keep going."),
  ("try:\n    {}[\"missing\"]\nexcept (KeyError, IndexError) as e:\n    print(\"caught\", type(e).__name__)", "Catch more than one kind, and keep the error as e."),
  ("def check_age(a):\n    if a < 0:\n        raise ValueError(\"age can't be negative\")\n    return a\ntry:\n    check_age(-3)\nexcept ValueError as e:\n    print(e)", "raise stops a function with an error of your own, and a message."),
  ("try:\n    n = int(\"7\")\nexcept ValueError:\n    n = 0\nelse:\n    n = n * 2\nfinally:\n    print(\"always runs\")\nn", "else runs when nothing went wrong; finally runs either way."),
 ]),
 _sec("comp", "Comprehensions", "compfilter", "A new list, dictionary or set built from an old one in a single line.", [
  ("xs = [5, 3, 8, 3]\n[x * 2 for x in xs]", "Every item, changed."),
  ("xs = [5, 3, 8, 3]\n[x for x in xs if x > 4]", "Only the items that pass the if."),
  ("xs = [5, 3, 8, 3]\n[\"big\" if x > 4 else \"small\" for x in xs]", "if and else before for picks a value for each item."),
  ("names = [\"Ann\", \"Ben\"]\nages = [31, 47]\n{n: a for n, a in zip(names, ages)}", "A dictionary comprehension."),
  ("xs = [5, 3, 8, 3]\n{x % 2 for x in xs}", "A set comprehension: the repeats drop out."),
  ("xs = [5, 3, 8, 3]\nsum(x for x in xs if x > 4)", "Hand a comprehension straight to sum, max or len without the square brackets."),
 ]),
 _sec("fstr", "f-strings", "fstring", "Text with values dropped in, and formatted the way a report needs.", [
  ("name, p = \"Sandton\", 1234567.891\nf\"{name}: {p}\"", "Put any value inside curly brackets."),
  ("p = 1234567.891\nf\"{p:,.2f}\"", "Thousands commas and 2 decimals."),
  ("f\"[{'Sandton':<12}]\", f\"[{1234.5:>12,.2f}]\"", "Left-align or right-align in a width of 12."),
  ("f\"{0.0734:.1%}\"", "A share as a percentage, 1 decimal."),
  ("lines = [f\"{n:<8}{v:>8,.0f}\" for n, v in [(\"GP\", 12000), (\"WC\", 950)]]\nprint(\"\\n\".join(lines))", "Lined-up report rows, joined with newlines."),
 ]),
 _sec("files", "Files: CSV and JSON", "csvread", "Read and write the office's files. Real files work the same as these io.StringIO stand-ins.", [
  ("import csv, io\nf = io.StringIO(\"policy,amount\\nP1,100\\nP2,250\\n\")\nfor row in csv.DictReader(f):\n    print(row[\"policy\"], float(row[\"amount\"]))", "csv.DictReader gives each row as a dictionary keyed by the header. Every value is text."),
  ("import csv, io\nf = io.StringIO(\"P1,100\\nP2,250\\n\")\nfor policy, amount in csv.reader(f):\n    print(policy, amount)", "csv.reader gives each row as a list."),
  ("import csv, io\nout = io.StringIO()\nw = csv.writer(out)\nw.writerow([\"region\", \"premium\"])\nw.writerow([\"GP\", 1200.5])\nprint(out.getvalue())", "csv.writer writes rows; on a real file, use with open(\"name.csv\", \"w\") as f."),
  ("import json\ndata = json.loads('[{\"status\": \"open\", \"paid\": 0}]')\ndata[0][\"status\"]", "JSON text becomes lists and dictionaries. json.load(f) reads it from a file."),
  ("import json\njson.dumps({\"n\": 3, \"ok\": True})", "And back to JSON text."),
 ]),
 _sec("dates", "Dates", "datesdue", "The datetime module: real dates you can subtract and add to.", [
  ("from datetime import date\nd = date.fromisoformat(\"2026-02-14\")\nd.year, d.month, d.day", "Text like 2026-02-14 to a date, and its parts."),
  ("from datetime import date\n(date(2026, 3, 1) - date(2026, 2, 14)).days", "Subtracting dates gives a gap; .days is it in days."),
  ("from datetime import date, timedelta\ndate(2026, 2, 14) + timedelta(days=30)", "Add a number of days."),
  ("from datetime import datetime\ndatetime.strptime(\"14/02/2026\", \"%d/%m/%Y\").date()", "Read a date in any layout by describing it."),
  ("from datetime import date\ndate(2026, 2, 14).strftime(\"%d %b %Y\"), date(2026, 2, 14).weekday()", "Write a date in any layout; weekday() is 0 for Monday."),
 ]),
 _sec("re", "Regular expressions", "regexids", "Patterns for finding text: \\d is a digit, {6} means six of them, ? means optional.", [
  ("import re\nm = re.search(r\"POL-?(\\d{6})\", \"EFT PMT POL-123456\")\nm.group(0), m.group(1)", "Find the first match; group(1) is the part in brackets."),
  ("import re\nre.search(r\"\\d{6}\", \"no number here\") is None", "No match gives None, so check before you use it."),
  ("import re\nre.findall(r\"\\d+\", \"3 claims, 12 days, R450\")", "Every match, as a list."),
  ("import re\nre.sub(r\"\\s+\", \" \", \"too    many   spaces\")", "Replace every match."),
  ("import re\nbool(re.fullmatch(r\"0\\d{9}\", \"0821234567\")), bool(re.search(r\"pol\", \"POL1\", re.I))", "fullmatch checks the whole string; re.I ignores case."),
 ]),
 _sec("pdclean", "pandas: cleaning", "cleanup", "Tidying a messy table, a whole column at a time.", [
  ("df = pd.DataFrame({\"a\": [1, 1, 2]})\ndf.drop_duplicates()", "Drop rows that appear twice."),
  ("df = pd.DataFrame({\"a\": [1.0, None, 3.0]})\ndf.dropna(), df[\"a\"].fillna(0).tolist()", "Drop rows with a gap, or fill the gaps."),
  ("s = pd.Series([\" R1 250 \", \"900\"])\ns.str.strip().str.replace(\"R\", \"\").str.replace(\" \", \"\").astype(float)", "The .str methods work on every text value; astype changes the type."),
  ("pd.to_datetime(pd.Series([\"2026-02-14\", \"2026-03-01\"])).dt.month", "Text to dates, then .dt gives their parts."),
  ("s = pd.Series([\"Y\", \"n\", \"yes\"])\ns.str.lower().str[0] == \"y\"", "Slice every string, then compare."),
 ]),
 _sec("merge", "pandas: merge", "experience", "Join two tables on a shared column, like a VLOOKUP.", [
  ("a = pd.DataFrame({\"age\": [30, 40], \"name\": [\"Ann\", \"Ben\"]})\nb = pd.DataFrame({\"age\": [30, 40], \"qx\": [0.001, 0.002]})\na.merge(b, on=\"age\")", "Every row of a gets the matching columns of b."),
  ("a = pd.DataFrame({\"age\": [30, 50]})\nb = pd.DataFrame({\"age\": [30], \"qx\": [0.001]})\na.merge(b, on=\"age\", how=\"left\")", "how=\"left\" keeps every row of a, with gaps where b has no match."),
  ("df = pd.DataFrame({\"band\": [30, 30, 40], \"died\": [1, 0, 1], \"exp\": [0.4, 0.3, 0.5]})\nt = df.groupby(\"band\")[[\"died\", \"exp\"]].sum()\nt[\"died\"] / t[\"exp\"]", "Total several columns per group, then divide one by another."),
 ]),
 _sec("pdfiles", "pandas: files and pivot tables", "readcsv", "Read a CSV straight into a table, and lay totals out in a grid.", [
  ("import io\npd.read_csv(io.StringIO(\"product,premium\\nLife,100\\nFuneral,\\n\"))", "A CSV becomes a DataFrame; empty cells become NaN. On the office's files, pd.read_csv(\"upload.csv\")."),
  ("df = pd.DataFrame({\"region\": [\"GP\", \"GP\", \"WC\"], \"product\": [\"Life\", \"Funeral\", \"Life\"], \"premium\": [100, 50, 80]})\ndf.pivot_table(index=\"region\", columns=\"product\", values=\"premium\", aggfunc=\"sum\", fill_value=0)", "One row per region, one column per product, the total in each cell."),
 ]),
 _sec("cls", "Classes", "products", "A class bundles data with the functions that use it.", [
  ("class Policy:\n    def __init__(self, holder, premium):\n        self.holder = holder\n        self.premium = premium\n\n    def yearly(self):\n        return self.premium * 12\n\np = Policy(\"Thandi\", 450.0)\np.holder, p.yearly()", "__init__ stores the data on self; a method uses it."),
  ("class Policy:\n    def __init__(self, premium):\n        self.premium = premium\n    def __repr__(self):\n        return f\"Policy({self.premium})\"\n[Policy(100), Policy(250)]", "__repr__ says how one prints."),
  ("class Policy:\n    def __init__(self, premium):\n        self.premium = premium\nclass Funeral(Policy):\n    def cover(self):\n        return self.premium * 100\nFuneral(50).cover()", "A class can build on another and add to it."),
 ]),
 _sec("hints", "Type hints and docstrings", "typed1", "Say what goes in and what comes out, for the next reader.", [
  ("def net_claim(amount: float, excess: float) -> float:\n    \"\"\"The claim less the excess, never below 0.\"\"\"\n    return max(amount - excess, 0)\nnet_claim.__doc__, net_claim.__annotations__", "Hints after each input and after ->; the docstring is the first line inside."),
  ("def first(xs: list[float]) -> float | None:\n    return xs[0] if xs else None\nfirst([]), first([2.5])", "list[float] is a list of floats; | None means it may give back None."),
 ]),
 _sec("mods", "Your own modules", "modules1", "In the editor, a line # file: name.py starts a new file that the main script can import.", [
  ("# file: rating.py\nRATES = {20: 1.1, 30: 1.6}\ndef rate_for(age):\n    return RATES[age // 10 * 10]\n\n# file: main.py\nfrom rating import rate_for, RATES\nrate_for(34), RATES", "Define once in rating.py, import it anywhere."),
  ("# file: tools.py\ndef vat(x):\n    return x * 1.15\n\n# file: main.py\nimport tools\ntools.vat(100)", "import the whole module and use its names with a dot."),
 ]),
 _sec("plt", "Charts with matplotlib", "wallchart", "fig, ax = plt.subplots() makes a chart; ax draws on it.", [
  ("fig, ax = plt.subplots()\nax.bar([1, 2, 3], [5, 3, 8])\nax.set_title(\"Claims by month\")\nfig", "A bar chart with a title."),
  ("fig, ax = plt.subplots()\nax.plot([1, 2, 3], [5, 3, 8], marker=\"o\", label=\"2026\")\nax.set_xlabel(\"month\")\nax.set_ylabel(\"R\")\nax.legend()\nfig", "A line chart, with labels and a legend."),
 ]),
 _sec("tests", "Tests with pytest", "codereview", "A test is a function named test_ something that asserts what should be true.", [
  ("def vat(x):\n    return round(x * 1.15, 2)\ndef test_vat():\n    assert vat(100) == 115\ntest_vat()\n\"passed\"", "assert does nothing when it's true, and fails the test when it isn't."),
  ("def test_bad():\n    with pytest.raises(ValueError):\n        float(\"ten\")\ntest_bad()\n\"passed\"", "Check that something raises the error it should."),
  ("0.1 + 0.2 == 0.3, 0.1 + 0.2 == pytest.approx(0.3)", "Compare decimals with a little room for rounding."),
 ]),
 _sec("sim", "Simulation", "risk", "Seeded random numbers, so the same seed always gives the same results.", [
  ("rng = np.random.default_rng(42)\nrng.random(3)", "Make a generator from a seed, then draw from it."),
  ("rng = np.random.default_rng(1)\nrng.random((2, 3)) < 0.5", "A table of draws: 2 simulations of 3 lives each."),
  ("rng = np.random.default_rng(1)\nrng.poisson(4, 5), rng.lognormal(10, 1, 3).round()", "Claim counts and claim sizes."),
  ("rng = np.random.default_rng(1)\nrng.integers(1, 7, 5), rng.choice([\"Life\", \"Funeral\"], 3)", "Whole numbers in a range, and picks from a list."),
  ("x = np.random.default_rng(1).normal(0, 1, 10000)\nnp.percentile(x, 99.5), x.mean(), x.std()", "Summaries of a simulation: a high percentile, the mean and the spread."),
  ("t = np.arange(6).reshape(2, 3)\nt.sum(axis=1), t.sum(axis=0)", "axis=1 adds along each row (one per simulation), axis=0 down each column."),
 ]),
]


# ---------------------------------------------------------------- added so the later stages are as full as the first
INTROS["lookups"] = {"desk": "valuation", "steps": [
 step("Tables you look things up in",
  "<p>Actuarial work runs on tables: mortality rates by age, premium rates by age band and term, annuity values by sex and age. "
  "This stage is about reading them the numpy way: hand the table a whole array of positions and get every answer back in one line, with no loop.</p>"
  "<p><code>qx</code> here is a mortality table: position 40 holds the chance a 40-year-old dies in the next year.</p>",
  "print(qx.shape)\nprint(qx[30], qx[60], qx[90])\nqx[[30, 60, 90]]\n"),
 step("What's in this stage",
  "<p>Four ideas, one after the other: looking up by an index array (including bands and capped indexes), looking up a grid by row and column, "
  "<b>broadcasting</b> a column against a row to make a whole table at once, and running totals and products along one direction of a table. "
  "Each idea's first task is required for the boss; the rest are extra practice with the same tools.</p>",
  "np.array([20, 30, 40])[:, None] + np.arange(3)\n"),
]}

LESSONS.update({
"bandfees": [
 step("Which band? np.searchsorted",
  "<p><code>np.searchsorted(edges, x, side=\"right\")</code> counts how many edges are at or below each value of <code>x</code>. With edges <code>[0, 2000, 6000]</code>, a premium of 2 500 has two edges at or below it, so it lands in band 2 &minus; 1 = 1.</p>"
  "<p><code>side=\"right\"</code> matters when a value sits exactly on an edge: 2 000 counts the 2 000 edge too, so it goes in the band that starts there.</p>",
  "e = np.array([0, 2000, 6000])\nnp.searchsorted(e, np.array([500, 2000, 2500, 9000]), side=\"right\") - 1\n",
  "<p>Make <code>b</code>: the band of each of today's premiums, using <code>edges</code>.</p>",
  "np.array_equal(b, np.searchsorted(edges, premium, side='right') - 1)",
  "b = np.searchsorted(edges, premium, side=\"right\") - 1"),
],
"claimgrid": [
 step("Counting with np.bincount",
  "<p><code>np.bincount(x)</code> counts how often each whole number 0, 1, 2, &hellip; appears in <code>x</code>. Position k of the answer is the count of k. "
  "<code>minlength=</code> makes sure the answer is at least that long, even if the biggest numbers never show up.</p>",
  "np.bincount(np.array([0, 2, 2, 3, 2]), minlength=6)\n",
  "<p>Make <code>per_region</code>: how many claims each region 0 to 4 has today, as an array of 5.</p>",
  "np.array_equal(per_region, np.bincount(region, minlength=5))",
  "per_region = np.bincount(region, minlength=5)"),
 step("Folding a row into a grid: reshape",
  "<p><code>.reshape(rows, cols)</code> lays a flat array out row by row. Twelve numbers become a 3 by 4 grid.</p>",
  "np.arange(12).reshape(3, 4)\n"),
],
"nearest": [
 step("Every pair at once",
  "<p>A column minus a row is a table of every difference. With 3 clients and 2 branches that's a 3 by 2 table; with today's book it's every client against all 8 branches.</p>",
  "c = np.array([0.0, 10.0, 50.0])\nb = np.array([5.0, 40.0])\nc[:, None] - b\n",
  "<p>Make <code>dx</code>: every client's <code>client_x</code> minus every branch's <code>branch_x</code>, one row per client.</p>",
  "dx.shape == (len(client_x), 8) and np.allclose(dx, client_x[:, None] - branch_x)",
  "dx = client_x[:, None] - branch_x"),
 step("Smallest in each row: argmin(axis=1)",
  "<p><code>.min(axis=1)</code> is the smallest value in each row; <code>.argmin(axis=1)</code> is the column it's in.</p>",
  "t = np.array([[4, 1, 9], [3, 8, 2]])\nt.min(axis=1), t.argmin(axis=1)\n"),
],
"discgrid": [
 step("A table from a column of rates",
  "<p><code>rates[:, None]</code> is a column, <code>np.arange(4)</code> a row. Raised to a power together they broadcast: one row per rate, one column per year.</p>",
  "r = np.array([0.05, 0.10])\n(1 + r[:, None]) ** -np.arange(4)\n",
  "<p>Make <code>v</code>: the 5 by 31 table of <code>(1 + rate) ** -t</code> for today's <code>rates</code> and t from 0 to 30.</p>",
  "v.shape == (5, 31) and np.allclose(v, (1 + rates[:, None]) ** -np.arange(31))",
  "v = (1 + rates[:, None]) ** -np.arange(31)"),
 step("Picking columns, and turning a table round",
  "<p><code>table[:, cols]</code> picks whole columns, one for each number in <code>cols</code>. <code>.T</code> swaps rows and columns.</p>",
  "t = np.arange(12).reshape(3, 4)\nprint(t[:, [3, 0]])\nt[:, [3, 0]].T\n"),
],
"survcurve": [
 step("Running products: np.cumprod",
  "<p><code>np.cumsum</code> gives running totals; <code>np.cumprod</code> gives running products. If the chances of surviving each of three years are 0.9, 0.8 and 0.5, "
  "the chances of being alive after one, two and three years are 0.9, 0.9 &times; 0.8 and 0.9 &times; 0.8 &times; 0.5.</p>",
  "np.cumprod(np.array([0.9, 0.8, 0.5]))\n",
  "<p>Make <code>s1</code>: the first policyholder's chance of being alive after each of the next 20 years. Their yearly survival chances are <code>1 - qx[age[0] + np.arange(20)]</code>.</p>",
  "np.allclose(s1, np.cumprod(1 - qx[age[0] + np.arange(20)]))",
  "s1 = np.cumprod(1 - qx[age[0] + np.arange(20)])"),
 step("Along each row: axis=1",
  "<p>On a table, <code>np.cumprod(t, axis=1)</code> runs the product along each row separately. <code>axis=0</code> would run it down each column instead, which here would mix different people.</p>",
  "t = np.array([[0.9, 0.8, 0.5], [0.99, 0.98, 0.97]])\nprint(np.cumprod(t, axis=1))\nnp.cumprod(t, axis=0)\n",
  "<p>Make <code>first5</code>: survival curves for just the first 5 policyholders, as a 5 by 20 table.</p>",
  "first5.shape == (5, 20) and np.allclose(first5, np.cumprod(1 - qx[age[:5, None] + np.arange(20)], axis=1))",
  "first5 = np.cumprod(1 - qx[age[:5, None] + np.arange(20)], axis=1)"),
 step("Now the task",
  "<p><code>survival</code> is the same table for everyone. Then add each row for <code>expected_years</code>, and look at the last column, <code>survival[:, -1]</code>, for <code>n_likely</code>.</p>",
  "age[:5]\n"),
],
})

REFERENCE += [
 _sec("npstats", "numpy statistics and sorting", "describe", "Summaries of a whole array, each in one call.", [
  ("a = np.array([5.0, 3.0, 8.0, 3.0, 11.0])\nnp.median(a), a.std(), a.var()", "The middle value, the spread (standard deviation) and its square."),
  ("a = np.array([5.0, 3.0, 8.0, 3.0, 11.0])\nnp.percentile(a, 90), np.percentile(a, [25, 50, 75])", "The value that 90% of items are at or below, or several percentiles at once."),
  ("a = np.array([5.0, 3.0, 8.0, 3.0, 11.0])\n(a - a.mean()) / a.std()", "z-scores: how many standard deviations each item is from the mean."),
  ("a = np.array([5, 3, 8, 3, 11])\nnp.argsort(a), a[np.argsort(a)]", "argsort gives the positions that would sort the array; use them to sort it, or to sort another array in the same order."),
  ("a = np.array([5, 3, 8, 3, 11])\nnp.sort(a)[::-1][:3], np.argsort(a)[::-1][:3]", "The three biggest values, and where they are."),
  ("a = np.array([5, 3, 8, 3, 11])\nnp.diff(a)", "The change from each item to the next."),
  ("a = np.array([5, 3, 8, 3, 11])\nnp.cumsum(a), np.cumsum(a)[-1] == a.sum()", "Running totals; the last one is the whole sum."),
  ("a = np.array([5.0, -3.0, 8.0])\nnp.clip(a, 0, 6), np.abs(a)", "Keep every item between a low and a high, or drop the minus signs."),
  ("a = np.array([5.0, np.nan, 8.0])\nnp.isnan(a), np.nanmean(a), np.nan_to_num(a)", "Find gaps (nan), average without them, or turn them into 0."),
  ("np.concatenate([np.array([1, 2]), np.array([3])]), np.round(np.linspace(0, 1, 5), 2)", "Join arrays end to end; evenly spaced numbers between two values."),
 ]),
 _sec("maskmore", "More with masks", "claims", "Questions you can ask a mask, and masks with more than two outcomes.", [
  ("a = np.array([5, 3, 8, 3])\n(a > 6).any(), (a > 2).all()", "Is any item True? Are they all?"),
  ("a = np.array([5, 3, 8, 3])\nnp.count_nonzero(a > 4), np.flatnonzero(a > 4)", "How many are True, and at which positions."),
  ("a = np.array([5, 3, 8, 3])\nnp.isin(a, [3, 8])", "True where the item is one of a list of values."),
  ("a = np.array([5, 30, 80, 3])\nnp.select([a < 10, a < 50], [\"small\", \"medium\"], default=\"large\")", "Several conditions in order: the first that's True picks the value."),
  ("a = np.array([5, 3, 8, 3])\nb = np.array([1, 9, 2, 7])\nnp.where(a > b, a, b), np.maximum(a, b)", "Item by item, pick from one array or the other."),
  ("a = np.array([5.0, 3.0, 8.0, 3.0])\nw = a > 4\na[w].mean(), a[~w].mean()", "Average the items that pass, and those that don't."),
 ]),
 _sec("idx", "Looking things up", "valuation", "Hand an array a list or array of positions and it gives back one value for each.", [
  ("qx = np.array([0.001, 0.002, 0.004, 0.009])\nqx[2], qx[[0, 3, 3]]", "One position, or many at once: repeats are fine."),
  ("qx = np.array([0.001, 0.002, 0.004, 0.009])\nages = np.array([3, 1, 1])\nqx[ages]", "An array of positions gives an array of answers, in the same order."),
  ("qx = np.array([0.001, 0.002, 0.004, 0.009])\nqx[-1], qx[1:3], qx[::-1]", "Counting from the end, a slice, and the table backwards."),
  ("years = np.array([2, 7, 15, 30])\nnp.minimum(years, 10), np.clip(years, 3, 10)", "Cap positions before a lookup, so nothing runs off the end of the table."),
  ("edges = np.array([0, 2000, 6000])\nnp.searchsorted(edges, np.array([500, 2000, 9000]), side=\"right\") - 1", "Which band each value falls in, given where the bands start."),
  ("edges = np.array([2000, 6000])\nnp.digitize(np.array([500, 2000, 9000]), edges)", "np.digitize does the same with the inside edges only: 0 below the first, 1 from there to the next, and so on."),
  ("rates = np.array([0.12, 0.10, 0.08])\nband = np.array([2, 0, 1, 1])\nrates[band] * 100", "Look a band up in a table of rates."),
  ("a = np.array([40, 10, 30])\nnames = np.array([\"Ann\", \"Ben\", \"Cara\"])\nnames[a.argmax()], names[np.argsort(a)]", "Use one array's positions to read another, like the name of the biggest."),
 ]),
 _sec("grid", "2D arrays", "twoway", "A grid of rows and columns. Each index has a row part and a column part.", [
  ("t = np.arange(12).reshape(3, 4)\nt, t.shape, t.ndim", "Lay 12 numbers out as 3 rows of 4."),
  ("t = np.arange(12).reshape(3, 4)\nt[1, 2], t[1], t[:, 2]", "One cell, a whole row, a whole column."),
  ("t = np.arange(12).reshape(3, 4)\nt[1:, :2]", "A block: rows from 1 on, the first two columns."),
  ("t = np.arange(12).reshape(3, 4)\nt[[0, 2, 2], [3, 0, 1]]", "Two index arrays pick one cell per pair: (0, 3), (2, 0), (2, 1)."),
  ("t = np.arange(12).reshape(3, 4).astype(float)\nu = t.copy()\nu[2, :] = u[2, :] * 10\nu", "Copy first, then change a block by assigning to its slice."),
  ("t = np.arange(12).reshape(3, 4)\nt.T, t.T.shape", "Turn the grid round: rows become columns."),
  ("t = np.array([[3, 9, 2], [7, 1, 8]])\nnp.unravel_index(t.argmax(), t.shape)", "argmax counts cells along the rows; unravel_index turns that count into a (row, column) pair."),
  ("r = np.array([0, 1, 1, 2])\nc = np.array([1, 0, 0, 1])\nnp.bincount(r * 2 + c, minlength=6).reshape(3, 2)", "Count into a grid: number each cell, bincount, reshape."),
  ("np.zeros((2, 3)), np.ones((2, 2)) * 5", "Ready-made grids."),
 ]),
 _sec("bcast", "Broadcasting", "quotes", "When shapes differ, numpy stretches the length-1 directions so they match.", [
  ("a = np.array([20, 30, 40])\na.shape, a[:, None].shape, a[None, :].shape", "[:, None] makes a column, [None, :] a row."),
  ("np.array([20, 30, 40])[:, None] + np.arange(4)", "A column plus a row is a whole table."),
  ("np.array([1.0, 2.0])[:, None] * np.array([10.0, 100.0, 1000.0])", "A column times a row: every pairing, like a times table."),
  ("t = np.arange(6).reshape(2, 3)\nt * np.array([1, 10, 100])", "A table times a row scales each column."),
  ("t = np.arange(6).reshape(2, 3)\nt - t.mean(axis=1)[:, None]", "Take each row's mean off that row: turn the means into a column first."),
  ("budget = np.array([100, 250])\nprice = np.array([80, 120, 300])\nprice <= budget[:, None]", "Compare a column with a row: a table of True and False."),
  ("x = np.array([0.0, 3.0])\nbx = np.array([0.0, 4.0, 10.0])\nnp.abs(x[:, None] - bx)", "Every distance between two sets of points."),
  ("r = np.array([0.05, 0.10])\n(1 + r[:, None]) ** -np.arange(4)", "Discount factors for several rates and years at once."),
 ]),
 _sec("axis", "Along an axis", "survcurve", "axis=1 works along each row, giving one answer per row; axis=0 works down each column.", [
  ("t = np.array([[1, 2, 3], [4, 5, 6]])\nt.sum(axis=1), t.sum(axis=0), t.sum()", "Row totals, column totals, everything."),
  ("t = np.array([[1, 2, 3], [4, 5, 6]])\nt.mean(axis=0), t.max(axis=1)", "Any summary takes an axis."),
  ("t = np.array([[4, 1, 9], [3, 8, 2]])\nt.argmax(axis=1), t.argmin(axis=0)", "Where the biggest is in each row, or the smallest in each column."),
  ("t = np.array([[1, 2, 3], [4, 5, 6]])\nnp.cumsum(t, axis=1)", "Running totals along each row."),
  ("t = np.array([[0.9, 0.8, 0.5], [0.99, 0.98, 0.97]])\nnp.cumprod(t, axis=1)", "Running products along each row: survival to each year."),
  ("t = np.array([[1, 0, 3], [0, 0, 6]])\n(t == 0).sum(axis=1), (t > 0).all(axis=1)", "Count or test something in every row."),
  ("t = np.array([[1, 2, 3], [4, 5, 6]])\nt / t.sum(axis=1, keepdims=True)", "keepdims keeps the answer as a column, so it divides each row by its own total."),
  ("t = np.array([[3, 1], [2, 5]])\nnp.sort(t, axis=1)", "Sort each row on its own."),
 ]),
]

LESSONS.update({
"topclaims": [
 step("Positions in sorted order: np.argsort",
  "<p><code>np.sort(a)</code> gives the values in order. <code>np.argsort(a)</code> gives the <b>positions</b> in that order: first the position of the smallest value, then the next, and so on. "
  "That's what you want when you need to know <i>which</i> rows are biggest, not just how big they are.</p>",
  "a = np.array([40, 10, 90, 30])\nprint(np.sort(a))\nnp.argsort(a)\n",
  "<p>Make <code>order</code>: the positions of today's claims from the smallest to the biggest.</p>",
  "np.array_equal(order, np.argsort(claims))",
  "order = np.argsort(claims)"),
 step("Biggest first, then the first few",
  "<p><code>[::-1]</code> turns any array round, so <code>np.argsort(a)[::-1]</code> runs from the biggest to the smallest. "
  "<code>[:3]</code> then keeps the first three. Looking those positions up in the original array gives the values themselves.</p>",
  "a = np.array([40, 10, 90, 30])\ntop = np.argsort(a)[::-1][:2]\ntop, a[top]\n",
  "<p>Make <code>top3</code>: the positions of today's three biggest claims, biggest first.</p>",
  "np.array_equal(top3, np.argsort(claims)[::-1][:3])",
  "top3 = np.argsort(claims)[::-1][:3]"),
 step("Ranking groups: totals per code",
  "<p>To rank brokers or regions by their total, first number the groups: <code>np.unique(x, return_inverse=True)</code> gives each code once, and for every row the position of its code. "
  "<code>np.bincount(positions, weights=values)</code> then adds up the values for each position, and argsort ranks the totals.</p>",
  "codes, where = np.unique(np.array([7, 3, 7, 9]), return_inverse=True)\ntotals = np.bincount(where, weights=np.array([10.0, 5.0, 20.0, 1.0]))\ncodes, where, totals, codes[np.argsort(totals)[::-1]]\n"),
],
})

REFERENCE += [
 _sec("rank", "Sorting and ranking", "topclaims", "Put things in order, find the biggest few, and rank groups by their totals.", [
  ("a = np.array([40, 10, 90, 30])\nnp.sort(a), np.sort(a)[::-1]", "Values in order, smallest first; [::-1] for biggest first."),
  ("a = np.array([40, 10, 90, 30])\nnp.argsort(a), np.argsort(a)[::-1][:2]", "Positions in sorted order; reverse and slice for the top few."),
  ("a = np.array([40, 10, 90, 30])\nnames = np.array(['A', 'B', 'C', 'D'])\nnames[np.argsort(a)[::-1]]", "Sort one array by another: look up with the argsort positions."),
  ("a = np.array([40, 10, 90, 30])\nb = np.sort(a)[::-1]\nnp.cumsum(b) / b.sum()", "Running share of the total, biggest first."),
  ("s = np.array([0.45, 0.75, 0.94, 1.0])\n(s < 0.5).sum() + 1", "How many steps it takes to reach half."),
  ("codes, where = np.unique(np.array([7, 3, 7, 9]), return_inverse=True)\ncodes, where", "Each code once, and every row's position in that list."),
  ("np.bincount(np.array([1, 0, 1, 2]), weights=np.array([10.0, 5.0, 20.0, 1.0]))", "Add up the weights for each position: a total per group."),
  ("a = np.array([40, 10, 90, 30])\nnp.argsort(np.argsort(a))", "argsort twice gives every value's rank (0 for the smallest)."),
 ]),
]

LESSONS.update({
"fstrcodes": [
 step("Zeros, signs and percentages",
  "<p>More format codes after the colon in an f-string: <code>:06d</code> pads a whole number with zeros to 6 digits, "
  "<code>:+.1%</code> shows a fraction as a percentage with 1 decimal and always a sign, and <code>:,.2f</code> is commas and 2 decimals, as before.</p>",
  "print(f\"POL-{42:06d}\")\nprint(f\"{0.06:+.1%}  {-0.05:+.1%}  {0.0:+.1%}\")\nprint(f\"R{1250:,.2f}\")\n",
  "<p>Make <code>first_code</code>: <code>POL-</code> and the first policy number, padded with zeros to 6 digits.</p>",
  "first_code == f'POL-{policy_no[0]:06d}'",
  "first_code = f\"POL-{policy_no[0]:06d}\""),
],
"sortkey": [
 step("Sorting by a rule: key=",
  "<p><code>sorted</code> puts things in their natural order: numbers small to big, text A to Z with capitals first. "
  "<code>key=</code> hands it a function, and it sorts by what that function gives back for each item instead. "
  "<code>key=str.lower</code> sorts text ignoring capitals; <code>key=len</code> sorts by length.</p>",
  "names = [\"Botha\", \"du Toit\", \"Ali\", \"Ndlovu\"]\nprint(sorted(names))\nprint(sorted(names, key=str.lower))\nsorted(names, key=len)\n"),
 step("lambda: a function in one line",
  "<p>Often the rule is too small to be worth a <code>def</code>. <code>lambda r: r[1]</code> is a function with no name: it takes <code>r</code> and gives back <code>r[1]</code>. "
  "So <code>sorted(rows, key=lambda r: r[1])</code> sorts rows by their second item.</p>",
  "rows = [(\"P1\", 12, 300.0), (\"P2\", 40, 120.0), (\"P3\", 12, 950.0)]\nprint(sorted(rows, key=lambda r: r[1]))\nsorted(rows, key=lambda r: r[2], reverse=True)\n",
  "<p>Make <code>latest3</code>: the three rows of <code>list(zip(policy_ids, days_late, premium))</code> that are the most days late, most late first.</p>",
  "[r[1] for r in latest3] == sorted(days_late, reverse=True)[:3]",
  "latest3 = sorted(list(zip(policy_ids, days_late, premium)), key=lambda r: r[1], reverse=True)[:3]"),
 step("Ties, and max or min by a rule",
  "<p>When the key gives back a tuple, Python compares the first values and only looks at the second when the first ones tie. "
  "<code>max</code> and <code>min</code> take <code>key=</code> too, and give back the whole item that wins.</p>",
  "rows = [(\"P1\", 12, 300.0), (\"P2\", 40, 120.0), (\"P3\", 12, 950.0)]\nprint(sorted(rows, key=lambda r: (r[1], r[2]), reverse=True))\nmax(rows, key=lambda r: r[2]), min(rows, key=lambda r: r[2])\n",
  "<p>Make <code>priciest</code>: the policy number with the biggest premium.</p>",
  "priciest == policy_ids[premium.index(max(premium))]",
  "priciest = max(list(zip(policy_ids, days_late, premium)), key=lambda r: r[2])[0]"),
],
"sortbroker": [
 step("Sorting a dictionary by its values",
  "<p><code>d.items()</code> gives (key, value) pairs. Sort those pairs with <code>key=lambda kv: kv[1]</code> and you get the dictionary in order of its values, "
  "with each name still next to its total.</p>",
  "totals = {\"Botha\": 5200.0, \"Naidoo\": 9100.0, \"Smith\": 3300.0}\nprint(list(totals.items()))\nsorted(totals.items(), key=lambda kv: kv[1], reverse=True)\n"),
],
})

for _s in REFERENCE:
    if _s["id"] == "fstr":
        _s["items"] += [
            ("f\"POL-{42:06d}\"", "Pad a whole number with zeros to 6 digits."),
            ("f\"{0.06:+.1%}\", f\"{-0.05:+.1%}\"", "A sign in front, always."),
            ("f\"[{'Rate':>8}]\", f\"[{0.161:>8.1%}]\", f\"[{'Total':^9}]\"", "Text and numbers take the same widths; ^ centres."),
            ("n = 1234\nf\"{n:>8,}\"", "Commas on a whole number, right-aligned in 8."),
        ]

REFERENCE += [
 _sec("sortkey", "Sorting with key= and lambda", "sortkey", "Sort, or find the biggest or smallest, by any rule you write.", [
  ("names = [\"Botha\", \"du Toit\", \"Ali\"]\nsorted(names), sorted(names, key=str.lower)", "Capitals sort before small letters; key=str.lower ignores that."),
  ("names = [\"Botha\", \"du Toit\", \"Ali\"]\nsorted(names, key=len)", "Sort by what a function gives back for each item."),
  ("rows = [(\"P1\", 12, 300.0), (\"P2\", 40, 120.0)]\nsorted(rows, key=lambda r: r[1], reverse=True)", "lambda r: r[1] is a one-line function: sort rows by their second item."),
  ("rows = [(\"P1\", 12, 300.0), (\"P2\", 40, 120.0), (\"P3\", 12, 950.0)]\nsorted(rows, key=lambda r: (r[1], r[2]))", "A tuple key: ties on the first value are settled by the second."),
  ("rows = [(\"P1\", 12, 300.0), (\"P2\", 40, 120.0), (\"P3\", 12, 950.0)]\nsorted(rows, key=lambda r: (-r[1], r[0]))", "A minus sign flips one number, so days run biggest first while names run A to Z."),
  ("rows = [(\"P1\", 12, 300.0), (\"P2\", 40, 120.0)]\nmax(rows, key=lambda r: r[2]), min(rows, key=lambda r: r[2])", "The whole item with the biggest or smallest value."),
  ("totals = {\"Botha\": 5200.0, \"Naidoo\": 9100.0}\nsorted(totals.items(), key=lambda kv: kv[1], reverse=True)", "A dictionary's pairs, sorted by value."),
  ("def surname(name):\n    return name.split(\" \", 1)[1].lower()\nsorted([\"Ann van Wyk\", \"Ben Botha\"], key=surname)", "key= takes a function you wrote with def too. split(\" \", 1) splits at the first space only."),
  ("xs = [5, 3, 8]\nxs.sort(reverse=True)\nxs", "list.sort() sorts the list itself and gives back nothing; sorted() makes a new one."),
 ]),
]

# ---------------------------------------------------------------- pandas extras
LESSONS.update({
"pdquery": [
 step("Masks that test a list or a range",
  "<p><code>col.isin([\"Life\", \"Funeral\"])</code> is True where the value is any of the ones in the list: one mask instead of several <code>==</code> tests joined with <code>|</code>. "
  "<code>col.between(30, 90)</code> is True from 30 to 90, and both ends count.</p>",
  "df = pd.DataFrame({\"product\": [\"Life\", \"Funeral\", \"Disability\", \"Life\"], \"days\": [12, 30, 45, 90]})\nprint(df[\"product\"].isin([\"Life\", \"Funeral\"]).tolist())\nprint(df[\"days\"].between(30, 90).tolist())\ndf[df[\"product\"].isin([\"Life\", \"Funeral\"]) & df[\"days\"].between(30, 90)]\n",
  "<p>Make <code>n_focus</code>: how many claims are for a product in <code>focus</code>, whatever their age.</p>",
  "n_focus == int(sum(p in focus for p in claims['product']))",
  "n_focus = claims[\"product\"].isin(focus).sum()"),
 step("~ flips a mask",
  "<p><code>~mask</code> swaps True and False, so <code>df[~df[\"product\"].isin(focus)]</code> keeps everything <i>not</i> in the list. "
  "<code>.query()</code> writes the same filter as text, which some people find easier to read.</p>",
  "df = pd.DataFrame({\"product\": [\"Life\", \"Funeral\", \"Disability\"], \"days\": [12, 30, 45]})\nprint(df[~df[\"product\"].isin([\"Life\"])])\ndf.query(\"days >= 30 and product != 'Life'\")\n"),
],
"pdcut": [
 step("Bands with pd.cut",
  "<p><code>pd.cut(values, edges, labels=names)</code> drops every value into a band. Out of the box a band includes its right edge, so with edges 0, 200, 500 the value 200 lands in the first band. "
  "<code>right=False</code> flips that, and 200 starts the second band. Watch the edges, because that's where bands go wrong.</p>",
  "prem = pd.Series([150.0, 200.0, 499.99, 500.0])\nprint(pd.cut(prem, [0, 200, 500, 1000], labels=[\"low\", \"mid\", \"high\"]).tolist())\npd.cut(prem, [0, 200, 500, 1000], labels=[\"low\", \"mid\", \"high\"], right=False).tolist()\n",
  "<p>Make <code>n_edge</code>: how many premiums in <code>policies</code> sit exactly on one of the <code>edges</code>.</p>",
  "n_edge == int(policies['premium'].isin(edges).sum())",
  "n_edge = policies[\"premium\"].isin(edges).sum()"),
 step("Counting bands in order",
  "<p>The bands pd.cut makes are a <b>category</b>: pandas knows every band, even an empty one. <code>.value_counts(sort=False)</code> counts them in band order and shows 0 for an empty band. "
  "<code>pd.qcut</code> is the sister tool: it picks the edges for you so each band holds about the same number of values.</p>",
  "prem = pd.Series([150.0, 180.0, 650.0])\nb = pd.cut(prem, [0, 200, 500, 1000], labels=[\"low\", \"mid\", \"high\"], right=False)\nprint(b.value_counts(sort=False))\npd.qcut(pd.Series(range(10)), 2, labels=[\"bottom half\", \"top half\"]).value_counts()\n"),
],
"gbtransform": [
 step("transform: the group's answer on every row",
  "<p><code>df.groupby(\"region\")[\"premium\"].sum()</code> gives one row per region. <code>.transform(\"sum\")</code> gives the same totals, but repeated on every row of the table, in the table's order. "
  "That's what you need to compare each row with its own group.</p>",
  "df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100.0, 250.0, 300.0]})\ng = df.groupby(\"region\")[\"premium\"]\nprint(g.sum())\nprint(g.transform(\"sum\").tolist())\n(df[\"premium\"] / g.transform(\"sum\")).tolist()\n",
  "<p>Make <code>region_mean</code>: every policy's region average premium, one per row, in table order.</p>",
  "len(region_mean) == len(policies) and abs(float(sum(region_mean)) - float(policies.groupby('region')['premium'].mean().reindex(policies['region']).sum())) < 1e-6",
  "region_mean = policies.groupby(\"region\")[\"premium\"].transform(\"mean\")"),
 step("Other per-group tools",
  "<p><code>.rank()</code> numbers the rows within each group, <code>.cumsum()</code> runs a total within each group, and <code>.filter()</code> keeps or drops whole groups. "
  "<code>.size()</code> counts rows per group, gaps included, while <code>.count()</code> skips gaps.</p>",
  "df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\", \"GP\"], \"premium\": [100.0, 250.0, 300.0, 50.0]})\ng = df.groupby(\"region\")[\"premium\"]\nprint(g.rank(ascending=False).tolist())\nprint(g.cumsum().tolist())\nprint(df.groupby(\"region\").size())\ndf.groupby(\"region\").filter(lambda t: len(t) > 1)\n"),
],
"pdconcat": [
 step("Stacking tables with concat",
  "<p>merge puts tables side by side on a shared column. <code>pd.concat([a, b])</code> stacks them on top of each other instead, when they have the same columns. "
  "Each keeps its old row numbers unless you say <code>ignore_index=True</code>.</p>",
  "a = pd.DataFrame({\"policy_id\": [\"P1\", \"P2\"], \"premium\": [100.0, 200.0]})\nb = pd.DataFrame({\"policy_id\": [\"P2\", \"P3\"], \"premium\": [210.0, 50.0]})\nprint(pd.concat([a, b]))\npd.concat([a, b], ignore_index=True)\n",
  "<p>Make <code>n_files</code>: how many files are in <code>uploads</code>, and <code>first_rows</code>: how many rows the first one has.</p>",
  "n_files == len(uploads) and first_rows == len(uploads[0])",
  "n_files = len(uploads)\nfirst_rows = len(uploads[0])"),
 step("Keeping the first or the last copy",
  "<p><code>drop_duplicates(\"policy_id\")</code> looks only at that column. <code>keep=\"first\"</code> (the default) keeps the earliest row of each policy, <code>keep=\"last\"</code> the latest. "
  "<code>.duplicated()</code> gives the matching mask, True for every copy that would be dropped.</p>",
  "df = pd.DataFrame({\"policy_id\": [\"P1\", \"P2\", \"P2\"], \"premium\": [100.0, 200.0, 210.0]})\nprint(df.drop_duplicates(\"policy_id\", keep=\"last\"))\ndf.duplicated(\"policy_id\", keep=\"last\").tolist()\n"),
],
"fillgroup": [
 step("Filling gaps from another column",
  "<p><code>col.fillna(0)</code> fills every gap with the same number. Give it a whole column instead, and each gap gets the value from the same row of that column. "
  "Pair it with <code>transform</code> and each gap gets its own group's figure.</p>",
  "df = pd.DataFrame({\"product\": [\"Funeral\", \"Funeral\", \"Life\", \"Life\"], \"age\": [60.0, None, 35.0, None]})\nmed = df.groupby(\"product\")[\"age\"].transform(\"median\")\nprint(med.tolist())\ndf[\"age\"].fillna(med).tolist()\n",
  "<p>Make <code>n_gaps</code>: how many ages in <code>policies</code> are missing.</p>",
  "n_gaps == int(policies['age'].isna().sum())",
  "n_gaps = policies[\"age\"].isna().sum()"),
],
"crosstab": [
 step("Counting pairs with crosstab",
  "<p><code>pd.crosstab(df[\"region\"], df[\"cause\"])</code> counts how many rows have each pair of values, laid out as a grid. It's the same as a pivot table with <code>aggfunc=\"count\"</code>, but quicker to write. "
  "<code>normalize=\"index\"</code> turns each row into shares that add to 1; <code>\"columns\"</code> does each column; <code>margins=True</code> adds an All row and column.</p>",
  "df = pd.DataFrame({\"region\": [\"GP\", \"GP\", \"WC\"], \"cause\": [\"Accident\", \"Illness\", \"Accident\"]})\nprint(pd.crosstab(df[\"region\"], df[\"cause\"]))\nprint(pd.crosstab(df[\"region\"], df[\"cause\"], normalize=\"index\"))\npd.crosstab(df[\"region\"], df[\"cause\"], margins=True)\n",
  "<p>Make <code>n_regions</code>: how many different regions the claims come from.</p>",
  "n_regions == claims['region'].nunique()",
  "n_regions = claims[\"region\"].nunique()"),
],
"rolling": [
 step("A rolling window",
  "<p>A time series is a column measured once a day (or month, or year), in order. <code>col.rolling(3).mean()</code> averages each value with the 2 before it: a window of 3 that slides down the column. "
  "The first 2 rows have no full window, so they come out as NaN.</p>",
  "s = pd.Series([10.0, 20.0, 30.0, 40.0, 100.0])\nprint(s.rolling(3).mean().tolist())\ns.rolling(3).sum().tolist()\n",
  "<p>Make <code>first_week</code>: the average premium of the first 7 days in <code>sales</code>, one number.</p>",
  "abs(first_week - float(sales['premium'].iloc[:7].mean())) < 1e-6",
  "first_week = sales[\"premium\"].iloc[:7].mean()"),
 step("Other window tools",
  "<p>Any summary works on a window: <code>.max()</code>, <code>.min()</code>, <code>.std()</code>. <code>min_periods=1</code> lets the first rows use what they have instead of giving NaN. "
  "<code>.shift(1)</code> moves every value down a row, so <code>s / s.shift(1) - 1</code> is the change from the day before, and <code>.pct_change()</code> is the shortcut.</p>",
  "s = pd.Series([10.0, 20.0, 30.0, 15.0])\nprint(s.rolling(2).max().tolist())\nprint(s.rolling(3, min_periods=1).mean().tolist())\nprint(s.shift(1).tolist())\ns.pct_change().tolist()\n"),
],
"resample": [
 step("Dates as the row labels",
  "<p>Once the dates are real dates and the row labels, pandas can group by calendar periods. <code>.resample(\"MS\")</code> groups by month (labelled by each month's start), <code>\"W\"</code> by week, <code>\"YS\"</code> by year. "
  "Months with nothing in them still show up, with 0 for a sum.</p>",
  "df = pd.DataFrame({\"date\": [\"2026-01-05\", \"2026-03-20\", \"2026-01-28\"], \"amount\": [100.0, 50.0, 30.0]})\ndf[\"date\"] = pd.to_datetime(df[\"date\"])\nm = df.set_index(\"date\")[\"amount\"].resample(\"MS\").sum()\nprint(m)\nm.index[0].strftime(\"%Y-%m\")\n",
  "<p>Make <code>n_pay</code>: how many payments are in <code>payments</code>, and <code>first_date</code>: the earliest date, as the text in the table.</p>",
  "n_pay == len(payments) and first_date == min(payments['date'])",
  "n_pay = len(payments)\nfirst_date = payments[\"date\"].min()"),
],
"fundpeak": [
 step("Running totals and records",
  "<p><code>.cumsum()</code> runs a total down a column. Its cousins <code>.cummax()</code> and <code>.cummin()</code> keep the biggest or smallest value so far. "
  "<code>.expanding()</code> is a window that starts at the top and grows, so <code>.expanding().mean()</code> is the average so far.</p>",
  "s = pd.Series([100.0, 104.0, 98.0, 107.0, 101.0])\nprint(s.cummax().tolist())\nprint((s / s.cummax() - 1).round(3).tolist())\ns.expanding().mean().tolist()\n"),
],
})

INTROS_TS = None   # the time-series group opens with the rolling lesson above

for _s in REFERENCE:
    if _s["id"] == "pd":
        _s["items"] += [
            ("df = pd.DataFrame({\"product\": [\"Life\", \"Funeral\", \"Disability\"], \"days\": [12, 30, 45]})\ndf[df[\"product\"].isin([\"Life\", \"Funeral\"])]", "isin: True where the value is any of the ones in a list."),
            ("df = pd.DataFrame({\"days\": [12, 30, 45, 90, 91]})\ndf[df[\"days\"].between(30, 90)]", "between: from one value to another, both ends in."),
            ("df = pd.DataFrame({\"product\": [\"Life\", \"Funeral\"], \"days\": [12, 30]})\ndf[~df[\"product\"].isin([\"Life\"])]", "~ flips a mask: everything not in the list."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 80]})\ndf[(df[\"region\"] == \"GP\") | (df[\"premium\"] > 200)]", "| means or, & means and. Put each test in brackets."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\"], \"premium\": [100, 250]})\ndf.query(\"premium > 90 and region == 'WC'\")", "query: the same filter written as text."),
            ("df = pd.DataFrame({\"premium\": [100, 250, 80]})\ndf.iloc[0], df.iloc[-1][\"premium\"], df.iloc[:2]", "iloc picks rows by position, like a list."),
            ("df = pd.DataFrame({\"premium\": [100, 250, 80]})\ndf[\"premium\"].idxmax(), df[\"premium\"].idxmin()", "The row label of the biggest or smallest value."),
            ("df = pd.DataFrame({\"premium\": [100.0, 250.0, 80.0]})\ndf[\"premium\"].describe()", "Count, mean, spread and quartiles in one go."),
            ("prem = pd.Series([150.0, 200.0, 650.0])\npd.cut(prem, [0, 200, 500, 1000], labels=[\"low\", \"mid\", \"high\"], right=False).tolist()", "pd.cut puts numbers into bands; right=False puts an edge in the band that starts there."),
            ("pd.qcut(pd.Series(range(8)), 4, labels=False).tolist()", "pd.qcut picks the edges so each band holds about the same number."),
            ("df = pd.DataFrame({\"premium\": [100.0, 250.0]})\ndf.assign(annual=df[\"premium\"] * 12, vat=lambda t: t[\"premium\"] * 0.15)", "assign makes new columns and gives back a new table."),
            ("df = pd.DataFrame({\"a\": [1, 2], \"b\": [3, 4]})\ndf.rename(columns={\"a\": \"policies\"}).drop(columns=[\"b\"])", "Rename or drop columns."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\"], \"premium\": [100, 250]})\ndf[\"premium\"].tolist(), df[\"premium\"].to_numpy(), df.to_dict(\"records\")", "Out of pandas: a list, a numpy array, or a list of row dictionaries."),
        ]
    if _s["id"] == "gb":
        _s["items"] += [
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100.0, 250.0, 300.0]})\ndf.groupby(\"region\")[\"premium\"].transform(\"sum\").tolist()", "transform: each row gets its group's answer, in table order."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100.0, 250.0, 300.0]})\n(df[\"premium\"] / df.groupby(\"region\")[\"premium\"].transform(\"sum\")).tolist()", "Each row's share of its own group."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 300]})\ndf.groupby(\"region\").agg(n=(\"premium\", \"count\"), total=(\"premium\", \"sum\"))", "Named answers: one column per (column, how) pair."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"product\": [\"Life\", \"Life\", \"Funeral\"], \"premium\": [100, 250, 300]})\ndf.groupby([\"region\", \"product\"])[\"premium\"].sum()", "Group by two columns at once."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 300]})\ndf.groupby(\"region\")[\"premium\"].sum().reset_index()", "reset_index turns the group labels back into a column."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 300]})\ndf.groupby(\"region\").size(), df.groupby(\"region\")[\"premium\"].count()", "size counts rows; count skips gaps."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 300]})\ndf.groupby(\"region\")[\"premium\"].rank(ascending=False).tolist()", "Rank within each group."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\", \"GP\"], \"premium\": [100, 250, 300]})\ndf.groupby(\"region\").filter(lambda t: len(t) > 1)", "Keep only the groups that pass a test."),
            ("s = pd.Series([0.1, 0.4, 0.3])\ns.groupby(pd.Series([\"GP\", \"WC\", \"GP\"])).max()", "Group a Series by another Series of the same length."),
        ]
    if _s["id"] == "merge":
        _s["items"] += [
            ("a = pd.DataFrame({\"id\": [\"P1\", \"P2\"], \"premium\": [100.0, 200.0]})\nb = pd.DataFrame({\"id\": [\"P2\", \"P3\"], \"premium\": [210.0, 50.0]})\npd.concat([a, b], ignore_index=True)", "concat stacks tables with the same columns, top to bottom."),
            ("df = pd.DataFrame({\"id\": [\"P1\", \"P2\", \"P2\"], \"premium\": [100.0, 200.0, 210.0]})\ndf.drop_duplicates(\"id\", keep=\"last\")", "Keep the last row of each id (keep=\"first\" keeps the earliest)."),
            ("a = pd.DataFrame({\"policy\": [\"P1\"], \"x\": [1]})\nb = pd.DataFrame({\"id\": [\"P1\"], \"y\": [2]})\na.merge(b, left_on=\"policy\", right_on=\"id\")", "Join on columns with different names."),
            ("a = pd.DataFrame({\"id\": [\"P1\", \"P2\"]})\nb = pd.DataFrame({\"id\": [\"P1\", \"P3\"]})\na.merge(b, on=\"id\", how=\"outer\", indicator=True)", "how=\"outer\" keeps rows from both; indicator says where each came from."),
            ("a = pd.DataFrame({\"id\": [\"P1\"], \"premium\": [100]})\nb = pd.DataFrame({\"id\": [\"P1\"], \"premium\": [120]})\na.merge(b, on=\"id\", suffixes=(\"_old\", \"_new\"))", "Same column name in both: suffixes tell them apart."),
        ]
    if _s["id"] == "pdclean":
        _s["items"] += [
            ("df = pd.DataFrame({\"product\": [\"Funeral\", \"Funeral\", \"Life\"], \"age\": [60.0, None, 35.0]})\ndf[\"age\"].fillna(df.groupby(\"product\")[\"age\"].transform(\"median\")).tolist()", "Fill each gap with its own group's median."),
            ("s = pd.Series([1.0, None, None, 4.0])\ns.ffill().tolist(), s.interpolate().tolist()", "Carry the last value forward, or draw a straight line across the gap."),
            ("s = pd.Series([1.0, None, 3.0])\ns.isna().sum(), s.notna().sum()", "Count the gaps, or the values that are there."),
            ("s = pd.Series([\"Life\", \"life \", \"LIFE\"])\ns.str.strip().str.title().unique()", "Tidy text so the same thing is spelt one way."),
            ("s = pd.Series([\"GP-001\", \"WC-017\"])\ns.str.split(\"-\", expand=True)", "Split text into columns."),
            ("s = pd.Series([\"POL123\", \"x\"])\ns.str.contains(r\"\\d\"), s.str.extract(r\"(\\d+)\")", "Search text with a pattern, or pull a part out."),
            ("s = pd.Series([\"Y\", \"N\", \"Y\"])\ns.map({\"Y\": True, \"N\": False}).tolist()", "map swaps each value for another, using a dictionary."),
            ("pd.to_numeric(pd.Series([\"12\", \"n/a\"]), errors=\"coerce\").tolist()", "Text to numbers, with NaN where it can't."),
        ]
    if _s["id"] == "pdfiles":
        _s["items"] += [
            ("df = pd.DataFrame({\"region\": [\"GP\", \"GP\", \"WC\"], \"cause\": [\"Accident\", \"Illness\", \"Accident\"]})\npd.crosstab(df[\"region\"], df[\"cause\"])", "crosstab counts every pair of values."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"GP\", \"WC\"], \"cause\": [\"Accident\", \"Illness\", \"Accident\"]})\npd.crosstab(df[\"region\"], df[\"cause\"], normalize=\"index\")", "normalize=\"index\" makes each row add up to 1."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"GP\", \"WC\"], \"cause\": [\"Accident\", \"Illness\", \"Accident\"]})\npd.crosstab(df[\"region\"], df[\"cause\"], margins=True)", "margins=True adds All totals."),
            ("import io\npd.read_csv(io.StringIO(\"id;amount\\nP1;1 250,50\\n\"), sep=\";\", decimal=\",\", thousands=\" \")", "Semicolons, decimal commas and space thousands, as South African files often have."),
            ("import io\npd.read_csv(io.StringIO(\"id,start\\nP1,2026-02-14\\n\"), parse_dates=[\"start\"]).dtypes", "parse_dates reads a column as dates."),
            ("import io\nout = io.StringIO()\npd.DataFrame({\"a\": [1, 2]}).to_csv(out, index=False)\nout.getvalue()", "Write a table back to CSV; index=False leaves out the row numbers."),
            ("df = pd.DataFrame({\"region\": [\"GP\", \"WC\"], \"Life\": [100, 80], \"Funeral\": [50, 20]})\ndf.melt(id_vars=\"region\", var_name=\"product\", value_name=\"premium\")", "melt turns a wide grid back into one row per cell."),
        ]

REFERENCE += [
 _sec("ts", "Time series: rolling and resample", "rolling", "Columns measured over time: windows that slide, totals that run, and calendar periods.", [
  ("s = pd.Series([10.0, 20.0, 30.0, 40.0])\ns.rolling(3).mean().tolist()", "Average of each value and the 2 before it. The first rows have no full window, so they're NaN."),
  ("s = pd.Series([10.0, 20.0, 30.0])\ns.rolling(3, min_periods=1).mean().tolist()", "min_periods lets the first rows use what they have."),
  ("s = pd.Series([10.0, 25.0, 30.0, 12.0])\ns.rolling(2).max().tolist(), s.rolling(3).std().round(2).tolist()", "Any summary works on a window."),
  ("s = pd.Series([10.0, 20.0, 15.0])\ns.shift(1).tolist(), s.diff().tolist()", "shift moves values down a row; diff is the change from the row before."),
  ("s = pd.Series([100.0, 110.0, 99.0])\ns.pct_change().round(3).tolist()", "The change as a share of the row before."),
  ("s = pd.Series([100.0, 104.0, 98.0, 107.0])\ns.cumsum().tolist(), s.cummax().tolist(), s.cummin().tolist()", "Running total, highest so far, lowest so far."),
  ("s = pd.Series([100.0, 104.0, 98.0])\n(s / s.cummax() - 1).round(3).tolist()", "Drawdown: how far below its best a price is."),
  ("s = pd.Series([2.0, 4.0, 6.0])\ns.expanding().mean().tolist()", "A window that starts at the top and grows: the average so far."),
  ("s = pd.Series([10.0, 20.0, 30.0])\ns.ewm(span=2).mean().round(2).tolist()", "An average that leans on recent values more."),
  ("df = pd.DataFrame({\"date\": pd.to_datetime([\"2026-01-05\", \"2026-03-20\"]), \"amount\": [100.0, 50.0]})\ndf.set_index(\"date\")[\"amount\"].resample(\"MS\").sum()", "Dates as the row labels, then totals per month; empty months show 0."),
  ("df = pd.DataFrame({\"date\": pd.to_datetime([\"2026-01-05\", \"2026-01-07\", \"2026-01-14\"]), \"amount\": [1.0, 2.0, 3.0]})\ndf.set_index(\"date\")[\"amount\"].resample(\"W\").sum()", "\"W\" groups by week, \"YS\" by year, \"QS\" by quarter."),
  ("df = pd.DataFrame({\"date\": pd.to_datetime([\"2026-01-05\", \"2026-02-07\"]), \"amount\": [1.0, 2.0]})\ndf.groupby(df[\"date\"].dt.to_period(\"M\"))[\"amount\"].sum()", "Another way: group by the month as a period."),
  ("pd.date_range(\"2026-01-01\", periods=4, freq=\"MS\")", "A run of dates: the start of 4 months."),
  ("s = pd.Series([1.0, 2.0], index=pd.to_datetime([\"2026-01-01\", \"2026-01-03\"]))\ns.asfreq(\"D\").tolist()", "asfreq fills in the missing days, as gaps."),
  ("s = pd.Series([5.0, 9.0, 7.0], index=pd.to_datetime([\"2026-01-01\", \"2026-01-02\", \"2026-01-03\"]))\ns.idxmax().strftime(\"%Y-%m-%d\"), s[\"2026-01-02\":]", "A date label works like a Python date; slice a range of dates with text."),
 ]),
]

# ---------------------------------------------------------------- classes, hints, dataclasses, tests: extras
LESSONS.update({
"propclass": [
 step("@property: a method you read like a field",
  "<p>Put <code>@property</code> on the line above a method and you read it with no brackets: <code>p.annual</code>, not <code>p.annual()</code>. "
  "It's worked out fresh every time, so it can never go stale when the premium changes.</p>",
  "class Policy:\n    def __init__(self, monthly):\n        self.monthly = monthly\n\n    @property\n    def annual(self):\n        return self.monthly * 12\n\np = Policy(450.0)\nprint(p.annual)\np.monthly = 500.0\np.annual\n",
  "<p>Make <code>first_annual</code>: the annual premium (monthly times 12) of the first policy in <code>book</code>.</p>",
  "abs(first_annual - float(book['monthly_premium'].iloc[0]) * 12) < 1e-6",
  "first_annual = book[\"monthly_premium\"].iloc[0] * 12"),
 step("A setter that checks the value",
  "<p>A property can also control what gets stored. Write a second method with the same name under <code>@name.setter</code>. "
  "Keep the real value under a slightly different name, by habit with an underscore in front (<code>self._monthly</code>), so the property and the value don't call each other forever. "
  "Even <code>__init__</code> goes through the setter when it does <code>self.monthly = monthly</code>.</p>",
  "class Policy:\n    def __init__(self, monthly):\n        self.monthly = monthly\n\n    @property\n    def monthly(self):\n        return self._monthly\n\n    @monthly.setter\n    def monthly(self, value):\n        if value < 0:\n            raise ValueError(\"a premium can't be negative\")\n        self._monthly = value\n\np = Policy(450.0)\ntry:\n    p.monthly = -5\nexcept ValueError as e:\n    print(\"refused:\", e)\np.monthly\n"),
],
"dunders": [
 step("Dunder methods: hooks Python calls for you",
  "<p>Methods named with double underscores (\"dunders\") aren't called by name. Python calls them when you use its own tools on your object: "
  "<code>repr(c)</code> and the scratchpad call <code>__repr__</code>, <code>a == b</code> calls <code>__eq__</code>, <code>a &lt; b</code> calls <code>__lt__</code>, <code>len(x)</code> calls <code>__len__</code>.</p>",
  "class Claim:\n    def __init__(self, claim_id, amount):\n        self.claim_id = claim_id\n        self.amount = amount\n\n    def __repr__(self):\n        return f\"Claim({self.claim_id!r}, {self.amount:.2f})\"\n\n    def __lt__(self, other):\n        return self.amount < other.amount\n\nclaims = [Claim(\"C1\", 500.0), Claim(\"C2\", 90.5)]\nprint(sorted(claims))\nmax(claims)\n",
  "<p>Make <code>n_rows</code>: how many claim rows came in today, repeats included.</p>",
  "n_rows == len(claim_ids)",
  "n_rows = len(claim_ids)"),
 step("Equal, and hashable",
  "<p>Without <code>__eq__</code>, two objects are only equal if they're the very same object. Write <code>__eq__</code> to say what \"the same claim\" means. "
  "Sets and dictionary keys also need <code>__hash__</code>, and it has to agree with <code>__eq__</code>: hash the same thing you compare.</p>",
  "class Claim:\n    def __init__(self, claim_id, amount):\n        self.claim_id = claim_id\n        self.amount = amount\n\n    def __eq__(self, other):\n        return self.claim_id == other.claim_id\n\n    def __hash__(self):\n        return hash(self.claim_id)\n\nprint(Claim(\"C1\", 500.0) == Claim(\"C1\", 1.0))\nlen({Claim(\"C1\", 500.0), Claim(\"C1\", 500.0), Claim(\"C2\", 9.0)})\n"),
],
"classfactory": [
 step("@classmethod: another way to make one",
  "<p>A <b>classmethod</b> gets the class itself as its first argument, by habit called <code>cls</code>, instead of an object. "
  "That makes it the natural place for a second way to build objects: <code>Policy.from_line(\"...\")</code> reads the text and calls <code>cls(...)</code>.</p>",
  "class Policy:\n    def __init__(self, policy_id, premium):\n        self.policy_id = policy_id\n        self.premium = premium\n\n    @classmethod\n    def from_line(cls, line):\n        pid, prem = line.split(\";\")\n        return cls(pid, float(prem))\n\np = Policy.from_line(\"POL-000123;350.50\")\np.policy_id, p.premium\n",
  "<p>Make <code>parts</code>: the first line of <code>lines</code>, split at the semicolons.</p>",
  "parts == lines[0].split(';')",
  "parts = lines[0].split(\";\")"),
 step("@staticmethod: a helper that lives on the class",
  "<p>A <b>staticmethod</b> gets neither <code>self</code> nor <code>cls</code>. It's an ordinary function, kept on the class because it belongs with it, "
  "so you call it as <code>Policy.valid_code(code)</code> from anywhere.</p>",
  "import re\n\nclass Policy:\n    @staticmethod\n    def valid_code(code):\n        return re.fullmatch(r\"POL-\\d{6}\", code) is not None\n\nPolicy.valid_code(\"POL-123456\"), Policy.valid_code(\"POL-1234567\")\n"),
],
"typed3": [
 step("Hints for containers and for None",
  "<p><code>dict[str, float]</code> says \"a dictionary from text to numbers\", <code>list[int]</code> a list of whole numbers, <code>tuple[str, float]</code> a pair. "
  "When a function can give back nothing, say so: <code>-&gt; float | None</code>. Python doesn't check hints when it runs; they're for the reader and for editors.</p>",
  "def find(table: dict[str, float], code: str) -> float | None:\n    \"\"\"The rate for a code, or None.\"\"\"\n    return table.get(code)\n\nprint(find({\"LIF\": 1.6}, \"LIF\"), find({\"LIF\": 1.6}, \"XYZ\"))\nfind.__annotations__\n",
  "<p>Make <code>n_codes</code>: how many different product codes appear in <code>codes</code>.</p>",
  "n_codes == len(set(codes))",
  "n_codes = len(set(codes))"),
],
"dataclass1": [
 step("A dataclass writes the dull parts for you",
  "<p>Most classes start with an <code>__init__</code> that copies each argument onto <code>self</code>. "
  "Put <code>@dataclass</code> above the class, list the fields with their types, and Python writes <code>__init__</code>, a readable <code>__repr__</code> and an <code>__eq__</code> that compares every field.</p>",
  "from dataclasses import dataclass\n\n@dataclass\nclass Quote:\n    code: str\n    age: int\n    cover: float\n\nq = Quote(\"LIF\", 35, 500000.0)\nprint(q)\nprint(q.age)\nq == Quote(\"LIF\", 35, 500000.0)\n",
  "<p>Make <code>n_apps</code>: how many applications came in today.</p>",
  "n_apps == len(applications)",
  "n_apps = len(applications)"),
 step("Defaults and methods",
  "<p>A field can have a default: <code>smoker: bool = False</code>. Fields with defaults go after the ones without. "
  "A dataclass is still a class, so add methods as usual.</p>",
  "from dataclasses import dataclass\n\n@dataclass\nclass Quote:\n    code: str\n    cover: float\n    smoker: bool = False\n\n    def loading(self):\n        return 1.25 if self.smoker else 1.0\n\nprint(Quote(\"LIF\", 100000.0))\nQuote(\"LIF\", 100000.0, True).loading()\n"),
],
"dataclass2": [
 step("Frozen and ordered",
  "<p><code>@dataclass(frozen=True)</code> makes objects that can't be changed after they're made: setting a field raises <code>FrozenInstanceError</code>. "
  "<code>order=True</code> adds <code>&lt;</code> and friends, comparing the fields in order like tuples, so <code>sorted</code> just works.</p>",
  "from dataclasses import dataclass, FrozenInstanceError\n\n@dataclass(frozen=True, order=True)\nclass Band:\n    lo: int\n    hi: int\n    rate: float\n\nprint(sorted([Band(40, 50, 2.9), Band(20, 30, 1.1)]))\ntry:\n    Band(20, 30, 1.1).rate = 9.9\nexcept FrozenInstanceError:\n    print(\"can't change a frozen band\")\n",
  "<p>Make <code>n_bands</code>: how many bands are in today's table.</p>",
  "n_bands == len(bands)",
  "n_bands = len(bands)"),
 step("Copies with a change",
  "<p>You can't edit a frozen object, but <code>dataclasses.replace(b, rate=3.0)</code> gives a new one with that field changed. "
  "<code>asdict(b)</code> turns one into a dictionary, and <code>astuple(b)</code> into a tuple.</p>",
  "from dataclasses import dataclass, replace, asdict, astuple\n\n@dataclass(frozen=True)\nclass Band:\n    lo: int\n    hi: int\n    rate: float\n\nb = Band(20, 30, 1.1)\nprint(replace(b, rate=1.2))\nasdict(b), astuple(b)\n"),
],
"dcfield": [
 step("A list field, and checks after __init__",
  "<p>A default like <code>payments: list = []</code> would be <i>one</i> list shared by every object, which is a classic bug; dataclasses refuse it. "
  "<code>field(default_factory=list)</code> makes a fresh list for each object. "
  "<code>__post_init__</code> runs straight after the written-for-you <code>__init__</code>, so that's where checks go.</p>",
  "from dataclasses import dataclass, field\n\n@dataclass\nclass ClaimFile:\n    claim_id: str\n    payments: list[float] = field(default_factory=list)\n\n    def __post_init__(self):\n        if not self.claim_id:\n            raise ValueError(\"a claim file needs a claim id\")\n\na, b = ClaimFile(\"C1\"), ClaimFile(\"C2\")\na.payments.append(500.0)\nprint(a, b)\ntry:\n    ClaimFile(\"\")\nexcept ValueError as e:\n    print(e)\n",
  "<p>Make <code>n_claims</code>: how many different claim ids the payments are for.</p>",
  "n_claims == len(set(pay_ids))",
  "n_claims = len(set(pay_ids))"),
],
"testparam": [
 step("One test, many cases",
  "<p>Writing a separate test for every year gets long. <code>@pytest.mark.parametrize(\"year, rate\", [(1, 0.5), (2, 0.1)])</code> runs the test below it once per row, "
  "passing the row's values in as the named arguments. A failure says which row broke.</p>",
  "def double(x):\n    return x * 2\n\n@pytest.mark.parametrize(\"x, want\", [(1, 2), (5, 10), (0, 0)])\ndef test_double(x, want):\n    assert double(x) == want\n\nfor x, want in [(1, 2), (5, 10), (0, 0)]:\n    test_double(x, want)\n\"all passed\"\n",
  "<p>Make <code>year1</code>: what today's build gives as commission on a R1 000 premium in year 1.</p>",
  "year1 == commission(1000, 1)",
  "year1 = commission(1000, 1)"),
],
})

REFERENCE += [
 _sec("clsmore", "Classes: properties, dunders, classmethods", "propclass", "The extra powers a class can have: computed fields, Python's own operators, and other ways to build one.", [
  ("class P:\n    def __init__(self, m):\n        self.m = m\n    @property\n    def annual(self):\n        return self.m * 12\nP(450).annual", "@property: read a method like a field, with no brackets."),
  ("class P:\n    def __init__(self, m):\n        self.m = m\n    @property\n    def m(self):\n        return self._m\n    @m.setter\n    def m(self, v):\n        if v < 0:\n            raise ValueError(\"negative\")\n        self._m = v\np = P(10)\np.m = 20\np.m", "A setter checks a value before storing it in self._m."),
  ("class C:\n    def __init__(self, a):\n        self.a = a\n    def __repr__(self):\n        return f\"C({self.a!r})\"\n    def __str__(self):\n        return f\"claim of R{self.a:,.2f}\"\nrepr(C(1250.5)), str(C(1250.5))", "__repr__ is for developers (and the scratchpad); __str__ is what print shows."),
  ("class C:\n    def __init__(self, i):\n        self.i = i\n    def __eq__(self, o):\n        return self.i == o.i\n    def __hash__(self):\n        return hash(self.i)\nC(1) == C(1), len({C(1), C(1), C(2)})", "__eq__ says what equal means; __hash__ lets it live in a set or be a dict key."),
  ("class C:\n    def __init__(self, a):\n        self.a = a\n    def __lt__(self, o):\n        return self.a < o.a\n    def __repr__(self):\n        return f\"C({self.a})\"\nsorted([C(3), C(1), C(2)]), max([C(3), C(9)])", "__lt__ makes sorted, max and min work."),
  ("class Book:\n    def __init__(self, ps):\n        self.ps = list(ps)\n    def __len__(self):\n        return len(self.ps)\n    def __getitem__(self, i):\n        return self.ps[i]\n    def __iter__(self):\n        return iter(self.ps)\nb = Book([5, 7, 9])\nlen(b), b[0], [x * 2 for x in b]", "__len__, __getitem__ and __iter__ make an object act like a list."),
  ("class R:\n    def __init__(self, x):\n        self.x = x\n    def __add__(self, o):\n        return R(self.x + o.x)\n    def __repr__(self):\n        return f\"R({self.x})\"\nR(100) + R(50)", "__add__ makes + work."),
  ("class P:\n    def __init__(self, pid, prem):\n        self.pid, self.prem = pid, prem\n    @classmethod\n    def from_line(cls, line):\n        a, b = line.split(\";\")\n        return cls(a, float(b))\nP.from_line(\"P1;99.5\").prem", "@classmethod gets cls, so it can build and return a new object."),
  ("class P:\n    @staticmethod\n    def vat(x):\n        return round(x * 1.15, 2)\nP.vat(100)", "@staticmethod: a plain function kept on the class."),
  ("class P:\n    count = 0\n    def __init__(self):\n        P.count += 1\nP(); P()\nP.count", "A class attribute is shared by every object of the class."),
  ("class P:\n    def __init__(self, a):\n        self.a = a\np = P(5)\nisinstance(p, P), hasattr(p, \"a\"), getattr(p, \"a\"), vars(p)", "Ask what an object is and what it holds."),
 ]),
 _sec("dc", "Dataclasses", "dataclass1", "@dataclass writes __init__, __repr__ and __eq__ from a list of fields.", [
  ("from dataclasses import dataclass\n@dataclass\nclass Q:\n    code: str\n    age: int\nQ(\"LIF\", 35)", "Fields with types; the repr and == come for free."),
  ("from dataclasses import dataclass\n@dataclass\nclass Q:\n    code: str\n    smoker: bool = False\nQ(\"LIF\"), Q(\"LIF\", True)", "A default value. Fields with defaults go last."),
  ("from dataclasses import dataclass\n@dataclass\nclass Q:\n    cover: float\n    def premium(self):\n        return self.cover * 1.6 / 1000\nQ(500000.0).premium()", "Methods work as in any class."),
  ("from dataclasses import dataclass\n@dataclass(order=True)\nclass B:\n    lo: int\n    rate: float\nsorted([B(40, 2.9), B(20, 1.1)])", "order=True compares field by field, so sorted works."),
  ("from dataclasses import dataclass, FrozenInstanceError\n@dataclass(frozen=True)\nclass B:\n    lo: int\ntry:\n    B(20).lo = 30\nexcept FrozenInstanceError:\n    print(\"frozen\")", "frozen=True: no changes after it's made (and it can go in a set)."),
  ("from dataclasses import dataclass, field\n@dataclass\nclass F:\n    pays: list[float] = field(default_factory=list)\na, b = F(), F()\na.pays.append(1.0)\na, b", "A fresh list for each object, never one shared list."),
  ("from dataclasses import dataclass\n@dataclass\nclass F:\n    cid: str\n    def __post_init__(self):\n        if not self.cid:\n            raise ValueError(\"empty id\")\nF(\"C1\")", "__post_init__ runs after __init__: the place for checks."),
  ("from dataclasses import dataclass, field\n@dataclass\nclass F:\n    cid: str\n    total: float = field(init=False, default=0.0)\nF(\"C1\")", "field(init=False) keeps a field out of the arguments."),
  ("from dataclasses import dataclass, replace, asdict, astuple, fields\n@dataclass(frozen=True)\nclass B:\n    lo: int\n    rate: float\nb = B(20, 1.1)\nreplace(b, rate=1.2), asdict(b), astuple(b), [f.name for f in fields(b)]", "Copy with a change, to a dict or tuple, and list the fields."),
 ]),
 _sec("testsmore", "Tests: parametrize", "testparam", "Run one test over many cases.", [
  ("@pytest.mark.parametrize(\"x, want\", [(1, 2), (5, 10)])\ndef test_double(x, want):\n    assert x * 2 == want\n[test_double(1, 2), test_double(5, 10)]\n\"passed\"", "One test, run once per row; each row fills the named arguments."),
  ("@pytest.mark.parametrize(\"code\", [\"POL-1\", \"pol-123456\", \"\"])\ndef test_rejects(code):\n    assert not code.startswith(\"POL-\") or len(code) != 10\ntest_rejects(\"POL-1\")\n\"passed\"", "One name: each row is a single value."),
  ("def test_close():\n    assert 0.1 + 0.2 == pytest.approx(0.3)\n    assert 100.004 == pytest.approx(100, abs=0.01)\ntest_close()\n\"passed\"", "approx with abs= sets how much room there is."),
  ("def test_msg():\n    x = 5\n    assert x > 0, f\"x should be positive, got {x}\"\ntest_msg()\n\"passed\"", "A message after the comma explains a failure."),
  ("def test_err():\n    with pytest.raises(ValueError) as e:\n        int(\"ten\")\n    assert \"invalid literal\" in str(e.value)\ntest_err()\n\"passed\"", "Check the error's message too."),
  ("def test_match():\n    with pytest.raises(ValueError, match=\"invalid literal\"):\n        int(\"ten\")\ntest_match()\n\"passed\"", "match= checks the message against a pattern in one go."),
  ("[0.1 * 3, 0.7] == pytest.approx([0.3, 0.7]), 10300 == pytest.approx(10000, rel=0.05)", "approx works on lists, dicts and arrays; rel= allows a share of the size."),
  ("@pytest.fixture\ndef book():\n    return [350, 120]\ndef test_total(book):\n    assert sum(book) == 470\ntest_total(book.__wrapped__())\n\"passed\"", "A fixture builds shared set-up; the office hands it to any test that names it."),
  ("@pytest.mark.xfail(reason=\"known bug\")\ndef test_round():\n    assert round(2.675, 2) == 2.68\n@pytest.mark.skip(reason=\"later\")\ndef test_later():\n    assert False\n\"marked\"", "xfail: a known failure that doesn't break the run. skip: left out."),
 ]),
]

for _s in REFERENCE:
    if _s["id"] == "hints":
        _s["items"] += [
            ("def split(total: float, n: int = 12) -> list[float]:\n    return [round(total / n, 2)] * n\nsplit(1200.0)[:2]", "A default value goes after the hint."),
            ("rates: dict[str, float] = {\"LIF\": 1.6}\npair: tuple[str, float] = (\"LIF\", 1.6)\nrates, pair", "Hints on plain variables too: dict[key, value], tuple[...]."),
            ("from typing import Optional\ndef f(x: Optional[float]) -> float:\n    return 0.0 if x is None else x\nf(None), f(2.5)", "Optional[float] is the older way to write float | None."),
            ("def f(x: int | str) -> str:\n    return str(x)\nf(5), f(\"a\")", "| between types means either one."),
            ("def f(a: int) -> int:\n    \"\"\"Double a.\"\"\"\n    return a * 2\nf.__annotations__, f.__doc__", "Read a function's hints and docstring."),
        ]
    if _s["id"] == "tests":
        _s["items"] += [
            ("def payout(c):\n    return max(c - 1000, 0)\ndef test_under_excess():\n    assert payout(500) == 0\ndef test_over():\n    assert payout(1500) == 500\ntest_under_excess(); test_over()\n\"passed\"", "One test per rule, with numbers on both sides of an edge."),
            ("def test_type():\n    assert isinstance(round(2.5), int)\ntest_type()\n\"passed\"", "Tests can check types as well as values."),
        ]
    if _s["id"] == "cls":
        _s["items"] += [
            ("class Policy:\n    def __init__(self, premium):\n        self.premium = premium\n    def raise_by(self, pct):\n        self.premium *= 1 + pct\n        return self\np = Policy(100.0)\np.raise_by(0.1).premium", "A method can change the object it belongs to."),
            ("class Policy:\n    def __init__(self, premium):\n        self.premium = premium\nclass Life(Policy):\n    def __init__(self, premium, cover):\n        super().__init__(premium)\n        self.cover = cover\nl = Life(100.0, 500000.0)\nl.premium, l.cover, isinstance(l, Policy)", "super() runs the parent's version, then you add to it."),
        ]
    if _s["id"] == "mods":
        _s["items"] += [
            ("# file: tools.py\ndef vat(x):\n    return x * 1.15\n\n# file: main.py\nimport tools as t\nfrom tools import vat as add_vat\nt.vat(100), add_vat(100)", "import ... as gives a module or name a shorter name."),
            ("# file: tools.py\nRATE = 0.15\ndef _helper():\n    return 1\n\n# file: main.py\nimport tools\n[n for n in dir(tools) if not n.startswith(\"__\")]", "dir lists what a module holds; a leading _ means 'for inside use'."),
        ]
    if _s["id"] == "plt":
        _s["items"] += [
            ("fig, ax = plt.subplots()\nax.barh([\"GP\", \"WC\"], [120, 80], color=\"tab:blue\")\nfig", "Horizontal bars; color sets the colour."),
            ("fig, ax = plt.subplots()\nax.hist([1, 2, 2, 3, 3, 3, 8], bins=4)\nfig", "A histogram: how values spread."),
            ("fig, ax = plt.subplots()\nax.scatter([30, 40, 50], [1.6, 2.9, 5.6])\nax.axhline(3, color=\"red\", linestyle=\"--\")\nfig", "A scatter plot and a line across at 3."),
            ("fig, (a, b) = plt.subplots(1, 2, figsize=(8, 3))\na.plot([1, 2, 3])\nb.bar([1, 2], [3, 4])\nfig", "Two charts side by side."),
        ]


# ---- stage 7 top-up: simulation and statistics
LESSONS.update({
"simmix": [
 step("Picks with their own chances",
  "<p><code>rng.choice(k, n, p=probs)</code> draws n positions from 0 to k&minus;1, where position i comes up with chance <code>probs[i]</code>. The chances must add up to 1. Use the positions to look things up: names, sizes, rates.</p>"
  "<p><code>rng.exponential(scale, n)</code> draws waiting times or sizes that average <code>scale</code>: lots of small ones and a long tail.</p>",
  "rng = np.random.default_rng(1)\nk = rng.choice(3, 10, p=[0.7, 0.2, 0.1])\nprint(k)\nprint(np.array([\"small\", \"medium\", \"big\"])[k])\nrng.exponential(1000, 5).round()\n",
  "<p>Make <code>expected_cost</code>: the average cost of one claim, the sum of each kind's chance times its average size.</p>",
  "abs(expected_cost - float((probs * mean_size).sum())) < 1e-6",
  "expected_cost = (probs * mean_size).sum()"),
],
"nbcounts": [
 step("When counts bunch up",
  "<p>A Poisson count's variance equals its mean. Real claim counts often have more variance than that (<b>overdispersion</b>): some months a storm brings dozens of claims at once. The <b>negative binomial</b> keeps the same mean but adds spread: with parameters r and p its mean is r(1&minus;p)/p and its variance is that over p.</p>",
  "rng = np.random.default_rng(1)\nnb = rng.negative_binomial(3, 3 / (3 + 20), 10000)\npo = rng.poisson(20, 10000)\nprint(nb.mean(), nb.var())\nprint(po.mean(), po.var())\n",
  "<p>Make <code>var_theory</code>: the negative binomial's variance from today's <code>r</code> and <code>p</code>, r(1&minus;p)/p&sup2;.</p>",
  "abs(var_theory - r * (1 - p) / p ** 2) < 1e-6",
  "var_theory = r * (1 - p) / p ** 2"),
],
"propci": [
 step("A proportion is a mean of 0s and 1s",
  "<p>The share of policies that lapsed is the mean of a 0/1 column, so the same idea as a simulated mean applies: it has a standard error, here &radic;(p(1&minus;p)/n), and a 95% interval of about 1.96 standard errors either side.</p>"
  "<p><code>NormalDist().inv_cdf(q)</code> gives the exact multiplier for any level: 0.975 for 95%, 0.995 for 99%.</p>",
  "from statistics import NormalDist\nprint(NormalDist().inv_cdf(0.975))\nprint(NormalDist().inv_cdf(0.995))\nx = np.array([1, 0, 0, 1, 0])\nx.mean(), np.sqrt(x.mean() * (1 - x.mean()) / len(x))\n",
  "<p>Make <code>n_lapsed</code>: how many policies lapsed.</p>",
  "int(n_lapsed) == int(lapsed.sum())",
  "n_lapsed = lapsed.sum()"),
],
"mlefit": [
 step("Most likely parameters",
  "<p><b>Maximum likelihood</b> picks the parameters that give the data the highest probability. For many models the answer is a simple formula: an exponential's rate is 1 / mean, and a lognormal's &mu; and &sigma; are the mean and standard deviation of the logs.</p>"
  "<p>The <b>log-likelihood</b> adds up the log of each data point's density. Bigger is better, and <b>AIC</b> = 2k &minus; 2 &times; log-likelihood turns it into a score where smaller is better, with a charge for each parameter.</p>",
  "x = np.array([1000.0, 2500.0, 800.0, 12000.0])\nlx = np.log(x)\nprint(lx.mean(), lx.std())\nrate = 1 / x.mean()\nlen(x) * np.log(rate) - rate * x.sum()\n",
  "<p>Make <code>median_claim</code>: the median of <code>claims</code>. For a lognormal it should be close to e<sup>&mu;</sup>.</p>",
  "abs(median_claim - float(np.median(claims))) < 1e-6",
  "median_claim = np.median(claims)"),
],
"permtest": [
 step("Shuffling the labels",
  "<p>A <b>permutation test</b> needs no formula. If the two groups are really the same, any split of the pooled values is as likely as the real one. Shuffle many times, recompute the difference, and see how often luck alone gets as far from 0 as the real difference did.</p>"
  "<p>Sorting random keys is a way to shuffle that numpy can do a whole table at a time: <code>keys.argsort(axis=1)</code> gives every row its own random order.</p>",
  "rng = np.random.default_rng(1)\nv = np.array([10, 20, 30, 40])\nkeys = rng.random((3, 4))\nprint(keys.argsort(axis=1))\nv[keys.argsort(axis=1)]\n",
  "<p>Make <code>gap</code>: the mean of <code>old</code> minus the mean of <code>new</code>, how many days faster the new process looks.</p>",
  "abs(gap - float(old.mean() - new.mean())) < 1e-9",
  "gap = old.mean() - new.mean()"),
],
"varback": [
 step("Exactly i out of n",
  "<p>If each day has chance p of an exception, the number of exceptions in n days is <b>binomial</b>. The chance of exactly i is C(n, i) p<sup>i</sup> (1&minus;p)<sup>n&minus;i</sup>, where <code>math.comb(n, i)</code> counts the ways to choose which i days.</p>"
  "<p>The chances for every i from 0 to n add up to 1, so \"at least k\" is 1 minus \"fewer than k\".</p>",
  "import math\nprint(math.comb(5, 2))\nprint([round(math.comb(10, i) * 0.1 ** i * 0.9 ** (10 - i), 4) for i in range(4)])\nsum(math.comb(10, i) * 0.1 ** i * 0.9 ** (10 - i) for i in range(11))\n",
  "<p>Make <code>worst_day</code>: the biggest single <code>loss</code>.</p>",
  "abs(worst_day - float(loss.max())) < 1e-9",
  "worst_day = loss.max()"),
],
"corrcoef": [
 step("Correlation",
  "<p>The <b>correlation</b> of two columns measures how well a straight line ties them together: 1 means they rise together exactly, &minus;1 that one falls as the other rises, 0 no straight-line link. It ignores scale, so rands and counts compare fine.</p>"
  "<p><code>np.corrcoef(x, y)</code> gives a 2 by 2 matrix; the number you want is at <code>[0, 1]</code>.</p>",
  "x = np.array([1.0, 2.0, 3.0, 4.0])\nprint(np.corrcoef(x, 2 * x + 1)[0, 1])\nprint(np.corrcoef(x, -x)[0, 1])\nnp.corrcoef(x, np.array([2.0, 1.0, 4.0, 3.0]))\n",
  "<p>Make <code>motor_home</code>: the correlation between the <code>Motor</code> and <code>Home</code> columns of <code>monthly</code>, one number.</p>",
  "abs(motor_home - float(np.corrcoef(monthly['Motor'], monthly['Home'])[0, 1])) < 1e-9",
  "motor_home = np.corrcoef(monthly[\"Motor\"], monthly[\"Home\"])[0, 1]"),
 step("The whole matrix at once",
  "<p>Give <code>np.corrcoef</code> a table with one <i>row</i> per variable and it gives every pair at once: entry [i, j] is the correlation of variable i with variable j. A DataFrame has one <i>column</i> per variable, so pass <code>df.values.T</code>, or use pandas' own <code>df.corr()</code>.</p>"
  "<p><code>np.triu_indices(k, 1)</code> gives the rows and columns of the cells above the diagonal: each pair once, no line paired with itself.</p>",
  "df = pd.DataFrame({\"a\": [1.0, 2, 3, 4], \"b\": [2.0, 4, 5, 9], \"c\": [4.0, 3, 2, 2]})\nc = np.corrcoef(df.values.T)\nprint(c.round(2))\niu = np.triu_indices(3, 1)\nprint(iu)\nc[iu].round(2)\n"),
],
"regress": [
 step("Least squares with more than one input",
  "<p><code>np.polyfit</code> fits a line through one input. With several inputs, build a matrix <code>X</code> with one column per input plus a column of 1s for the constant, and <code>np.linalg.lstsq(X, y, rcond=None)[0]</code> finds the coefficients that make the squared errors smallest.</p>"
  "<p><code>X @ coef</code> multiplies each row of X by the coefficients and adds up: every fitted value at once.</p>",
  "x1 = np.array([1.0, 2, 3, 4])\nx2 = np.array([0.0, 1, 0, 1])\ny = 5 + 2 * x1 + 3 * x2\nX = np.column_stack([np.ones(4), x1, x2])\ncoef = np.linalg.lstsq(X, y, rcond=None)[0]\nprint(coef.round(6))\nX @ coef\n",
  "<p>Make <code>avg_cost</code>: the average <code>claim_cost</code> in <code>policies</code>. It's what a model with only the constant would predict.</p>",
  "abs(avg_cost - float(policies['claim_cost'].mean())) < 1e-6",
  "avg_cost = policies[\"claim_cost\"].mean()"),
],
"corrsim": [
 step("Making draws move together",
  "<p>Independent normals have correlation 0. Multiply them by the <b>Cholesky factor</b> of a correlation matrix and they get exactly that correlation: <code>np.linalg.cholesky(C)</code> gives a lower-triangular L with L @ L.T = C.</p>",
  "C = np.array([[1.0, 0.8], [0.8, 1.0]])\nL = np.linalg.cholesky(C)\nprint(L)\nz = np.random.default_rng(1).standard_normal((10000, 2)) @ L.T\nnp.corrcoef(z[:, 0], z[:, 1])[0, 1]\n",
  "<p>Make <code>L</code>: the Cholesky factor for today's <code>rho</code>.</p>",
  "np.allclose(np.asarray(L), np.linalg.cholesky(np.array([[1, rho], [rho, 1]])))",
  "L = np.linalg.cholesky([[1, rho], [rho, 1]])"),
],
})

REFERENCE += [
 _sec("ci", "Confidence intervals and the normal", "mcci", "How sure a simulated or observed number is, and the normal distribution behind the 1.96.", [
  ("x = np.random.default_rng(1).lognormal(10, 1, 400)\nse = x.std(ddof=1) / np.sqrt(len(x))\nx.mean(), se", "The standard error of a mean: sample sd over the square root of n."),
  ("x = np.random.default_rng(1).lognormal(10, 1, 400)\nm, se = x.mean(), x.std(ddof=1) / np.sqrt(400)\nm - 1.96 * se, m + 1.96 * se", "A 95% confidence interval: 1.96 standard errors either side."),
  ("from statistics import NormalDist\nNormalDist().cdf(1.96), NormalDist().inv_cdf(0.975)", "cdf goes from z to probability; inv_cdf goes back."),
  ("from statistics import NormalDist\nN = NormalDist(100, 15)\nN.cdf(130), N.inv_cdf(0.99), N.mean, N.stdev", "A normal with its own mean and sd."),
  ("from statistics import NormalDist\nN = NormalDist(0, 1)\nN.pdf(0), 1 - N.cdf(2.326)", "pdf is the height of the curve; 1 minus cdf is the upper tail."),
  ("from statistics import NormalDist\nNormalDist.from_samples([3.0, 5.0, 4.0, 6.0])", "Fit a normal to data: mean and sample sd."),
  ("x = np.array([1, 0, 0, 1, 0, 0, 0, 1])\np = x.mean()\np, np.sqrt(p * (1 - p) / len(x))", "A proportion and its standard error."),
  ("import math\nz, sd, half = 1.96, 2500.0, 100.0\nmath.ceil((z * sd / half) ** 2)", "How many draws to get the half-width down to a target."),
  ("x = np.random.default_rng(1).lognormal(10, 1, 400)\nb = np.random.default_rng(2).choice(x, (1000, 400)).mean(axis=1)\nnp.percentile(b, [2.5, 97.5])", "A bootstrap interval: percentiles of resampled means."),
  ("x = np.random.default_rng(1).lognormal(10, 1, 400)\nb = np.random.default_rng(2).choice(x, (1000, 400))\nnp.median(b, axis=1)[:3]", "The bootstrap works for any summary, not only the mean."),
 ]),
 _sec("fit", "Fitting and testing models", "fitmom", "Pick a model's parameters from data, then check whether the model fits.", [
  ("x = np.array([1000.0, 2500.0, 800.0, 12000.0])\nm, v = x.mean(), x.var()\ns2 = np.log(1 + v / m ** 2)\nnp.log(m) - s2 / 2, np.sqrt(s2)", "Lognormal by the method of moments."),
  ("x = np.array([1000.0, 2500.0, 800.0, 12000.0])\nlx = np.log(x)\nlx.mean(), lx.std()", "Lognormal by maximum likelihood: mean and sd of the logs."),
  ("x = np.array([1000.0, 2500.0, 800.0, 12000.0])\nrate = 1 / x.mean()\nrate, len(x) * np.log(rate) - rate * x.sum()", "Exponential by maximum likelihood, and its log-likelihood."),
  ("counts = np.array([3, 5, 2, 4])\nlam = counts.mean()\nlam", "A Poisson's maximum likelihood rate is the mean count."),
  ("ll1, k1, ll2, k2 = -520.4, 2, -523.9, 1\n2 * k1 - 2 * ll1, 2 * k2 - 2 * ll2", "AIC = 2k - 2 log-likelihood: smaller wins."),
  ("x = np.arange(2016, 2026)\ny = 100 * 1.06 ** (x - 2016)\nnp.polyfit(x, np.log(y), 1)", "A straight line through logs: the slope is a growth rate."),
  ("x = np.array([1.0, 2, 3, 4])\nnp.polyval(np.polyfit(x, x ** 2, 2), 5)", "polyfit with a higher degree, and polyval to use the fit."),
  ("actual = np.array([12, 30, 8])\nexpected = np.array([10.0, 28.0, 12.0])\n((actual - expected) ** 2 / expected).sum()", "A chi-square statistic: actual against expected."),
  ("actual, expected = np.array([12, 30, 8]), np.array([10.0, 28.0, 12.0])\nactual.sum() / expected.sum()", "Actual over expected, all groups together."),
  ("sims = np.random.default_rng(1).normal(0, 1, 10000)\n(np.abs(sims) >= 2.1).mean()", "A simulated two-sided p-value: how often luck gets this far from 0."),
  ("rng = np.random.default_rng(1)\nv = np.array([1.0, 2, 3, 4, 5, 6])\nsh = v[rng.random((4, 6)).argsort(axis=1)]\nsh[:, 3:].mean(axis=1) - sh[:, :3].mean(axis=1)", "A permutation test: shuffle, split, compare."),
  ("import math\nn, p, k = 250, 0.01, 6\n1 - sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k))", "A binomial tail: the chance of at least k with math.comb."),
  ("import math\nmath.comb(6, 2), math.factorial(4), math.log(math.e), math.isclose(0.1 + 0.2, 0.3)", "A few more of the math module's tools."),
 ]),
 _sec("corr", "Correlation and regression", "corrcoef", "How two columns move together, and fitting one column from several others.", [
  ("x = np.array([1.0, 2, 3, 4])\ny = np.array([2.0, 4, 5, 9])\nnp.corrcoef(x, y)[0, 1]", "The correlation of two arrays."),
  ("x = np.array([1.0, 2, 3, 4])\ny = np.array([2.0, 4, 5, 9])\nnp.cov(x, y)", "The covariance matrix: variances on the diagonal."),
  ("df = pd.DataFrame({\"a\": [1.0, 2, 3, 4], \"b\": [2.0, 4, 5, 9], \"c\": [4.0, 3, 2, 2]})\ndf.corr().round(2)", "pandas: every pair of columns at once."),
  ("df = pd.DataFrame({\"a\": [1.0, 2, 3, 4], \"b\": [2.0, 4, 5, 9]})\ndf[\"a\"].corr(df[\"b\"])", "pandas: the correlation of two columns."),
  ("c = np.corrcoef(np.random.default_rng(1).normal(size=(4, 50)))\niu = np.triu_indices(4, 1)\nc[iu].round(2)", "Each pair once: the cells above the diagonal."),
  ("a = np.array([[1, 2], [3, 4]])\nv = np.array([10, 1])\na @ v, a @ a", "@ multiplies a matrix by a vector or another matrix."),
  ("X = np.column_stack([np.ones(3), [1.0, 2, 3]])\nX", "column_stack puts arrays side by side as columns."),
  ("X = np.column_stack([np.ones(4), [1.0, 2, 3, 4]])\ny = np.array([3.0, 5, 7, 9])\nnp.linalg.lstsq(X, y, rcond=None)[0]", "Least squares: intercept and slope."),
  ("X = np.column_stack([np.ones(4), [1.0, 2, 3, 4]])\ny = np.array([3.0, 5, 7, 9])\nnp.linalg.solve(X.T @ X, X.T @ y)", "The same answer from the normal equations."),
  ("y = np.array([3.0, 5, 7, 10])\nfit = np.array([3.0, 5, 7, 9])\n1 - ((y - fit) ** 2).sum() / ((y - y.mean()) ** 2).sum()", "R squared: the share of the variation the fit explains."),
  ("C = np.array([[1.0, 0.5], [0.5, 1.0]])\nL = np.linalg.cholesky(C)\nL, L @ L.T", "The Cholesky factor of a correlation matrix."),
  ("z = np.random.default_rng(1).standard_normal((5000, 2)) @ np.linalg.cholesky([[1, 0.7], [0.7, 1]]).T\nnp.corrcoef(z.T)[0, 1]", "Correlated normal draws."),
  ("np.linalg.inv(np.array([[2.0, 0], [0, 4]])), np.linalg.det(np.array([[2.0, 1], [1, 3]]))", "A matrix's inverse and determinant."),
 ]),
]
for _s in REFERENCE:
    if _s["id"] == "sim":
        _s["items"] += [
            ("rng = np.random.default_rng(1)\nrng.choice(3, 8, p=[0.6, 0.3, 0.1])", "Picks with their own chances: p= must add up to 1."),
            ("rng = np.random.default_rng(1)\nrng.choice([\"a\", \"b\", \"c\", \"d\"], 3, replace=False)", "Picks without repeats."),
            ("rng = np.random.default_rng(1)\nrng.exponential(1000, 4).round(), rng.normal(50, 10, 3).round(1)", "Exponential sizes and normal values."),
            ("rng = np.random.default_rng(1)\nrng.binomial(100, 0.02, 5), rng.negative_binomial(3, 0.2, 5)", "Binomial counts (deaths out of lives) and negative binomial counts (bunched claims)."),
            ("rng = np.random.default_rng(1)\nrng.gamma(2.0, 500.0, 3).round(), rng.uniform(0, 1, 3).round(3)", "Gamma sizes and plain uniform numbers."),
            ("rng = np.random.default_rng(1)\nrng.standard_normal((2, 3)).round(2)", "A table of standard normals."),
            ("rng = np.random.default_rng(1)\nv = np.arange(6)\nrng.permutation(v), rng.permuted(np.tile(v, (2, 1)), axis=1)", "A shuffled copy, and every row shuffled on its own."),
            ("a = np.random.default_rng(7).random(3)\nb = np.random.default_rng(7).random(3)\n(a == b).all()", "Same seed, same numbers: why the tasks give you one."),
            ("rng = np.random.default_rng(1)\nfirst = rng.random(2)\nsecond = rng.random(2)\nfirst, second", "One generator keeps going: the order of your draws matters."),
            ("x = np.random.default_rng(1).lognormal(10, 1, 10000)\nnp.quantile(x, [0.5, 0.99, 0.995])", "np.quantile takes fractions; np.percentile takes percents."),
            ("x = np.random.default_rng(1).lognormal(10, 1, 10000)\nv = np.quantile(x, 0.99)\nx[x > v].mean()", "Tail value at risk: the average of the years beyond the VaR."),
            ("counts = np.array([2, 0, 3])\nsizes = np.array([5.0, 6, 1, 1, 1])\nnp.bincount(np.repeat(np.arange(3), counts), weights=sizes, minlength=3)", "Add up each simulation's claims with repeat and bincount."),
            ("cash = np.array([[5, -1, 3], [4, 6, 8]])\ncash.min(axis=1), (cash.min(axis=1) < 0).mean()", "Each simulation's worst point, and the share that ever go below 0."),
        ]

# Stage 4 top-up: each practice task that brings in something new (raise, dict comprehensions, JSON,
# writing a file, comparing pairs of numbers for ages, re.sub and fullmatch, dates written out in words)
# now opens with an example of it, like the first task in each group.
LESSONS.update({
"raisefn": [
 step("Raising your own error",
  "<p>So far errors came from Python. Your own function can raise one too: <code>raise ValueError(\"...\")</code> stops the function there and hands the problem to whoever called it. The caller decides what to do, usually with <code>try</code>/<code>except</code>.</p><p>That's better than giving back a made-up number like 0, which looks like a real answer.</p>",
  "def cover_ok(cover):\n    if cover <= 0:\n        raise ValueError(\"cover must be above zero\")\n    return cover\n\nprint(cover_ok(250000))\ntry:\n    cover_ok(0)\nexcept ValueError as e:\n    print(\"refused:\", e)\n",
  "<p>Write <code>check_age(a)</code>: it gives back <code>a</code>, but raises a ValueError when <code>a</code> is under 18. Then make <code>n_young</code>: how many of today's <code>age</code> it refuses, counted with try/except.</p>",
  "check_age(30) == 30 and n_young == sum(1 for a in age if a < 18)",
  "def check_age(a):\n    if a < 18:\n        raise ValueError(\"too young\")\n    return a\n\nn_young = 0\nfor a in age:\n    try:\n        check_age(a)\n    except ValueError:\n        n_young += 1"),
],
"dictcomp": [
 step("A dict in one line",
  "<p>A comprehension can build a dict as well as a list: curly brackets, and <code>key: value</code> in front of the <code>for</code>. With <code>zip</code> it pairs two lists up. An <code>if</code> at the end keeps only some.</p>",
  "first = {p: m for p, m in zip(policy_ids[:3], premiums[:3])}\nprint(first)\n{p: round(m * 12) for p, m in zip(policy_ids[:8], premiums[:8]) if m > 1000}\n",
  "<p>Make <code>small</code>: every policy paying under R200 a month, to its monthly premium.</p>",
  "small == {p: m for p, m in zip(policy_ids, premiums) if m < 200}",
  "small = {p: m for p, m in zip(policy_ids, premiums) if m < 200}"),
],
"jsonread": [
 step("JSON: lists and dicts in a file",
  "<p>A <code>.json</code> file holds lists, dicts, text and numbers written the way Python writes them. <code>json.load(f)</code> reads the whole file back into Python. Reach inside with square brackets, one level at a time.</p>",
  "import json\nwith open(\"claims.json\") as f:\n    claims = json.load(f)\nprint(len(claims), \"claims\")\nprint(claims[0])\nclaims[0][\"status\"], claims[0][\"amounts\"][\"claimed\"]\n",
  "<p>Make <code>claimed_total</code>: the total claimed (not paid) across every claim in the file.</p>",
  "abs(claimed_total - sum(c['amounts']['claimed'] for c in __import__('json').load(open('claims.json')))) < 0.01",
  "import json\nwith open(\"claims.json\") as f:\n    claims = json.load(f)\nclaimed_total = sum(c[\"amounts\"][\"claimed\"] for c in claims)"),
],
"writecsv": [
 step("Writing a file",
  "<p><code>open(name, \"w\")</code> opens a file for writing (and empties it first). <code>f.write(text)</code> adds text exactly as given, so each line needs its own <code>\\n</code> at the end. Reading it back is the easiest check.</p>",
  "with open(\"test.txt\", \"w\") as f:\n    f.write(\"region,policies\\n\")\n    f.write(f\"Gauteng,{3}\\n\")\nprint(open(\"test.txt\").read())\n",
  "<p>Write <code>regions.txt</code>: each region in today's <code>region</code> once, in alphabetical order, one per line.</p>",
  "open('regions.txt').read().strip().splitlines() == sorted(set(region))",
  "with open(\"regions.txt\", \"w\") as f:\n    for r in sorted(set(region)):\n        f.write(r + \"\\n\")"),
],
"agecalc": [
 step("Has the birthday come yet?",
  "<p>Pairs (tuples) compare item by item: <code>(3, 14) &lt; (3, 20)</code> is True because the first items tie and 14 is less than 20. So <code>(v.month, v.day) &lt; (b.month, b.day)</code> asks whether the valuation date comes before this year's birthday.</p><p>And True counts as 1 when you subtract it, which takes care of the \"less one\".</p>",
  "from datetime import date\nv = date.fromisoformat(valuation_date)\nb = date.fromisoformat(dob[0])\nprint(v, b)\nprint((v.month, v.day) < (b.month, b.day))\nv.year - b.year\n",
  "<p>Make <code>age0</code>: the first member's age last birthday on <code>valuation_date</code>.</p>",
  "age0 == (lambda v, b: v.year - b.year - ((v.month, v.day) < (b.month, b.day)))(__import__('datetime').date.fromisoformat(valuation_date), __import__('datetime').date.fromisoformat(dob[0]))",
  "from datetime import date\nv = date.fromisoformat(valuation_date)\nb = date.fromisoformat(dob[0])\nage0 = v.year - b.year - ((v.month, v.day) < (b.month, b.day))"),
],
"statement": [
 step("Dates written out",
  "<p><code>d.strftime(...)</code> writes a date the way you ask: <code>%d</code> is the day with a leading zero, <code>%B</code> the full month name, <code>%b</code> the short one, <code>%Y</code> the year.</p>",
  "from datetime import date\nd = date.fromisoformat(due_dates[0])\nprint(d.strftime(\"%d %B %Y\"))\nprint(d.strftime(\"%d %b\"))\n",
  "<p>Make <code>due0</code>: the first client's due date written like <code>02 April 2026</code>.</p>",
  "due0 == __import__('datetime').date.fromisoformat(due_dates[0]).strftime('%d %B %Y')",
  "from datetime import date\ndue0 = date.fromisoformat(due_dates[0]).strftime(\"%d %B %Y\")"),
],
"regexphone": [
 step("Replacing, and matching the whole text",
  "<p><code>re.sub(pattern, new, text)</code> swaps every match for <code>new</code>; square brackets match any one of the characters inside. <code>re.fullmatch</code> only matches when the whole text fits the pattern, where <code>re.search</code> is happy with a piece of it.</p>",
  "import re\nprint(re.sub(r\"[ ()-]\", \"\", \"(082) 123-4567\"))\nprint(bool(re.fullmatch(r\"0\\d{9}\", \"0821234567\")), bool(re.fullmatch(r\"0\\d{9}\", \"08212345678\")))\nprint(bool(re.search(r\"0\\d{9}\", \"08212345678\")))\n",
  "<p>Make <code>stripped</code>: the first 10 <code>phones</code> with their spaces, dashes and brackets taken out (a list).</p>",
  "stripped == [__import__('re').sub(r'[\\s\\-()]', '', p) for p in phones[:10]]",
  "import re\nstripped = [re.sub(r\"[\\s\\-()]\", \"\", p) for p in phones[:10]]"),
],
})
