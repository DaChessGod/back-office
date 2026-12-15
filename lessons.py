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
  "def band(age):\n    if age < 40:\n        return \"under 40\"\n    return \"40 or older\"\n\n[band(a) for a in ages[:6]]\n",
  "<p>Write <code>rate_for(age)</code>: 1.2 for anyone under 40, otherwise 2.5.</p>",
  "rate_for(39) == 1.2 and rate_for(40) == 2.5 and rate_for(70) == 2.5",
  "def rate_for(age):\n    if age < 40:\n        return 1.2\n    return 2.5"),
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
  "<p>The starter is a loop with gaps. You can fill those in, but try writing it with masks instead.</p>",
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
  "<p>The desk wants <code>premium_by_region</code> (step 3 with <code>.sum()</code>) and <code>top_region</code>, the name of the biggest one.</p>",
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
"brokers": [
 step("Dictionaries",
  "<p>A <b>dictionary</b> maps keys to values: <code>{\"Botha\": 1200.0, \"Naidoo\": 800.0}</code>. Read one with <code>d[key]</code>, and set or replace one with <code>d[key] = value</code>.</p>"
  "<p><code>d.get(key, 0)</code> is like <code>d[key]</code>, but gives 0 instead of an error when the key isn't there yet. That's what makes running totals easy.</p>",
  "d = {}\nfor b in broker[:6]:\n    d[b] = d.get(b, 0) + 1\nprint(broker[:6])\nd\n",
  "<p>Count how many sales each broker made today, into a dictionary called <code>sales</code>.</p>",
  "sales == {b: broker.count(b) for b in set(broker)}",
  "sales = {}\nfor b in broker:\n    sales[b] = sales.get(b, 0) + 1"),
 step("Biggest value, by key",
  "<p><code>max(d)</code> on its own compares the <i>keys</i> (alphabetically, for names). To compare the values, tell it how to score each key: <code>max(d, key=d.get)</code>.</p>",
  "d = {\"Botha\": 3, \"Naidoo\": 7, \"Smith\": 5}\nmax(d), max(d, key=d.get)\n"),
],
"doublepay": [
 step("Sets",
  "<p>A <b>set</b> is a bag of values with no repeats and no order. <code>s.add(x)</code> puts a value in, and <code>x in s</code> asks if it's there, fast however big the set gets.</p>",
  "s = set()\nfor r in refs[:5]:\n    s.add(r)\ns.add(refs[0])\nprint(len(s))\nrefs[0] in s, \"P99999\" in s\n",
  "<p>How many <i>different</i> policies paid today? Put the answer in <code>n_policies</code>.</p>",
  "n_policies == len(set(refs))",
  "n_policies = len(set(refs))"),
 step("Seen it before?",
  "<p>The trick for repeats: check first, then add. If the reference is already in <code>seen</code> when it arrives, this payment is a repeat.</p>",
  "seen = set()\nrepeats = 0\nfor r in refs:\n    if r in seen:\n        repeats = repeats + 1\n    seen.add(r)\nrepeats\n"),
],
"streaks": [
 step("Strings are sequences",
  "<p>A string is a sequence of characters: <code>h[0]</code> is its first letter and <code>len(h)</code> its length. You can ask <code>\"M\" in h</code>, and <code>h.count(\"M\")</code> counts them.</p>",
  "h = history[0]\nprint(h)\nh[0], len(h), \"M\" in h, h.count(\"M\")\n",
  "<p>How many policies missed exactly one month in the whole year? Put it in <code>n_once</code>.</p>",
  "n_once == len([h for h in history if h.count(\"M\") == 1])",
  "n_once = 0\nfor h in history:\n    if h.count(\"M\") == 1:\n        n_once = n_once + 1"),
 step("Splitting text into pieces",
  "<p><code>.split()</code> cuts a string at spaces and drops the empty bits. <code>.replace(a, b)</code> swaps every <code>a</code> for <code>b</code>. Together they can pull the runs of one letter out of a string.</p>",
  "h = \"PPMMPPPMMMPM\"\nruns = h.replace(\"P\", \" \").split()\nruns, [len(r) for r in runs]\n"),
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
 step("Loops",
  "<p>A <code>for</code> loop runs the same lines once for every item. Inside the loop, <code>p</code> is the current premium.</p>"
  "<p>The <code>if</code> line only lets some items through. Indentation (four spaces) is how Python knows which lines belong to the loop.</p>",
  "count = 0\nfor p in premiums:\n    if p > 10_000:\n        count = count + 1\ncount\n",
  "<p>Write a loop that adds up only the premiums over R10 000, into <code>big_total</code>. Start it at 0 like <code>count</code> above.</p>",
  "abs(big_total - sum(p for p in premiums if p > 10_000)) < 0.01",
  "big_total = 0\nfor p in premiums:\n    if p > 10_000:\n        big_total = big_total + p"),
 step("How the office works",
  "<p>Pick a task on the left. Write a script that sets what the task asks for, and press <b>Test</b>. A correct script goes onto the floor and earns its fee every day of the shift, minus a wage for every tick it takes.</p>"
  "<p>Get <b>any 3</b> stage 1 tasks working and the stage boss opens; beat it to open stage 2, with numpy. Billing is the easiest start: its script already works. Tasks marked <b>harder</b> are optional: they stretch you further and pay more.</p>",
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
"pandas": {"desk": "agents", "steps": [
 step("DataFrames",
  "<p>pandas gives you the <b>DataFrame</b>: a table with named columns, like a sheet in Excel. "
  "<code>.head()</code> shows the first rows, <code>.shape</code> gives rows and columns.</p>"
  "<p>One column, <code>sales[\"premium\"]</code>, is a <b>Series</b>: a labelled array with the same maths as numpy.</p>",
  "print(sales.shape)\nsales.head()\n",
  "<p>Put the total premium of all sales in <code>all_premium</code>.</p>",
  "abs(all_premium - sales['premium'].sum()) < 0.01",
  "all_premium = sales[\"premium\"].sum()"),
 step("Picking rows",
  "<p>Masks work on DataFrames too: <code>sales[mask]</code> keeps the rows where the mask is True. Build the mask from a column, exactly like with numpy.</p>",
  "life = sales[sales[\"product\"] == \"Life\"]\nprint(len(life))\nlife.head()\n",
  "<p>Put the total premium from Funeral sales in <code>funeral</code>.</p>",
  "abs(funeral - sales.loc[sales['product'] == 'Funeral', 'premium'].sum()) < 0.01",
  "funeral = sales[sales[\"product\"] == \"Funeral\"][\"premium\"].sum()"),
 step("groupby",
  "<p><code>groupby</code> splits the rows into groups, then works something out for each group. "
  "Read <code>sales.groupby(\"product\")[\"premium\"].mean()</code> as: split by product, take the premium column, average each group.</p>",
  "sales.groupby(\"product\")[\"premium\"].mean()\n",
  "<p>Make <code>biggest_sale</code>: the largest single premium for each product. <code>.max()</code> works on groups too.</p>",
  "biggest_sale.sort_index().tolist() == sales.groupby('product')['premium'].max().sort_index().tolist()",
  "biggest_sale = sales.groupby(\"product\")[\"premium\"].max()"),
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
  "<p>Stage 5's main tasks: a class for products, an object that simulates cash day by day, a chart for the office wall, and tests that catch a colleague's bugs. Product launch is a harder optional one. "
  "Get three working, then beat the boss to open Simulation. Ticks still count, but here the point is tidy, trustworthy code.</p>",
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
  "<p>The tasks here simulate thousands of possible years and ask how bad a bad one gets. Get <b>two</b> working to open the last boss, then beat it for the corner office. The Capital model is a harder optional one.</p>",
  "np.random.default_rng(seed).integers(1, 7, 10)\n"),
]},
}
