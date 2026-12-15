"""Writes desks.json: the desks, the shop and the economy. Edit here, not in the JSON."""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"))
from solutions import FAST, PLAIN, FIXED
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lessons import LESSONS, INTROS
import engine

D = []
def desk(id, name, rate, teaches, brief, inbox, produce, starter, hint):
    d = dict(id=id, name=name, rate=rate, teaches=teaches, brief=brief, inbox=inbox,
             produce=produce, starter=starter, hint=hint, solution=FAST[id])
    if id in PLAIN:
        d["plain"] = PLAIN[id]
    D.append(d)

desk("billing", "Billing", 0.5, "Lists, loops, then numpy's sum",
 "<p>Every morning the bank sends over the premiums it collected yesterday, one number per policy. Add them up so the books balance.</p>"
 "<p>Your starter script already works: it walks the list one premium at a time. Start a shift and watch it earn. Then notice what each tick costs you in wages.</p>",
 [["premiums", "a plain Python list of today's premiums, in rand"]],
 [["total", "the sum of every premium"]],
 "# premiums is a list of numbers, one per policy.\ntotal = 0\nfor p in premiums:\n    total = total + p\n",
 "<p>A <code>for</code> loop costs a tick per line per policy. Python's own <code>sum(premiums)</code> is shorter, but the office still charges it one tick per item, because it walks the list too.</p>"
 "<p>Once numpy opens at stage 2, <code>np.sum(premiums)</code> hands the whole list to fast C code in one go: one line, one tick.</p>")

desk("underwriting", "New business", 1.0, "Boolean masks: & | ~",
 "<p>Applications come in all day. Accept or decline each one using the house rules:</p>"
 "<ul><li>Decline anyone older than 65.</li><li>Decline smokers asking for more than R2 million.</li><li>Decline anyone asking for more than R8 million.</li><li>Accept everyone else.</li></ul>"
 "<p>Accepting a bad risk costs the company, so a wrong answer earns a fine instead of a fee.</p>",
 [["age", "numpy array of ages"], ["smoker", "numpy array of True/False"], ["sum_assured", "numpy array of cover asked for, in rand"]],
 [["accept", "one True/False per application, in the same order"]],
 "# One True/False per application, in the same order.\naccept = []\nfor i in range(len(age)):\n    ok = True\n    # decline if older than 65\n    # decline smokers asking for more than R2 million\n    # decline anyone asking for more than R8 million\n    accept.append(ok)\n",
 "<p>Comparing a whole array gives a whole array of True/False: <code>age &gt; 65</code> is a <em>mask</em>, one answer per applicant, in one tick.</p>"
 "<p>Combine masks with <code>&amp;</code> (and), <code>|</code> (or) and <code>~</code> (not). Wrap each comparison in brackets, because <code>&amp;</code> binds tighter than <code>&gt;</code>: <code>smoker &amp; (sum_assured &gt; 2_000_000)</code>.</p>")

desk("claims", "Claims", 2.0, "Masks as filters: arr[mask]",
 "<p>Claims arrive with the policy they're made on. Pay a claim only if both are true:</p>"
 "<ul><li>the policy has been in force for at least 6 months, and</li><li>the amount claimed isn't more than the sum assured.</li></ul>"
 "<p>Then work out how much money goes out today.</p>",
 [["claim_amount", "numpy array: what each claimant asks for"], ["sum_assured", "numpy array: the cover on that policy"], ["months_in_force", "numpy array: how long the policy has run"]],
 [["pay", "one True/False per claim"], ["total_paid", "the total of the claims you pay"]],
 "pay = []\ntotal_paid = 0\nfor i in range(len(claim_amount)):\n    ok = ...   # in force 6+ months and not claiming more than the cover\n    pay.append(ok)\n    if ok:\n        total_paid = total_paid + claim_amount[i]\n",
 "<p>Build <code>pay</code> as a mask from two comparisons joined with <code>&amp;</code>.</p>"
 "<p>A mask can also <em>filter</em>: <code>claim_amount[pay]</code> keeps only the claims where <code>pay</code> is True. Add <code>.sum()</code> on the end.</p>")

desk("valuation", "Valuation", 0.8, "Lookup by index: qx[age]",
 "<p>The actuaries want next year's expected death claims for the in-force book: for each policy, the chance the life dies this year times the sum assured, all added up.</p>"
 "<p><code>qx</code> is the mortality table: <code>qx[40]</code> is the chance a 40-year-old dies within a year.</p>",
 [["age", "numpy array of ages"], ["sum_assured", "numpy array of cover"], ["qx", "numpy array, 121 entries, indexed by age 0 to 120"]],
 [["expected_claims", "the sum over policies of qx at their age times sum assured"]],
 "# qx[a] is the chance someone aged a dies this year.\nexpected_claims = 0\nfor i in range(len(age)):\n    expected_claims = expected_claims + ...\n",
 "<p>You can index an array with another array. <code>qx[age]</code> looks up every policy's rate at once and gives back an array as long as <code>age</code>. That's the numpy version of a lookup table.</p>"
 "<p>Then it's arrays times arrays, and <code>.sum()</code>.</p>")

desk("quotes", "Quotes", 4.0, "Broadcasting: age[:, None] + np.arange(10)",
 "<p>Brokers want a 10-year term quote for each applicant, and pricing starts with the chance they survive the whole 10 years:</p>"
 "<p><code>p10 = (1 - qx[age]) &times; (1 - qx[age+1]) &times; &hellip; &times; (1 - qx[age+9])</code></p>",
 [["age", "numpy array of applicant ages"], ["qx", "the mortality table, indexed by age"]],
 [["p10", "one survival probability per applicant"]],
 "# p10[i] = chance applicant i survives the next 10 years\np10 = []\nfor a in age:\n    p = 1.0\n    for k in range(10):\n        p = p * ...\n    p10.append(p)\n",
 "<p>Make a grid: one row per applicant, one column per year. <code>age[:, None]</code> turns ages into a column, <code>np.arange(10)</code> is a row of 0 to 9, and adding them <em>broadcasts</em> into a table of every age each applicant passes through.</p>"
 "<p>Look the grid up in <code>qx</code>, take <code>1 - </code> that, and multiply along each row with <code>.prod(axis=1)</code>.</p>")

desk("reports", "Regional report", 1.0, "DataFrames and groupby",
 "<p>Head office wants today's premium income split by region, and which region brought in the most.</p>"
 "<p>This inbox is a pandas <b>DataFrame</b>, a table with named columns. Try <code>policies.head()</code> and <code>policies.dtypes</code> in the scratchpad first; it's free.</p>",
 [["policies", "DataFrame: policy_id, region, age, smoker, premium, sum_assured"]],
 [["premium_by_region", "total premium per region (a Series, or a dict)"], ["top_region", "the name of the region with the most premium"]],
 "# policies is a DataFrame. Look at it in the scratchpad first.\npremium_by_region = ...\ntop_region = ...\n",
 "<p><code>policies.groupby(\"region\")[\"premium\"].sum()</code> reads as: split the rows by region, take the premium column, add up each group. You get a Series with one total per region.</p>"
 "<p>A Series knows where its biggest value is: <code>.idxmax()</code>.</p>")

desk("experience", "Experience study", 1.5, "merge, new columns and A/E",
 "<p>Every quarter the actuaries compare deaths that actually happened with the deaths the table expected: the <b>A/E ratio</b>.</p>"
 "<ul><li>Expected deaths for a policy = its exposure (fraction of a year observed) times qx at its age.</li><li>Group by 10-year age band: 20, 30, 40, &hellip; (that's <code>age // 10 * 10</code>).</li><li>A/E for a band = actual deaths over expected deaths.</li></ul>",
 [["policies", "DataFrame: policy_id, age, exposure, died (0 or 1)"], ["table", "DataFrame: age, qx"]],
 [["ae", "A/E per age band (a Series indexed by band)"], ["overall_ae", "A/E for the whole book"]],
 "# Bring qx onto each policy, work out expected deaths, then group.\nae = ...\noverall_ae = ...\n",
 "<p><code>df = policies.merge(table, on=\"age\")</code> brings each policy's qx across, like a VLOOKUP. New columns are just assignments: <code>df[\"expected\"] = df[\"exposure\"] * df[\"qx\"]</code>.</p>"
 "<p>Add a band column the same way, then <code>df.groupby(\"band\")[[\"died\", \"expected\"]].sum()</code> and divide one column by the other.</p>")

desk("cleanup", "Data clean-up", 5.0, "Cleaning: duplicates, missing values, .str",
 "<p>A broker sends a spreadsheet that's a mess:</p>"
 "<ul><li>some rows appear twice;</li><li>some birth dates are missing (empty or None): drop those rows;</li><li>dates come as 1980-04-17 or 17/04/1980;</li><li>sums assured come as <code>R1 250 000</code> or <code>1250000.0</code>;</li><li>smoker is written Y, yes, Yes, YES, N, no and so on.</li></ul>",
 [["raw", "DataFrame of text: policy_id, birth_date, sum_assured, smoker"]],
 [["n_clean", "rows left after dropping duplicates and missing birth dates"], ["smoker_sa", "total sum assured of the smokers left"], ["mean_birth_year", "average birth year of the rows left"]],
 "# Have a look first: raw.head(20) and raw.sample(10) in the scratchpad.\nn_clean = ...\nsmoker_sa = ...\nmean_birth_year = ...\n",
 "<p><code>raw.drop_duplicates()</code> drops repeated rows. To drop missing dates, keep rows where <code>df[\"birth_date\"].fillna(\"\") != \"\"</code>.</p>"
 "<p>Text columns have a <code>.str</code> toolkit that works on every row at once: <code>.str.replace(\"R\", \"\")</code>, <code>.str.upper()</code>, <code>.str.startswith(\"Y\")</code>. <code>.astype(float)</code> turns cleaned text into numbers. For the year, <code>.str.extract(r\"(\\d{4})\")</code> pulls out the first four digits in a row.</p>")

desk("risk", "Risk", 10.0, "Seeded Monte Carlo in 2D arrays",
 "<p>The regulator wants to know how bad a really bad year could be. Simulate <code>sims</code> possible years for the book: in each one, every life dies with probability <code>qx[age]</code>.</p>"
 "<p>To match the regulator's numbers, draw exactly like this: <code>rng = np.random.default_rng(seed)</code>, then <code>rng.random((sims, len(age))) &lt; qx[age]</code>, one row per simulated year.</p>"
 "<p>Report the total claims in each year, and the 1-in-200 year: the 99.5th percentile of those totals.</p>",
 [["age", "numpy array of ages"], ["sum_assured", "numpy array of cover"], ["qx", "the mortality table"], ["seed", "today's random seed"], ["sims", "how many years to simulate"]],
 [["claims", "total claims in each simulated year (one number per year)"], ["var995", "the 99.5th percentile of claims"]],
 "rng = np.random.default_rng(seed)\ndied = rng.random((sims, len(age))) < qx[age]   # True where a life dies in that year\nclaims = ...      # total claims in each simulated year\nvar995 = ...      # the 99.5th percentile of claims\n",
 "<p><code>died</code> is a table of True/False with one row per year and one column per life. Multiplying by <code>sum_assured</code> broadcasts the cover across every row, and <code>.sum(axis=1)</code> adds along each row.</p>"
 "<p><code>np.quantile(claims, 0.995)</code> gives the 1-in-200 year.</p>")


desk("overdue", "Arrears", 0.3, "Counting with if, and keeping a running max",
 "<p>Collections wants to know who's behind on payments. Each number is how many days late a policy's premium is (0 means paid on time).</p>"
 "<ul><li>Count the policies more than 30 days late.</li><li>Find the worst case: the most days any policy is late.</li></ul>",
 [["days_late", "a plain Python list of whole numbers, one per policy"]],
 [["n_overdue", "how many policies are more than 30 days late"], ["worst", "the largest number of days late"]],
 "n_overdue = 0\nworst = 0\nfor d in days_late:\n    # count d if it's more than 30\n    # keep worst as the biggest d seen so far\n    ...\n",
 "<p>Inside the loop you need two <code>if</code> lines: one that adds 1 to <code>n_overdue</code>, and one that replaces <code>worst</code> when <code>d</code> is bigger.</p>"
 "<p><code>max(days_late)</code> also works for the worst case. In stage 2, <code>(d &gt; 30).sum()</code> counts in one tick.</p>")

desk("biggest", "Big policies", 0.3, "Positions in a list: range(len(...)) and .index",
 "<p>Head office wants to phone the policyholder paying the biggest premium today. Find the premium, and its position in the list so the call centre can look it up.</p>"
 "<p>Positions count from 0: the first premium is at position 0.</p>",
 [["premiums", "a plain Python list of today's premiums"]],
 [["top_premium", "the biggest premium"], ["top_index", "its position in the list, counting from 0"]],
 "top_premium = premiums[0]\ntop_index = 0\nfor i in range(len(premiums)):\n    # if premiums[i] beats top_premium, remember it and i\n    ...\n",
 "<p><code>for i in range(len(premiums))</code> walks the positions 0, 1, 2, and so on, and <code>premiums[i]</code> is the premium at each one.</p>"
 "<p>Shortcut: <code>max(premiums)</code> gives the value, and a list's <code>.index(value)</code> tells you where it first appears.</p>")

desk("commission", "Broker commission", 0.6, "if / else inside a loop",
 "<p>Brokers earn commission on each premium they bring in:</p>"
 "<ul><li>10% of the first R5 000 of the premium, and</li><li>5% of whatever is above R5 000.</li></ul>"
 "<p>So a R2 000 premium earns R200, and a R9 000 premium earns R500 + R200 = R700. Work out the total commission for today.</p>",
 [["premiums", "a plain Python list of today's premiums"]],
 [["commission", "total commission on all premiums"]],
 "commission = 0\nfor p in premiums:\n    if p <= 5000:\n        commission = commission + ...\n    else:\n        commission = commission + ...\n",
 "<p>Under R5 000 it's just <code>0.10 * p</code>. Above it, the first R5 000 always earns R500, plus <code>0.05 * (p - 5000)</code>.</p>"
 "<p>With numpy later: <code>np.minimum(a, 5000)</code> and <code>np.maximum(a - 5000, 0)</code> split every premium at once.</p>")

desk("indexation", "Annual increase", 0.8, "Choosing per item: np.where",
 "<p>Every year premiums go up. The rule this year:</p>"
 "<ul><li>policyholders under 60 go up 6%;</li><li>everyone 60 or older goes up 3%.</li></ul>"
 "<p>Work out each new premium, and how much extra income the increase brings in altogether.</p>",
 [["age", "numpy array of ages"], ["premium", "numpy array of current premiums"]],
 [["new_premium", "each policy's premium after the increase"], ["extra_income", "total of new minus old premiums"]],
 "new_premium = []\nextra_income = 0\nfor i in range(len(age)):\n    ...\n",
 "<p><code>np.where(condition, a, b)</code> picks <code>a</code> where the condition is True and <code>b</code> where it's False, item by item. "
 "So <code>np.where(age &lt; 60, 1.06, 1.03)</code> is everyone's increase factor in one line.</p>")

desk("lapses", "Lapses", 0.6, "Counting and averaging with masks",
 "<p>A policy <b>lapses</b> (stops) once it has 3 or more months of premiums unpaid. Head office wants:</p>"
 "<ul><li>how many policies lapsed,</li><li>the lapse rate: the fraction of all policies that lapsed,</li><li>the monthly premium income lost with them.</li></ul>",
 [["months_unpaid", "numpy array: months of premiums each policy owes"], ["premium", "numpy array of monthly premiums"]],
 [["n_lapsed", "number of lapsed policies"], ["lapse_rate", "lapsed divided by all policies"], ["lost_premium", "total premium of the lapsed policies"]],
 "n_lapsed = ...\nlapse_rate = ...\nlost_premium = ...\n",
 "<p>Make one mask, <code>lapsed = months_unpaid &gt;= 3</code>, and reuse it. <code>.sum()</code> counts Trues, and <code>.mean()</code> gives the fraction that are True.</p>"
 "<p>The lost premium is the filter trick: <code>premium[lapsed].sum()</code>.</p>")

desk("rating", "Pricing", 1.0, "Looking up a rate table by a worked-out index",
 "<p>New business is priced from a rate table: a rate per R1 000 of cover for each age band. "
 "<code>rate_per_1000[3]</code> is the rate for people in their 30s, <code>rate_per_1000[4]</code> for their 40s, and so on.</p>"
 "<p>Premium = rate for their band &times; sum assured / 1000. Work out every applicant's premium and the total.</p>",
 [["age", "numpy array of ages"], ["sum_assured", "numpy array of cover"], ["rate_per_1000", "numpy array of rates, one per decade of age"]],
 [["premium", "each applicant's premium"], ["total_premium", "all premiums added up"]],
 "premium = []\nfor i in range(len(age)):\n    band = ...\n    premium.append(...)\ntotal_premium = ...\n",
 "<p><code>age // 10</code> is the band number for every applicant at once: 47 becomes 4. Then look them all up in one go: <code>rate_per_1000[age // 10]</code>.</p>")

desk("agents", "Sales league", 1.0, "value_counts and groupby again",
 "<p>The sales manager wants two things from today's sales:</p>"
 "<ul><li>how many policies were sold of each product, and</li><li>which agent brought in the most premium in total.</li></ul>",
 [["sales", "DataFrame: sale_id, agent, product, premium"]],
 [["sales_by_product", "number of sales per product (a Series, or a dict)"], ["top_agent", "the agent with the most premium in total"]],
 "sales_by_product = ...\ntop_agent = ...\n",
 "<p><code>sales[\"product\"].value_counts()</code> counts how often each value appears in a column.</p>"
 "<p>For the agent, group by agent, add up premium, then <code>.idxmax()</code>.</p>")

desk("catastrophe", "Claims count", 8.0, "Simulating counts: rng.poisson",
 "<p>Reinsurers want to know how likely a bad year is. The number of claims in a year is random, averaging <code>expected_claims</code>, and actuaries model it with a <b>Poisson</b> distribution.</p>"
 "<p>Simulate <code>sims</code> years with <code>np.random.default_rng(seed).poisson(expected_claims, sims)</code>, exactly like that so your numbers match the reinsurer's. "
 "Then work out the chance that a year has more than <code>threshold</code> claims.</p>",
 [["expected_claims", "the average number of claims a year"], ["threshold", "what counts as a bad year"], ["seed", "today's random seed"], ["sims", "how many years to simulate"]],
 [["counts", "the number of claims in each simulated year"], ["p_over", "the fraction of years with more than threshold claims"]],
 "rng = np.random.default_rng(seed)\ncounts = ...\np_over = ...\n",
 "<p>One call makes all the years: <code>rng.poisson(expected_claims, sims)</code>. Then it's a mask and <code>.mean()</code>.</p>")

# ---- mixed practice: these were the first bosses; now they're harder optional tasks
desk("monthend", "Month-end close", 2.0, "Mixed practice: lists, loops, if and zip together",
 "<p>It's month end, and the finance director wants three numbers before anyone goes home. Two lists arrive, one entry per policy and in the same order: what each policy was billed, and how many days late its payment is.</p>"
 "<ul><li><code>total_billed</code>: everything billed this month.</li><li><code>n_overdue</code>: how many policies are more than 30 days late.</li><li><code>overdue_premium</code>: the total billed on those overdue policies.</li></ul>"
 "<p><code>zip(premiums, days_late)</code> walks both lists side by side.</p>",
 [["premiums", "a list: what each policy was billed"], ["days_late", "a list: days late, same order"]],
 [["total_billed", "the sum of all premiums"], ["n_overdue", "policies more than 30 days late"], ["overdue_premium", "premiums on those overdue policies"]],
 "total_billed = 0\nn_overdue = 0\noverdue_premium = 0\nfor p, d in zip(premiums, days_late):\n    # add p to the total, and handle the overdue ones\n    ...\n",
 "<p>Inside the loop: always add <code>p</code> to <code>total_billed</code>. Then <code>if d &gt; 30:</code> add 1 to <code>n_overdue</code> and <code>p</code> to <code>overdue_premium</code>.</p>"
 "<p>With numpy later, turn both lists into arrays and use the mask <code>d &gt; 30</code> to pick out the premiums.</p>")

desk("renewals", "Renewal run", 4.0, "Mixed practice: masks, np.where and filtering together",
 "<p>The yearly renewal run. For every policy:</p>"
 "<ul><li>Drop it if it has 3 or more months unpaid: it has lapsed and won't renew.</li><li>Otherwise its new premium is 6% higher if the holder is under 60, or 3% higher if 60 or older.</li><li>Smokers pay a further 10% on top of that.</li></ul>"
 "<p>Report how many policies renew and the total of their new premiums.</p>",
 [["age", "numpy array of ages"], ["smoker", "numpy array of True/False"], ["premium", "numpy array of this year's premiums"], ["months_unpaid", "numpy array of months unpaid"]],
 [["n_renewed", "how many policies renew"], ["renewal_premium", "the total of their new premiums"]],
 "keep = ...        # mask: True for policies that renew\nnew = ...         # every policy's new premium\nn_renewed = ...\nrenewal_premium = ...\n",
 "<p>Build the increase with <code>np.where(age &lt; 60, 1.06, 1.03)</code> and the smoker loading with <code>np.where(smoker, 1.10, 1.0)</code>; multiply them into <code>premium</code>.</p>"
 "<p>Then filter: <code>new[keep].sum()</code>, and <code>keep.sum()</code> counts the renewals.</p>")

desk("fullval", "Five-year valuation", 4.0, "Mixed practice: lookups, broadcasting and cumprod together",
 "<p>The actuaries want expected death claims for each of the next five years, not just one. A life can only die in year 2 if it survived year 1, so each year's expected claim is:</p>"
 "<p>chance of being alive at the start of year t &times; <code>qx</code> at age + t &times; sum assured</p>"
 "<p>Year 0 starts with everyone alive. Add up over policies to get <code>by_year</code>, five numbers, and their <code>total</code>.</p>",
 [["age", "numpy array of ages"], ["sum_assured", "numpy array of cover"], ["qx", "the mortality table, indexed by age"]],
 [["by_year", "5 numbers: expected claims in years 0 to 4"], ["total", "their sum"]],
 "q = ...        # one row per policy, one column per year: qx at age + t\nalive = ...    # chance each life is alive at the start of each year\nby_year = ...\ntotal = ...\n",
 "<p><code>q = qx[age[:, None] + np.arange(5)]</code> is the table of rates. Survival to the end of each year is <code>np.cumprod(1 - q, axis=1)</code>; to get survival to the <i>start</i> of each year, divide that by <code>(1 - q)</code>.</p>"
 "<p>Then <code>(alive * q * sum_assured[:, None]).sum(axis=0)</code> adds down the policies, leaving one number per year.</p>")

desk("boardpack", "Board pack", 4.0, "Mixed practice: merge, groupby and ratios together",
 "<p>The board wants a loss ratio for each region: claims paid divided by premium collected. Premiums live in <code>policies</code>, claims in <code>claims</code>, and the only link between them is <code>policy_id</code>.</p>"
 "<p>Report <code>loss_ratio</code> as a Series by region, and the region with the worst (highest) one.</p>",
 [["policies", "DataFrame: policy_id, region, premium"], ["claims", "DataFrame: claim_id, policy_id, amount"]],
 [["loss_ratio", "Series: claims / premium, one per region"], ["worst_region", "the region with the highest loss ratio"]],
 "df = ...        # claims with each policy's region attached\npaid = ...      # claims by region\nprem = ...      # premium by region\nloss_ratio = ...\nworst_region = ...\n",
 "<p><code>claims.merge(policies, on=\"policy_id\")</code> gives every claim its region. Group that by region for claims paid, and group <code>policies</code> by region for premium.</p>"
 "<p>Dividing one Series by another lines them up by label, so <code>paid / prem</code> just works. Then <code>.idxmax()</code>.</p>")

# ---- stage 5: classes, charts and tests
desk("products", "Product range", 1.5, "Classes and dataclasses",
 "<p>The pricing team wants products to be proper objects rather than loose numbers. Write a class <code>Product</code> with a <code>name</code> and a <code>rate</code> (rand per R1 000 of cover), and a method <code>premium(sum_assured)</code> that returns <code>rate &times; sum_assured / 1000</code>.</p>"
 "<p>Then build <code>products</code>, a dict from each name in <code>rates</code> to its <code>Product</code>, and use it to work out the total premium on today's sales.</p>",
 [["rates", "dict: product name to rate per R1 000"], ["sale_product", "numpy array: which product each sale is"], ["sale_sa", "numpy array: each sale's sum assured"]],
 [["Product", "your class"], ["products", "dict: name to Product"], ["total_premium", "total premium on today's sales"]],
 "from dataclasses import dataclass\n\n@dataclass\nclass Product:\n    name: str\n    rate: float\n\n    def premium(self, sum_assured):\n        ...\n\nproducts = ...\ntotal_premium = ...\n",
 "<p>A dict comprehension builds the products: <code>{name: Product(name, rate) for name, rate in rates.items()}</code>.</p>"
 "<p>A loop over the sales calling <code>products[name].premium(sa)</code> works. For gold, look up every sale's rate at once with <code>pd.Series(rates)[sale_product].values</code>.</p>")

desk("office", "Cash forecast", 1.0, "Objects that change: methods and self",
 "<p>Finance wants a little simulator of the company's cash. Write a class <code>Office</code>:</p>"
 "<ul><li><code>Office(cash)</code> starts with that much cash and an empty <code>history</code> list.</li>"
 "<li><code>step(income, claims)</code> adds the day's income, takes off its claims, appends the new cash to <code>history</code>, and returns it.</li></ul>"
 "<p>Then run <code>office = Office(start_cash)</code> through all the days and report the final cash and the lowest it ever got.</p>",
 [["start_cash", "cash at the start, in rand"], ["daily_income", "numpy array: income each day"], ["daily_claims", "numpy array: claims paid each day"]],
 [["Office", "your class"], ["final_cash", "cash after the last day"], ["lowest", "the lowest cash at the end of any day"]],
 "class Office:\n    def __init__(self, cash):\n        self.cash = cash\n        self.history = []\n\n    def step(self, income, claims):\n        ...\n\noffice = Office(start_cash)\n# step it through every day\nfinal_cash = ...\nlowest = ...\n",
 "<p>Inside <code>step</code>, change <code>self.cash</code>, then <code>self.history.append(self.cash)</code> and <code>return self.cash</code>.</p>"
 "<p>Drive it with <code>for inc, cl in zip(daily_income, daily_claims): office.step(inc, cl)</code>. Then <code>min(office.history)</code>.</p>")

desk("wallchart", "Wall chart", 6.0, "Charts with matplotlib",
 "<p>The CEO likes a chart on the wall. Total today's claims by month (1 to 12), then draw them as a bar chart with a title. A passing chart gets hung on the office wall, on the floor tab.</p>",
 [["claim_month", "numpy array: the month of each claim, 1 to 12"], ["claim_amount", "numpy array: each claim's amount"]],
 [["monthly", "12 numbers: total claims in January to December"], ["fig", "your matplotlib figure, with 12 bars and a title"]],
 "monthly = ...\n\nfig, ax = plt.subplots()\n# draw the bars and give it a title\n",
 "<p><code>np.bincount(claim_month, weights=claim_amount, minlength=13)</code> adds up the amounts for each month number. Position 0 is empty because months start at 1, so slice it off with <code>[1:]</code>.</p>"
 "<p><code>ax.bar(np.arange(1, 13), monthly)</code> draws the bars and <code>ax.set_title(\"...\")</code> names the chart.</p>")

desk("codereview", "Code review", 2.0, "Testing with assert and pytest.raises",
 "<p>A colleague wrote <code>instalment(annual, frequency)</code>, and every day a different version lands on your desk. The spec says it should:</p>"
 "<ul><li>split an annual premium into <code>frequency</code> equal payments, rounded to cents: <code>instalment(1000, 12)</code> is <code>83.33</code>;</li>"
 "<li>only accept a frequency of 1, 2, 4 or 12, and raise <code>ValueError</code> for anything else.</li></ul>"
 "<p>Write test functions (names starting <code>test_</code>) that pass on a correct version and catch broken ones. Don't call them yourself; the reviewer runs them against a correct version and several broken ones.</p>",
 [["instalment", "today's version of the colleague's function (usually broken)"], ["pytest", "pytest.raises(...) for checking errors"]],
 [["test_...", "your test functions, each using assert"]],
 "def test_monthly():\n    assert instalment(1200, 12) == 100\n\n# more tests: rounding, quarterly, a bad frequency...\n",
 "<p>Each test pins down one rule. Try a value that doesn't divide evenly, like <code>instalment(1000, 12) == 83.33</code>, and each allowed frequency.</p>"
 "<p>For the error rule: <code>with pytest.raises(ValueError):</code> then <code>instalment(1000, 3)</code> indented under it. Try your tests in the scratchpad on today's version to see which bug it has.</p>")

desk("launch", "Product launch", 5.0, "Mixed practice: classes, pandas and a chart together",
 "<p>Marketing is launching the range. Build the <code>Product</code> class and the <code>products</code> dict as on the Product range task, then work out the premium income by product from today's <code>sales</code> table, and chart it as bars with a title.</p>",
 [["rates", "dict: product name to rate per R1 000"], ["sales", "DataFrame: sale_id, product, sum_assured"]],
 [["Product", "your class"], ["products", "dict: name to Product"], ["income_by_product", "Series: premium income per product"], ["fig", "a bar chart of that income, with a title"]],
 "from dataclasses import dataclass\n\n@dataclass\nclass Product:\n    ...\n\nproducts = ...\nincome_by_product = ...\nfig, ax = plt.subplots()\n",
 "<p>A new column does most of the work: <code>sales[\"product\"].map(rates)</code> gives each sale its rate. Times <code>sum_assured / 1000</code> is its premium; then <code>groupby(\"product\")</code>.</p>"
 "<p><code>ax.bar(income_by_product.index, income_by_product.values)</code> draws one bar per product.</p>")

desk("orsa", "Capital model", 12.0, "Mixed practice: seeded simulation, catastrophes and quantiles",
 "<p>The regulator wants the company's capital requirement. Simulate <code>sims</code> years. In each year, every life dies with probability <code>qx[age]</code>, and on top of that a random number of catastrophes happens, averaging <code>cat_rate</code> a year, each costing <code>cat_size</code>.</p>"
 "<p>To match the regulator, use one generator <code>rng = np.random.default_rng(seed)</code>, draw the deaths first with <code>rng.random((sims, len(age)))</code>, then the catastrophes with <code>rng.poisson(cat_rate, sims)</code>.</p>"
 "<p>Report each year's loss, the mean loss, the 1-in-200 loss (99.5th percentile), and the capital: the 1-in-200 loss minus the mean.</p>",
 [["age", "numpy array of ages"], ["sum_assured", "numpy array of cover"], ["qx", "the mortality table"], ["seed", "today's seed"], ["sims", "years to simulate"], ["cat_rate", "average catastrophes a year"], ["cat_size", "cost of one catastrophe"]],
 [["losses", "one total loss per simulated year"], ["mean_loss", "their average"], ["var995", "the 99.5th percentile"], ["capital", "var995 minus mean_loss"]],
 "rng = np.random.default_rng(seed)\ndied = ...\ncats = ...\nlosses = ...\nmean_loss = ...\nvar995 = ...\ncapital = ...\n",
 "<p>It's the Risk task plus one line: <code>cats = rng.poisson(cat_rate, sims)</code>, drawn <i>after</i> the deaths. Add <code>cats * cat_size</code> to each year's death claims.</p>"
 "<p><code>np.quantile(losses, 0.995)</code> gives the 1-in-200 year.</p>")

desk("portfolio", "Boss: Portfolio object", 5.0, "Boss task: a class that wraps a table, raises errors and draws a chart",
 "<p>The pricing team keeps writing the same pandas lines over and over. Wrap the book in a class they can reuse. <code>Portfolio(df)</code> keeps a policies table (with a <code>premium</code> column) and has three methods:</p>"
 "<ul><li><code>income()</code>: the total premium.</li>"
 "<li><code>by(col)</code>: premium totals for each value of any column, like <code>by(\"region\")</code> or <code>by(\"product\")</code>.</li>"
 "<li><code>stressed(factor)</code>: a <i>new</i> <code>Portfolio</code> with every premium times <code>factor</code>. The original must keep its premiums. A factor of 0 or less raises <code>ValueError</code>.</li></ul>"
 "<p>Then make <code>book = Portfolio(policies)</code>, report premium income by region and the income after today's <code>stress</code>, and chart income by region as bars with a title.</p>"
 "<p>The checker tries your class on a small test book of its own first, so it has to work for any table, not just today's.</p>",
 [["policies", "DataFrame: policy_id, region, product, premium"], ["stress", "today's stress factor, like 1.2"]],
 [["Portfolio", "your class"], ["book", "Portfolio(policies)"], ["income_by_region", "premium per region, from book.by(\"region\")"], ["stressed_income", "book.stressed(stress).income()"], ["fig", "bars of income by region, with a title"]],
 "class Portfolio:\n    def __init__(self, df):\n        self.df = df\n\n    def income(self):\n        ...\n\n    def by(self, col):\n        ...\n\n    def stressed(self, factor):\n        ...\n\nbook = Portfolio(policies)\nincome_by_region = ...\nstressed_income = ...\nfig, ax = plt.subplots()\n",
 "<p><code>self.df.groupby(col)[\"premium\"].sum()</code> works for any column name passed in. For <code>stressed</code>, check the factor first and <code>raise ValueError(\"...\")</code>, then build the new one from a copy: <code>self.df.assign(premium=self.df[\"premium\"] * factor)</code> leaves the original alone.</p>"
 "<p>Return <code>Portfolio(...)</code> from <code>stressed</code>, so <code>.income()</code> works on what comes back.</p>")

desk("solvency", "Boss: Solvency over a year", 12.0, "Boss task: simulating cash month by month, ruin and the capital to avoid it",
 "<p><b>The final boss.</b> The regulator doesn't just want a bad year's loss: it wants to know whether the company runs out of cash <i>during</i> the year. Simulate <code>sims</code> years, month by month.</p>"
 "<ul><li>Cash starts at <code>start_capital</code>.</li>"
 "<li>Every month, <code>monthly_premium</code> comes in and a random number of claims goes out: on average <code>claims_per_month</code> of them, each costing <code>claim_size</code>.</li>"
 "<li>Draw all the claim counts at once with <code>rng = np.random.default_rng(seed)</code> and <code>rng.poisson(claims_per_month, (sims, 12))</code>.</li></ul>"
 "<p>Report <code>cash</code>, the cash at the end of every month in every simulation (one row per simulation), <code>p_ruin</code>, the share of simulations where cash drops below 0 at any month-end, and <code>extra_capital</code>: how much more starting capital would cut ruin to 1 in 200 or less. That's minus the 0.5th percentile of each simulation's lowest cash, or 0 if that's already positive.</p>"
 "<p>Pass this to win the corner office.</p>",
 [["start_capital", "cash at the start"], ["monthly_premium", "premium in each month"], ["claims_per_month", "average claims a month"], ["claim_size", "cost of each claim"], ["seed", "today's seed"], ["sims", "how many years to simulate"]],
 [["cash", "sims rows by 12 columns: cash after each month"], ["p_ruin", "share of simulations that go below 0"], ["extra_capital", "extra start capital for 1-in-200 ruin"]],
 "rng = np.random.default_rng(seed)\ncounts = rng.poisson(claims_per_month, (sims, 12))\ncash = ...\np_ruin = ...\nextra_capital = ...\n",
 "<p>Each month's net cash flow is <code>monthly_premium - counts * claim_size</code>, a whole grid at once. <code>np.cumsum(..., axis=1)</code> runs the total along each row, month by month; add <code>start_capital</code>.</p>"
 "<p><code>cash.min(axis=1)</code> is each simulation's worst month. Below 0 means ruin, so <code>.mean()</code> of that mask is <code>p_ruin</code>. <code>np.quantile(low, 0.005)</code> gives the 1-in-200 worst month.</p>")

# ---- harder optional tasks: a stage doesn't need them, but they stretch you and pay more
desk("brokers", "Broker league", 1.0, "Dictionaries: a running total per name",
 "<p>Sales want a league table: how much premium each broker brought in today, and who's on top. Two lists arrive side by side: who sold each policy, and its premium.</p>"
 "<p>You don't know the broker names in advance, so you can't set up one variable each. A <b>dictionary</b> keeps a total per name as you go.</p>",
 [["broker", "a list of broker names, one per sale"], ["premiums", "a list of premiums, same order"]],
 [["by_broker", "dict: broker name to their total premium"], ["top_broker", "the name of the broker with the most premium"]],
 "by_broker = {}\nfor b, p in zip(broker, premiums):\n    # add p to this broker's total (it may be their first sale)\n    ...\ntop_broker = ...\n",
 "<p><code>by_broker.get(b, 0)</code> gives the total so far, or 0 for a new name. Add <code>p</code> to it and store it back under <code>b</code>.</p>"
 "<p>For the top broker, <code>max(by_broker, key=by_broker.get)</code> picks the name whose total is biggest.</p>")

desk("doublepay", "Double payments", 1.2, "Sets: remembering what you've already seen",
 "<p>The bank's batch file has some policies paying twice, and a few three times. Every payment after the first gets refunded.</p>"
 "<ul><li><code>n_double</code>: how many different policies paid more than once.</li><li><code>refund</code>: the total of all the extra payments (everything except each policy's first).</li></ul>",
 [["refs", "a list of policy references, one per payment, in the order they arrived"], ["amounts", "a list of amounts, same order"]],
 [["n_double", "how many policies paid more than once"], ["refund", "the total of every repeat payment"]],
 "seen = set()\nn_double = ...\nrefund = 0\nfor r, a in zip(refs, amounts):\n    # have we seen r before?\n    ...\n",
 "<p>A <b>set</b> holds each value once, and <code>r in seen</code> is a fast question however big it gets. Check before you add: if <code>r</code> is already there, this payment is a repeat.</p>"
 "<p>Careful with <code>n_double</code>: a policy that pays three times still counts once. A second set of the repeat offenders does it.</p>")

desk("streaks", "Missed payments", 1.5, "Working with text: in, count, replace and split",
 "<p>Each policy's last 12 months arrive as one string, oldest month first: <code>P</code> for paid and <code>M</code> for missed, like <code>PPPMMPPPPMMM</code>.</p>"
 "<ul><li><code>n_clean</code>: policies that never missed a month.</li><li><code>n_lapsed</code>: policies that missed 3 or more months <i>in a row</i> at some point.</li><li><code>longest</code>: the longest run of missed months on any policy.</li></ul>"
 "<p>Missing 3 months in total isn't enough to lapse: <code>PMPMPMPPPPPP</code> stays on the books.</p>",
 [["history", "a list of 12-letter strings, one per policy"]],
 [["n_clean", "policies with no M at all"], ["n_lapsed", "policies with 3 or more Ms in a row"], ["longest", "the longest run of Ms anywhere"]],
 "n_clean = 0\nn_lapsed = 0\nlongest = 0\nfor h in history:\n    ...\n",
 "<p>Strings answer questions too: <code>\"MMM\" in h</code> is True when three misses sit side by side.</p>"
 "<p>For the longest run, turn every P into a space and split: <code>h.replace(\"P\", \" \").split()</code> leaves just the runs of Ms, and <code>len</code> measures each.</p>")

desk("outliers", "Suspicious claims", 6.0, "Statistics on arrays: mean, std and a cut-off",
 "<p>The fraud team flags any claim far bigger than usual. Today's rule:</p>"
 "<ul><li>Reversals (negative amounts, money coming back) aren't claims: leave them out of the statistics.</li>"
 "<li>Work out the mean and standard deviation of the real claims, using numpy's <code>.std()</code>.</li>"
 "<li><code>cutoff</code> is the mean plus 3 standard deviations. Flag every claim above it.</li></ul>",
 [["amount", "numpy array of claim amounts; negatives are reversals"]],
 [["cutoff", "mean + 3 x std of the positive amounts"], ["n_flagged", "how many claims are above the cut-off"], ["flagged_total", "the total of the flagged claims"]],
 "real = ...      # just the positive amounts\ncutoff = ...\nn_flagged = ...\nflagged_total = ...\n",
 "<p>A mask filters first: <code>amount[amount &gt; 0]</code>. Then arrays have <code>.mean()</code> and <code>.std()</code>.</p>"
 "<p>Compare the whole <code>amount</code> array to the cut-off for the flags. The reversals are negative, so they never get flagged.</p>")

# ---- the bosses: each uses its stage's ideas on a new, harder problem
desk("reconcile", "Boss: Bank reconciliation", 3.0, "Boss: text, dictionaries, loops and if on a messy statement",
 "<p><b>Boss task.</b> The bank statement has come in, and it's a mess. Match it against what was billed.</p>"
 "<p>Each statement line is a policy reference and an amount, but typed every which way: <code>P00042 812.40</code>, <code>p00042,812.40</code>, <code>  P00042   R812.40 </code>, <code>P00042,R812.40</code>. Some lines are blank. Some policies paid twice, some paid short, some didn't pay. Some lines are for policies that aren't on our books at all.</p>"
 "<ul><li><code>n_unpaid</code>: billed policies with no payment at all.</li>"
 "<li><code>outstanding</code>: for every billed policy, what's still owed (billed minus received, never below 0), added up. Unpaid policies owe the lot.</li>"
 "<li><code>unknown_total</code>: the money on lines for policies we didn't bill. It goes to a suspense account.</li></ul>"
 "<p>Beat this to open stage 2.</p>",
 [["billed", "dict: policy reference to the premium billed"], ["statement", "list of text lines from the bank"]],
 [["n_unpaid", "billed policies that paid nothing"], ["outstanding", "total still owed on billed policies"], ["unknown_total", "money paid against unknown policies"]],
 "received = {}         # policy -> total paid\nunknown_total = 0\nfor line in statement:\n    # tidy the line, split it into a reference and an amount\n    ...\n\nn_unpaid = ...\noutstanding = ...\n",
 "<p>Make every line look the same before you split it: <code>.strip()</code>, <code>.upper()</code>, swap commas for spaces and drop the R. Then <code>.split()</code> gives <code>[ref, amount]</code>, or an empty list for a blank line, which you skip with <code>continue</code>.</p>"
 "<p>Add each amount onto <code>received</code> the way Broker league did, or onto <code>unknown_total</code> if <code>ref not in billed</code>. Then loop over <code>billed</code> once to count the unpaid and add up what's owed.</p>")

desk("debitrun", "Boss: Debit order run", 4.0, "Boss: masks, NaN, np.minimum and filters chained together",
 "<p><b>Boss task.</b> Tomorrow's debit orders go to the bank tonight. For every policy:</p>"
 "<ul><li>Some have no debit order on file yet: their premium is <code>nan</code> (not a number). Skip them.</li>"
 "<li>Policies whose debit orders bounced 2 or more times go to manual collection instead. Count them, don't debit them.</li>"
 "<li>Everyone else is debited their premium plus any arrears, but never more than twice their premium.</li></ul>"
 "<ul><li><code>n_debited</code>, <code>n_manual</code>: the two counts.</li><li><code>collected</code>: the total debited.</li><li><code>first_week</code>: the part of that from debit days 1 to 7.</li></ul>"
 "<p>Beat this to open stage 3.</p>",
 [["premium", "numpy array; nan where there's no debit order"], ["arrears", "numpy array of what each policy owes from before"], ["bounced", "numpy array: earlier bounced debits"], ["debit_day", "numpy array: day of the month each debit runs, 1 to 28"]],
 [["n_debited", "how many policies get debited"], ["n_manual", "how many go to manual collection"], ["collected", "the total debited"], ["first_week", "the total debited on days 1 to 7"]],
 "ok = ...        # has a debit order (premium isn't nan)\nmanual = ...\ngo = ...\namount = ...\nn_debited = ...\nn_manual = ...\ncollected = ...\nfirst_week = ...\n",
 "<p><code>nan</code> never equals anything, even itself, so test for it with <code>np.isnan(premium)</code>, and flip it with <code>~</code>.</p>"
 "<p>Build the masks one at a time: <code>ok</code>, then <code>manual = ok &amp; (bounced &gt;= 2)</code>, then the ones to debit. <code>np.minimum</code> applies the cap to every policy at once, and a mask picks out what to add up.</p>")

desk("groupcover", "Boss: Group scheme quote", 4.0, "Boss: lookups by two indexes, and broadcasting against cover limits",
 "<p><b>Boss task.</b> A company wants death cover for all its staff, and wants to know what it would cost with different limits on cover.</p>"
 "<ul><li>Cover is salary times a multiple that depends on job grade: <code>multiple[grade]</code>.</li>"
 "<li>The rate per R1 000 of cover comes from a two-way table: <code>rate[band, s]</code>, where <code>s</code> is 0 for non-smokers and 1 for smokers, and <code>band</code> is the decade of age: 0 for teens, 1 for twenties, up to 5 for 60s. Staff over 69 use band 5 too.</li>"
 "<li>Premium is rate times cover over 1 000.</li></ul>"
 "<ul><li><code>premium</code>: each employee's premium; <code>total</code>: all of them.</li>"
 "<li><code>by_cap</code>: the total premium if each person's cover were capped at each of the limits in <code>caps</code> (4 numbers).</li></ul>"
 "<p>Beat this to open stage 4.</p>",
 [["age", "numpy array"], ["grade", "numpy array, 0 to 3"], ["salary", "numpy array, rand a year"], ["smoker", "numpy array of True/False"], ["multiple", "numpy array: cover multiple per grade"], ["rate", "numpy array, 6 bands by 2 smoker columns"], ["caps", "numpy array of 4 cover limits"]],
 [["premium", "each employee's premium"], ["total", "all premiums added up"], ["by_cap", "4 totals, one per cover limit"]],
 "band = ...\nr = ...          # each employee's rate\ncover = ...\npremium = ...\ntotal = ...\nby_cap = ...\n",
 "<p>Indexing with two arrays at once, <code>rate[band, smoker.astype(int)]</code>, picks one cell per employee. <code>np.minimum(age // 10 - 1, 5)</code> keeps the over-69s on the last band.</p>"
 "<p>For <code>by_cap</code>, make a grid: <code>np.minimum(cover[:, None], caps)</code> has one row per employee and one column per limit. Times the rates as a column, divide by 1 000, and add down each column with <code>.sum(axis=0)</code>.</p>")

desk("bordereau", "Boss: Reinsurance recoveries", 4.0, "Boss: cleaning, merge, new columns and groupby, chained",
 "<p><b>Boss task.</b> Big claims are shared with a reinsurer: for every claim, they pay back 60% of whatever is above R50 000. The claims file came from a partner system and needs tidying first:</p>"
 "<ul><li>some claims appear twice;</li><li>policy ids come in lower case or with spaces around them;</li><li>amounts come as <code>R47 500</code> or <code>47500.00</code>.</li></ul>"
 "<ul><li><code>recovery_by_product</code>: what the reinsurer owes, by product (every product, even if it's 0).</li><li><code>total_recovery</code>: the lot.</li></ul>"
 "<p>Beat this to open stage 5.</p>",
 [["policies", "DataFrame: policy_id, product"], ["claims", "DataFrame of text: claim_id, policy_id, amount"]],
 [["recovery_by_product", "Series: recovery per product"], ["total_recovery", "all recoveries added up"]],
 "cl = claims.drop_duplicates()\n# tidy policy_id and amount, merge on the product, work out each recovery\nrecovery_by_product = ...\ntotal_recovery = ...\n",
 "<p>Tidy before you merge, or the ids won't match: <code>.str.strip().str.upper()</code>. Amounts: <code>.str.replace(\"R\", \"\").str.replace(\" \", \"\").astype(float)</code>.</p>"
 "<p>After the merge, <code>.clip(lower=0)</code> keeps the part above R50 000 from going negative. Group by product, then <code>.reindex(...)</code> with <code>fill_value=0</code> puts in any product with no big claims.</p>")

# ---- practice: more goes at each stage 1 idea, in other corners of the office
desk("avgprem", "Average premium", 0.4, "Practice: a running total and a count",
 "<p>Pricing wants two numbers from today's premiums: the <b>average</b> premium, and the <b>smallest</b> one.</p>"
 "<p>An average is a running total divided by how many items there were. Keep both as you walk the list.</p>",
 [["premiums", "a plain Python list of today's premiums"]],
 [["average", "the average premium"], ["smallest", "the smallest premium"]],
 "total = 0\ncount = 0\nsmallest = premiums[0]\nfor p in premiums:\n    # add to the total, count it, and keep the smallest so far\n    ...\naverage = ...\n",
 "<p>Inside the loop: <code>total = total + p</code>, <code>count = count + 1</code>, and an <code>if p &lt; smallest:</code> that replaces <code>smallest</code>.</p>"
 "<p>Shortcut: <code>sum(premiums) / len(premiums)</code> and <code>min(premiums)</code>.</p>")

desk("bankbal", "Bank balance", 0.5, "Practice: a running balance",
 "<p>Treasury tracks the company's current account. It starts the period at <code>opening</code>, and each number in <code>flows</code> is one day's net cash in (positive) or out (negative), in order.</p>"
 "<ul><li><code>closing</code>: the balance after the last day.</li><li><code>lowest</code>: the lowest balance at the end of any day.</li><li><code>days_negative</code>: how many days ended overdrawn (below 0).</li></ul>",
 [["opening", "the balance before the first day"], ["flows", "a list of daily net cash flows, in order"]],
 [["closing", "the final balance"], ["lowest", "the lowest end-of-day balance"], ["days_negative", "days that ended below 0"]],
 "balance = opening\nlowest = ...\ndays_negative = 0\nfor f in flows:\n    balance = balance + f\n    # update lowest and days_negative\n    ...\nclosing = balance\n",
 "<p>The balance is a running total that starts at <code>opening</code>. After adding each day's flow, compare it with the lowest so far and check whether it's below 0.</p>"
 "<p>Careful: <code>lowest</code> is the lowest balance <i>after</i> a day, so don't start it at <code>opening</code> unless you then also check every day. Starting it at <code>float(\"inf\")</code> is the safe way.</p>")

desk("agebands", "Age bands", 0.3, "Practice: if, elif and else",
 "<p>Marketing wants today's applicants split into three age bands:</p>"
 "<ul><li>young: under 30;</li><li>middle: 30 to 59;</li><li>older: 60 and up.</li></ul>"
 "<p>Every applicant lands in exactly one band. That's what <code>if</code>, <code>elif</code> and <code>else</code> are for: Python tries each test in turn and runs only the first one that's true.</p>",
 [["ages", "a plain Python list of ages"]],
 [["n_young", "how many are under 30"], ["n_middle", "how many are 30 to 59"], ["n_older", "how many are 60 or older"]],
 "n_young = 0\nn_middle = 0\nn_older = 0\nfor a in ages:\n    if a < 30:\n        ...\n    elif ...:\n        ...\n    else:\n        ...\n",
 "<p>Once <code>a &lt; 30</code> has failed, you already know <code>a</code> is at least 30, so the <code>elif</code> only needs <code>a &lt; 60</code>.</p>"
 "<p>Check: the three counts should add up to <code>len(ages)</code>.</p>")

desk("excess", "Claim excess", 0.5, "Practice: if, elif and else with amounts",
 "<p>Household claims have an excess and a limit:</p>"
 "<ul><li>the first R1 000 of every claim is the client's own (so a claim of R1 000 or less pays nothing);</li>"
 "<li>above that, the insurer pays the amount minus R1 000;</li><li>but never more than R50 000 on one claim.</li></ul>"
 "<p>Work out the total paid today, and how many claims got something.</p>",
 [["claims", "a plain Python list of claim amounts"]],
 [["total_paid", "the total the insurer pays"], ["n_paid", "how many claims pay more than 0"]],
 "total_paid = 0\nn_paid = 0\nfor c in claims:\n    if c <= 1000:\n        pay = 0\n    elif ...:\n        pay = 50000\n    else:\n        pay = ...\n    ...\n",
 "<p>The limit kicks in when <code>c - 1000</code> is more than 50 000. Order matters in an <code>elif</code> chain: test the excess first, then the limit, then the normal case.</p>"
 "<p>Shortcut: <code>min(max(c - 1000, 0), 50000)</code> does all three rules in one line.</p>")

desk("loyalty", "Loyalty bonus", 0.6, "Mixing it up: and, or, elif in one loop",
 "<p>Once a year loyal clients get money back:</p>"
 "<ul><li>10% of their premium if they've been with us <b>5 years or more and made no claims</b>;</li>"
 "<li>otherwise 5% if they've been with us <b>3 years or more and made at most 1 claim</b>;</li><li>otherwise nothing.</li></ul>"
 "<p>Three lists arrive side by side. Work out the total bonus, and how many clients get one.</p>",
 [["years", "years each client has been with us"], ["claims_made", "how many claims each made"], ["premiums", "each client's premium"]],
 [["bonus_total", "the total bonus paid"], ["n_bonus", "how many clients get a bonus"]],
 "bonus_total = 0\nn_bonus = 0\nfor y, c, p in zip(years, claims_made, premiums):\n    if ...:\n        ...\n    elif ...:\n        ...\n",
 "<p><code>zip</code> walks the three lists together, one client at a time. Join two tests with <code>and</code>: <code>y &gt;= 5 and c == 0</code>.</p>"
 "<p>A client with 6 years and one claim fails the first test but passes the second, so they get 5%.</p>")

desk("claimq", "Claims queue", 0.6, "Mixing it up: a loop that stops early",
 "<p>The claims team pays claims strictly in the order they arrived, out of today's <code>reserve</code>. They pay the next claim only if the reserve still covers it in full. At the first claim it can't cover, they stop for the day, even if smaller claims come after it.</p>"
 "<p>How many claims get paid, and how much is left in the reserve?</p>",
 [["reserve", "money available for claims today"], ["queue", "a list of claim amounts, in the order they arrived"]],
 [["n_paid", "how many claims are paid"], ["left", "what's left of the reserve"]],
 "left = reserve\nn_paid = 0\nfor c in queue:\n    # stop at the first claim you can't cover\n    ...\n",
 "<p><code>break</code> jumps straight out of a loop. Put it inside an <code>if c &gt; left:</code>, and pay the claim after that.</p>"
 "<p>A <code>while</code> loop works too: keep going while there are claims left and the next one fits.</p>")

desk("premfn", "Premium rule", 0.5, "Functions: def and return",
 "<p>The pricing team wants its rule written once as a <b>function</b>, so every desk can use the same one:</p>"
 "<ul><li>rate per R1 000 of cover: 1.2 under age 40, 2.5 from 40 to 59, 6.0 from 60;</li><li>premium = cover / 1000 &times; rate.</li></ul>"
 "<p>Write <code>premium(age, cover)</code>, then use it to add up the premiums for today's applicants. The office tests your function on a few ages of its own, including the ones on the edges.</p>",
 [["ages", "a list of applicant ages"], ["covers", "a list of cover amounts, same order"]],
 [["premium", "your function: premium(age, cover) gives back one premium"], ["total", "the total premium for today's applicants"]],
 "def premium(age, cover):\n    # work out the rate, then give back the premium\n    ...\n\ntotal = 0\nfor a, c in zip(ages, covers):\n    total = total + premium(a, c)\n",
 "<p>A function's body is indented under <code>def</code>. <code>return</code> hands a value back to whoever called it; without one, the function gives back <code>None</code>.</p>"
 "<p>Inside, an <code>if</code> / <code>elif</code> / <code>else</code> picks the rate. Check the edges: age 40 pays 2.5, and age 60 pays 6.0.</p>")

desk("commfn", "Commission function", 0.6, "Mixing it up: a function with an if inside",
 "<p>Same broker rule as Broker commission (10% of the first R5 000, 5% of the rest), but this time finance wants it as a function, and each policy's commission, not just the total.</p>"
 "<ul><li><code>commission_on(p)</code>: the commission on one premium.</li><li><code>commissions</code>: a list with each premium's commission, in order.</li><li><code>top</code>: the biggest single commission.</li></ul>",
 [["premiums", "a plain Python list of today's premiums"]],
 [["commission_on", "your function"], ["commissions", "one commission per premium"], ["top", "the biggest commission"]],
 "def commission_on(p):\n    ...\n\ncommissions = []\nfor p in premiums:\n    ...\ntop = ...\n",
 "<p>Write the rule once in the function, with an <code>if</code> for premiums up to R5 000. Then the loop is just <code>commissions.append(commission_on(p))</code>.</p>"
 "<p>A list comprehension does the loop in one line: <code>[commission_on(p) for p in premiums]</code>.</p>")

desk("prodcount", "Product counts", 0.4, "Dictionaries: counting per name",
 "<p>Sales want to know how many of each product sold today, and which sold most.</p>"
 "<p>A <b>dictionary</b> maps keys to values, like <code>{\"Funeral\": 12, \"Life\": 7}</code>. You don't need to know the product names in advance: add each key the first time you see it.</p>",
 [["products", "a list of product names, one per sale"]],
 [["counts", "dict: product name to how many sold"], ["most_common", "the product that sold most"]],
 "counts = {}\nfor p in products:\n    # add 1 to this product's count (it may be new)\n    ...\nmost_common = ...\n",
 "<p><code>counts.get(p, 0)</code> gives the count so far, or 0 if <code>p</code> isn't in the dictionary yet. Add 1 and store it back with <code>counts[p] = ...</code>.</p>"
 "<p><code>max(counts, key=counts.get)</code> gives the key with the biggest value.</p>")

desk("ratecard", "Rate card", 0.5, "Practice: looking things up in a dictionary",
 "<p>Today's rate card arrives as a dictionary: <code>rates[\"Funeral\"]</code> is the rate per R1 000 of cover for funeral policies. The rates move a little every day.</p>"
 "<p>Each sale's premium is its product's rate &times; cover / 1000. Work out every premium, in order, and the total.</p>",
 [["rates", "dict: product name to rate per R1 000"], ["product", "a list of product names, one per sale"], ["cover", "a list of cover amounts, same order"]],
 [["premiums", "one premium per sale, in order"], ["total", "the total of today's premiums"]],
 "premiums = []\nfor p, c in zip(product, cover):\n    ...\ntotal = ...\n",
 "<p>Square brackets look a key up: <code>rates[p]</code>. Then multiply by <code>c / 1000</code> and append.</p>"
 "<p>Print <code>rates</code> in the scratchpad first to see what today's card looks like.</p>")

desk("newclients", "New and lost clients", 0.5, "Sets: what's new, what's gone",
 "<p>Two lists of client ids arrive: yesterday's in-force clients and today's. Each id appears at most once in each list.</p>"
 "<ul><li><code>n_new</code>: clients in today's list who weren't there yesterday.</li><li><code>n_lost</code>: clients who were there yesterday but are gone today.</li><li><code>n_stayed</code>: clients in both.</li></ul>"
 "<p>A <b>set</b> holds each value once and answers <code>x in s</code> instantly, however big it is. Two sets can be compared in one go.</p>",
 [["yesterday", "a list of client ids"], ["today", "a list of client ids"]],
 [["n_new", "how many joined"], ["n_lost", "how many left"], ["n_stayed", "how many are in both"]],
 "old = set(yesterday)\nnew = set(today)\nn_new = ...\nn_lost = ...\nn_stayed = ...\n",
 "<p>Set maths: <code>new - old</code> is what's in today but not yesterday, <code>old &amp; new</code> is what's in both. <code>len(...)</code> counts them.</p>"
 "<p>Looping works too: <code>if t not in old:</code> for each <code>t</code> in today.</p>")

desk("crosssell", "Cross-sell", 0.5, "Practice: sets of clients",
 "<p>Marketing wants to know how well life and funeral sell to the same people. Two lists of client ids: everyone with a life policy, and everyone with a funeral policy.</p>"
 "<ul><li><code>n_both</code>: clients with both.</li><li><code>n_any</code>: clients with at least one (count each person once).</li><li><code>only_life</code>: clients with life but no funeral.</li></ul>",
 [["life", "client ids with a life policy"], ["funeral", "client ids with a funeral policy"]],
 [["n_both", "clients with both"], ["n_any", "clients with at least one"], ["only_life", "life but not funeral"]],
 "l = set(life)\nf = set(funeral)\nn_both = ...\nn_any = ...\nonly_life = ...\n",
 "<p><code>&amp;</code> is both, <code>|</code> is either (each once), <code>-</code> is in the first but not the second.</p>"
 "<p>Check: <code>n_any</code> should be <code>len(life) + len(funeral) - n_both</code>.</p>")

desk("polcodes", "Policy codes", 0.5, "Text: split a string into parts",
 "<p>Every policy has a code like <code>KZN-FUN-004211</code>: the region, the product and a number, with a dash between them. Region codes aren't all the same length (GP, WC, KZN, EC, FS), so you can't just take the first two letters.</p>"
 "<ul><li><code>n_funeral</code>: how many are funeral policies (product <code>FUN</code>).</li><li><code>by_region</code>: how many policies per region code.</li></ul>",
 [["codes", "a list of policy codes"]],
 [["n_funeral", "how many FUN policies"], ["by_region", "dict: region code to number of policies"]],
 "n_funeral = 0\nby_region = {}\nfor c in codes:\n    parts = c.split(\"-\")\n    ...\n",
 "<p><code>\"KZN-FUN-004211\".split(\"-\")</code> gives <code>[\"KZN\", \"FUN\", \"004211\"]</code>, so <code>parts[0]</code> is the region and <code>parts[1]</code> the product.</p>"
 "<p>You can unpack straight into names: <code>region, product, number = c.split(\"-\")</code>. Then count regions in a dictionary.</p>")

desk("names", "Name tidy-up", 0.6, "Mixing it up: text, then a dictionary",
 "<p>The call centre typed client names by hand: extra spaces, and the caps lock on and off, so <code>  thabo   MOKOENA</code> and <code>Thabo Mokoena</code> are the same person.</p>"
 "<p>Tidy every name to single spaces and Title Case, then report how many different people there are, and which tidied name comes up most.</p>",
 [["names", "a list of names as typed"]],
 [["n_unique", "how many different people after tidying"], ["most_common", "the tidied name that comes up most"]],
 "counts = {}\nfor n in names:\n    clean = ...\n    ...\nn_unique = ...\nmost_common = ...\n",
 "<p><code>n.split()</code> with no argument splits on any run of spaces and drops the ones at the ends; <code>\" \".join(...)</code> glues the words back with single spaces. <code>.title()</code> fixes the capitals.</p>"
 "<p>Then count the clean names in a dictionary, as in Product counts.</p>")

desk("instalfn", "Instalments", 0.5, "Functions: default values for arguments",
 "<p>Clients pay their annual premium in 1, 2, 4 or 12 instalments. Billing wants one function for it, <code>instalment(annual, frequency=12, fee=0)</code>:</p>"
 "<ul><li>it gives back <code>annual / frequency + fee</code>;</li><li>if you leave out <code>frequency</code> it means monthly (12), and if you leave out <code>fee</code> it means no fee.</li></ul>"
 "<p>Then use it twice: each client's instalment at their own frequency, and what the whole book would bring in each month if everyone paid monthly.</p>",
 [["annual", "a list of annual premiums"], ["frequency", "a list of payments a year (1, 2, 4 or 12), same order"]],
 [["instalment", "your function, with the defaults"], ["instalments", "each client's instalment at their own frequency"], ["monthly_total", "the total if everyone paid monthly with no fee"]],
 "def instalment(annual, frequency, fee):\n    ...\n\ninstalments = []\nfor a, f in zip(annual, frequency):\n    ...\nmonthly_total = ...\n",
 "<p>A default goes in the <code>def</code> line: <code>def instalment(annual, frequency=12, fee=0):</code>. Then <code>instalment(1200)</code> is 100, <code>instalment(1000, 4)</code> is 250, and <code>instalment(1000, 12, 5)</code> adds a R5 fee.</p>"
 "<p>For <code>monthly_total</code>, call it with just the annual premium and let the default do the rest.</p>")

desk("lapsefn", "Lapse check", 0.5, "Mixing it up: a function that answers True or False",
 "<p>Same payment histories as Missed payments: 12 letters, <code>P</code> for paid and <code>M</code> for missed. A policy lapses if it ever missed 3 months in a row.</p>"
 "<p>Write the rule as <code>is_lapsed(history)</code>, giving back <code>True</code> or <code>False</code> for one history. Then use it to count today's lapses and add up the premium they took with them.</p>",
 [["history", "a list of 12-letter strings, one per policy"], ["premiums", "a list of each policy's premium, same order"]],
 [["is_lapsed", "your function: True if a history has 3 Ms in a row"], ["n_lapsed", "how many policies lapsed"], ["lost_premium", "the premium of the lapsed policies"]],
 "def is_lapsed(history):\n    ...\n\nn_lapsed = 0\nlost_premium = 0\nfor h, p in zip(history, premiums):\n    ...\n",
 "<p>A comparison is already True or False, so the function can be one line: <code>return \"MMM\" in history</code>.</p>"
 "<p>A function that answers True or False reads well in an <code>if</code>: <code>if is_lapsed(h):</code>.</p>")

desk("helpers", "Underwriting helpers", 0.7, "Mixing it up: small functions that call each other",
 "<p>Underwriting loads the premium for a high BMI. Build it from small helpers, each doing one job:</p>"
 "<ul><li><code>bmi(weight, height)</code>: weight / height&sup2; (kg and metres);</li>"
 "<li>a loading for that BMI: 0 under 30, 25% from 30 to under 35, 50% from 35;</li>"
 "<li><code>risk_premium(base, weight, height)</code>: base &times; (1 + loading).</li></ul>"
 "<p>The office tests <code>bmi</code> and <code>risk_premium</code> on its own cases (including a BMI of exactly 30), then wants today's total.</p>",
 [["base", "a list of base premiums"], ["weight", "a list of weights in kg"], ["height", "a list of heights in metres"]],
 [["bmi", "your function"], ["risk_premium", "your function, which uses bmi"], ["total", "the total risk premium for today"]],
 "def bmi(weight, height):\n    ...\n\ndef loading(b):\n    ...\n\ndef risk_premium(base, weight, height):\n    ...\n\ntotal = 0\nfor b, w, h in zip(base, weight, height):\n    total = total + risk_premium(b, w, h)\n",
 "<p>One function can call another: inside <code>risk_premium</code>, write <code>loading(bmi(weight, height))</code>. Each helper is short and easy to check on its own in the scratchpad.</p>"
 "<p><code>**</code> is power: <code>height ** 2</code>. A BMI of exactly 30 gets the 25% loading.</p>")

# The game is six stages. Get a stage's core tasks working (or `need` tasks, if it has no groups), then pass its boss, to open the next.
STAGES = [
 {"id": "python", "name": "Plain Python", "need": 3, "tools": [], "boss": "reconcile",
  "groups": [["Loops and running totals", ["billing", "biggest", "avgprem", "bankbal"]],
             ["if, elif and else", ["overdue", "commission", "agebands", "excess"]],
             ["Loops and conditions together", ["loyalty", "claimq", "monthend"]],
             ["Your own functions", ["premfn", "instalfn", "commfn", "lapsefn", "helpers"]],
             ["Dictionaries", ["prodcount", "ratecard", "brokers"]],
             ["Sets", ["newclients", "crosssell", "doublepay"]],
             ["Working with text", ["polcodes", "names", "streaks"]]],
  "blurb": "Lists, loops, if, functions, dictionaries, sets and text. Every line costs a tick, so loops are slow, but they work."},
 {"id": "numpy", "name": "numpy arrays and masks", "need": 3, "tools": ["numpy"], "boss": "debitrun",
  "tasks": ["underwriting", "claims", "indexation", "lapses", "outliers", "renewals"],
  "blurb": "numpy opens: whole arrays at once, masks and np.where. Go back and speed up stage 1 too."},
 {"id": "lookups", "name": "Lookups and broadcasting", "need": 2, "tools": ["numpy"], "boss": "groupcover",
  "tasks": ["valuation", "rating", "quotes", "fullval"],
  "blurb": "Index one array with another, and stretch columns and rows into tables."},
 {"id": "pandas", "name": "pandas tables", "need": 3, "tools": ["numpy", "pandas"], "boss": "bordereau",
  "tasks": ["reports", "agents", "experience", "cleanup", "boardpack"],
  "blurb": "pandas opens: DataFrames, groupby, merge and cleaning messy text."},
 {"id": "oop", "name": "Classes, charts and tests", "need": 3, "tools": ["numpy", "pandas", "matplotlib", "pytest"], "boss": "portfolio",
  "tasks": ["products", "office", "wallchart", "codereview", "launch"],
  "blurb": "Your own classes, matplotlib charts for the office wall, and tests that catch a colleague's bugs."},
 {"id": "sim", "name": "Simulation", "need": 2, "tools": ["numpy", "pandas", "matplotlib", "pytest"], "boss": "solvency",
  "tasks": ["risk", "catastrophe", "orsa"],
  "blurb": "Seeded random numbers and Monte Carlo. Beat the solvency boss to win the corner office."},
]

for st in STAGES:   # a stage's task list is its groups, in order
    if "groups" in st:
        st["tasks"] = [t for _, ts in st["groups"] for t in ts]
        # the first task of each idea is the core one: all of them must work before the boss opens.
        # The rest are optional practice. Stages without groups still open on any `need` tasks.
        st["core"] = [ts[0] for _, ts in st["groups"]]

# Office crises: now and then one hits for a few days and changes some tasks' inbox.
# A script that can't cope jams, so you patch it. A patched script still works on a normal day.
EVENTS = [
 {"id": "glitch", "name": "The bank's feed is glitching", "days": 6,
  "blurb": "Some numbers in the lists arrive as None instead of a number.",
  "fix": "Skip the missing ones, for example [p for p in premiums if p is not None]. The books ignore them too."},
 {"id": "pandemic", "name": "A pandemic hits", "days": 6,
  "blurb": "Mortality is 50% higher while it lasts, so these tasks get shock = 1.5 (it's 1.0 on a normal day).",
  "fix": "Use np.minimum(qx * shock, 1) wherever your script uses qx."},
 {"id": "duplicates", "name": "The system sent rows twice", "days": 6,
  "blurb": "Some rows in today's tables appear twice.",
  "fix": "Drop the copies first with .drop_duplicates()."},
 {"id": "rush", "name": "Month-end rush", "days": 4,
  "blurb": "Five times the usual rows land on most tasks, and they pay five times the fee.",
  "fix": "A loop over every row may not finish before closing. Hand whole columns to numpy or pandas."},
]
# Optional tasks that stretch further than the basics, marked "harder" in the list. They pay more.
HARDER = {"brokers", "doublepay", "streaks", "monthend", "outliers", "renewals", "fullval", "boardpack", "launch", "orsa"}
# These were the bosses before the bosses got their own problems. A save that beat one keeps its stage open.
OLD_BOSSES = {"python": "monthend", "numpy": "renewals", "lookups": "fullval", "pandas": "boardpack", "oop": "launch", "sim": "orsa"}

for ev in EVENTS:
    ev["desks"] = list(engine.EVENT_DESKS[ev["id"]])

# Money buys bigger books (more income, and loops get slower) and "Show one way" peeks.
# "needs": "stage:N" means stage N (counting from 1) must be open.
SHOP = [
 # Bigger books: more rows on every task, so more fees, and slower loops.
 {"id": "book1000", "kind": "book", "cat": "books", "name": "Grow the book to 1 000 policies", "price": 8000, "needs": "stage:1", "book": 1000,
  "blurb": "Every task gets more than three times the rows and earns more than three times the fees. A loop also takes three times as long, and its wages grow with it."},
 {"id": "book3000", "kind": "book", "cat": "books", "name": "Grow the book to 3 000 policies", "price": 750000, "needs": "stage:2", "book": 3000,
  "blurb": "Three times the rows again. Worth it once your scripts hand whole arrays to numpy, because then a bigger book costs no extra wages."},
 {"id": "book10000", "kind": "book", "cat": "books", "name": "Grow the book to 10 000 policies", "price": 12000000, "needs": "stage:3", "book": 10000,
  "blurb": "More than three times the income again. Loops over 10 000 rows start running into closing time."},
 {"id": "book30000", "kind": "book", "cat": "books", "name": "Grow the book to 30 000 policies", "price": 180000000, "needs": "stage:5", "book": 30000,
  "blurb": "Three times the income again. Loops over 30 000 rows mostly won't finish before closing time."},
 # Upgrades come in tiers: each tier opens at a later stage, once you own the one before ("after").
 # Early tiers are small, so the game's balance comes from your scripts, not the shop.
 {"id": "juniors", "kind": "perk", "cat": "staff", "name": "Hire junior clerks I", "price": 4000, "needs": "stage:1", "effect": {"wage": 0.95}, "blurb": "Wages drop 5%, from R0.100 to R0.095 a tick. Small, but it adds up while your scripts still loop."},
 {"id": "juniors2", "kind": "perk", "cat": "staff", "name": "Hire junior clerks II", "price": 150000, "needs": "stage:2", "effect": {"wage": 0.93}, "blurb": "Wages drop another 7%, from R0.095 to R0.088 a tick.", "after": "juniors"},
 {"id": "juniors3", "kind": "perk", "cat": "staff", "name": "Hire junior clerks III", "price": 2000000, "needs": "stage:4", "effect": {"wage": 0.9}, "blurb": "Wages drop another 10%, from R0.088 to R0.080 a tick.", "after": "juniors2"},
 {"id": "overtime", "kind": "perk", "cat": "staff", "name": "Overtime budget I", "price": 1500000, "needs": "stage:3", "effect": {"closing": 130000}, "blurb": "Closing time moves from 100 000 to 130 000 ticks, so a slow script gets a little longer before it jams. A loop still pays a tick of wages per row."},
 {"id": "overtime2", "kind": "perk", "cat": "staff", "name": "Overtime budget II", "price": 30000000, "needs": "stage:5", "effect": {"closing": 200000}, "blurb": "Closing time moves to 200 000 ticks.", "after": "overtime"},
 {"id": "express", "kind": "perk", "cat": "speed", "name": "Express post room I", "price": 4000000, "needs": "stage:3", "effect": {"day": 0.93}, "blurb": "Inboxes arrive faster: a shift day's fixed wait drops from 3.0 to 2.8 seconds, about 8% more days a minute."},
 {"id": "express2", "kind": "perk", "cat": "speed", "name": "Express post room II", "price": 12000000, "needs": "stage:4", "effect": {"day": 0.9}, "blurb": "Inboxes arrive faster: a shift day's fixed wait drops from 2.8 to 2.5 seconds, about 11% more days a minute.", "after": "express"},
 {"id": "express3", "kind": "perk", "cat": "speed", "name": "Express post room III", "price": 80000000, "needs": "stage:6", "effect": {"day": 0.88}, "blurb": "Inboxes arrive faster: a shift day's fixed wait drops from 2.5 to 2.2 seconds, about 14% more days a minute.", "after": "express2"},
 {"id": "legal", "kind": "perk", "cat": "crisis", "name": "In-house legal team I", "price": 60000, "needs": "stage:2", "effect": {"fine": 0.85}, "blurb": "Fines for a jammed task drop 15%, crisis or not."},
 {"id": "legal2", "kind": "perk", "cat": "crisis", "name": "In-house legal team II", "price": 5000000, "needs": "stage:4", "effect": {"fine": 0.75}, "blurb": "Fines drop another 25%, to about two thirds of the full fine.", "after": "legal"},
 {"id": "drplan", "kind": "perk", "cat": "crisis", "name": "Disaster recovery plan I", "price": 100000, "needs": "stage:2", "effect": {"crisis_days": 0.8}, "blurb": "Crises last a fifth fewer shift days (rounded up). They still come as often."},
 {"id": "drplan2", "kind": "perk", "cat": "crisis", "name": "Disaster recovery plan II", "price": 8000000, "needs": "stage:4", "effect": {"crisis_days": 0.75}, "blurb": "Crises shrink again, to about 60% of their full length.", "after": "drplan"},
 {"id": "training", "kind": "perk", "cat": "bonus", "name": "Training budget I", "price": 2000, "needs": "stage:1", "effect": {"peek": 0.9}, "blurb": "Every \"Show one way\" answer costs 10% less."},
 {"id": "training2", "kind": "perk", "cat": "bonus", "name": "Training budget II", "price": 800000, "needs": "stage:3", "effect": {"peek": 0.8}, "blurb": "\"Show one way\" answers cost another 20% less.", "after": "training"},
 {"id": "goldclients", "kind": "perk", "cat": "bonus", "name": "Three-star client programme I", "price": 250000, "needs": "stage:2", "effect": {"gold_fee": 1.05}, "blurb": "Tasks with all three stars earn 5% more in fees every day. A reason to go back and polish old scripts."},
 {"id": "goldclients2", "kind": "perk", "cat": "bonus", "name": "Three-star client programme II", "price": 8000000, "needs": "stage:4", "effect": {"gold_fee": 1.1}, "blurb": "Three-star tasks earn another 10%, 16% over the base fee in all.", "after": "goldclients"},
 {"id": "goldclients3", "kind": "perk", "cat": "bonus", "name": "Three-star client programme III", "price": 45000000, "needs": "stage:6", "effect": {"gold_fee": 1.1}, "blurb": "Three-star tasks earn another 10%, 27% over the base fee in all.", "after": "goldclients2"},
 # The office itself: nothing changes but the view. Something to save up for late on.
 {"id": "espresso", "kind": "office", "cat": "office", "name": "Espresso machine", "price": 25000000, "needs": "stage:4", "icon": "☕",
  "blurb": "For the office. Changes nothing but morale. Shows on the office floor."},
 {"id": "garden", "kind": "office", "cat": "office", "name": "Rooftop garden", "price": 400000000, "needs": "stage:6", "icon": "🌿",
  "blurb": "For the office. Shows on the office floor."},
 {"id": "jet", "kind": "office", "cat": "office", "name": "Company jet", "price": 1500000000, "needs": "stage:6", "icon": "✈",
  "blurb": "For the office, and the long game after the corner office. Shows on the office floor."},
]
# What the old one-step upgrades cost. A save that owned one gets that money back once, to buy the new tiers.
REFUND_PERKS = {"juniors": 15000, "overtime": 4000000, "express": 60000000, "legal": 250000, "drplan": 400000, "training": 3000, "goldclients": 8000000}
SHOP_CATS = [["books", "Bigger books"], ["staff", "Staff"], ["speed", "Speed"], ["crisis", "Crisis protection"], ["bonus", "Bonuses"], ["office", "The office"]]

ECON = {"wage": 0.10, "day_ms": 3000, "ms_per_tick": 0.15, "max_day_ms": 25000,
        "start_money": 0, "start_book": 300, "peek_days": 15, "peek_min": 200,
        "bonus_days": 5, "star_days": 1.5,
        # crises follow progress: none in stage 1, then one after every few new passes, with a long real-time gap
        "crisis_start_stage": 2, "crisis_every": 3, "crisis_gap_min": 5}


# Hints toward the Efficient star in plain Python, for stage 1 before numpy opens.
PLAIN_HINTS = {
 "billing": ["Python's own sum() adds up a whole list in one call, so you don't need a loop of your own.", "total = sum(premiums) does the lot."],
 "overdue": ["One pass to count and one call to find the largest is about as lean as plain Python gets here.", "len([d for d in days_late if d > 30]) counts them, and max(days_late) finds the worst."],
 "biggest": ["max() finds the biggest premium in one call, and a list's .index() finds where it sits.", "top_premium = max(premiums), then top_index = premiums.index(top_premium)."],
 "commission": ["One loop that adds each policy's commission straight onto a running total is as lean as plain Python gets here.", "Use min(p, 5000) and max(p - 5000, 0) inside the loop instead of an if and else, so each policy costs one line."],
 "brokers": ["One loop that adds each premium onto its broker's total is as lean as it gets; then one max() call.", "by_broker[b] = by_broker.get(b, 0) + p in the loop, then max(by_broker, key=by_broker.get)."],
 "doublepay": ["One loop with a set of what you've seen is as lean as plain Python gets here.", "Inside the loop: if r in seen, add a to refund and add r to a second set. Always add r to seen."],
 "streaks": ["Let the string methods do the inner work, so each policy costs only a few lines.", "Use \"M\" not in h, \"MMM\" in h, and max(map(len, h.replace(\"P\", \" \").split()), default=0) for each policy's longest run."],
 "reconcile": ["Tidy and split each line in a single expression, so each line of the statement costs only a few ticks.", "parts = line.strip().upper().replace(\",\", \" \").replace(\"R\", \"\").split(), then received.get(ref, 0) + amount. One loop over the statement, one over billed."],
 "monthend": ["Do everything in a single loop over zip(premiums, days_late), not one loop per answer.", "Inside that one loop, add to the total, then use an if to count and add up the overdue ones."],
 "avgprem": ["Python's own sum(), len() and min() each do a whole list in one call.", "average = sum(premiums) / len(premiums), and smallest = min(premiums)."],
 "bankbal": ["One loop is all you need: update the balance, then the lowest and the count, each in a line.", "Start lowest at float(\"inf\") and use lowest = min(lowest, balance), and days_negative += balance < 0, so there's no if."],
 "agebands": ["Count two bands with a list comprehension each, and get the third by subtracting.", "n_young = len([a for a in ages if a < 30]); the same for 60+, then n_middle = len(ages) - n_young - n_older."],
 "excess": ["min() and max() together replace the whole if/elif/else chain.", "pay = min(max(c - 1000, 0), 50000), and n_paid = n_paid + (c > 1000), since True counts as 1."],
 "loyalty": ["Do it all in one loop with one if/elif, and add the bonus and the count straight away.", "Inside the loop: if y >= 5 and c == 0, add 0.10 * p and 1; elif y >= 3 and c <= 1, add 0.05 * p and 1."],
 "claimq": ["Stop as soon as a claim doesn't fit, so the loop never walks the rest of the queue.", "for c in queue: if c > left: break; then left = left - c and n_paid = n_paid + 1."],
 "premfn": ["The function can return straight from each branch, so there's no rate variable to set.", "if age < 40: return cover / 1000 * 1.2, and so on; then total = sum([premium(a, c) for a, c in zip(ages, covers)])."],
 "commfn": ["Write the rule in one return line with min() and max(), so each call costs two ticks.", "return 0.10 * min(p, 5000) + 0.05 * max(p - 5000, 0), then a list comprehension for commissions."],
 "prodcount": ["One loop with counts.get() is as lean as plain Python gets here.", "counts[p] = counts.get(p, 0) + 1, then max(counts, key=counts.get)."],
 "ratecard": ["A list comprehension builds every premium in one line.", "premiums = [rates[p] * c / 1000 for p, c in zip(product, cover)], then sum(premiums)."],
 "newclients": ["Set maths answers each question in one line, no loop.", "len(new - old), len(old - new) and len(old & new)."],
 "crosssell": ["Set maths does it: &, | and -.", "len(l & f), len(l | f) and len(l - f)."],
 "polcodes": ["One loop that splits each code once and updates both answers.", "region, product, number = c.split(\"-\"), then an if for FUN and by_region.get(region, 0) + 1."],
 "instalfn": ["A list comprehension calls the function once per client in one line.", "instalments = [instalment(a, f) for a, f in zip(annual, frequency)], and monthly_total = sum(annual) / 12 gives the same total."],
 "lapsefn": ["Make the function one line, and let a list comprehension do the counting.", "return \"MMM\" in history; then lapsed = [is_lapsed(h) for h in history] and sum(lapsed)."],
 "helpers": ["Keep each helper to a single return line.", "loading can be one line too: return 0 if b < 30 else 0.25 if b < 35 else 0.5."],
 "names": ["One loop: tidy, then count in a dictionary.", "clean = \" \".join(n.split()).title(), then counts[clean] = counts.get(clean, 0) + 1."],
}

# Hints toward the Efficient star with every tool open, shown one at a time. They point the way without giving the answer.
GOLD_HINTS = {
 "billing": ["numpy can add up a whole list in one call, so there's no loop at all.", "Look at np.sum. It takes the whole list."],
 "overdue": ["Turn days_late into a numpy array once, then ask questions of the whole array.", "A comparison like d > 30 gives True/False for every policy at once, and True counts as 1 when you add. Arrays also have .max()."],
 "biggest": ["You need the position of the biggest premium, and numpy can find it without a loop.", "Look at .argmax() on an array. It gives the index, and the index gives the premium."],
 "commission": ["Split each premium into the part up to R5 000 and the part above it, for every policy at once.", "np.minimum(a, 5000) is the first part and np.maximum(a - 5000, 0) is the second. Weight them and add the lot."],
 "monthend": ["Each answer is one numpy call on a whole array. The overdue premium uses a True/False mask.", "Make the mask d > 30 once, then use it to pick premiums with p[mask] before you add them up."],
 "brokers": ["pandas can group one list by another in one call.", "pd.Series(premiums).groupby(broker).sum(), then .idxmax()."],
 "doublepay": ["Put both lists in a DataFrame and let pandas spot the repeats.", "df.duplicated('ref') is True for every payment after a policy's first. Use it to pick rows, then .nunique() and .sum()."],
 "streaks": ["pandas' .str methods ask every string a question at once.", "s.str.contains('MMM') for lapses, and s.str.findall('M+') finds every run; .explode().str.len().max() measures the longest."],
 "reconcile": ["Tidy the whole statement as a pandas Series with .str methods, then group the amounts by reference.", "After .str.split(), .str[0] is the reference and .str[1] the amount. Reindex the totals on the billed references with fill_value=0."],
 "avgprem": ["numpy arrays know their own mean and minimum.", "a = np.array(premiums), then a.mean() and a.min()."],
 "bankbal": ["A running total of every day at once is a cumulative sum.", "b = opening + np.cumsum(flows) is the balance after each day. Then b[-1], b.min() and (b < 0).sum()."],
 "agebands": ["Turn ages into an array once, then count with masks.", "(a < 30).sum() counts the young; get the middle band by subtracting."],
 "excess": ["np.clip does the excess and the limit for every claim at once.", "np.clip(c - 1000, 0, 50000).sum(), and (c > 1000).sum()."],
 "loyalty": ["Two masks and two np.where calls pick every client's bonus rate at once.", "np.where((y >= 5) & (c == 0), 0.10, np.where((y >= 3) & (c <= 1), 0.05, 0.0)) * p."],
 "claimq": ["A cumulative sum tells you how much the first k claims cost, for every k.", "c = np.cumsum(queue); the claims paid are the ones where c <= reserve."],
 "premfn": ["Write the function so it works on whole arrays, then call it once.", "Inside, np.where(age < 40, 1.2, np.where(age < 60, 2.5, 6.0)) picks every rate. np.asarray makes plain numbers work too."],
 "commfn": ["np.minimum and np.maximum work on a single number and on a whole array.", "return 0.10 * np.minimum(p, 5000) + 0.05 * np.maximum(np.asarray(p) - 5000, 0), then call it once on the array."],
 "prodcount": ["pandas counts every value in one call.", "pd.Series(products).value_counts(), then .idxmax()."],
 "ratecard": ["pandas can look up every product's rate in one go with .map().", "pd.Series(product).map(rates).to_numpy() * np.array(cover) / 1000."],
 "newclients": ["np.isin asks 'is this in that list?' for every item at once.", "stays = np.isin(yesterday, today); the rest comes from counting and subtracting."],
 "crosssell": ["np.isin gives the overlap in one call.", "n_both = np.isin(life, funeral).sum(); the other two come from lengths."],
 "polcodes": ["pandas .str.split can split every code into columns at once.", "pd.Series(codes).str.split(\"-\", expand=True) gives a column per part."],
 "instalfn": ["Write the function so it works on a whole array, then call it once for each answer.", "return np.asarray(annual) / frequency + fee works on one number and on arrays."],
 "lapsefn": ["Let the function take the whole list and answer for every policy at once.", "pd.Series(history).str.contains(\"MMM\").to_numpy() gives a mask you can count and use to pick premiums."],
 "helpers": ["Make the helpers work on whole arrays, so one call does the book.", "bmi returns np.asarray(weight) / np.asarray(height) ** 2, and np.where picks the loading for every BMI at once."],
 "names": ["pandas .str methods tidy every name at once.", "s.str.split().str.join(\" \").str.title(), then .nunique() and .value_counts().idxmax()."],
 "outliers": ["Every step is one numpy call: filter, mean, std, compare.", "real = amount[amount > 0], then the cut-off, then one mask for the flags."],
 "debitrun": ["Three masks and one np.minimum do the whole run.", "ok = ~np.isnan(premium); manual = ok & (bounced >= 2); go = ok & ~manual. Then pick amounts with each mask."],
 "groupcover": ["Two lookups, one grid, no loops.", "rate[band, smoker.astype(int)] picks every rate at once, and np.minimum(cover[:, None], caps) makes the grid for by_cap."],
 "portfolio": ["Each method is one pandas line; the class just keeps the table in self.df.", "by() is self.df.groupby(col)['premium'].sum(); stressed() checks the factor, then returns Portfolio(self.df.assign(premium=...))."],
 "solvency": ["One Poisson grid, one cumsum along the months, then masks on each row's minimum.", "cash = start_capital + np.cumsum(monthly_premium - counts * claim_size, axis=1); low = cash.min(axis=1)."],
 "bordereau": ["Tidy two columns with .str, merge once, and let groupby add up.", "Use .assign(...) to replace policy_id and amount in one go, merge on policy_id, then groupby product and reindex."],
 "underwriting": ["Every rule is a comparison on a whole column. Build each one as a mask, then combine the masks.", "Use & for and, | for or and ~ for not. Brackets matter: (a > 1) & (b < 2)."],
 "claims": ["Build one True/False mask for 'this claim gets paid', then use it once.", "The mask is two conditions joined with &. Then claim_amount[mask].sum()."],
 "indexation": ["Pick the increase for every policy at once instead of an if inside a loop.", "np.where(condition, value_if_true, value_if_false) works on whole arrays."],
 "lapses": ["Make one mask for lapsed policies and get all four answers from it.", "A mask's .sum() counts the Trues and its .mean() gives the share. premium[mask] picks their premiums."],
 "renewals": ["Two np.where calls cover both increases, and a mask picks the policies that stay.", "Multiply premium by one np.where for age and another for smoker, then pick with the keep mask."],
 "valuation": ["qx is a table you can index with a whole array of ages in one go.", "qx[age] gives every policy's mortality rate at once. Multiply by sum_assured and add up."],
 "rating": ["Work out every policy's age band at once, then look up all the rates in one go.", "age // 10 gives the band for every policy, and rate_per_1000[bands] looks them all up."],
 "quotes": ["Build a grid with one row per policy and one column per future year, then work down the rows.", "age[:, None] + np.arange(10) makes the grid of ages. Index qx with it, and .prod(axis=1) multiplies along each row."],
 "fullval": ["Same grid idea as Quotes: one row per policy, one column per year, no loops.", "np.cumprod(1 - q, axis=1) gives survival to each year. Sum the grid with axis=0 for one total per year."],
 "reports": ["pandas can group the whole table by region in one call.", "Look at .groupby('region')['premium'].sum(), then .idxmax()."],
 "agents": ["Both answers are one pandas call each, with no loop.", "Look at .value_counts() for counting, and groupby then .idxmax() for the top agent."],
 "experience": ["Join the mortality table on once, then let groupby do the banding and adding up.", "merge on age, add the columns you need, then groupby the age band and sum died and expected together."],
 "cleanup": ["Every clean-up step works on a whole column with pandas' .str methods. No loops needed.", "Chain .str.replace(...).astype(float) for amounts, .str.upper().str.startswith('Y') for smokers, and .str.extract for years."],
 "boardpack": ["Merge the two tables once, then group by region for both claims and premiums.", "Divide the two grouped Series straight away: pandas lines them up by region for you."],
 "products": ["Your class can stay as it is. The ticks go on working out every sale's premium.", "Turn rates into a pandas Series, look up every sale's rate with it in one go, and do the sum on arrays."],
 "office": ["Most ticks here are the class itself running, so keep step() short.", "step only needs to update cash, append to history and return. Avoid extra loops or copies inside it."],
 "wallchart": ["Add up the claims for each month without looping over the claims.", "np.bincount(claim_month, weights=claim_amount) adds amounts per month in one call."],
 "codereview": ["Each test only needs one assert. Extra set-up code costs ticks.", "Call instalment directly inside each test, and use pytest.raises for the bad frequency."],
 "launch": ["Work out every sale's premium as one column, then group by product.", "sales['product'].map(rates) looks up every rate at once."],
 "risk": ["Simulate every policy in every scenario at once as one big True/False grid.", "rng.random((sims, len(age))) < q[age] gives deaths for the lot. Sum along axis=1 for each scenario's claims."],
 "catastrophe": ["Draw all the simulated years in one call.", "rng.poisson(expected_claims, sims) gives every year's count. Then compare and take the mean."],
 "orsa": ["Same grid as Risk, plus one Poisson draw for all the catastrophe years.", "Build the deaths grid, add cats * cat_size, then np.quantile for the 99.5% point."],
}

# Every task gets the `shock` variable if a pandemic can reach it.
for d in D:
    if d["id"] in engine.SHOCKED:
        d["inbox"].append(["shock", "mortality multiplier: 1.0 on a normal day, higher in a pandemic"])

# The Efficient star: about as few ticks as the reference answer (`gold`, with numpy and friends),
# or, for stage 1 before numpy opens, the plain-Python answer: a + b*rows ticks (`eff_plain`).
for d in D:
    r = json.loads(engine.run_day(d["id"], 1, 300, FAST[d["id"]], "numpy,pandas,matplotlib,pytest", False))
    assert r["correct"], d["id"]
    d["gold"] = max(r["ticks"] + 2, math.ceil(r["ticks"] * 1.5))
    if d["id"] == "codereview":
        d["gold"] = 60    # more tests shouldn't cost a medal
    # "Show one way" for pandemic-hit tasks uses `shock`, so it still passes during a pandemic.
    if d["id"] in engine.SHOCKED:
        d["solution"] = FIXED["pandemic"][d["id"]]
    d["gold_hints"] = GOLD_HINTS[d["id"]]
    if d["id"] in PLAIN_HINTS:
        a = json.loads(engine.run_day(d["id"], 5, 300, PLAIN[d["id"]], "", False))
        b = json.loads(engine.run_day(d["id"], 5, 3000, PLAIN[d["id"]], "", False))
        assert a["correct"] and b["correct"], d["id"]
        slope = (b["ticks"] - a["ticks"]) / (b["rows"] - a["rows"])
        d["eff_plain"] = [round(a["ticks"] - slope * a["rows"], 2), round(slope, 4)]
        d["plain_hints"] = PLAIN_HINTS[d["id"]]
    d["rows_kind"] = "fifth" if d["id"] in engine.ROWS_FIFTH else "cap" if d["id"] in engine.ROWS_CAP else "all"

here = os.path.dirname(os.path.abspath(__file__))
order = [t for st in STAGES for t in st["tasks"] + [st["boss"]]]
assert sorted(order) == sorted(d["id"] for d in D), "every task in exactly one stage"
D.sort(key=lambda d: order.index(d["id"]))
for d in D:
    d["stage"] = next(i for i, st in enumerate(STAGES) if d["id"] in st["tasks"] + [st["boss"]])
    if any(st["boss"] == d["id"] for st in STAGES):
        d["boss"] = True
    if d["id"] in HARDER:
        d["harder"] = True
json.dump({"desks": D, "stages": STAGES, "old_bosses": OLD_BOSSES, "refund_perks": REFUND_PERKS, "shop": SHOP, "shop_cats": SHOP_CATS, "econ": ECON, "lessons": LESSONS, "intros": INTROS, "events": EVENTS}, open(os.path.join(here, "desks.json"), "w"), indent=1, ensure_ascii=False)
print("desks.json:", len(D), "desks,", len(SHOP), "shop items")
