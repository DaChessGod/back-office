"""Writes desks.json: the desks, the shop and the economy. Edit here, not in the JSON."""
import json, math, os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tests"))
from solutions import FAST, PLAIN, FIXED
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lessons import LESSONS, INTROS, REFERENCE
from courses import COURSES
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

desk("underwriting", "New business", 1.1, "Boolean masks: & | ~",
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


desk("overdue", "Arrears", 0.6, "Counting with if, and keeping a running max",
 "<p>Collections wants to know who's behind on payments. Each number is how many days late a policy's premium is (0 means paid on time).</p>"
 "<ul><li>Count the policies more than 30 days late.</li><li>Find the worst case: the most days any policy is late.</li></ul>",
 [["days_late", "a plain Python list of whole numbers, one per policy"]],
 [["n_overdue", "how many policies are more than 30 days late"], ["worst", "the largest number of days late"]],
 "n_overdue = 0\nworst = 0\nfor d in days_late:\n    # count d if it's more than 30\n    # keep worst as the biggest d seen so far\n    ...\n",
 "<p>Inside the loop you need two <code>if</code> lines: one that adds 1 to <code>n_overdue</code>, and one that replaces <code>worst</code> when <code>d</code> is bigger.</p>"
 "<p><code>max(days_late)</code> also works for the worst case. In stage 2, <code>(d &gt; 30).sum()</code> counts in one tick.</p>")

desk("biggest", "Big policies", 0.4, "Positions in a list: range(len(...)) and .index",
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

desk("indexation", "Annual increase", 0.9, "Choosing per item: np.where",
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

desk("worstweek", "Worst week", 6.0, "Statistics on arrays: a rolling total",
 "<p>The reinsurer's storm cover is priced on the worst seven days in a row, not the worst single day. <code>daily</code> is the total claims paid on each day, in order.</p>"
 "<ul><li><code>weekly</code>: an array where <code>weekly[i]</code> is the total of days <code>i</code> to <code>i + 6</code>. So it's 6 shorter than <code>daily</code>.</li>"
 "<li><code>worst_start</code>: the day the worst seven days started.</li><li><code>worst_total</code>: the total for those seven days.</li></ul>",
 [["daily", "numpy array: claims paid on each day, in order"]],
 [["weekly", "every seven-day total"], ["worst_start", "where the worst one starts"], ["worst_total", "its total"]],
 "weekly = ...\nworst_start = ...\nworst_total = ...\n",
 "<p>Adding up seven numbers for every day is a loop inside a loop. There's a trick: a running total (<code>np.cumsum</code>) means any seven-day total is one subtraction of two running totals.</p>"
 "<p>Put a 0 in front of the running total so the first week works too, then subtract the array from itself shifted by 7.</p>")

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
 "<p>Beat this to open stage 6.</p>",
 [["policies", "DataFrame: policy_id, product"], ["claims", "DataFrame of text: claim_id, policy_id, amount"]],
 [["recovery_by_product", "Series: recovery per product"], ["total_recovery", "all recoveries added up"]],
 "cl = claims.drop_duplicates()\n# tidy policy_id and amount, merge on the product, work out each recovery\nrecovery_by_product = ...\ntotal_recovery = ...\n",
 "<p>Tidy before you merge, or the ids won't match: <code>.str.strip().str.upper()</code>. Amounts: <code>.str.replace(\"R\", \"\").str.replace(\" \", \"\").astype(float)</code>.</p>"
 "<p>After the merge, <code>.clip(lower=0)</code> keeps the part above R50 000 from going negative. Group by product, then <code>.reindex(...)</code> with <code>fill_value=0</code> puts in any product with no big claims.</p>")

# ---- practice: more goes at each stage 1 idea, in other corners of the office
desk("abovavg", "Above average", 0.7, "Practice: two passes over one list",
 "<p>Pricing wants to know how lopsided today's premiums are: the <b>average</b> premium, and <b>how many</b> premiums are above it.</p>"
 "<p>You can't count the ones above the average until you know the average, so this takes two goes through the list.</p>",
 [["premiums", "a plain Python list of today's premiums"]],
 [["average", "the average premium"], ["n_above", "how many premiums are above the average"]],
 "average = ...\nn_above = ...\n",
 "<p>First pass: a running total, divided by how many premiums there are. Second pass: walk the list again and count every premium bigger than that average.</p>"
 "<p>The second pass is a loop with an <code>if</code> that adds 1 to a count for each premium over the average.</p>")
desk("bankbal", "Bank balance", 0.7, "Practice: a running balance",
 "<p>Treasury tracks the company's current account. It starts the period at <code>opening</code>, and each number in <code>flows</code> is one day's net cash in (positive) or out (negative), in order.</p>"
 "<ul><li><code>closing</code>: the balance after the last day.</li><li><code>lowest</code>: the lowest balance at the end of any day.</li><li><code>days_negative</code>: how many days ended overdrawn (below 0).</li></ul>",
 [["opening", "the balance before the first day"], ["flows", "a list of daily net cash flows, in order"]],
 [["closing", "the final balance"], ["lowest", "the lowest end-of-day balance"], ["days_negative", "days that ended below 0"]],
 "balance = opening\nlowest = ...\ndays_negative = 0\nfor f in flows:\n    balance = balance + f\n    # update lowest and days_negative\n    ...\nclosing = balance\n",
 "<p>The balance is a running total that starts at <code>opening</code>. After adding each day's flow, compare it with the lowest so far and check whether it's below 0.</p>"
 "<p>Careful: <code>lowest</code> is the lowest balance <i>after</i> a day, so don't start it at <code>opening</code> unless you then also check every day. Starting it at <code>float(\"inf\")</code> is the safe way.</p>")

desk("agebands", "Age bands", 0.7, "Practice: if, elif and else",
 "<p>Marketing wants today's applicants split into three age bands:</p>"
 "<ul><li>young: under 30;</li><li>middle: 30 to 59;</li><li>older: 60 and up.</li></ul>"
 "<p>Every applicant lands in exactly one band. That's what <code>if</code>, <code>elif</code> and <code>else</code> are for: Python tries each test in turn and runs only the first one that's true.</p>",
 [["ages", "a plain Python list of ages"]],
 [["n_young", "how many are under 30"], ["n_middle", "how many are 30 to 59"], ["n_older", "how many are 60 or older"]],
 "n_young = 0\nn_middle = 0\nn_older = 0\nfor a in ages:\n    if a < 30:\n        ...\n    elif ...:\n        ...\n    else:\n        ...\n",
 "<p>Once <code>a &lt; 30</code> has failed, you already know <code>a</code> is at least 30, so the <code>elif</code> only needs <code>a &lt; 60</code>.</p>"
 "<p>Check: the three counts should add up to <code>len(ages)</code>.</p>")

desk("excess", "Claim excess", 1.2, "Practice: if, elif and else with amounts",
 "<p>Household claims have an excess and a limit:</p>"
 "<ul><li>the first R1 000 of every claim is the client's own (so a claim of R1 000 or less pays nothing);</li>"
 "<li>above that, the insurer pays the amount minus R1 000;</li><li>but never more than R50 000 on one claim.</li></ul>"
 "<p>Work out the total paid today, and how many claims got something.</p>",
 [["claims", "a plain Python list of claim amounts"]],
 [["total_paid", "the total the insurer pays"], ["n_paid", "how many claims pay more than 0"]],
 "total_paid = 0\nn_paid = 0\nfor c in claims:\n    if c <= 1000:\n        pay = 0\n    elif ...:\n        pay = 50000\n    else:\n        pay = ...\n    ...\n",
 "<p>The limit kicks in when <code>c - 1000</code> is more than 50 000. Order matters in an <code>elif</code> chain: test the excess first, then the limit, then the normal case.</p>"
 "<p>Shortcut: <code>min(max(c - 1000, 0), 50000)</code> does all three rules in one line.</p>")

desk("loyalty", "Loyalty bonus", 0.7, "Mixing it up: and, or, elif in one loop",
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

desk("premfn", "Premium rule", 1.0, "Functions: def and return",
 "<p>The pricing team wants its rule written once as a <b>function</b>, so every desk can use the same one:</p>"
 "<ul><li>rate per R1 000 of cover: 1.2 under age 40, 2.5 from 40 to 59, 6.0 from 60;</li><li>premium = cover / 1000 &times; rate.</li></ul>"
 "<p>Write <code>premium(age, cover)</code>, then use it to add up the premiums for today's applicants. The office tests your function on a few ages of its own, including the ones on the edges.</p>",
 [["ages", "a list of applicant ages"], ["covers", "a list of cover amounts, same order"]],
 [["premium", "your function: premium(age, cover) gives back one premium"], ["total", "the total premium for today's applicants"]],
 "def premium(age, cover):\n    # work out the rate, then give back the premium\n    ...\n\ntotal = 0\nfor a, c in zip(ages, covers):\n    total = total + premium(a, c)\n",
 "<p>A function's body is indented under <code>def</code>. <code>return</code> hands a value back to whoever called it; without one, the function gives back <code>None</code>.</p>"
 "<p>Inside, an <code>if</code> / <code>elif</code> / <code>else</code> picks the rate. Check the edges: age 40 pays 2.5, and age 60 pays 6.0.</p>")

desk("trimfn", "Trimmed average", 0.7, "Mixing it up: a function that takes a whole list",
 "<p>Sales wants to compare branches by a normal day's sales. A plain average is no good: one branch had a huge one-off deal, another had a day the system was down. So finance uses a <b>trimmed average</b>: sort the days, drop the <code>cut</code> smallest and the <code>cut</code> biggest, and average what's left.</p>"
 "<ul><li><code>trimmed_mean(values, cut=1)</code>: the trimmed average of a list. If you leave out <code>cut</code>, it drops one from each end.</li>"
 "<li><code>by_branch</code>: a dictionary from each branch to its trimmed average (with <code>cut=1</code>).</li>"
 "<li><code>best_branch</code>: the branch with the highest one.</li></ul>",
 [["sales", "a dictionary: each branch name to its list of daily sales"]],
 [["trimmed_mean", "your function"], ["by_branch", "dict: branch to trimmed average"], ["best_branch", "the branch with the highest"]],
 "def trimmed_mean(values, cut=1):\n    ...\n\nby_branch = ...\nbest_branch = ...\n",
 "<p><code>sorted(values)</code> gives a new list from smallest to biggest. A slice can then drop both ends at once; think about where it should stop when <code>cut</code> is 0.</p>"
 "<p>Loop over the dictionary's keys to fill <code>by_branch</code>, then find the key with the biggest value.</p>")
desk("prodcount", "Product counts", 0.4, "Dictionaries: counting per name",
 "<p>Sales want to know how many of each product sold today, and which sold most.</p>"
 "<p>A <b>dictionary</b> maps keys to values, like <code>{\"Funeral\": 12, \"Life\": 7}</code>. You don't need to know the product names in advance: add each key the first time you see it.</p>",
 [["products", "a list of product names, one per sale"]],
 [["counts", "dict: product name to how many sold"], ["most_common", "the product that sold most"]],
 "counts = {}\nfor p in products:\n    # add 1 to this product's count (it may be new)\n    ...\nmost_common = ...\n",
 "<p><code>counts.get(p, 0)</code> gives the count so far, or 0 if <code>p</code> isn't in the dictionary yet. Add 1 and store it back with <code>counts[p] = ...</code>.</p>"
 "<p><code>max(counts, key=counts.get)</code> gives the key with the biggest value.</p>")

desk("ratecard", "Rate card", 0.7, "Practice: looking things up in a dictionary",
 "<p>Today's rate card arrives as a dictionary: <code>rates[\"Funeral\"]</code> is the rate per R1 000 of cover for funeral policies. The rates move a little every day.</p>"
 "<p>Each sale's premium is its product's rate &times; cover / 1000. Work out every premium, in order, and the total.</p>",
 [["rates", "dict: product name to rate per R1 000"], ["product", "a list of product names, one per sale"], ["cover", "a list of cover amounts, same order"]],
 [["premiums", "one premium per sale, in order"], ["total", "the total of today's premiums"]],
 "premiums = []\nfor p, c in zip(product, cover):\n    ...\ntotal = ...\n",
 "<p>Square brackets look a key up: <code>rates[p]</code>. Then multiply by <code>c / 1000</code> and append.</p>"
 "<p>Print <code>rates</code> in the scratchpad first to see what today's card looks like.</p>")

desk("newclients", "New and lost clients", 1.2, "Sets: what's new, what's gone",
 "<p>Two lists of client ids arrive: yesterday's in-force clients and today's. Each id appears at most once in each list.</p>"
 "<ul><li><code>n_new</code>: clients in today's list who weren't there yesterday.</li><li><code>n_lost</code>: clients who were there yesterday but are gone today.</li><li><code>n_stayed</code>: clients in both.</li></ul>"
 "<p>A <b>set</b> holds each value once and answers <code>x in s</code> instantly, however big it is. Two sets can be compared in one go.</p>",
 [["yesterday", "a list of client ids"], ["today", "a list of client ids"]],
 [["n_new", "how many joined"], ["n_lost", "how many left"], ["n_stayed", "how many are in both"]],
 "old = set(yesterday)\nnew = set(today)\nn_new = ...\nn_lost = ...\nn_stayed = ...\n",
 "<p>Set maths: <code>new - old</code> is what's in today but not yesterday, <code>old &amp; new</code> is what's in both. <code>len(...)</code> counts them.</p>"
 "<p>Looping works too: <code>if t not in old:</code> for each <code>t</code> in today.</p>")

desk("territory", "Coverage gaps", 0.6, "Practice: building one set from many",
 "<p>Every sales agent covers a patch of postcodes. Today's website leads came from all over, and the sales manager wants to know where the patches don't fit:</p>"
 "<ul><li><code>n_uncovered</code>: how many <i>different</i> postcodes sent a lead that no agent covers.</li>"
 "<li><code>n_shared</code>: how many postcodes are in two or more agents' patches, where agents could end up calling the same people.</li></ul>",
 [["leads", "a list of postcodes, one per lead (the same postcode can come up many times)"], ["areas", "a dictionary: each agent to the list of postcodes they cover"]],
 [["n_uncovered", "lead postcodes nobody covers"], ["n_shared", "postcodes covered by 2 or more agents"]],
 "n_uncovered = ...\nn_shared = ...\n",
 "<p>Start with an empty set and add every agent's postcodes to it: that's everything covered. Any lead postcode not in it is a gap, and a set of the leads counts each postcode once.</p>"
 "<p>For the shared ones, keep a second set: when a postcode is already in the covered set before you add it, it's shared.</p>")
desk("polcodes", "Policy codes", 0.8, "Text: split a string into parts",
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

desk("instalfn", "Instalments", 0.9, "Functions: default values for arguments",
 "<p>Clients pay their annual premium in 1, 2, 4 or 12 instalments. Billing wants one function for it, <code>instalment(annual, frequency=12, fee=0)</code>:</p>"
 "<ul><li>it gives back <code>annual / frequency + fee</code>;</li><li>if you leave out <code>frequency</code> it means monthly (12), and if you leave out <code>fee</code> it means no fee.</li></ul>"
 "<p>Then use it twice: each client's instalment at their own frequency, and what the whole book would bring in each month if everyone paid monthly.</p>",
 [["annual", "a list of annual premiums"], ["frequency", "a list of payments a year (1, 2, 4 or 12), same order"]],
 [["instalment", "your function, with the defaults"], ["instalments", "each client's instalment at their own frequency"], ["monthly_total", "the total if everyone paid monthly with no fee"]],
 "def instalment(annual, frequency, fee):\n    ...\n\ninstalments = []\nfor a, f in zip(annual, frequency):\n    ...\nmonthly_total = ...\n",
 "<p>A default goes in the <code>def</code> line: <code>def instalment(annual, frequency=12, fee=0):</code>. Then <code>instalment(1200)</code> is 100, <code>instalment(1000, 4)</code> is 250, and <code>instalment(1000, 12, 5)</code> adds a R5 fee.</p>"
 "<p>For <code>monthly_total</code>, call it with just the annual premium and let the default do the rest.</p>")

desk("behindfn", "Months behind", 1.6, "Mixing it up: a function that reads a string from the end",
 "<p>Each policy's last 12 months arrive as one string, oldest month first: <b>P</b> for paid and <b>M</b> for missed, like <code>PPPPMPPPPMMM</code>.</p>"
 "<p>Collections only cares about where each policy stands <i>now</i>: the missed months at the end of the string, since the last payment. Earlier misses were caught up.</p>"
 "<ul><li><code>months_behind(history)</code>: how many months in a row are missed at the end. <code>PPPPMPPPPMMM</code> is 3; a history that ends in P is 0.</li>"
 "<li><code>n_behind</code>: how many policies are behind right now.</li>"
 "<li><code>owed</code>: what they owe altogether: each policy's months behind times its monthly premium.</li></ul>",
 [["history", "a list of 12-letter strings, one per policy"], ["premiums", "a list of monthly premiums, in the same order"]],
 [["months_behind", "your function"], ["n_behind", "policies behind now"], ["owed", "months behind times premium, added up"]],
 "def months_behind(history):\n    ...\n\nn_behind = ...\nowed = ...\n",
 "<p>Walk the string backwards and stop at the first P: <code>reversed(history)</code> gives the letters from the end, and <code>break</code> leaves a loop early.</p>"
 "<p>Or let a string method do it: <code>.rstrip(\"M\")</code> takes every M off the end. Compare the lengths before and after.</p>")
desk("helpers", "Underwriting helpers", 1.1, "Mixing it up: small functions that call each other",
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

desk("compfilter", "Quick lists", 0.6, "Comprehensions: a list in one line",
 "<p>Two jobs on today's premiums, both new lists built from the old one:</p>"
 "<ul><li><code>big</code>: just the premiums over R5 000, in the order they came;</li>"
 "<li><code>with_vat</code>: every premium with 15% VAT added (times 1.15).</li></ul>",
 [["premiums", "a list of premiums"]],
 [["big", "the premiums over 5 000"], ["with_vat", "every premium times 1.15"]],
 "big = []\nfor p in premiums:\n    ...\n\nwith_vat = ...\n",
 "<p>A <b>list comprehension</b> builds a list in one line: <code>[p * 1.15 for p in premiums]</code>. Put an <code>if</code> on the end to keep only some: <code>[p for p in premiums if p &gt; 5000]</code>.</p>"
 "<p>It's still a loop underneath, so it costs a tick per premium, but it's shorter and harder to get wrong.</p>")

desk("dictcomp", "Policy lookup", 0.6, "Practice: dictionary comprehensions",
 "<p>Build two lookups from today's lists, so other desks can find a policy's premium by its number:</p>"
 "<ul><li><code>monthly</code>: every policy number to its monthly premium;</li>"
 "<li><code>annual_big</code>: only policies paying R1 000 or more a month, to their premium for the year (12 times).</li></ul>",
 [["policy_ids", "a list of policy numbers"], ["premiums", "the monthly premium for each, in the same order"]],
 [["monthly", "a dict: policy number to premium"], ["annual_big", "a dict: policy number to 12 times its premium, for premiums of 1 000 or more"]],
 "monthly = {}\nannual_big = {}\nfor i, p in zip(policy_ids, premiums):\n    ...\n",
 "<p>A dictionary comprehension uses braces and a colon: <code>{i: p for i, p in zip(policy_ids, premiums)}</code>. The <code>if</code> on the end works the same as in a list one.</p>"
 "<p><code>dict(zip(policy_ids, premiums))</code> builds the first one with no loop of your own.</p>")

desk("compnest", "Rate check", 1.3, "Mixing it up: comprehensions with if and else inside",
 "<p>Underwriting wants each applicant's rate per R1 000 of cover, the total premium, and a head count per age band:</p>"
 "<ul><li>smokers pay 6.0; non-smokers aged 50 or more pay 2.5; everyone else pays 1.2;</li>"
 "<li><code>total</code> is rate &times; cover / 1000, added up;</li>"
 "<li><code>per_band</code> counts applicants per 10-year band (a 47-year-old is in band 40).</li></ul>",
 [["ages", "a list of ages"], ["smoker", "a list of True/False"], ["covers", "a list of cover amounts"]],
 [["rates", "one rate per applicant"], ["total", "the total premium"], ["per_band", "a dict: band to how many applicants"]],
 "rates = []\nfor a, s in zip(ages, smoker):\n    ...\n\ntotal = ...\nper_band = {}\n",
 "<p>An <code>if</code>/<code>else</code> can sit at the front of a comprehension: <code>[6.0 if s else 1.2 for s in smoker]</code>. Chain another for the third rate: <code>6.0 if s else 2.5 if a &gt;= 50 else 1.2</code>.</p>"
 "<p>For the bands, make the list of bands first, then <code>{b: bands.count(b) for b in set(bands)}</code>.</p>")

desk("superpy", "Super boss: The great migration", 6.0, "Super boss: functions, text, dictionaries, sets of rules and a ledger in order",
 "<p>The old policy system is being switched off. All you get from it is its ledger: every event since January, one line each, oldest first. Replay it to rebuild today's book.</p>"
 "<ul><li><b>NEW</b>|policy|product|cover|premium starts a policy (if that number doesn't exist yet).</li>"
 "<li><b>LAPSE</b> stops an active policy. <b>REINSTATE</b> brings a lapsed one back.</li>"
 "<li><b>COVER</b>|policy|new cover changes an active policy's cover, and its premium in proportion (old premium &times; new cover / old cover, rounded to cents).</li>"
 "<li><b>PREM</b>|policy|new premium sets an active policy's premium.</li>"
 "<li>Any other line is <b>rejected</b>: a NEW for a number that exists, anything for a number that doesn't, a LAPSE on a lapsed policy, a REINSTATE on an active one, a COVER or PREM on a lapsed one, or a kind the system doesn't know.</li></ul>"
 "<p>The old system was sloppy: kinds and policy numbers can be in lower case, fields can have spaces round them, and amounts can look like <code>R 250 000</code> or <code>182,50</code>. Write <code>parse_amount(text)</code> to read any of them; the office tests it on its own cases.</p>"
 "<p>Then give the number of active policies, their total premium, active policies per product code, how many lines were rejected and how many reinstatements worked.</p>"
 "<p>This one is optional. It's much harder than the boss, and it pays a lot.</p>",
 [["ledger", "a list of text lines, oldest first, like 2026-01-03|NEW|P00012|LIF|R 250 000|182.50"]],
 [["parse_amount", "your function: text to a number"], ["n_active", "active policies at the end"], ["active_premium", "their total premium"],
  ["by_product", "a dict: product code to active policies"], ["n_rejected", "lines rejected"], ["n_reinstated", "reinstatements that worked"]],
 "def parse_amount(text):\n    ...\n\npolicies = {}      # policy number -> a dict of its details\nn_rejected = 0\nn_reinstated = 0\nfor line in ledger:\n    parts = line.split(\"|\")\n    ...\n",
 "<p>Keep a dictionary from policy number to a small dictionary of its details: product, cover, premium and whether it's active. Each line looks up its policy with <code>.get()</code>, then one <code>if</code>/<code>elif</code> chain decides what happens; the final <code>else</code> counts a rejection.</p>"
 "<p>Tidy before you compare: <code>.strip()</code> each part and <code>.upper()</code> the kind and number. <code>parse_amount</code> can drop R and spaces with <code>.replace</code> and turn a comma into a point.</p>")

desk("fraudflags", "Fraud desk", 1.0, "Practice: building a mask from several rules",
 "<p>The fraud team has two red flags for a claim, and wants every claim that raises either one:</p>"
 "<ul><li>the claim is more than three times the policy's own average claim; or</li>"
 "<li>the policy started less than 60 days ago, and the claim isn't for a hospital stay.</li></ul>"
 "<p>They want the flags themselves, how many claims are flagged, and the rand value at stake.</p>",
 [["claim", "array: today's claim amounts"], ["avg_claim", "array: each policy's average claim until now"],
  ["days_since_start", "array: days since the policy started"], ["hospital", "array of True/False: a hospital claim"]],
 [["flagged", "one True/False per claim"], ["n_flagged", "how many are flagged"], ["flagged_value", "the total of the flagged claims"]],
 "flagged = []\nfor i in range(len(claim)):\n    f = ...\n    flagged.append(f)\nn_flagged = ...\nflagged_value = ...\n",
 "<p>Each rule is a mask. The second one is two masks joined with <code>&amp;</code>, and <code>~hospital</code> flips True and False. Join the two rules with <code>|</code>.</p>"
 "<p>Brackets matter: <code>a | (b &amp; ~c)</code>. Then <code>claim[flagged].sum()</code>.</p>")

desk("unclaimed", "Unclaimed benefits", 0.6, "Practice: filtering with a mask",
 "<p>The regulator is asking about benefits that are owed but never paid: the life insured has died, and nobody has claimed. "
 "The office wants to trace the families, oldest cases first.</p>"
 "<p>Find how many there are, the money owed, the longest wait in days, and how many have waited more than a year.</p>",
 [["died", "array of True/False"], ["paid", "array of True/False: the benefit was paid"],
  ["benefit", "array: the benefit on each policy"], ["days_since_death", "array: days since the death (0 if alive)"]],
 [["n_unclaimed", "deaths not paid"], ["unclaimed_total", "the benefits owed on them"], ["oldest", "the most days any of them has waited"],
  ["urgent", "how many have waited more than 365 days"]],
 "n_unclaimed = 0\nunclaimed_total = 0\noldest = 0\nurgent = 0\nfor i in range(len(died)):\n    ...\n",
 "<p>One mask does it: <code>u = died &amp; ~paid</code>. Use it to filter: <code>benefit[u].sum()</code>, <code>days_since_death[u].max()</code>.</p>"
 "<p>For the urgent ones, join <code>u</code> with a second comparison.</p>")

desk("discounts", "Loyalty discounts", 1.0, "Practice: choosing between several values with np.where or np.select",
 "<p>Marketing is rewarding long-standing clients with a discount off this year's premium:</p>"
 "<ul><li>10 years or more: 15% off;</li><li>5 to 9 years: 10% off;</li><li>2 to 4 years: 5% off;</li><li>under 2 years: nothing.</li></ul>"
 "<p>Work out each client's new premium and what the discount costs the company in total.</p>",
 [["years", "array: years each client has been with us"], ["premium", "array: this year's premium before any discount"]],
 [["new_premium", "each premium after its discount"], ["total_discount", "the total rand given away"]],
 "new_premium = []\nfor y, p in zip(years, premium):\n    ...\ntotal_discount = ...\n",
 "<p><code>np.where</code> inside <code>np.where</code> handles three or four choices. <code>np.select</code> is tidier: a list of masks, a list of values, and a default.</p>"
 "<p>Order matters in <code>np.select</code>: the first mask that's True wins, so put 10 years first.</p>")

desk("describe", "Claims dashboard", 1.0, "Statistics: mean, median, standard deviation and percentiles",
 "<p>Every morning the head of claims looks at one dashboard. Fill it in from today's claim amounts:</p>"
 "<ul><li>the mean and the median claim;</li><li>the standard deviation (numpy's <code>np.std</code>, which divides by n);</li>"
 "<li>the 90th and 99th percentiles (numpy's <code>np.percentile</code>, its usual method);</li>"
 "<li>the share of claims over R100 000, as a fraction between 0 and 1.</li></ul>"
 "<p>Claims are skewed: a few huge ones pull the mean far above the median. That gap is the first thing the head of claims looks at.</p>",
 [["claims", "array of today's claim amounts"]],
 [["mean", "the mean claim"], ["median", "the median claim"], ["std", "the standard deviation"], ["p90", "the 90th percentile"],
  ["p99", "the 99th percentile"], ["share_big", "the fraction of claims over 100 000"]],
 "mean = ...\nmedian = ...\nstd = ...\np90 = ...\np99 = ...\nshare_big = ...\n",
 "<p>Arrays have <code>.mean()</code> and <code>.std()</code>. numpy has <code>np.median(a)</code> and <code>np.percentile(a, 90)</code>; give percentile a list, <code>[90, 99]</code>, to get both at once.</p>"
 "<p>The mean of a mask is the fraction of Trues: <code>(claims &gt; 100_000).mean()</code>.</p>")

desk("zscores", "Branch league", 1.5, "Practice: standardising with z-scores",
 "<p>Sales wants to know which branches had a remarkable month, good or bad. A branch's <b>z-score</b> is how many standard deviations its sales sit from the average branch:</p>"
 "<p><code>z = (sales - mean) / std</code>, using <code>np.std</code> (dividing by n).</p>"
 "<p>Branches above 2 get a bonus; branches below -2 get a visit from head office.</p>",
 [["sales", "array: this month's sales per branch"]],
 [["z", "one z-score per branch"], ["stars", "branches with z above 2"], ["concerns", "branches with z below -2"]],
 "z = []\nfor x in sales:\n    ...\nstars = ...\nconcerns = ...\n",
 "<p>Arithmetic on an array works item by item, and a number like <code>sales.mean()</code> stretches to fit: <code>(sales - sales.mean()) / sales.std()</code> is the lot.</p>"
 "<p>Then count with masks: <code>(z &gt; 2).sum()</code>.</p>")

desk("vecfn", "Broker statements", 0.7, "Functions that take whole arrays",
 "<p>Brokers keep commission out of what they pay us. We receive the premium less their commission, and commission is capped at 35% however generous the broker's contract says it is.</p>"
 "<p>Write <code>net_premium(premium, commission)</code>. The office tests it on single numbers and on whole arrays, so it must work on both. Then use it on today's statements.</p>",
 [["premiums", "array of gross premiums"], ["commission", "array of commission rates, like 0.2 for 20%"]],
 [["net_premium", "your function"], ["net", "the net premium on each statement"], ["net_total", "the total we receive"]],
 "def net_premium(premium, commission):\n    ...\n\nnet = ...\nnet_total = ...\n",
 "<p>Write the function with numpy operations and it works on a number and on an array alike: <code>np.minimum(commission, 0.35)</code> caps one rate or a million.</p>"
 "<p>Python's <code>min()</code> and an <code>if</code> only work on single numbers; on an array they raise an error.</p>")

desk("pvfn", "Settlement values", 0.9, "Practice: a function with a power, on arrays",
 "<p>Some big claims are agreed now but paid in instalments over the years ahead. A rand paid in <code>years</code> years is worth less today, so the reserve holds each claim's <b>present value</b>: <code>amount / (1 + rate) ** years</code>.</p>"
 "<ul><li><code>pv(amount, rate, years)</code>: the present value. The office tests it on single numbers and on whole arrays, so it must work on both.</li>"
 "<li><code>values</code>: the present value of every claim today.</li>"
 "<li><code>saving</code>: how much less the reserve needs than the claims' face values added up.</li></ul>",
 [["amount", "numpy array: what each claim will pay"], ["years", "numpy array: how many years until it's paid"], ["rate", "the interest rate, like 0.08"]],
 [["pv", "your function"], ["values", "every claim's present value"], ["saving", "face value less present value, in total"]],
 "def pv(amount, rate, years):\n    ...\n\nvalues = ...\nsaving = ...\n",
 "<p><code>**</code> raises to a power, and like <code>+</code> and <code>/</code> it works number by number on whole arrays.</p>"
 "<p>A claim paid now (0 years) is worth exactly its amount, since anything to the power 0 is 1.</p>")
desk("supernumpy", "Super boss: Hailstorm night", 5.0, "Super boss: masks, np.select, percentiles and bincount on a flood of claims",
 "<p>A hailstorm hit overnight, and twice the usual number of motor claims is waiting. Triage every one:</p>"
 "<ul><li><b>Refuse</b> (decision 0, pays nothing) anything reported more than 168 hours after the storm.</li>"
 "<li><b>Write-off</b> (decision 3) when the claim is more than 60% of the sum insured: pay the sum insured less the excess.</li>"
 "<li><b>Auto-approve</b> (decision 1) claims of R15 000 or less with at least 2 photos, no prior claims, reported within 72 hours: pay the claim (at most the sum insured) less the excess, never below zero.</li>"
 "<li>Everything else gets an <b>assessor</b> (decision 2), who usually agrees to 90% of the claim: pay that less the excess, never below zero.</li></ul>"
 "<p>The rules apply in that order. Write <code>payout_for(claim, insured, excess, hours, photos, prior)</code> for one claim (the office tests it), then give every decision and payout, "
 "the 95th percentile of the payouts that pay something, the total paid in each of the 5 regions (numbered 0 to 4), and how many days the 40 assessors need at 6 visits each a day (round up).</p>"
 "<p>This one is optional. It's much harder than the boss, and it pays a lot.</p>",
 [["claim", "array of claim amounts"], ["sum_insured", "array"], ["excess", "array"], ["region", "array of region numbers, 0 to 4"],
  ["hours", "array: hours after the storm it was reported"], ["photos", "array: photos sent"], ["prior_claims", "array: earlier claims on the policy"]],
 [["payout_for", "your function for one claim"], ["decision", "0, 1, 2 or 3 per claim"], ["payout", "what each claim pays"],
  ["p95", "95th percentile of payouts above zero"], ["region_total", "5 totals, region 0 first"], ["assessor_days", "days of assessor visits, rounded up"]],
 "def payout_for(claim, insured, excess, hours, photos, prior):\n    ...\n\ndecision = ...\npayout = ...\np95 = ...\nregion_total = ...\nassessor_days = ...\n",
 "<p>Make one mask per rule, each excluding the ones before it: <code>refuse</code>, then <code>wo = ~refuse &amp; (...)</code>, and so on. <code>np.select([refuse, wo, auto], [0, 3, 1], 2)</code> turns them into decisions; the same call with amounts gives the payouts.</p>"
 "<p><code>np.bincount(region, weights=payout, minlength=5)</code> adds up the payouts per region in one go. A function written with <code>np.asarray</code> and numpy operations works for one claim and for all of them.</p>")

desk("pensaudit", "Transfer audit", 1.1, "Practice: a lookup used to check other numbers",
 "<p>Pensioners moving to another fund get a transfer value, and the auditor thinks some were quoted too low. The fair value is the yearly pension times <code>ax[age]</code>, the value today of R1 a year for life from that age.</p>"
 "<ul><li><code>fair</code>: every pensioner's fair transfer value.</li>"
 "<li><code>n_short</code>: how many quotes are more than 2% below fair.</li>"
 "<li><code>shortfall</code>: for those quotes only, how much below fair they are, added up.</li>"
 "<li><code>worst</code>: the position of the pensioner quoted furthest below fair, in rand.</li></ul>",
 [["age", "numpy array of ages"], ["pension", "numpy array: yearly pension"], ["quoted", "numpy array: the transfer value they were quoted"], ["ax", "numpy array: annuity value by age"]],
 [["fair", "fair transfer values"], ["n_short", "quotes more than 2% short"], ["shortfall", "how short those are, in total"], ["worst", "position of the biggest gap"]],
 "fair = ...\nn_short = ...\nshortfall = ...\nworst = ...\n",
 "<p>\"More than 2% below fair\" means the quote is less than 98% of fair.</p>"
 "<p><code>argmax</code> gives the position of the biggest value in an array.</p>")
desk("twoway", "Term rates", 1.0, "Two-way lookup: table[row, column]",
 "<p>Term life is priced from a grid: rows are age bands, columns are policy terms. <code>rates[2, 1]</code> is the rate per R1 000 of cover for someone in their 40s taking a 10-year term.</p>"
 "<ul><li>Row: <code>(age - 20) // 10</code>, so 20s are row 0 and 60s are row 4.</li>"
 "<li>Column: terms of 5, 10, 15 and 20 years are columns 0 to 3, so <code>term // 5 - 1</code>.</li></ul>"
 "<p>Premium is the rate times cover over 1 000. Quote everyone on today's list and give the total.</p>",
 [["age", "numpy array, 20 to 69"], ["term", "numpy array: 5, 10, 15 or 20"], ["cover", "numpy array of cover"], ["rates", "numpy array, 5 age bands by 4 terms"]],
 [["premium", "each applicant's premium"], ["total", "all premiums added up"]],
 "premium = []\nfor i in range(len(age)):\n    row = ...\n    col = ...\n    premium.append(...)\ntotal = ...\n",
 "<p>A 2D array takes two index arrays at once: <code>rates[rows, cols]</code> picks one cell per applicant, where <code>rows</code> and <code>cols</code> are arrays of the same length.</p>")

desk("ratemoves", "Rate review", 1.1, "Practice: two grids, compared",
 "<p>The new term rate grid is out. Rows are age bands (<code>(age - 20) // 10</code>) and columns are terms (<code>term // 5 - 1</code>), the same layout as on Term rates. Before it goes live, the actuaries want to see what it does to the book:</p>"
 "<ul><li><code>change</code>: for every policy, its new rate less its old rate.</li>"
 "<li><code>n_up</code>: how many policies' rates go up.</li>"
 "<li><code>worst_row</code> and <code>worst_col</code>: the row and column of the cell in the grid that went up the most.</li></ul>",
 [["age", "numpy array of ages"], ["term", "numpy array of terms (5, 10, 15 or 20 years)"], ["old_rates", "the old grid, 5 rows by 4 columns"], ["new_rates", "the new grid, the same shape"]],
 [["change", "new rate less old rate, per policy"], ["n_up", "policies whose rate goes up"], ["worst_row", "row of the biggest rise"], ["worst_col", "column of the biggest rise"]],
 "change = ...\nn_up = ...\nworst_row = ...\nworst_col = ...\n",
 "<p>Two grids of the same shape subtract cell by cell, so you can work out every cell's move once and then look the policies up in that.</p>"
 "<p><code>argmax</code> on a grid gives one flat position; <code>np.unravel_index</code> turns it back into a row and a column.</p>")
desk("scenarios", "Planning scenarios", 3.6, "Practice: broadcasting a column against a row of scenarios",
 "<p>Finance is planning the next five years and wants premium income under four scenarios. Each scenario has a yearly premium growth and a yearly lapse rate.</p>"
 "<p>After five years a policy's premium income is <code>premium &times; ((1 + growth) &times; (1 - lapse)) ** 5</code>, worked out for every policy in every scenario.</p>"
 "<p>Give the full table (one row per policy, one column per scenario), the total for each scenario, and the number of the worst scenario (0 to 3).</p>",
 [["premium", "numpy array: each policy's premium today"], ["growth", "numpy array of 4 growth rates"], ["lapse", "numpy array of 4 lapse rates"]],
 [["projected", "a table, policies by scenarios"], ["totals", "4 totals, one per scenario"], ["worst", "the scenario number with the lowest total"]],
 "projected = []\nfor p in premium:\n    row = []\n    for s in range(4):\n        row.append(...)\n    projected.append(row)\ntotals = ...\nworst = ...\n",
 "<p><code>premium[:, None]</code> is a column; <code>((1 + growth) * (1 - lapse)) ** 5</code> is a row of 4. Multiply them and numpy broadcasts a full table.</p>"
 "<p><code>.sum(axis=0)</code> adds down each column, and <code>np.argmin</code> gives the position of the smallest.</p>")

desk("superlookup", "Super boss: The pension fund", 6.0, "Super boss: 2D lookups, broadcasting over years, cumprod and discounting",
 "<p>The trustees of a staff pension fund want to know whether today's contributions pay for the pensions they promise. Value every member, year by year, for the next 45 years (<code>t = 0</code> to 44):</p>"
 "<ul><li>Chance alive at the start of year <code>t</code>: 1 for <code>t = 0</code>, then the product of <code>1 - qx[sex, age + k]</code> for every earlier year <code>k</code>. Ages never go past 120.</li>"
 "<li>Contribution in year <code>t</code>: 15% of salary, and salary grows 5% a year (<code>salary &times; 1.05 ** t</code>), paid only while <code>age + t</code> is under 65.</li>"
 "<li>Money in year <code>t</code> is worth <code>1.07 ** -t</code> today.</li>"
 "<li><code>pv_contrib</code>: the sum over the years of chance alive &times; contribution &times; discount.</li>"
 "<li>At 65 the member gets a pension of 2.5% &times; years until 65 &times; final salary, where final salary is <code>salary &times; 1.05 ** (years - 1)</code>. "
 "It's worth <code>annuity[sex, 65]</code> per rand a year at 65, so <code>pv_pension</code> is pension &times; that annuity &times; chance alive at 65 &times; <code>1.07 ** -years</code>.</li></ul>"
 "<p>Give both present values for every member, the fund's <code>funding_gap</code> (total pensions minus total contributions) and <code>worst_member</code>, the position of the member whose pension most outweighs their contributions.</p>"
 "<p>This one is optional. It's much harder than the boss, and it pays a lot.</p>",
 [["age", "numpy array, 25 to 60"], ["sex", "numpy array: 0 men, 1 women"], ["salary", "numpy array: salary this year"],
  ["qx", "numpy array, 2 rows (men, women) by 121 ages"], ["pensaudit", "numpy array, 2 rows by 121 ages: value of R1 a year for life"]],
 [["pv_contrib", "one value per member"], ["pv_pension", "one value per member"], ["funding_gap", "total pv_pension minus total pv_contrib"], ["worst_member", "position of the biggest pv_pension - pv_contrib"]],
 "t = np.arange(45)\npv_contrib = ...\npv_pension = ...\nfunding_gap = ...\nworst_member = ...\n",
 "<p>Make a grid of ages, <code>np.minimum(age[:, None] + t, 120)</code>, one row per member and one column per year. <code>qx[sex[:, None], grid]</code> looks up the whole grid in one go.</p>"
 "<p><code>np.cumprod(1 - q, axis=1)</code> gives the chance of surviving to the end of each year; shift it one column right with a column of ones in front (<code>np.hstack</code>) to get the chance alive at the start. "
 "Pick each member's own column at 65 with <code>surv[np.arange(len(age)), 65 - age]</code>.</p>")

desk("safeparse", "Broker uploads", 1.0, "try and except: carry on when a line is junk",
 "<p>Brokers type their premium totals into a web form, and the form takes anything. Most lines are numbers like <code>1250.00</code> or <code>3,400.50</code>; some say <code>n/a</code>, <code>TBC</code> or nothing at all.</p>"
 "<p>Write <code>to_amount(text)</code>: the number (with any commas taken out), or <code>None</code> when the text can't be read as one. The office tests it on a few lines of its own. Then add up everything that can be read, and count the lines that can't.</p>",
 [["amounts", "a list of text, one line per broker"]],
 [["to_amount", "your function: a number, or None"], ["total", "the total of every readable amount"], ["n_bad", "how many lines couldn't be read"]],
 "def to_amount(text):\n    return float(text.replace(\",\", \"\"))   # crashes on 'n/a'. Catch that.\n\ntotal = 0\nn_bad = 0\nfor a in amounts:\n    ...\n",
 "<p>Put the risky line inside <code>try:</code>, and under <code>except ValueError:</code> say what to do instead, here <code>return None</code>. Only that kind of error is caught; anything else still stops the script, which is what you want.</p>")

desk("raisefn", "Quote rules", 1.1, "raise: refuse bad input with a clear error",
 "<p>The quoting system has been giving prices to 15-year-olds and to people asking for R0 of cover. Compliance wants it to refuse instead.</p>"
 "<p>Write <code>quote(age, cover)</code>: cover &times; <code>rate_per_1000[age // 10]</code> / 1000, but <b>raise a ValueError</b> when the age is under 18 or over 70, or the cover isn't above zero. "
 "The office checks it gives the right price and raises on bad input.</p>"
 "<p>Then run today's applications through it: add up the quotes that work, and count the ones it refuses.</p>",
 [["age", "a list of ages"], ["cover", "a list of cover amounts"], ["rate_per_1000", "a list of rates, one per decade of age"]],
 [["quote", "your function"], ["total", "the total of every quote given"], ["n_refused", "how many applications it refused"]],
 "def quote(age, cover):\n    ...\n    return cover * rate_per_1000[age // 10] / 1000\n\ntotal = 0\nn_refused = 0\nfor a, c in zip(age, cover):\n    ...\n",
 "<p><code>raise ValueError(\"age out of range\")</code> stops the function on the spot, and the message travels up to whoever called it.</p>"
 "<p>The caller decides what to do: <code>try: total += quote(a, c)</code> then <code>except ValueError: n_refused += 1</code>.</p>")

desk("fixscript", "The night batch", 0.9, "Reading a traceback and fixing a broken script",
 "<p>Last night's arrears script crashed, and the person who wrote it is on leave. It's already in your editor. Run it, read the error at the bottom (the line number and the last line tell you most of what you need), fix that, and run again. There are three bugs.</p>"
 "<p>What it should do: add up what each policy paid this quarter into <code>paid</code>, then compare it with three months of premium (<code>3 &times; due[policy]</code>) for <b>every</b> policy in <code>policies</code>, including ones that paid nothing. "
 "Count the policies that are short and add up how short they are.</p>",
 [["payments", "a list of dicts: policy, amount (as text)"], ["due", "dict: each policy's monthly premium"], ["policies", "list of every policy"]],
 [["paid", "dict: total paid per policy"], ["n_short", "how many policies paid less than 3 months"], ["short_total", "the total shortfall"]],
 "paid = {}\nfor p in payments:\n    paid[p[\"policy\"]] += p[\"amount\"]\n\nn_short = 0\nshort_total = 0\nfor i in range(len(policies) + 1):\n    pol = policies[i]\n    gap = 3 * due[pol] - paid.get(pol, 0)\n    if gap > 0:\n        n_short += 1\n        short_total += gap\n",
 "<p>A <code>KeyError</code> means a dict was asked for a key it doesn't have yet: <code>paid.get(key, 0)</code> gives 0 instead. A <code>TypeError</code> about adding str and float means a number is still text: <code>float(...)</code> it. "
 "An <code>IndexError</code> means a loop ran one step too far.</p>")

desk("csvread", "Debit order file", 0.8, "Reading a CSV file with the csv module",
 "<p>The bank has dropped this morning's debit order results into the office as <code>debits.csv</code>: one line per debit, with the policy, the amount and whether it was <code>paid</code>, <code>failed</code> or <code>pending</code>.</p>"
 "<p>Finance wants the money collected, how many debits failed, and how much the failed ones were for.</p>",
 [["debits.csv", "a file: policy,amount,status"]],
 [["collected", "the total of paid debits"], ["n_failed", "how many failed"], ["failed_amount", "the total of failed debits"]],
 "import csv\n\nwith open(\"debits.csv\") as f:\n    for row in csv.DictReader(f):\n        print(row)   # each row is a dict\n        break\n\ncollected = ...\nn_failed = ...\nfailed_amount = ...\n",
 "<p><code>csv.DictReader(f)</code> gives one dict per line, keyed by the header: <code>row[\"status\"]</code>. Everything in a CSV is text, so <code>float(row[\"amount\"])</code> before adding.</p>")

desk("jsonread", "Claims export", 0.8, "Practice: JSON files and nested dicts",
 "<p>The claims system exports everything as <code>claims.json</code>: a list of claims, each with an id, a policy, a status and a dict of amounts inside it.</p>"
 "<p>The claims meeting wants how many are still open, the total actually paid, and a count of claims by status.</p>",
 [["claims.json", "a file: a list of claims, each with status and amounts: {claimed, paid}"]],
 [["n_open", "claims with status open"], ["paid_total", "the total of amounts paid"], ["by_status", "dict: status to number of claims"]],
 "import json\n\nwith open(\"claims.json\") as f:\n    claims = json.load(f)\nprint(claims[0])\n\nn_open = ...\npaid_total = ...\nby_status = ...\n",
 "<p><code>json.load(f)</code> turns the file into ordinary lists and dicts. A dict inside a dict is read with two keys: <code>c[\"amounts\"][\"paid\"]</code>.</p>")

desk("writecsv", "Regional summary file", 0.8, "Practice: writing a file",
 "<p>The regional managers want a file, not a number. Write <code>summary.csv</code> into the office: a header line <code>region,policies,premium</code>, then one line per region in alphabetical order, with the number of policies and the total premium to 2 decimals.</p>"
 "<p>For example: <code>Gauteng,214,183402.17</code>.</p>",
 [["region", "a list: each policy's region"], ["premium", "a list: each policy's premium"]],
 [["summary.csv", "the file you write"]],
 "with open(\"summary.csv\", \"w\") as f:\n    f.write(\"region,policies,premium\\n\")\n    ...\n",
 "<p><code>open(name, \"w\")</code> makes a new file, and <code>f.write(...)</code> adds text; put <code>\\n</code> at the end of each line yourself. The <code>with</code> block closes it, which is when it's saved.</p>"
 "<p><code>f\"{x:.2f}\"</code> writes a number with exactly 2 decimals.</p>")

desk("datesdue", "Claims ageing", 1.0, "Dates: date.fromisoformat and subtracting dates",
 "<p>The ombud asks how long claims sit with us. For every open claim, work out how many days since it was notified, then count the ones open more than 30 days and give the oldest.</p>"
 "<p>Dates arrive as text like <code>2026-02-14</code>, and <code>today</code> is today's date in the same form.</p>",
 [["notified", "a list of dates as text"], ["today", "today's date as text"]],
 [["days_open", "days since each claim was notified"], ["n_over_30", "how many are older than 30 days"], ["oldest", "the most days any claim has been open"]],
 "from datetime import date\n\nt = date.fromisoformat(today)\ndays_open = []\nfor d in notified:\n    ...\nn_over_30 = ...\noldest = ...\n",
 "<p><code>date.fromisoformat(\"2026-02-14\")</code> makes a date. Subtract two dates and you get a gap with a <code>.days</code>.</p>"
 "<p>numpy does dates too: <code>np.array(notified, dtype=\"datetime64[D]\")</code> turns the whole list into dates at once, and subtracting <code>np.datetime64(today)</code> gives every gap in one line.</p>")

desk("agecalc", "Age at valuation", 0.9, "Practice: age last birthday from a date of birth",
 "<p>Valuation works with each member's age last birthday on the valuation date. That's the difference in years, less one if this year's birthday hasn't come yet.</p>"
 "<p>Give every member's age, the average age, and how many are 65 or older.</p>",
 [["dob", "a list of dates of birth as text"], ["valuation_date", "the valuation date as text"]],
 [["ages", "age last birthday for each member"], ["mean_age", "the average age"], ["n_65_plus", "how many are 65 or older"]],
 "from datetime import date\n\nv = date.fromisoformat(valuation_date)\nages = []\nfor s in dob:\n    b = date.fromisoformat(s)\n    ...\nmean_age = ...\nn_65_plus = ...\n",
 "<p>A date has <code>.year</code>, <code>.month</code> and <code>.day</code>. Tuples compare item by item, so <code>(v.month, v.day) &lt; (b.month, b.day)</code> is True when the birthday is still to come this year, and True counts as 1.</p>")

desk("graceperiod", "Grace periods", 1.1, "Practice: timedelta and date rules",
 "<p>A policy has 30 days of grace after its premium is due. Look at every premium:</p>"
 "<ul><li>paid on or before the due date: fine;</li><li>paid after the due date but no later than 30 days after it: <b>in grace</b>;</li>"
 "<li>paid more than 30 days late, or not paid and today is already more than 30 days past due: <b>lapsed</b>.</li></ul>"
 "<p>An empty <code>paid_on</code> means not paid yet.</p>",
 [["due", "a list of due dates as text"], ["paid_on", "a list of payment dates as text, or \"\""], ["today", "today's date as text"]],
 [["n_lapsed", "how many lapsed"], ["n_in_grace", "how many were paid in grace"]],
 "from datetime import date, timedelta\n\nt = date.fromisoformat(today)\nn_lapsed = 0\nn_in_grace = 0\nfor d, p in zip(due, paid_on):\n    ...\n",
 "<p><code>d + timedelta(days=30)</code> is the date 30 days on. Work out that limit once per premium, then one <code>if</code>/<code>elif</code> chain sorts it.</p>")

desk("regexids", "Bank references", 1.2, "Regular expressions: re.search and groups",
 "<p>Clients pay by EFT and type whatever they like as the reference: <code>EFT PMT POL-123456</code>, <code>pol 123456 monthly</code>, <code>Ref: POL123456</code>. Some don't mention a policy at all.</p>"
 "<p>Write <code>find_policy(text)</code>: the policy number written as <code>POL-</code> and its 6 digits, or <code>\"\"</code> if there isn't one. "
 "The policy is the letters POL (any case), maybe a dash or a space, then exactly 6 digits. Then count how many payments you matched and add up their amounts.</p>",
 [["narrative", "a list of bank references"], ["amount", "a list of amounts"]],
 [["find_policy", "your function"], ["n_matched", "payments with a policy number"], ["matched_total", "the total of those payments"]],
 "import re\n\ndef find_policy(text):\n    m = re.search(r\"...\", text)\n    ...\n\nn_matched = ...\nmatched_total = ...\n",
 "<p>In a pattern, <code>\\d</code> is any digit, <code>{6}</code> means exactly six, <code>[- ]?</code> is an optional dash or space, and brackets <code>( )</code> capture a part you want back with <code>m.group(1)</code>. "
 "Pass <code>re.I</code> to ignore case. <code>re.search</code> gives <code>None</code> when nothing matches.</p>")

desk("regexphone", "Cellphone clean-up", 1.0, "Practice: re.sub and re.fullmatch",
 "<p>Marketing wants to send SMS reminders, but the cellphone numbers were typed every which way: <code>082 123 4567</code>, <code>+27 82 123 4567</code>, <code>(082) 123-4567</code>, <code>27821234567</code>.</p>"
 "<p>Write <code>clean_phone(text)</code>: take out spaces, dashes and brackets; turn a leading <code>+27</code>, or a leading <code>27</code> on an 11-digit number, into <code>0</code>; "
 "then give it back only if it's a 0, then 6, 7 or 8, then 8 more digits. Otherwise give back <code>\"\"</code>. Count the valid numbers.</p>",
 [["phones", "a list of numbers as typed"]],
 [["clean_phone", "your function"], ["n_valid", "how many are valid cellphone numbers"]],
 "import re\n\ndef clean_phone(text):\n    t = re.sub(r\"[\\s\\-()]\", \"\", text)\n    ...\n\nn_valid = ...\n",
 "<p><code>re.sub(pattern, \"\", t)</code> deletes everything that matches. <code>re.fullmatch(r\"0[6-8]\\d{8}\", t)</code> only matches when the whole string fits; <code>[6-8]</code> is one character from 6 to 8.</p>")

desk("fstring", "Branch report", 0.6, "f-strings: widths, alignment and thousands",
 "<p>The CEO reads the branch report on paper, so the columns have to line up. Each line is the branch name, left-aligned in 12 characters, then its premium right-aligned in 14 characters with thousands commas and 2 decimals. "
 "A last line says <code>Total</code> the same way.</p>"
 "<pre>Sandton          73,084.75\nDurban           52,129.92\nTotal           125,214.67</pre>",
 [["branches", "a list of branch names"], ["premium", "a list of premiums, one per branch"]],
 [["report", "the report, one string with a line per branch and the total"]],
 "lines = []\nfor name, p in zip(branches, premium):\n    lines.append(f\"{name} {p}\")   # fix the widths\nreport = \"\\n\".join(lines)\n",
 "<p>After the colon in <code>{ }</code> comes the format: <code>{name:&lt;12}</code> pads to 12 characters, text on the left; <code>{p:&gt;14,.2f}</code> is 14 wide on the right, commas between thousands, 2 decimals.</p>"
 "<p><code>\"\\n\".join(lines)</code> glues the lines together with a line break between each.</p>")

desk("statement", "Premium reminders", 0.7, "Practice: f-strings with dates",
 "<p>Each client gets a one-line reminder, like <code>Sipho Dlamini: R1,234.50 due 01 April 2026</code>: their name, the amount with commas and 2 decimals, and the due date as day, full month name and year.</p>"
 "<p>Write <code>statement_line(name, amount, due)</code> (the due date comes as text), then join every client's line into <code>letters</code>, one per line.</p>",
 [["names", "a list of client names"], ["amounts", "a list of amounts"], ["due_dates", "a list of due dates as text"]],
 [["statement_line", "your function"], ["letters", "every line, joined with line breaks"]],
 "from datetime import date\n\ndef statement_line(name, amount, due):\n    ...\n\nletters = ...\n",
 "<p>Dates have their own format codes inside an f-string: <code>{d:%d %B %Y}</code> gives <code>01 April 2026</code>. <code>%b</code> would give <code>Apr</code>, which isn't what the letters use.</p>")

desk("monthclose", "Boss: Month-end bank file", 4.0, "Boss: a CSV file, dates, regex, try/except and an f-string summary",
 "<p><b>Boss task.</b> Close last month's books from the bank file <code>bank.csv</code> (date, narrative, amount). The file spills over into the months on either side, so keep only rows whose date is in <code>month</code> (like <code>2026-02</code>).</p>"
 "<ul><li>Some amounts can't be read (<code>n/a</code>, <code>TBC</code> and so on): skip them and count them in <code>bad_rows</code>.</li>"
 "<li>Find the policy in each narrative as in Bank references (POL, maybe a dash or space, 6 digits, any case) and add each readable amount to <code>by_policy</code> under <code>POL-</code> and the digits.</li>"
 "<li>Readable amounts with no policy are unmatched.</li></ul>"
 "<p>Finish with one <code>summary</code> line, exactly like this: <code>2026-02: 192 payments, R160,223.01 matched, R55,166.03 unmatched, 12 unreadable</code>, where payments counts the readable rows in the month.</p>"
 "<p>Beat this to open stage 5.</p>",
 [["bank.csv", "a file: date,narrative,amount"], ["month", "the month to close, like 2026-02"]],
 [["by_policy", "dict: policy to total paid"], ["bad_rows", "unreadable amounts in the month"], ["summary", "the one-line summary"]],
 "import csv, re\n\nby_policy = {}\nbad_rows = 0\nwith open(\"bank.csv\") as f:\n    for row in csv.DictReader(f):\n        ...\nsummary = ...\n",
 "<p>Reuse what you built: a <code>to_amount</code> with try/except, a <code>re.search</code> for the policy, <code>row[\"date\"].startswith(month)</code> for the month, and one f-string at the end with <code>:,.2f</code>.</p>")

desk("supertoolkit", "Super boss: The audit trail", 6.0, "Super boss: a JSON-lines log, bad lines, duplicates, datetimes and a written report",
 "<p>The regulator wants to know how long we take to pay claims, and the only record is the claims system's log, <code>events.jsonl</code>: one JSON object per line, each with a claim, a time (<code>2026-02-10 15:25</code>), a type (notified, docs, approved, paid, reopened) and an amount on paid lines (<code>20254.43</code> or <code>R20,254.43</code>).</p>"
 "<ul><li>The log is messy. Skip blank lines and any line that's an exact copy of an earlier one. Of what's left, lines that aren't valid JSON were cut off mid-write: skip them and count them in <code>bad_lines</code>.</li>"
 "<li><code>paid_total</code>: every paid amount added up. A reopened claim can be paid twice; both count.</li>"
 "<li>For each claim that has a notified and a paid event, its time to pay is from its earliest notified to its latest paid, in whole days (the <code>.days</code> of the gap). "
 "<code>mean_days</code> is the average of those, and a claim over 30 days is a breach.</li>"
 "<li>Write <code>breaches.csv</code> with the header <code>claim,days</code> and one line per breach, longest first, ties in claim order.</li></ul>"
 "<p>This one is optional. It's much harder than the boss, and it pays a lot.</p>",
 [["events.jsonl", "a file: one JSON event per line"]],
 [["bad_lines", "cut-off lines skipped"], ["paid_total", "all paid amounts"], ["mean_days", "average days to pay"], ["n_breaches", "claims over 30 days"], ["breaches.csv", "the file you write"]],
 "import json\nfrom datetime import datetime\n\nwith open(\"events.jsonl\") as f:\n    for line in f:\n        ...\n",
 "<p>Keep a <code>set</code> of lines already seen. <code>json.loads(line)</code> raises <code>json.JSONDecodeError</code> on a cut-off line. "
 "<code>datetime.strptime(e[\"at\"], \"%Y-%m-%d %H:%M\")</code> reads a time; keep the earliest notified and latest paid per claim in two dicts.</p>"
 "<p><code>sorted(items, key=lambda x: (-x[1], x[0]))</code> sorts longest first, then by claim.</p>")

# The game is six stages. Get a stage's core tasks working (or `need` tasks, if it has no groups), then pass its boss, to open the next.
# ---- stage 5 practice: every idea gets more than one job
desk("bigcover", "Reinsurance list", 1.0, "Picking rows: masks, .loc and sorting",
 "<p>Our reinsurer, Atlas Re, takes every rand of cover above our <b>retention</b> on each policy. Their underwriter wants today's list before lunch:</p>"
 "<ul><li>how many policies have a sum assured above the retention,</li><li>the total cover we pass on (each one's sum assured less the retention),</li>"
 "<li>and, because they always ask, the total sum assured of our ten biggest policies.</li></ul>",
 [["policies", "DataFrame: policy_id, region, product, sum_assured"], ["retention", "the most cover we keep on one life"]],
 [["n_ceded", "how many policies are above the retention"], ["ceded_amount", "the cover above the retention, added up"], ["top10_total", "sum assured of the ten biggest policies"]],
 "# Have a look first: policies.head() and policies.describe() in the scratchpad.\nn_ceded = ...\nceded_amount = ...\ntop10_total = ...\n",
 "<p>A mask picks rows: <code>policies[policies[\"sum_assured\"] &gt; retention]</code>. <code>.loc[mask, \"sum_assured\"]</code> picks the rows and one column in a single step.</p>"
 "<p><code>.sort_values(ascending=False).head(10)</code> gives the ten biggest; <code>.nlargest(10)</code> is the shortcut.</p>")

desk("newcols", "Premium review", 1.0, "Practice: new columns and np.where on a table",
 "<p>Compliance is reviewing policies that look expensive for their cover. For each policy:</p>"
 "<ul><li>annual premium = monthly premium times 12, plus a 25% loading for smokers;</li>"
 "<li>its rate = annual premium per R1 000 of sum assured;</li><li>a rate above today's <code>limit</code> goes on the review list.</li></ul>"
 "<p>Report the total annual premium (loadings included), how many policies go on the list, and their annual premium.</p>",
 [["policies", "DataFrame: policy_id, age, smoker (True/False), sum_assured, monthly_premium"], ["limit", "the highest rate per R1 000 that's allowed without a review"]],
 [["annual_total", "annual premium of every policy, loadings in"], ["n_review", "how many go on the review list"], ["review_premium", "their annual premium, added up"]],
 "df = policies.copy()\ndf[\"annual\"] = ...\ndf[\"rate\"] = ...\nannual_total = ...\nn_review = ...\nreview_premium = ...\n",
 "<p>A new column is an assignment: <code>df[\"annual\"] = df[\"monthly_premium\"] * 12</code>. <code>np.where(df[\"smoker\"], 1.25, 1.0)</code> gives every row its loading in one go.</p>"
 "<p>Then a mask on the rate column picks the review list, exactly like on the Reinsurance list.</p>")

desk("multiagg", "Broker scorecard", 1.2, "Practice: groupby with several answers at once, then filtering groups",
 "<p>Sales wants a scorecard for every broker: how many policies each sold, and what share of them lapsed within the year.</p>"
 "<p>Then name the broker with the worst lapse rate. Two brokers joined this month and have only a handful of sales, so only brokers with at least <code>min_sales</code> sales count for that.</p>",
 [["sales", "DataFrame: sale_id, broker, premium, lapsed (True/False)"], ["min_sales", "the fewest sales that count for the worst broker"]],
 [["n_sales", "sales per broker (a Series)"], ["lapse_rate", "share lapsed per broker (a Series)"], ["worst_broker", "highest lapse rate among brokers with at least min_sales sales"]],
 "card = sales.groupby(\"broker\").agg(...)\nn_sales = ...\nlapse_rate = ...\nworst_broker = ...\n",
 "<p><code>.agg(n=(\"sale_id\", \"count\"), rate=(\"lapsed\", \"mean\"))</code> makes a table with one row per broker and a column for each answer. The mean of True/False is the share that's True.</p>"
 "<p>A mask on that table drops the small brokers before <code>.idxmax()</code>.</p>")

desk("joinrates", "Repricing", 1.5, "Practice: merge on two keys",
 "<p>The new rate table is out, and it rates by 10-year age band <i>and</i> smoker status. Reprice every policy:</p>"
 "<ul><li>band = <code>age // 10 * 10</code>;</li><li>new premium = the table's rate for that band and smoker status, per R1 000 of sum assured.</li></ul>"
 "<p>Report the total new premium, how many policies go up, and the change in premium (new less current) by region, so the regional managers can warn their brokers.</p>",
 [["policies", "DataFrame: policy_id, region, age, smoker (\"Y\"/\"N\"), sum_assured, premium"], ["rates", "DataFrame: band, smoker, rate (per R1 000)"]],
 [["total_new", "total new premium"], ["n_up", "how many policies' premium goes up"], ["change_by_region", "new less current premium, by region"]],
 "df = policies.copy()\ndf[\"band\"] = ...\ndf = df.merge(rates, on=...)\ntotal_new = ...\nn_up = ...\nchange_by_region = ...\n",
 "<p><code>merge(rates, on=[\"band\", \"smoker\"])</code> matches rows where <i>both</i> columns agree, like a VLOOKUP on two keys at once.</p>"
 "<p>After the merge, every policy has its rate in a column, so the rest is new columns and a groupby.</p>")

desk("pdates", "Late reporting", 1.2, "Practice: dates in pandas with to_datetime and .dt",
 "<p>Claims reported long after the event cost more and are harder to check. The claims manager wants:</p>"
 "<ul><li>the average delay in days between the event and the report,</li><li>how many were reported more than 90 days late,</li><li>and how many claims came in each month of the year the report was made.</li></ul>"
 "<p>The two date columns are written differently: events as <code>2026-02-14</code>, reports as <code>14 Feb 2026</code>.</p>",
 [["claims", "DataFrame: claim_id, event_date, reported (both text)"]],
 [["mean_delay", "average days from event to report"], ["n_late", "how many took more than 90 days"], ["by_month", "claims per report month, 1 to 12 (a Series)"]],
 "event = pd.to_datetime(claims[\"event_date\"])\nreported = ...\ndelay = ...\nmean_delay = ...\nn_late = ...\nby_month = ...\n",
 "<p><code>pd.to_datetime(col, format=\"%d %b %Y\")</code> reads dates written like <code>14 Feb 2026</code>. Subtracting two date columns gives gaps, and <code>.dt.days</code> turns them into numbers.</p>"
 "<p><code>.dt.month</code> pulls the month out of every date, and <code>.value_counts()</code> counts them.</p>")

desk("readcsv", "Broker upload", 1.0, "Files into pandas: read_csv and missing values",
 "<p>A broker uploads today's new business as a CSV file, <code>upload.csv</code>. Before it goes into the system, check it:</p>"
 "<ul><li>how many rows it has,</li><li>how many rows have no premium (an empty cell),</li><li>and the premium by product, counting the missing ones as nothing.</li></ul>",
 [["upload.csv", "a file: policy_id, product, premium, start_date"]],
 [["n_rows", "rows in the file (not counting the header)"], ["n_missing", "rows with no premium"], ["premium_by_product", "premium per product (a Series)"]],
 "df = pd.read_csv(\"upload.csv\")\nn_rows = ...\nn_missing = ...\npremium_by_product = ...\n",
 "<p><code>pd.read_csv(\"upload.csv\")</code> reads the whole file into a DataFrame in one line; the header becomes the column names. An empty cell becomes <code>NaN</code>, pandas' \"missing\".</p>"
 "<p><code>.isna()</code> is True where a value is missing, so <code>.isna().sum()</code> counts them. <code>.sum()</code> skips NaN on its own.</p>")

desk("pivot", "Product mix", 1.2, "Practice: pivot tables",
 "<p>The marketing director wants one table on a slide: premium for every region (rows) and product (columns), with 0 where a region sold none of a product.</p>"
 "<p>Then, for her talking point, each region's share of premium that comes from Life.</p>",
 [["policies", "DataFrame: policy_id, region, product, premium"]],
 [["mix", "a table: regions down the side, products across, premium added up"], ["life_share", "Life premium over all premium, per region"]],
 "mix = policies.pivot_table(index=..., columns=..., values=..., aggfunc=..., fill_value=0)\nlife_share = ...\n",
 "<p><code>pivot_table</code> is a groupby on two columns at once, laid out as a grid, like Excel's pivot tables. <code>aggfunc=\"sum\"</code> adds the premium up.</p>"
 "<p>A column of the grid is <code>mix[\"Life\"]</code>, and <code>mix.sum(axis=1)</code> adds across each row.</p>")

desk("superpandas", "Super boss: The claims triangle", 6.0, "Super boss: dates, duplicates, pivot, cumulative sums and the chain ladder",
 "<p>Year end. The statutory actuary needs the claims reserve, and it comes from the oldest tool in the trade: the <b>run-off triangle</b>.</p>"
 "<ul><li><code>payments</code> lists every claim payment. The feed sent some rows twice (drop exact copies), and it already holds payments scheduled after <code>valuation_year</code>: leave those out. Negative amounts are recoveries; keep them.</li>"
 "<li>Each payment's <b>accident year</b> is the year of its accident date; its <b>development year</b> is the payment's year less the accident year (0 to 5).</li>"
 "<li><code>triangle</code>: cumulative paid by accident year (rows, the last six years) and development year (columns 0 to 5), <i>blank</i> (NaN) where accident year + development year is after the valuation year. A cell with no payments that year carries the total from the left.</li>"
 "<li><code>factors</code>: the five chain-ladder factors. Factor <i>j</i> is the total of column <i>j</i>+1 over the total of column <i>j</i>, using only the rows where column <i>j</i>+1 is known.</li>"
 "<li><code>ultimate</code>: each accident year's latest known cumulative times every factor still to come. <code>reserve</code>: the ultimates less the latest known, added up.</li></ul>",
 [["payments", "DataFrame: claim_id, accident_date, paid_date (text), amount"], ["valuation_year", "the year we're valuing at"]],
 [["triangle", "cumulative paid: accident years by development years 0 to 5, NaN in the future"], ["factors", "the five chain-ladder factors"], ["ultimate", "projected ultimate per accident year (a Series)"], ["reserve", "ultimate less paid so far, added up"]],
 "p = payments.drop_duplicates()\n# accident year, payment year, development year...\ntriangle = ...\nfactors = ...\nultimate = ...\nreserve = ...\n",
 "<p><code>pivot_table(index=\"ay\", columns=\"dev\", values=\"amount\", aggfunc=\"sum\", fill_value=0)</code> gives the payments in each cell; <code>.cumsum(axis=1)</code> runs them along each row. "
 "<code>np.add.outer(years, np.arange(6)) &lt;= valuation_year</code> is True for every known cell, and <code>.where(known)</code> blanks the rest.</p>"
 "<p>Keep the full cumulative grid (no blanks) for the factors: <code>cum.loc[known[:, j + 1], j + 1].sum()</code> adds up column <i>j</i>+1 over the rows where it's known.</p>")

# ---- stage 6 practice: classes, type hints, modules, charts and tests
desk("policyclass", "Arrears letters", 3.0, "Practice: a class with methods, built from a table",
 "<p>Collections sends letters to every policy behind on its premiums. Write a class <code>Policy</code>:</p>"
 "<ul><li><code>Policy(policy_id, monthly_premium, paid_to)</code>, where <code>paid_to</code> is the last month (a number) the premiums cover;</li>"
 "<li><code>arrears(month)</code>: the months unpaid up to <code>month</code> times the monthly premium, or 0 when it's paid up (or ahead);</li>"
 "<li><code>is_lapsed(month)</code>: True when it's 3 or more months behind.</li></ul>"
 "<p>Make one <code>Policy</code> for every row of <code>book</code>, then report the total arrears and the number lapsed in <code>this_month</code>. The checker also tries your class on test policies of its own.</p>",
 [["book", "DataFrame: policy_id, monthly_premium, paid_to"], ["this_month", "the month it is now, 1 to 12"]],
 [["Policy", "your class"], ["total_arrears", "arrears of every policy this month, added up"], ["n_lapsed", "how many are 3 or more months behind"]],
 "class Policy:\n    def __init__(self, policy_id, monthly_premium, paid_to):\n        ...\n\n    def arrears(self, month):\n        ...\n\n    def is_lapsed(self, month):\n        ...\n\npolicies = [Policy(*row) for row in book.itertuples(index=False)]\ntotal_arrears = ...\nn_lapsed = ...\n",
 "<p><code>book.itertuples(index=False)</code> gives each row as a tuple in column order, and <code>Policy(*row)</code> spreads it into the arguments.</p>"
 "<p>In <code>arrears</code>, <code>max(0, month - self.paid_to)</code> stops a paid-ahead policy from owing a negative amount.</p>")

desk("typed1", "House style", 1.5, "Type hints and docstrings",
 "<p>The new head of IT has a rule: no function goes onto the floor without <b>type hints</b> and a <b>docstring</b>, so the next person knows what goes in and what comes out without reading the body.</p>"
 "<p>Write <code>net_claim(amount, excess, limit)</code>: the claim less the excess, never below 0, never above the limit. Hint every argument and the return, and give it a docstring. Then use it for the total paid on today's claims.</p>",
 [["claims", "numpy array of claim amounts"], ["excess", "today's excess"], ["limit", "the most we pay on one claim"]],
 [["net_claim", "your function, hinted and documented"], ["total_paid", "what we pay on today's claims, added up"]],
 "def net_claim(amount: float, excess: float, limit: float) -> float:\n    \"\"\"...\"\"\"\n    ...\n\ntotal_paid = ...\n",
 "<p>A hint goes after each argument (<code>amount: float</code>) and the return type after <code>-&gt;</code>. The docstring is a string in triple quotes on the first line inside the function.</p>"
 "<p>Write the body with <code>np.minimum</code> and <code>np.maximum</code> and the same function works on one claim or the whole array: hints are notes for people, and Python doesn't enforce them.</p>")

desk("typed2", "Instalment plans", 2.5, "Practice: hints for lists, default arguments and rounding to the cent",
 "<p>Clients can pay their annual premium in 1, 2, 4 or 12 payments. Write <code>schedule(annual, payments=12)</code> that gives back the list of payments:</p>"
 "<ul><li>every payment is the annual premium over the number of payments, rounded to the cent with <code>round(x, 2)</code>,</li>"
 "<li>except the last, which takes whatever's left so the payments add up to the annual premium exactly.</li></ul>"
 "<p>Hint it (it gives back a <code>list[float]</code>), give it a docstring, then report every client's last payment and how many clients have a last payment that differs from the others.</p>",
 [["annual", "a list of annual premiums"], ["payments", "a list: each client's number of payments"]],
 [["schedule", "your function, hinted and documented"], ["last_payments", "each client's last payment"], ["n_uneven", "clients whose last payment differs from their first"]],
 "def schedule(annual: float, payments: int = 12) -> list[float]:\n    \"\"\"...\"\"\"\n    ...\n\nplans = [schedule(a, p) for a, p in zip(annual, payments)]\nlast_payments = ...\nn_uneven = ...\n",
 "<p><code>payments: int = 12</code> is a hint and a default together: leave the argument out and it's 12.</p>"
 "<p><code>[first] * (payments - 1)</code> repeats a value in a list; add a one-item list for the last payment.</p>")

desk("modules1", "Shared rating file", 2.0, "Your own module: a file of functions other scripts import",
 "<p>Three desks each have their own copy of the rate table, and last month one of them was out of date. Fix it for good: put the table and the rating functions in one file, <code>rating.py</code>, that every script imports.</p>"
 "<p>The rate per R1 000 by age band: 20s 1.1, 30s 1.6, 40s 2.9, 50s 5.6, 60s 10.8. In <code>rating.py</code> write <code>rate_for(age)</code> and <code>premium(age, cover)</code> (rate &times; cover / 1000). The main script imports <code>premium</code> and totals today's quotes.</p>"
 "<p>In the editor, a line <code># file: rating.py</code> starts a module file, and <code># file: main.py</code> starts the main script again.</p>",
 [["age", "a list of ages"], ["cover", "a list of cover amounts"]],
 [["rating.py", "your module, with rate_for and premium"], ["total", "today's premiums, added up"]],
 "# file: rating.py\nRATES = {20: 1.1, 30: 1.6, 40: 2.9, 50: 5.6, 60: 10.8}\n\ndef rate_for(age):\n    ...\n\ndef premium(age, cover):\n    ...\n\n# file: main.py\nfrom rating import premium\ntotal = ...\n",
 "<p>A module can't see the main script's variables, so it keeps its own table. Anything the module defines (the table, both functions) can be imported: <code>from rating import premium, RATES</code>.</p>"
 "<p>The checker tries <code>rate_for</code> and <code>premium</code> straight from your module, so they have to work for any age in the table.</p>")

desk("modules2", "Validation module", 3.0, "Practice: import a whole module and call module.function",
 "<p>Every upload gets the same two checks, so they belong in one module, <code>checks.py</code>:</p>"
 "<ul><li><code>valid_id(code)</code>: True if, once spaces round it are stripped, the code is exactly <code>POL-</code> and six digits (capital letters only);</li>"
 "<li><code>valid_amount(text)</code>: True if the text reads as a number above 0; False otherwise, including for text that isn't a number.</li></ul>"
 "<p>Import the module as a whole (<code>import checks</code>) and report how many rows pass both checks, their amounts added up, and how many ids fail.</p>",
 [["ids", "a list of policy ids as text"], ["amounts", "a list of amounts as text"]],
 [["checks.py", "your module, with valid_id and valid_amount"], ["n_valid", "rows that pass both checks"], ["valid_total", "their amounts, added up"], ["n_bad_id", "rows whose id fails"]],
 "# file: checks.py\nimport re\n\ndef valid_id(code):\n    ...\n\ndef valid_amount(text):\n    ...\n\n# file: main.py\nimport checks\nn_valid = ...\nvalid_total = ...\nn_bad_id = ...\n",
 "<p><code>re.fullmatch(r\"POL-\\d{6}\", code.strip())</code> matches only when the whole string fits. A module imports what it needs itself: <code>import re</code> goes inside <code>checks.py</code>.</p>"
 "<p>With <code>import checks</code>, call the functions as <code>checks.valid_id(...)</code>. Wrap <code>float(text)</code> in try/except for the amounts.</p>")

desk("linechart", "Lapse trend", 1.5, "Practice: line charts with labelled axes",
 "<p>The lapse rate has been creeping up, and the board wants to see it. Work out the lapse rate for each of the last 24 months (lapses over policies in force), and draw it as a line.</p>"
 "<p>The board's secretary sends back any chart without a title and labels on both axes. Also give the month (1 to 24) with the highest rate.</p>",
 [["inforce", "numpy array: policies in force at the start of each month"], ["lapses", "numpy array: lapses in each month"]],
 [["rate", "the 24 monthly lapse rates"], ["worst_month", "the month with the highest rate, counting from 1"], ["fig", "a line chart of rate, with a title and both axes labelled"]],
 "rate = ...\nworst_month = ...\nfig, ax = plt.subplots()\n# plot the line, then a title and both axis labels\n",
 "<p><code>ax.plot(x, y)</code> draws a line; <code>np.arange(1, 25)</code> gives the months. <code>ax.set_xlabel(...)</code> and <code>ax.set_ylabel(...)</code> label the axes.</p>"
 "<p><code>rate.argmax()</code> counts from 0, so add 1.</p>")

desk("testfix", "Vendor release", 2.0, "Practice: tests that catch a different function's bugs",
 "<p>The claims system's vendor ships a new build of <code>payout(claim, excess, limit)</code> every day, and some builds are broken. The spec:</p>"
 "<ul><li>pay the claim less the excess, but never less than 0 and never more than the limit, rounded to the cent: <code>payout(12000, 1000, 50000)</code> is <code>11000</code>;</li>"
 "<li>take the excess off <i>before</i> applying the limit: <code>payout(50500, 1000, 50000)</code> is <code>49500</code>;</li>"
 "<li>a negative claim raises <code>ValueError</code>.</li></ul>"
 "<p>Write tests (functions named <code>test_...</code>) that pass on a correct build and catch broken ones. The reviewer runs them against a correct build and four broken ones.</p>",
 [["payout", "today's build from the vendor (often broken)"], ["pytest", "pytest.raises(...) for checking errors"]],
 [["test_...", "your test functions, each using assert"]],
 "import pytest\n\ndef test_basic():\n    assert payout(12000, 1000, 50000) == 11000\n\n# a test for each rule in the spec...\n",
 "<p>One test per rule. Pick numbers that only a correct build gets right: a claim under the excess, a claim far over the limit, and one just over the limit, where the order of excess and limit matters.</p>"
 "<p>Try today's build in the scratchpad: <code>payout(500, 1000, 50000)</code> and friends show which rule it breaks.</p>")

desk("superoop", "Super boss: The product catalogue", 6.0, "Super boss: inheritance, super(), a module, a typed factory and errors",
 "<p>Product development wants one place that knows every product, so that a new one is a few lines, not a new script. Build <code>catalogue.py</code>:</p>"
 "<ul><li><code>Product(cover)</code> keeps its cover. <code>premium(age)</code> is <code>self.rate(age) * self.cover / 1000</code>, and <code>rate(age)</code> raises <code>NotImplementedError</code>: a plain Product has no rate.</li>"
 "<li><code>Funeral(Product)</code>: a flat rate of 4.5 at every age, and cover over R100 000 raises <code>ValueError</code> when it's made.</li>"
 "<li><code>Life(Product)</code>: the rate per R1 000 by age band: <code>[0.0, 0.9, 1.1, 1.6, 2.9, 5.6, 10.8, 19.5][age // 10]</code>.</li>"
 "<li><code>Disability(Life)</code>: Life's rate times 1.4. Get Life's rate with <code>super().rate(age)</code>, so a change to Life flows through.</li>"
 "<li><code>make(code, cover)</code> gives back the right product for <code>FUN</code>, <code>LIF</code> or <code>DIS</code>, and raises <code>ValueError</code> for any other code. House style: hints on <code>code</code>, <code>cover</code> and the return, and a docstring.</li></ul>"
 "<p>Then run today's <code>applications</code> through <code>make</code>. Count the ones refused with ValueError, and report the total premium and the premium by product code.</p>",
 [["applications", "DataFrame: app_id, code, age, cover"]],
 [["catalogue.py", "your module: Product, Funeral, Life, Disability and make"], ["total_premium", "premium of every accepted application"], ["n_refused", "applications refused with ValueError"], ["by_product", "premium by code: FUN, LIF, DIS (a Series)"]],
 "# file: catalogue.py\nclass Product:\n    def __init__(self, cover):\n        self.cover = cover\n\n    def rate(self, age):\n        raise NotImplementedError\n\n    def premium(self, age):\n        return self.rate(age) * self.cover / 1000\n\n# Funeral, Life, Disability, make...\n\n# file: main.py\nfrom catalogue import make\n",
 "<p><code>class Life(Product):</code> inherits everything from Product, and only needs its own <code>rate</code>. A subclass's <code>__init__</code> can check its arguments, then call <code>super().__init__(cover)</code> to do the rest.</p>"
 "<p>A dict from code to class makes <code>make</code> short: <code>{\"FUN\": Funeral, \"LIF\": Life, \"DIS\": Disability}[code](cover)</code>, once you've raised for unknown codes.</p>")

# ---- stage 7: simulation and statistics
desk("seedpractice", "Retention forecast", 8.0, "Practice: seeded draws month by month, and running totals of True",
 "<p>The CFO wants to know how much of the book will still be here in a year. Each policy has its own monthly chance of lapsing, <code>lapse_prob</code>. Once a policy lapses it's gone for good.</p>"
 "<p>To match finance's numbers, draw like this: <code>np.random.default_rng(seed).random((12, n))</code> (one row per month, one column per policy). A policy lapses in a month if its draw is below its <code>lapse_prob</code>.</p>"
 "<p>Report how many policies are still in force at the end of each month, the share left after 12 months, and their premium.</p>",
 [["lapse_prob", "numpy array: each policy's chance of lapsing in a month"], ["premium", "numpy array: each policy's premium"], ["seed", "today's seed"]],
 [["inforce", "policies still in force after each of the 12 months"], ["retention", "share still in force after 12 months"], ["premium_kept", "premium of the policies still in force"]],
 "rng = np.random.default_rng(seed)\nlapse_now = rng.random((12, len(lapse_prob))) < lapse_prob\ngone = ...   # True from the month a policy lapses onwards\ninforce = ...\nretention = ...\npremium_kept = ...\n",
 "<p><code>np.logical_or.accumulate(lapse_now, axis=0)</code> runs an \"or\" down each column: once a True appears, every month after it is True too.</p>"
 "<p>Then <code>len(lapse_prob) - gone.sum(axis=1)</code> counts the survivors month by month, and <code>~gone[-1]</code> picks the ones still here at the end.</p>")

desk("aggregate", "Hail season", 10.0, "Distributions: Poisson counts with lognormal sizes",
 "<p>The motor book's hail cover: in a season the number of claims is <b>Poisson</b> (averaging <code>expected_claims</code>), and each claim's size is <b>lognormal</b> with parameters <code>mu</code> and <code>sigma</code>.</p>"
 "<p>Simulate <code>sims</code> seasons. To match the reinsurer, use one generator and draw all the counts first, then every claim's size in one call: <code>rng.poisson(expected_claims, sims)</code>, then <code>rng.lognormal(mu, sigma, counts.sum())</code>. The first <code>counts[0]</code> sizes belong to season 0, the next <code>counts[1]</code> to season 1, and so on.</p>"
 "<p>Report every season's total, their average, and the share of seasons over the <code>budget</code>.</p>",
 [["expected_claims", "average claims in a season"], ["mu", "lognormal mu of a claim's size"], ["sigma", "lognormal sigma"], ["seed", "today's seed"], ["sims", "seasons to simulate"], ["budget", "what the season's claims are budgeted at"]],
 [["totals", "total claims in each simulated season"], ["mean_total", "their average"], ["p_over", "share of seasons over budget"]],
 "rng = np.random.default_rng(seed)\ncounts = rng.poisson(expected_claims, sims)\nsizes = rng.lognormal(mu, sigma, counts.sum())\ntotals = ...\nmean_total = ...\np_over = ...\n",
 "<p><code>np.repeat(np.arange(sims), counts)</code> labels every claim with its season: season 0 repeated <code>counts[0]</code> times, and so on.</p>"
 "<p><code>np.bincount(labels, weights=sizes, minlength=sims)</code> then adds up the sizes for each label, seasons with no claims included.</p>")

desk("mcci", "How sure are we?", 8.0, "Confidence intervals: the standard error of a simulated mean",
 "<p>Pricing simulated <code>sims</code> years of a group scheme's claims cost and quoted the average. The CFO asks the right question: <i>how sure are we?</i></p>"
 "<ul><li>Draw the years with <code>np.random.default_rng(seed).lognormal(mu, sigma, sims)</code>.</li>"
 "<li>The standard error of the mean is the sample standard deviation (<code>ddof=1</code>) over the square root of <code>sims</code>.</li>"
 "<li>The 95% confidence interval is the mean less and plus 1.96 standard errors.</li>"
 "<li>To get the half-width of that interval down to <code>target</code>, you'd need (1.96 &times; sd / target)&sup2; simulations, rounded up.</li></ul>",
 [["mu", "lognormal mu"], ["sigma", "lognormal sigma"], ["seed", "today's seed"], ["sims", "years simulated"], ["target", "the half-width the CFO would like"]],
 [["mean_cost", "the simulated average"], ["se", "its standard error"], ["ci_low", "bottom of the 95% interval"], ["ci_high", "top of the 95% interval"], ["sims_needed", "simulations needed for the target half-width (a whole number)"]],
 "costs = np.random.default_rng(seed).lognormal(mu, sigma, sims)\nmean_cost = ...\nse = ...\nci_low = ...\nci_high = ...\nsims_needed = ...\n",
 "<p><code>costs.std(ddof=1)</code> is the sample standard deviation. <code>np.sqrt</code> and <code>np.ceil</code> do the rest; wrap the last one in <code>int(...)</code>.</p>"
 "<p>Notice the square root: four times the simulations only halves the interval.</p>")

desk("bootstrap", "Bootstrap the average claim", 9.0, "Practice: resampling with rng.choice",
 "<p>We only have this year's claims, and the reinsurer wants a range for the average claim, not one number. The <b>bootstrap</b> fakes many more years from the one we have: draw the same number of claims again, <i>with replacement</i>, and take the mean. Do that <code>B</code> times.</p>"
 "<p>To match their numbers, draw all of it in one call: <code>np.random.default_rng(seed).choice(claims, (B, len(claims)))</code>, one resample per row. The 95% range runs from the 2.5th to the 97.5th percentile of the resampled means.</p>",
 [["claims", "numpy array: this year's claims"], ["seed", "today's seed"], ["B", "how many resamples"]],
 [["boot_means", "the mean of each resample"], ["ci_low", "2.5th percentile of boot_means"], ["ci_high", "97.5th percentile of boot_means"]],
 "rng = np.random.default_rng(seed)\nresamples = rng.choice(claims, (B, len(claims)))\nboot_means = ...\nci_low = ...\nci_high = ...\n",
 "<p><code>.mean(axis=1)</code> averages along each row, so one line gives all <code>B</code> means.</p>"
 "<p><code>np.percentile(boot_means, [2.5, 97.5])</code> gives both ends at once.</p>")

desk("fitmom", "Fit the claim sizes", 8.0, "Fitting a distribution: the method of moments",
 "<p>Reinsurance pricing needs a model for claim sizes, not just a list. Fit a <b>lognormal</b> to this year's claims by matching its mean and variance (the <b>method of moments</b>):</p>"
 "<ul><li>&sigma;&sup2; = ln(1 + variance / mean&sup2;), using <code>claims.var()</code> (it divides by n);</li><li>&mu; = ln(mean) &minus; &sigma;&sup2; / 2.</li></ul>"
 "<p>Then compare: the model's chance that a claim is over <code>limit</code>, which is 1 minus the normal CDF of (ln(limit) &minus; &mu;) / &sigma;, against the share of real claims over it.</p>",
 [["claims", "numpy array: this year's claim sizes"], ["limit", "the reinsurance limit"]],
 [["mu", "fitted mu"], ["sigma", "fitted sigma"], ["p_model", "the model's chance of a claim over the limit"], ["p_observed", "the share of real claims over the limit"]],
 "from statistics import NormalDist\n\nmean = claims.mean()\nvar = claims.var()\nsigma = ...\nmu = ...\np_model = ...\np_observed = ...\n",
 "<p>Python's <code>statistics.NormalDist</code> is a normal distribution: <code>NormalDist().cdf(z)</code> is the standard normal CDF, and <code>NormalDist(mu, sigma).cdf(np.log(limit))</code> does the shift for you.</p>"
 "<p>The share over the limit is a mask's mean, as always.</p>")

desk("trend", "Claims inflation", 2.0, "Practice: fitting a trend with np.polyfit",
 "<p>Average claims creep up every year. Fit the trend so pricing can load for it:</p>"
 "<ul><li>average claim per year from the <code>claims</code> table;</li><li>fit a straight line to the <i>log</i> of those averages against the year with <code>np.polyfit(years, np.log(avg), 1)</code>, which gives back the slope, then the intercept;</li>"
 "<li>yearly inflation = e<sup>slope</sup> &minus; 1, and the projected average claim for 2026 = e<sup>intercept + slope &times; 2026</sup>.</li></ul>",
 [["claims", "DataFrame: claim_id, year, amount"]],
 [["avg_by_year", "average claim per year (a Series)"], ["inflation", "fitted yearly inflation, like 0.06"], ["projected", "the projected average claim for 2026"]],
 "avg_by_year = ...\nslope, intercept = np.polyfit(avg_by_year.index, np.log(avg_by_year), 1)\ninflation = ...\nprojected = ...\n",
 "<p>Growth by a fixed percentage is a straight line once you take logs, which is why the fit is on <code>np.log(avg)</code>.</p>"
 "<p><code>np.exp</code> undoes the log at the end.</p>")

desk("chisq", "Is the table still right?", 9.0, "Testing a model: a chi-square statistic and a simulated p-value",
 "<p>Every year we check whether our mortality table still fits. Compare deaths in each age band with what the table expects:</p>"
 "<ul><li>expected deaths = lives &times; qx in each band;</li><li>the <b>chi-square statistic</b> = the sum over bands of (actual &minus; expected)&sup2; / expected;</li>"
 "<li>to judge it, simulate <code>sims</code> years in which the table <i>is</i> right: <code>np.random.default_rng(seed).binomial(lives, qx, (sims, 6))</code>, and work out the same statistic for each;</li>"
 "<li>the <b>p-value</b> is the share of simulated statistics at least as big as ours.</li></ul>"
 "<p>A p-value under 0.05 means the table is unlikely to be right: the verdict is <code>\"review\"</code>. Otherwise it's <code>\"keep\"</code>.</p>",
 [["bands", "the six age bands, as text"], ["lives", "numpy array: lives in each band"], ["deaths", "numpy array: deaths in each band"], ["qx", "numpy array: the table's qx for each band"], ["seed", "today's seed"], ["sims", "years to simulate"]],
 [["expected", "expected deaths per band"], ["stat", "the chi-square statistic"], ["p_value", "share of simulated statistics at least as big"], ["verdict", "\"review\" if p_value < 0.05, else \"keep\""]],
 "expected = ...\nstat = ...\nD = np.random.default_rng(seed).binomial(lives, qx, (sims, 6))\nsim_stats = ...\np_value = ...\nverdict = ...\n",
 "<p>The formula for <code>stat</code> works on a whole row of simulated deaths too: with <code>D</code> as a (sims, 6) table, broadcasting does every year at once and <code>.sum(axis=1)</code> adds across the bands.</p>"
 "<p>A conditional expression picks the verdict: <code>\"review\" if p_value &lt; 0.05 else \"keep\"</code>.</p>")

desk("supersim", "Super boss: The reinsurance treaty", 16.0, "Super boss: compound simulation, per-claim treaties, quantiles and a decision",
 "<p>The board has to choose next year's reinsurance, and it's your model that decides. Simulate <code>sims</code> years of claims: Poisson counts (<code>expected_claims</code>), lognormal sizes (<code>mu</code>, <code>sigma</code>). One generator; all the counts first, then every size in one call.</p>"
 "<ul><li><b>none</b>: we keep every claim.</li>"
 "<li><b>xl</b> (excess of loss, per claim): the reinsurer pays the part of each claim above <code>retention</code>, up to <code>xl_limit</code>; we pay <code>xl_premium</code> for it.</li>"
 "<li><b>quota</b> (quota share): the reinsurer pays <code>qs_share</code> of every claim; we pay <code>qs_premium</code>.</li></ul>"
 "<p><code>net</code>: our cost in each year under each option, a <code>(sims, 3)</code> array with columns in the order none, xl, quota (claims we keep plus the reinsurance premium). Then each option's mean and 99.5th percentile, and the option with the lowest <b>mean + cost_of_capital &times; (99.5th percentile &minus; mean)</b>, as <code>\"none\"</code>, <code>\"xl\"</code> or <code>\"quota\"</code>.</p>",
 [["expected_claims", "average claims a year"], ["mu", "lognormal mu"], ["sigma", "lognormal sigma"], ["seed", "today's seed"], ["sims", "years to simulate"],
  ["retention", "the XL treaty's retention per claim"], ["xl_limit", "the most the XL treaty pays on one claim"], ["xl_premium", "the XL treaty's price"],
  ["qs_share", "the share the quota share takes"], ["qs_premium", "the quota share's price"], ["cost_of_capital", "what each rand of capital costs a year"]],
 [["net", "(sims, 3): our cost each year under none, xl and quota"], ["mean_net", "the three means"], ["var995", "the three 99.5th percentiles"], ["best", "\"none\", \"xl\" or \"quota\""]],
 "rng = np.random.default_rng(seed)\ncounts = rng.poisson(expected_claims, sims)\nx = rng.lognormal(mu, sigma, counts.sum())\nyear = np.repeat(np.arange(sims), counts)\n# what the XL treaty pays on each claim, then add up by year...\nnet = ...\nmean_net = ...\nvar995 = ...\nbest = ...\n",
 "<p>Work per claim, then add up per year: <code>np.minimum(np.maximum(x - retention, 0), xl_limit)</code> is the XL recovery on every claim, and <code>np.bincount(year, weights=..., minlength=sims)</code> totals anything by year.</p>"
 "<p><code>np.column_stack([a, b, c])</code> puts three columns side by side; <code>np.quantile(net, 0.995, axis=0)</code> does all three at once, and <code>argmin</code> picks the winner.</p>")

# ---- the bosses: every idea in the stage, mixed together, plus something older
desk("closeday", "Boss: Closing the day's takings", 3.75, "Boss: functions, text, dictionaries, sets, loops and if/elif together",
 "<p><b>Boss task.</b> Close today's takings. The bank statement is a mess: each line is a policy reference and an amount, typed every which way "
 "(<code>P00042 812.40</code>, <code>p00042,812.40</code>, <code>  P00042   R812.40 </code>, <code>P00042,R812.40</code>), with blank lines mixed in. "
 "Some policies paid twice, some paid short, some paid too much, some didn't pay, and some lines are for policies we never billed.</p>"
 "<ul><li><code>parse_line(line)</code>: your function. It gives back a tuple <code>(\"P00042\", 812.4)</code>, reference in capitals and amount as a number, or <code>None</code> for a blank line. The checker tries it on lines of its own.</li>"
 "<li><code>n_unpaid</code>: billed policies with no payment at all.</li>"
 "<li><code>outstanding</code>: for every billed policy, billed minus received (never below 0), added up.</li>"
 "<li><code>unknown_total</code>: money on lines for policies we didn't bill.</li>"
 "<li><code>counts</code>: a dict with the keys <code>paid</code>, <code>short</code>, <code>over</code> and <code>unpaid</code>: how many billed policies received exactly the bill, less, more, or nothing. Round each policy's total received to 2 decimals before you compare.</li>"
 "<li><code>held_paid</code>: Collections put some policies on hold. How many <i>different</i> policies on <code>on_hold</code> show up anywhere on the statement? The hold list has repeats.</li></ul>"
 "<p>Beat this to open stage 2.</p>",
 [["billed", "dict: policy reference to the premium billed"], ["statement", "list of text lines from the bank"], ["on_hold", "list of policy references on hold, with repeats"]],
 [["parse_line", "your function"], ["n_unpaid", "billed policies that paid nothing"], ["outstanding", "total still owed"], ["unknown_total", "money paid against unknown policies"],
  ["counts", "dict: paid, short, over, unpaid"], ["held_paid", "different held policies on the statement"]],
 "def parse_line(line):\n    ...\n\nn_unpaid = ...\noutstanding = ...\nunknown_total = ...\ncounts = {\"paid\": 0, \"short\": 0, \"over\": 0, \"unpaid\": 0}\nheld_paid = ...\n",
 "<p>Build <code>parse_line</code> first and test it in the scratchpad: tidy the line (<code>.strip()</code>, <code>.upper()</code>, commas to spaces, drop the R), <code>.split()</code> it, and <code>return None</code> if nothing's left.</p>"
 "<p>One loop over the statement can fill a dict of what each billed policy received, <code>unknown_total</code>, and a <code>set</code> of every reference seen. "
 "One loop over <code>billed</code> with <code>if</code>/<code>elif</code> does the counts. Two sets and <code>&amp;</code> answer <code>held_paid</code>.</p>")

desk("debitday", "Boss: Debit order day", 5.0, "Boss: functions on arrays, NaN, masks, np.where, filtering and statistics",
 "<p><b>Boss task.</b> Tonight's debit orders go to the bank. For every policy:</p>"
 "<ul><li>no debit order on file yet means the premium is <code>nan</code>: skip it;</li>"
 "<li>2 or more earlier bounces means manual collection instead: count it, don't debit it;</li>"
 "<li>everyone else is debited premium plus arrears, but never more than twice the premium.</li></ul>"
 "<ul><li><code>debit_amount(premium, arrears)</code>: your function for that capped amount. It must work on whole arrays at once; the checker tries it on arrays of its own.</li>"
 "<li><code>amount</code>: an array with what each policy is debited, 0 for the ones skipped or sent to manual.</li>"
 "<li><code>n_debited</code>, <code>n_manual</code>, <code>collected</code> (the total debited) and <code>first_week</code> (the part from debit days 1 to 7).</li>"
 "<li><code>median_debit</code> and <code>p90_debit</code>: the median and 90th percentile of the amounts actually debited, so only the debited policies.</li>"
 "<li><code>bounce_counts</code>: a dict from 0, 1, 2 and 3 to how many policies <i>with a debit order</i> have bounced that many times.</li></ul>"
 "<p>Beat this to open stage 3.</p>",
 [["premium", "numpy array; nan where there's no debit order"], ["arrears", "numpy array of what each policy owes from before"], ["bounced", "numpy array: earlier bounced debits, 0 to 3"], ["debit_day", "numpy array: day of the month each debit runs, 1 to 28"]],
 [["debit_amount", "your function"], ["amount", "what each policy is debited"], ["n_debited", "policies debited"], ["n_manual", "policies sent to manual"], ["collected", "total debited"],
  ["first_week", "total on days 1 to 7"], ["median_debit", "median debit"], ["p90_debit", "90th percentile debit"], ["bounce_counts", "dict: bounces to policies"]],
 "def debit_amount(premium, arrears):\n    ...\n\namount = ...\nn_debited = ...\nn_manual = ...\ncollected = ...\nfirst_week = ...\nmedian_debit = ...\np90_debit = ...\nbounce_counts = ...\n",
 "<p><code>np.minimum</code> inside the function caps every policy at once. Build the masks one at a time: <code>ok = ~np.isnan(premium)</code>, then manual, then the ones to debit, and let <code>np.where(go, ..., 0)</code> fill <code>amount</code>.</p>"
 "<p>Filter with the mask before <code>np.median</code> and <code>np.percentile</code>, or the zeros drag them down. A dict comprehension over <code>range(4)</code> fills <code>bounce_counts</code>.</p>")

desk("schemequote", "Boss: Group scheme quote", 5.0, "Boss: two-way lookups, broadcasting, masks and statistics on a quote",
 "<p><b>Boss task.</b> A company wants death cover for all its staff, with a quote at different limits on cover, and the usual questions from its finance team.</p>"
 "<ul><li>Cover is salary times the multiple for the job grade: <code>multiple[grade]</code>.</li>"
 "<li>The rate per R1 000 of cover is <code>rate[band, s]</code>: <code>s</code> is 0 for non-smokers and 1 for smokers, and <code>band</code> is the decade of age, 0 for teens up to 5 for 60s. Staff over 69 use band 5 too.</li>"
 "<li>Premium is rate times cover over 1 000.</li></ul>"
 "<ul><li><code>premium</code> for each employee, and <code>total</code>.</li>"
 "<li><code>by_cap</code>: the total premium if cover were capped at each limit in <code>caps</code>.</li>"
 "<li><code>n_over_cap</code>: how many employees have cover above even the highest cap.</li>"
 "<li><code>grade_mean</code>: an array of 4: the average premium in each grade (0 if a grade has nobody).</li>"
 "<li><code>smoker_share</code>: the share of the total premium that comes from smokers.</li></ul>"
 "<p>Beat this to open stage 4.</p>",
 [["age", "numpy array"], ["grade", "numpy array, 0 to 3"], ["salary", "numpy array, rand a year"], ["smoker", "numpy array of True/False"], ["multiple", "numpy array: cover multiple per grade"], ["rate", "numpy array, 6 bands by 2 smoker columns"], ["caps", "numpy array of 4 cover limits"]],
 [["premium", "each employee's premium"], ["total", "all premiums"], ["by_cap", "4 totals, one per limit"], ["n_over_cap", "cover above every cap"], ["grade_mean", "average premium per grade"], ["smoker_share", "smokers' share of premium"]],
 "premium = ...\ntotal = ...\nby_cap = ...\nn_over_cap = ...\ngrade_mean = ...\nsmoker_share = ...\n",
 "<p><code>rate[band, smoker.astype(int)]</code> picks one cell per employee, and <code>np.minimum(age // 10 - 1, 5)</code> keeps the over-69s on the last band. "
 "For <code>by_cap</code>, <code>np.minimum(cover[:, None], caps)</code> is a grid with one column per limit.</p>"
 "<p>A mask per grade works for <code>grade_mean</code>; <code>np.bincount(grade, weights=premium, minlength=4)</code> does all four sums at once. <code>premium[smoker]</code> picks the smokers.</p>")

desk("bankclose", "Boss: Month-end bank close", 5.0, "Boss: files, raise, dates, regex, comprehensions and f-strings, all on one bank file",
 "<p><b>Boss task.</b> Close last month's books from <code>bank.csv</code> (date, narrative, amount). The file spills into the months on either side, so keep only rows whose date is in <code>month</code> (like <code>2026-02</code>). "
 "Amounts over 999 sometimes come with a thousands comma, in quotes: <code>\"1,234.50\"</code>.</p>"
 "<ul><li><code>bank_amount(text)</code>: your function. It reads an amount like <code>\" 1,234.50 \"</code> as <code>1234.5</code>, and <i>raises</i> <code>ValueError</code> for anything it can't read (<code>n/a</code>, <code>TBC</code>, blank). The checker tries it on text of its own.</li>"
 "<li><code>bad_rows</code>: rows in the month whose amount can't be read. Skip them.</li>"
 "<li><code>by_policy</code>: find the policy in each narrative (POL, maybe a dash or space, 6 digits, any case) and add each readable amount under <code>POL-</code> and the digits.</li>"
 "<li><code>n_weekend</code>: readable payments in the month that landed on a Saturday or Sunday.</li>"
 "<li><code>big_payers</code>: a dict of just the policies that paid more than R2 000 in total.</li>"
 "<li>Write <code>unmatched.csv</code>: the header <code>date,amount</code>, then one line per readable payment in the month with no policy, in file order, amount to 2 decimals.</li>"
 "<li><code>summary</code>, exactly like: <code>2026-02: 192 payments, R160,223.01 matched, R55,166.03 unmatched, 12 unreadable</code>, where payments counts the readable rows in the month.</li></ul>"
 "<p>Beat this to open stage 5.</p>",
 [["bank.csv", "a file: date,narrative,amount"], ["month", "the month to close, like 2026-02"]],
 [["bank_amount", "your function"], ["by_policy", "dict: policy to total paid"], ["bad_rows", "unreadable amounts in the month"], ["n_weekend", "weekend payments"],
  ["big_payers", "dict: policies over R2 000"], ["unmatched.csv", "the file you write"], ["summary", "the one-line summary"]],
 "import csv, re\nfrom datetime import date\n\ndef bank_amount(text):\n    ...\n\nwith open(\"bank.csv\") as f:\n    for row in csv.DictReader(f):\n        ...\n",
 "<p><code>csv.DictReader</code> copes with the quoted commas for you. In <code>bank_amount</code>, drop the commas, and turn the <code>float()</code> error into your own with <code>raise ValueError(...)</code>; around the call, <code>except ValueError</code> counts the bad rows.</p>"
 "<p><code>date.fromisoformat(row[\"date\"]).weekday()</code> is 5 or 6 at the weekend. Keep the unmatched rows in a list and write them after the loop.</p>")

desk("recoveries", "Boss: Recoveries by year", 5.0, "Boss: a CSV file, cleaning text and dates, merge, groupby and a pivot table",
 "<p><b>Boss task.</b> The reinsurer pays back 60% of every claim above R50 000, and wants it split by the year of the loss. "
 "The policies are in <code>policies.csv</code> (policy_id, product, start_date). The claims came from a partner system and need tidying:</p>"
 "<ul><li>some claims appear twice;</li><li>policy ids come in lower case or with spaces round them;</li><li>amounts come as <code>R47 500</code> or <code>47500.00</code>;</li>"
 "<li>loss dates come as <code>2025-03-14</code> or <code>14 Mar 2025</code>.</li></ul>"
 "<ul><li><code>recovery_by_product</code>: what the reinsurer owes, by product (every product in the policy file, even if it's 0).</li><li><code>total_recovery</code>: the lot.</li>"
 "<li><code>by_year</code>: a table with one row per loss year and one column per product, recoveries added up, 0 where there are none.</li>"
 "<li><code>summary</code>, exactly like: <code>27 claims over R50 000, R1,234,560.00 to recover</code>, counting each claim once.</li></ul>"
 "<p>Beat this to open stage 6.</p>",
 [["policies.csv", "a file: policy_id, product, start_date"], ["claims", "DataFrame of text: claim_id, policy_id, amount, loss_date"]],
 [["recovery_by_product", "Series: recovery per product"], ["total_recovery", "all recoveries"], ["by_year", "pivot: loss year by product"], ["summary", "the one-line summary"]],
 "policies = pd.read_csv(\"policies.csv\")\nrecovery_by_product = ...\ntotal_recovery = ...\nby_year = ...\nsummary = ...\n",
 "<p>Tidy before you merge: <code>.drop_duplicates()</code>, <code>.str.strip().str.upper()</code> on the ids, and the R and spaces off the amounts. "
 "<code>pd.to_datetime(..., format=\"mixed\")</code> reads both date styles, and <code>.dt.year</code> gives the year.</p>"
 "<p><code>.pivot_table(index=\"year\", columns=\"product\", values=..., aggfunc=\"sum\", fill_value=0)</code> builds <code>by_year</code>.</p>")

desk("bookobject", "Boss: The pricing toolkit", 6.25, "Boss: a module with a class and a typed function, tests, and a chart",
 "<p><b>Boss task.</b> Give the pricing team one module they can import, <code>portfolio_tools.py</code>, holding:</p>"
 "<ul><li><code>Portfolio(df)</code>, the class from the Portfolio object task: <code>income()</code>, <code>by(col)</code> and <code>stressed(factor)</code>, which gives back a new <code>Portfolio</code> and raises <code>ValueError</code> for a factor of 0 or less.</li>"
 "<li><code>loss_ratio(claims, premium)</code>: claims over premium. It raises <code>ValueError</code> when the premium is 0 or less. Give it type hints on both arguments and the return, and a docstring.</li></ul>"
 "<p>Then, in <code>main.py</code>:</p>"
 "<ul><li>import from your module, and write pytest tests for <code>loss_ratio</code> (functions starting <code>test_</code>). The checker runs them against broken versions, so test normal ratios <i>and</i> the premiums that must raise.</li>"
 "<li><code>book = Portfolio(policies)</code>, <code>income_by_region</code> and <code>stressed_income</code> (the income after today's <code>stress</code>).</li>"
 "<li><code>loss_ratios</code>: a dict from each region to its loss ratio, using <code>claims</code> and your function.</li>"
 "<li>a bar chart of income by region, with a title.</li></ul>"
 "<p>Beat this to open stage 7.</p>",
 [["policies", "DataFrame: policy_id, region, product, premium"], ["claims", "DataFrame: region, claims"], ["stress", "today's stress factor, like 1.2"]],
 [["portfolio_tools.py", "your module"], ["Portfolio", "your class"], ["loss_ratio", "typed, with a docstring"], ["tests", "your test_ functions"],
  ["income_by_region", "premium per region"], ["stressed_income", "income after the stress"], ["loss_ratios", "dict: region to loss ratio"], ["fig", "bars with a title"]],
 "# file: portfolio_tools.py\nclass Portfolio:\n    ...\n\ndef loss_ratio(claims: float, premium: float) -> float:\n    ...\n\n# file: main.py\nimport pytest\nfrom portfolio_tools import Portfolio, loss_ratio\n\ndef test_loss_ratio():\n    ...\n",
 "<p>A module imports what it needs itself, so <code>import pandas as pd</code> goes in <code>portfolio_tools.py</code> if you use it there. A docstring is a line in triple quotes just under the <code>def</code>.</p>"
 "<p><code>with pytest.raises(ValueError):</code> wraps a call that must raise. <code>claims.set_index(\"region\")[\"claims\"]</code> lines the claims up by region for a dict comprehension.</p>")

desk("capital", "Boss: Capital for next year", 15.0, "Boss: fitting, testing a model, seeded simulation and a confidence interval",
 "<p><b>The final boss.</b> Set next year's capital from your own data. You have <code>history</code>, the claim counts of the last 24 months, and <code>past_sizes</code>, 200 past claim sizes.</p>"
 "<ul><li><b>Fit.</b> <code>lam</code>: the average monthly count. <code>mu</code> and <code>sigma</code>: the mean and standard deviation of the <i>log</i> of the past sizes (numpy's usual <code>.std()</code>).</li>"
 "<li><b>Test.</b> Is a Poisson good enough for the counts? The statistic is <code>((history - lam) ** 2).sum() / lam</code>. "
 "Simulate <code>sims</code> fake 24-month histories with <code>np.random.default_rng(test_seed).poisson(lam, (sims, 24))</code>, and work out each one's statistic with its <i>own</i> mean (use 1 where that mean is 0). "
 "<code>p_value</code> is the share of fake statistics at or above the real one, and <code>verdict</code> is <code>\"Poisson fits\"</code> if it's 0.05 or more, else <code>\"too spread out\"</code>.</li>"
 "<li><b>Simulate.</b> With <code>rng = np.random.default_rng(seed)</code>, draw <code>rng.poisson(lam, (sims, 12))</code> claim counts, then one lognormal size per claim (<code>mu</code>, <code>sigma</code>), handed out in order: simulation 1's month 1 first, then its month 2, and so on. "
 "Cash starts at <code>start_capital</code> and moves by <code>monthly_premium</code> less that month's claims.</li>"
 "<li><code>p_ruin</code>: the share of simulations where cash drops below 0 at some month-end. <code>ruin_ci</code>: its 95% confidence interval, <code>p_ruin</code> plus and minus 1.96 standard errors, as an array of 2. "
 "<code>extra_capital</code>: minus the 0.5th percentile of each simulation's lowest cash, or 0 if that's already positive.</li></ul>"
 "<p>Pass this to win the corner office.</p>",
 [["history", "numpy array: claims in each of the last 24 months"], ["past_sizes", "numpy array: 200 past claim sizes"], ["start_capital", "cash at the start"], ["monthly_premium", "premium each month"],
  ["test_seed", "seed for the test"], ["seed", "seed for the simulation"], ["sims", "how many to simulate"]],
 [["lam", "average monthly count"], ["mu", "mean of log sizes"], ["sigma", "std of log sizes"], ["p_value", "the test's p-value"], ["verdict", "Poisson fits or too spread out"],
  ["p_ruin", "share of simulations ruined"], ["ruin_ci", "95% interval for p_ruin"], ["extra_capital", "extra capital for 1-in-200"]],
 "lam = ...\nmu = ...\nsigma = ...\np_value = ...\nverdict = ...\nrng = np.random.default_rng(seed)\np_ruin = ...\nruin_ci = ...\nextra_capital = ...\n",
 "<p>For the test, <code>H.mean(axis=1)</code> is each fake history's mean; broadcast it back with <code>[:, None]</code>. "
 "For the sizes, <code>np.repeat(np.arange(sims * 12), counts.ravel())</code> says which simulation-month each claim belongs to, and <code>np.bincount(..., weights=sizes, minlength=sims * 12).reshape(sims, 12)</code> adds them up.</p>"
 "<p>Then it's the solvency boss: <code>np.cumsum(..., axis=1)</code>, the lowest cash per row, and <code>np.quantile</code>.</p>")

# The bosses before these became harder optional tasks: they keep their own problems, minus the boss wording.
for _d in D:
    if _d["id"] in ("reconcile", "debitrun", "groupcover", "monthclose", "bordereau", "portfolio", "solvency"):
        _d["name"] = _d["name"].replace("Boss: ", "")
        _d["teaches"] = _d["teaches"].replace("Boss task: ", "").replace("Boss: ", "")
        _d["teaches"] = _d["teaches"][0].upper() + _d["teaches"][1:]
        for _s in ("<p><b>Boss task.</b> ", "<p><b>The final boss.</b> "):
            _d["brief"] = _d["brief"].replace(_s, "<p>")
        _d["brief"] = re.sub(r"<p>(Beat this to open stage \d\.|Pass this to win the corner office\.)</p>", "", _d["brief"])


exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "desks_dense.py")).read(), "desks_dense.py", "exec"))

STAGES = [
 {"id": "python", "name": "Plain Python", "need": 3, "tools": [], "boss": "closeday",
  "groups": [["Loops and running totals", ["billing", "biggest", "abovavg", "bankbal"]],
             ["if, elif and else", ["overdue", "commission", "agebands", "excess"]],
             ["Loops and conditions together", ["loyalty", "claimq", "monthend"]],
             ["Your own functions", ["premfn", "instalfn", "helpers"]],
             ["Dictionaries", ["prodcount", "ratecard", "brokers", "trimfn"]],
             ["Sets", ["newclients", "territory", "doublepay"]],
             ["Working with text", ["polcodes", "names", "streaks", "reconcile", "behindfn"]]],
  "blurb": "Lists, loops, if, functions, dictionaries, sets and text. Every line costs a tick, so loops are slow, but they work."},
 {"id": "numpy", "name": "numpy arrays and masks", "need": 3, "tools": ["numpy"], "boss": "debitday",
  "groups": [["Whole arrays and np.where", ["indexation", "discounts", "minprem"]],
             ["Masks: & | ~", ["underwriting", "referrals", "riskclass"]],
             ["Filtering with a mask", ["claims", "lapses", "unclaimed", "renewals", "fraudflags", "debitrun"]],
             ["Statistics on arrays", ["describe", "zscores", "outliers", "worstweek"]],
             ["Sorting and ranking", ["topclaims", "paretoclaims", "brokercodes"]],
             ["Functions that take whole arrays", ["vecfn", "pvfn", "taxfn"]]],
  "blurb": "numpy opens: whole arrays at once, masks and np.where. Go back and speed up stage 1 too."},
 {"id": "lookups", "name": "Lookups and broadcasting", "need": 2, "tools": ["numpy"], "boss": "schemequote",
  "groups": [["Looking up by index", ["valuation", "rating", "bandfees", "loyaltyidx", "pensaudit"]],
             ["Two-way lookups", ["twoway", "sexrates", "claimgrid", "ratereview", "ratemoves"]],
             ["Broadcasting", ["quotes", "coveropts", "nearest", "scenarios", "discgrid", "groupcover", "fullval"]],
             ["Running products and totals along an axis", ["survcurve", "paygrid", "annuityval"]]],
  "blurb": "Index one array with another, and stretch columns and rows into tables."},
 {"id": "toolkit", "name": "Files, dates, text and errors", "need": 3, "tools": ["numpy", "toolkit"], "boss": "bankclose",
  "groups": [["Errors: try, except and raise", ["safeparse", "raisefn", "fixscript"]],
             ["Comprehensions", ["compfilter", "dictcomp", "compnest"]],
             ["Reports with f-strings", ["fstring", "fstrcodes", "fstrtable"]],
             ["Sorting with key= and lambda", ["sortkey", "sortbroker", "sortnames"]],
             ["Reading and writing files", ["csvread", "jsonread", "writecsv"]],
             ["Dates", ["datesdue", "agecalc", "graceperiod", "statement"]],
             ["Finding text with regex", ["regexids", "regexphone", "monthclose"]]],
  "blurb": "Python's own toolbox opens: try and except, CSV and JSON files, dates, regular expressions, tidy reports and comprehensions."},
 {"id": "pandas", "name": "pandas tables", "need": 3, "tools": ["numpy", "toolkit", "pandas"], "boss": "recoveries",
  "groups": [["Picking rows and making columns", ["bigcover", "newcols", "pdquery", "pdcut"]],
             ["groupby", ["reports", "agents", "multiagg", "gbtransform"]],
             ["merge and concat", ["experience", "joinrates", "boardpack", "pdconcat"]],
             ["Cleaning text and dates", ["cleanup", "pdates", "bordereau", "fillgroup"]],
             ["Reading files, pivot tables and crosstabs", ["readcsv", "pivot", "crosstab"]],
             ["Time series: rolling and resample", ["rolling", "resample", "fundpeak"]]],
  "blurb": "pandas opens: DataFrames, picking rows, groupby and transform, merge and concat, cleaning, CSV files, pivot tables and time series."},
 {"id": "oop", "name": "Classes, modules and tests", "need": 3, "tools": ["numpy", "toolkit", "pandas", "matplotlib", "pytest"], "boss": "bookobject",
  "groups": [["Classes", ["products", "office", "policyclass", "propclass", "dunders", "classfactory"]],
             ["Type hints and docstrings", ["typed1", "typed2", "typed3"]],
             ["Your own modules", ["modules1", "modules2"]],
             ["Charts", ["wallchart", "linechart", "launch", "portfolio"]],
             ["Tests", ["codereview", "testfix", "testparam"]],
             ["Dataclasses", ["dataclass1", "dataclass2", "dcfield"]]],
  "blurb": "Your own classes with properties and dunder methods, type hints and docstrings, module files you import, matplotlib charts, tests that catch bugs, and dataclasses."},
 {"id": "sim", "name": "Simulation and statistics", "need": 2, "tools": ["numpy", "toolkit", "pandas", "matplotlib", "pytest"], "boss": "capital",
  "groups": [["Seeded simulation", ["risk", "seedpractice", "solvency", "simmix"]],
             ["Distributions", ["catastrophe", "aggregate", "orsa", "nbcounts"]],
             ["Confidence intervals", ["mcci", "bootstrap", "propci"]],
             ["Fitting a model", ["fitmom", "trend", "mlefit"]],
             ["Testing a model", ["chisq", "permtest", "varback"]],
             ["Correlation and regression", ["corrcoef", "regress", "corrsim"]]],
  "blurb": "Seeded Monte Carlo, Poisson, negative binomial and lognormal claims, confidence intervals, the bootstrap, fitting by moments and maximum likelihood, chi-square and permutation tests, VaR backtests, correlation, regression and correlated simulation. Beat the capital boss to win the corner office."},
]

# Each stage's optional super boss: very hard, opens once the stage's boss is beaten, and opens nothing itself.
SUPERS = {"python": "superpy", "numpy": "supernumpy", "lookups": "superlookup", "toolkit": "supertoolkit",
          "pandas": "superpandas", "oop": "superoop", "sim": "supersim"}
# Tasks whose work is one row at a time by nature (parsing text, a ledger in order): their Efficient bar grows with the rows.
SEQ = {"superpy", "safeparse", "raisefn", "fixscript", "csvread", "jsonread", "writecsv", "agecalc", "graceperiod",
       "regexids", "regexphone", "statement", "monthclose", "bankclose", "supertoolkit",
       "fstrcodes", "fstrtable", "sortkey", "sortbroker", "sortnames",
       "dunders", "classfactory", "typed3", "dataclass1", "dataclass2", "dcfield",
       "policyclass", "typed2", "modules1", "modules2", "superoop"}
for st in STAGES:
    if st["id"] in SUPERS:
        st["super"] = SUPERS[st["id"]]
for st in STAGES:   # a stage's task list is its groups, in order
    if "groups" in st:
        st["tasks"] = [t for _, ts in st["groups"] for t in ts]
        # the first task of each idea is the core one: all of them must work before the boss opens.
        # The rest are optional practice. Stages without groups still open on any `need` tasks.
        st["core"] = [ts[0] for _, ts in st["groups"]]

# A task that mixes ideas stays locked until the tasks that teach each of those ideas work.
# Every name listed must come earlier in the stage list (same stage or an earlier one).
# A task you've already staffed never locks, so old saves keep everything they had.
NEEDS = {
 # Plain Python
 "overdue": ["billing"], "biggest": ["billing"], "abovavg": ["billing"], "bankbal": ["billing"],
 "commission": ["overdue"], "agebands": ["overdue"], "excess": ["overdue"],
 "loyalty": ["overdue"], "claimq": ["loyalty"], "monthend": ["loyalty"],
 "premfn": ["overdue", "loyalty"], "instalfn": ["premfn", "loyalty"], "helpers": ["premfn", "loyalty"],
 "prodcount": ["loyalty"], "ratecard": ["prodcount", "loyalty"], "brokers": ["prodcount", "loyalty"],
 "trimfn": ["instalfn", "prodcount"],
 "newclients": ["loyalty"], "territory": ["newclients", "prodcount"], "doublepay": ["newclients", "loyalty"],
 "polcodes": ["prodcount"], "names": ["polcodes", "prodcount"], "streaks": ["polcodes"],
 "reconcile": ["polcodes", "prodcount"], "behindfn": ["polcodes", "premfn", "loyalty"],
 # numpy
 "discounts": ["indexation"], "underwriting": ["indexation"], "claims": ["underwriting"],
 "lapses": ["claims"], "unclaimed": ["claims"], "renewals": ["indexation", "claims"],
 "fraudflags": ["underwriting", "claims"], "debitrun": ["claims"],
 "describe": ["claims"], "zscores": ["describe"], "worstweek": ["describe"],
 "vecfn": ["indexation"], "pvfn": ["vecfn"],
 # Lookups
 "rating": ["valuation"], "pensaudit": ["valuation"], "twoway": ["valuation"], "ratemoves": ["twoway"],
 "quotes": ["valuation"], "scenarios": ["quotes"], "groupcover": ["twoway", "quotes"], "fullval": ["quotes", "valuation"],
 # Toolkit
 "raisefn": ["safeparse"], "fixscript": ["safeparse"],
 "dictcomp": ["compfilter"], "compnest": ["compfilter"],
 "jsonread": ["csvread"], "writecsv": ["csvread", "fstring"],
 "agecalc": ["datesdue"], "graceperiod": ["datesdue"], "statement": ["fstring", "datesdue"],
 "regexphone": ["regexids"], "monthclose": ["safeparse", "csvread", "regexids", "fstring"],
 # pandas
 "newcols": ["bigcover"], "reports": ["bigcover"], "agents": ["reports"], "multiagg": ["reports", "bigcover"],
 "experience": ["reports"], "joinrates": ["experience"], "boardpack": ["experience", "reports"],
 "cleanup": ["bigcover"], "pdates": ["cleanup"], "bordereau": ["experience", "cleanup", "reports"],
 "readcsv": ["reports"], "pivot": ["readcsv"],
 # Classes, modules and tests
 "office": ["products"], "policyclass": ["products"], "typed2": ["typed1"], "modules2": ["modules1"],
 "linechart": ["wallchart"], "launch": ["products", "wallchart"], "portfolio": ["products", "wallchart"],
 "testfix": ["codereview"],
 # Simulation
 "seedpractice": ["risk"], "solvency": ["risk"], "aggregate": ["catastrophe"], "orsa": ["risk", "catastrophe"],
 "bootstrap": ["mcci"], "trend": ["fitmom"],
}
NEEDS.update(DENSE_NEEDS)
_order = [t for st in STAGES for t in st.get("tasks", [])]
for t, ns in NEEDS.items():
    assert t in _order, t
    for n in ns:
        assert n in _order and _order.index(n) < _order.index(t), (t, n)
for st in STAGES:
    if "tasks" in st:
        st["needs"] = {t: NEEDS[t] for t in st["tasks"] if t in NEEDS}

# Office crises: now and then one hits for a few days and changes some tasks' inbox.
# A script that can't cope jams, so you patch it. A patched script still works on a normal day.
EVENTS = [
 {"id": "glitch", "name": "The bank's feed is glitching", "days": 6,
  "blurb": "Some numbers in the lists arrive as None instead of a number.",
  "fix": "Skip the missing ones: inside your loop, add if p is None: continue (with numpy, keep only the real numbers first). The books ignore them too."},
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
HARDER = DENSE_HARDER | {"multiagg", "joinrates", "pivot", "typed2", "modules2", "orsa", "fitmom", "fixscript", "graceperiod", "regexphone", "fraudflags", "compnest", "brokers", "doublepay", "streaks", "monthend", "worstweek", "renewals", "fullval", "boardpack", "launch", "orsa",
          "reconcile", "debitrun", "groupcover", "monthclose", "bordereau", "portfolio", "solvency"}
# These were the bosses before the bosses got their own problems. A save that beat one keeps its stage open.
OLD_BOSSES = {"python": ["monthend", "reconcile"], "numpy": ["renewals", "debitrun"], "lookups": ["fullval", "groupcover"], "toolkit": ["monthclose"],
              "pandas": ["boardpack", "bordereau"], "oop": ["launch", "portfolio"], "sim": ["orsa", "solvency"]}

for ev in EVENTS:
    ev["desks"] = list(engine.EVENT_DESKS[ev["id"]])

# Money buys bigger books (more income, and loops get slower) and "Show one way" peeks.
# "needs": "stage:N" means stage N (counting from 1) must be open.
SHOP = [
 # Bigger books: more rows on every task, so more fees, and slower loops.
 {"id": "book1000", "kind": "book", "cat": "books", "name": "Take over Mopani Mutual (book grows to 1 000 policies)", "price": 8000, "needs": "stage:1", "book": 1000,
  "blurb": "Every task gets more than three times the rows and earns more than three times the fees. A loop also takes three times as long, and its wages grow with it."},
 {"id": "book3000", "kind": "book", "cat": "books", "name": "Take over Silverleaf Life (book grows to 3 000 policies)", "price": 750000, "needs": "stage:2", "book": 3000,
  "blurb": "Three times the rows again. Worth it once your scripts hand whole arrays to numpy, because then a bigger book costs no extra wages."},
 {"id": "book10000", "kind": "book", "cat": "books", "name": "Take over Kestrel Assurance (book grows to 10 000 policies)", "price": 12000000, "needs": "stage:3", "book": 10000,
  "blurb": "More than three times the income again. Loops over 10 000 rows start running into closing time."},
 {"id": "book30000", "kind": "book", "cat": "books", "name": "Take over Baobab General (book grows to 30 000 policies)", "price": 400000000, "needs": "stage:6", "book": 30000,
  "blurb": "Three times the income again. Loops over 30 000 rows mostly won't finish before closing time."},
 # Upgrades come in tiers: each tier opens at a later stage, once you own the one before ("after").
 # Early tiers are small, so the game's balance comes from your scripts, not the shop.
 {"id": "juniors", "kind": "perk", "cat": "staff", "name": "Hire junior clerks I", "price": 4000, "needs": "stage:1", "effect": {"wage": 0.95}, "blurb": "Wages drop 5%, from R0.100 to R0.095 a tick. Small, but it adds up while your scripts still loop."},
 {"id": "juniors2", "kind": "perk", "cat": "staff", "name": "Hire junior clerks II", "price": 150000, "needs": "stage:2", "into": 3, "effect": {"wage": 0.9}, "blurb": "Wages drop another 10%, from R0.095 to R0.086 a tick.", "after": "juniors"},
 {"id": "juniors3", "kind": "perk", "cat": "staff", "name": "Hire junior clerks III", "price": 20000000, "needs": "stage:5", "into": 15, "effect": {"wage": 0.85}, "blurb": "Wages drop another 15%, from R0.086 to R0.073 a tick.", "after": "juniors2"},
 {"id": "overtime", "kind": "perk", "cat": "staff", "name": "Overtime budget I", "price": 1500000, "needs": "stage:3", "into": 6, "effect": {"closing": 130000}, "blurb": "Closing time moves from 100 000 to 130 000 ticks, so a slow script gets a little longer before it jams. A loop still pays a tick of wages per row."},
 {"id": "overtime2", "kind": "perk", "cat": "staff", "name": "Overtime budget II", "price": 150000000, "needs": "stage:6", "into": 5, "effect": {"closing": 200000}, "blurb": "Closing time moves to 200 000 ticks.", "after": "overtime"},
 {"id": "express", "kind": "perk", "cat": "speed", "name": "Express post room I", "price": 4000000, "needs": "stage:3", "into": 3, "effect": {"day": 0.85}, "blurb": "Inboxes arrive faster: a shift day's fixed wait drops from 3.0 to 2.55 seconds, about 18% more days a minute when your scripts are quick."},
 {"id": "express2", "kind": "perk", "cat": "speed", "name": "Express post room II", "price": 60000000, "needs": "stage:4", "into": 3, "effect": {"day": 0.85}, "blurb": "Inboxes arrive faster again: the fixed wait drops from 2.55 to 2.17 seconds, another 18% more days a minute.", "after": "express"},
 {"id": "express3", "kind": "perk", "cat": "speed", "name": "Express post room III", "price": 400000000, "needs": "stage:7", "into": 3, "effect": {"day": 0.85}, "blurb": "Inboxes arrive faster again: the fixed wait drops from 2.17 to 1.84 seconds, another 18% more days a minute.", "after": "express2"},
 {"id": "legal", "kind": "perk", "cat": "crisis", "name": "In-house legal team I", "price": 60000, "needs": "stage:2", "into": 6, "effect": {"fine": 0.85}, "blurb": "Fines for a jammed task drop 15%, crisis or not."},
 {"id": "legal2", "kind": "perk", "cat": "crisis", "name": "In-house legal team II", "price": 30000000, "needs": "stage:4", "into": 6, "effect": {"fine": 0.75}, "blurb": "Fines drop another 25%, to about two thirds of the full fine.", "after": "legal"},
 {"id": "drplan", "kind": "perk", "cat": "crisis", "name": "Disaster recovery plan I", "price": 100000, "needs": "stage:2", "into": 12, "effect": {"crisis_days": 0.8}, "blurb": "Crises last a fifth fewer shift days (rounded up). They still come as often."},
 {"id": "drplan2", "kind": "perk", "cat": "crisis", "name": "Disaster recovery plan II", "price": 40000000, "needs": "stage:5", "into": 12, "effect": {"crisis_days": 0.75}, "blurb": "Crises shrink again, to about 60% of their full length.", "after": "drplan"},
 {"id": "training", "kind": "perk", "cat": "bonus", "name": "Training budget I", "price": 2000, "needs": "stage:1", "effect": {"peek": 0.9}, "blurb": "Every \"Show one way\" answer costs 10% less."},
 {"id": "training2", "kind": "perk", "cat": "bonus", "name": "Training budget II", "price": 800000, "needs": "stage:3", "into": 9, "effect": {"peek": 0.8}, "blurb": "\"Show one way\" answers cost another 20% less.", "after": "training"},
 {"id": "goldclients", "kind": "perk", "cat": "bonus", "name": "Three-star client programme I", "price": 250000, "needs": "stage:2", "into": 9, "effect": {"gold_fee": 1.1}, "blurb": "Tasks with all three stars earn 10% more in fees every day. A reason to go back and polish old scripts."},
 {"id": "goldclients2", "kind": "perk", "cat": "bonus", "name": "Three-star client programme II", "price": 60000000, "needs": "stage:4", "into": 9, "effect": {"gold_fee": 1.15}, "blurb": "Three-star tasks earn another 15%, 26% over the base fee in all.", "after": "goldclients"},
 {"id": "goldclients3", "kind": "perk", "cat": "bonus", "name": "Three-star client programme III", "price": 300000000, "needs": "stage:7", "into": 8, "effect": {"gold_fee": 1.2}, "blurb": "Three-star tasks earn another 20%, 52% over the base fee in all.", "after": "goldclients2"},
 # The office itself: nothing changes but the view. Something to save up for late on.
 {"id": "espresso", "kind": "office", "cat": "office", "name": "Espresso machine", "price": 100000000, "needs": "stage:5", "into": 18, "icon": "☕",
  "blurb": "For the office. Changes nothing but morale. Shows on the office floor."},
 {"id": "garden", "kind": "office", "cat": "office", "name": "Rooftop garden", "price": 1500000000, "needs": "stage:7", "into": 14, "icon": "🌿",
  "blurb": "For the office. Shows on the office floor."},
 {"id": "jet", "kind": "office", "cat": "office", "name": "Company jet", "price": 5000000000, "needs": "stage:7", "into": 20, "icon": "✈",
  "blurb": "For the office, and the long game after the corner office. Shows on the office floor."},
]
# What the old one-step upgrades cost. A save that owned one gets that money back once, to buy the new tiers.
REFUND_PERKS = {"juniors": 15000, "overtime": 4000000, "express": 60000000, "legal": 250000, "drplan": 400000, "training": 3000, "goldclients": 8000000}
SHOP_CATS = [["books", "Insurer takeovers"], ["acq", "Acquisitions"], ["staff", "Staff"], ["speed", "Speed"], ["crisis", "Crisis protection"], ["bonus", "Bonuses"], ["office", "The office"]]

ECON = {"wage": 0.10, "train_cut": 0.85, "day_ms": 3000, "ms_per_tick": 0.15, "max_day_ms": 25000,
        "start_money": 0, "start_book": 300, "peek_days": 15, "peek_min": 200,
        "bonus_days": 5, "star_days": 1.5, "super_bonus_days": 40,
        # a first pass (and each star) pays at least this many real minutes of what the whole office already earns,
        # so bosses keep up with passive income late in the game
        "first_pass_minutes": {"task": 0.5, "boss": 8, "super": 20, "star": 0.25},
        # crises follow progress: none in stage 1, then one after every few new passes, with a long real-time gap
        "crisis_start_stage": 2, "crisis_every": 3, "crisis_gap_min": 5,
        # client contracts: a signing fee of so many days of the expected bonus, a wait before signing one
        # you cancelled again, a month-end every so many shift days, and how many you can hold by stage
        "contract_sign_days": 20, "contract_cooldown": 20, "monthend_every": 20, "contract_slots": [[2, 1], [4, 2], [6, 3]],
        # operating models: one at a time from this stage; switching costs so many days of the office's income
        # and locks the choice for so many shift days
        "model_stage": 3, "model_switch_days": 5, "model_lock": 20}

# Operating models. Each one changes how the shift plays, not just a price. Numbers multiply the normal ones:
# day = the shift day's base length, closing = closing time, vol = rows on every task, tick = how much each
# tick slows the day. A risk-controlled model (smaller fines, shorter crises, contracts paying through a jam's
# first day) was tried in the economy simulation and dropped: it never paid more than standard, because a jam
# costs about one day's fee and a crisis lasts a few seconds of real time.
MODELS = [
    {"id": "standard", "name": "Standard", "fx": {},
     "gain": "Nothing changes.", "cost": "Nothing.", "suits": "Anyone. This is how the office runs until you pick a model."},
    {"id": "lean", "name": "Lean", "fx": {"day": 0.8, "closing": 0.6},
     "gain": "Shift days run 20% shorter, so the money comes in faster.",
     "cost": "Closing time drops to 60% of normal, so heavy loops jam sooner.",
     "suits": "An office where every script works on whole arrays."},
    {"id": "volume", "name": "High throughput", "fx": {"vol": 1.2, "closing": 1.5, "tick": 3},
     "gain": "20% more rows on every task, so 20% more fees, and closing time goes up by half.",
     "cost": "Every tick slows the day three times as much, so loops drag the whole shift.",
     "suits": "Big books, and scripts that work but still loop over rows."},
]

# Lines of business. A task's line says which client contracts (and later, acquisitions) it belongs to.
# Tasks not listed here are general office work: they count for the contracts that cover the whole office.
LINES = {
 "brokers": ("Brokers", "commission brokers vecfn safeparse multiagg readcsv agents"),
 "group": ("Group schemes", "groupcover schemequote products launch typed1 ratecard premfn helpers underwriting quotes"),
 "pensions": ("Pensions", "pensaudit valuation superlookup fullval agecalc instalfn indexation pvfn"),
 "reinsurance": ("Reinsurance", "bigcover bordereau recoveries capital supersim catastrophe aggregate risk orsa solvency"),
 "claims": ("Claims", "excess claimq claims describe worstweek jsonread datesdue pdates experience superpandas trend bootstrap fitmom supertoolkit supernumpy"),
 "collections": ("Collections", "closeday debitday bankclose billing overdue behindfn streaks doublepay debitrun csvread regexids monthclose statement policyclass bankbal reconcile lapses"),
}

# Acquisitions: buy a portfolio and one line's tasks get more rows (and more fees) for good, and that line
# joins the month-end rush. Tier II needs tier I. "boss" means that stage's boss must be beaten too.
# Prices are set below from what the line earns: so many days of the extra income at a typical book for that stage.
ACQUISITIONS = [
 ("brokers", "Broker network", 2, 4, None,
  "An independent broker network moves its new business and commission runs onto your desks."),
 ("pensions", "Pension fund administration", 3, 5, None,
  "You take on the administration of a retirement fund: member records, valuations and benefit statements."),
 ("group", "Corporate group schemes", 3, 6, "schemequote",
  "Employers move their staff cover to you, scheme by scheme."),
 ("reinsurance", "Inwards reinsurance", 5, 7, "recoveries",
  "Smaller insurers cede part of their risk to you, with bordereaux and recoveries to match."),
]
ACQ_DAYS = {1: 150, 2: 250}
ACQ_BOOK = {2: 3000, 3: 10000, 4: 10000, 5: 10000, 6: 30000, 7: 30000}

# Client contracts: optional agreements that pay a bonus on every shift day their standard holds.
# The bonus is a share of the fees the covered tasks earned that day, so it grows with the business.
# A day that misses the standard just pays no bonus. The jam fine, if any, is the only penalty.
CONTRACTS = [
 {"id": "brokerpa", "name": "Broker processing agreement", "opens": 2, "rule": "line_all", "line": "brokers", "share": 0.15, "min_tasks": 3,
  "client": "A broker network sends you its new business and commission runs.",
  "terms": "Every broker task you've passed works on every shift day."},
 {"id": "claimsla", "name": "Claims service level agreement", "opens": 2, "rule": "line_eff", "line": "claims", "share": 0.25, "min_tasks": 3,
  "client": "A reinsurer pays extra for claims handled quickly and cheaply.",
  "terms": "Every claims task you've passed is correct and within its Efficient tick limit on that day's inbox."},
 {"id": "monthsla", "name": "Month-end service agreement", "opens": 3, "rule": "monthend", "days": 4, "min_tasks": 3,
  "client": "A corporate client wants its month-end processed on time.",
  "terms": "Every 20th shift day is a month-end: the month-end rush tasks get five times the rows. None of them may jam that day."},
 {"id": "integrity", "name": "Data integrity agreement", "opens": 4, "rule": "nojam", "share": 0.08, "crisis_mult": 3, "crises": ["glitch", "duplicates"],
  "client": "The regulator's data team rewards an office whose figures never break.",
  "terms": "Nothing on the floor jams. Pays three times as much during a glitchy feed or duplicate rows crisis. To sign, every task on the floor needs its Sturdy star."},
 {"id": "largepf", "name": "Large portfolio agreement", "opens": 5, "rule": "large", "share": 0.08, "book": 10000,
  "client": "A large insurer outsources its back office to you, as long as the whole office keeps running.",
  "terms": "Your book holds at least 10 000 policies, and every required task of every open stage works on the shift day."},
]


# Hints toward the Efficient star in plain Python, for stage 1 before numpy opens.
PLAIN_HINTS = {
 "compfilter": ["Comprehensions are as lean as plain Python gets here: one line for each list.", "big = [p for p in premiums if p > 5000], and with_vat = [p * 1.15 for p in premiums]."],
 "dictcomp": ["dict() and zip() together build the first lookup with no loop of your own.", "monthly = dict(zip(policy_ids, premiums)), then one dictionary comprehension with an if for annual_big."],
 "compnest": ["One comprehension per answer, with the if/else chain inside the first.", "rates = [6.0 if s else 2.5 if a >= 50 else 1.2 for a, s in zip(ages, smoker)]."],
 "billing": ["Python's own sum() adds up a whole list in one call, so you don't need a loop of your own.", "total = sum(premiums) does the lot."],
 "overdue": ["One pass to count and one call to find the largest is about as lean as plain Python gets here.", "One loop with an if counts them, and max(days_late) finds the worst without a loop of your own."],
 "biggest": ["max() finds the biggest premium in one call, and a list's .index() finds where it sits.", "top_premium = max(premiums), then top_index = premiums.index(top_premium)."],
 "commission": ["One loop that adds each policy's commission straight onto a running total is as lean as plain Python gets here.", "Use min(p, 5000) and max(p - 5000, 0) inside the loop instead of an if and else, so each policy costs one line."],
 "brokers": ["One loop that adds each premium onto its broker's total is as lean as it gets; then one max() call.", "by_broker[b] = by_broker.get(b, 0) + p in the loop, then max(by_broker, key=by_broker.get)."],
 "doublepay": ["One loop with a set of what you've seen is as lean as plain Python gets here.", "Inside the loop: if r in seen, add a to refund and add r to a second set. Always add r to seen."],
 "streaks": ["Let the string methods do the inner work, so each policy costs only a few lines.", "Use \"M\" not in h, \"MMM\" in h, then a short loop over h.replace(\"P\", \" \").split() keeps the longest run."],
 "reconcile": ["Tidy and split each line in a single expression, so each line of the statement costs only a few ticks.", "parts = line.strip().upper().replace(\",\", \" \").replace(\"R\", \"\").split(), then received.get(ref, 0) + amount. One loop over the statement, one over billed."],
 "monthend": ["Do everything in a single loop over zip(premiums, days_late), not one loop per answer.", "Inside that one loop, add to the total, then use an if to count and add up the overdue ones."],
 "bankbal": ["One loop is all you need: update the balance, then the lowest and the count, each in a line.", "Start lowest at float(\"inf\") and use lowest = min(lowest, balance), and days_negative += balance < 0, so there's no if."],
 "agebands": ["One loop with if and elif counts two bands, and the third comes from subtracting.", "Count a < 30 and a >= 60 in the loop, then n_middle = len(ages) - n_young - n_older."],
 "excess": ["min() and max() together replace the whole if/elif/else chain.", "pay = min(max(c - 1000, 0), 50000), and n_paid = n_paid + (c > 1000), since True counts as 1."],
 "loyalty": ["Do it all in one loop with one if/elif, and add the bonus and the count straight away.", "Inside the loop: if y >= 5 and c == 0, add 0.10 * p and 1; elif y >= 3 and c <= 1, add 0.05 * p and 1."],
 "claimq": ["Stop as soon as a claim doesn't fit, so the loop never walks the rest of the queue.", "for c in queue: if c > left: break; then left = left - c and n_paid = n_paid + 1."],
 "premfn": ["The function can return straight from each branch, so there's no rate variable to set.", "if age < 40: return cover / 1000 * 1.2, and so on; then one loop over zip(ages, covers) adds up premium(a, c)."],
 "prodcount": ["One loop with counts.get() is as lean as plain Python gets here.", "counts[p] = counts.get(p, 0) + 1, then max(counts, key=counts.get)."],
 "ratecard": ["One loop over zip(product, cover) builds every premium and the total together.", "Inside it: premium = rates[p] * c / 1000, append it to premiums and add it to the total."],
 "newclients": ["Set maths answers each question in one line, no loop.", "len(new - old), len(old - new) and len(old & new)."],
 "polcodes": ["One loop that splits each code once and updates both answers.", "region, product, number = c.split(\"-\"), then an if for FUN and by_region.get(region, 0) + 1."],
 "instalfn": ["One loop over zip(annual, frequency) appends each instalment, and the total needs no loop at all.", "monthly_total = sum(annual) / 12 gives the same total as calling instalment on each client."],
 "helpers": ["Keep each helper to a single return line.", "loading can be one line too: return 0 if b < 30 else 0.25 if b < 35 else 0.5."],
 "names": ["One loop: tidy, then count in a dictionary.", "clean = \" \".join(n.split()).title(), then counts[clean] = counts.get(clean, 0) + 1."],
}

# Hints toward the Efficient star with every tool open, shown one at a time. They point the way without giving the answer.
GOLD_HINTS = {
 "bigcover": ["One mask, then .loc for the rows and the column together.", "big = policies.loc[policies['sum_assured'] > retention, 'sum_assured']; len(big), (big - retention).sum(), policies['sum_assured'].nlargest(10).sum()."],
 "newcols": ["Every column is one line on the whole table.", "df['annual'] = df['monthly_premium'] * 12 * np.where(df['smoker'], 1.25, 1.0); df['rate'] = df['annual'] / df['sum_assured'] * 1000; then a mask."],
 "multiagg": ["One .agg call builds the whole scorecard.", "card = sales.groupby('broker').agg(n=('sale_id', 'count'), rate=('lapsed', 'mean')); card.loc[card['n'] >= min_sales, 'rate'].idxmax()."],
 "joinrates": ["Make the band column, then merge on both keys.", "df['band'] = df['age'] // 10 * 10; df = df.merge(rates, on=['band', 'smoker']); df['new'] = df['rate'] * df['sum_assured'] / 1000."],
 "pdates": ["Turn both columns into dates, then subtract.", "pd.to_datetime(claims['reported'], format='%d %b %Y'); delay = (reported - event).dt.days; reported.dt.month.value_counts().sort_index()."],
 "readcsv": ["read_csv does the reading; isna and groupby do the rest.", "df = pd.read_csv('upload.csv'); len(df), df['premium'].isna().sum(), df.groupby('product')['premium'].sum()."],
 "pivot": ["pivot_table builds the whole grid in one call.", "mix = policies.pivot_table(index='region', columns='product', values='premium', aggfunc='sum', fill_value=0); mix['Life'] / mix.sum(axis=1)."],
 "superpandas": ["Build the full cumulative grid once, then blank the future with a mask.", "pivot_table(... fill_value=0).cumsum(axis=1); known = np.add.outer(years, np.arange(6)) <= valuation_year; factors from column sums over known rows."],
 "policyclass": ["Arrears is one max() and a multiply; lapsed reuses it.", "max(0, month - self.paid_to) * self.monthly_premium, and month - self.paid_to >= 3."],
 "typed1": ["np.minimum and np.maximum make the function work on the whole array.", "return np.minimum(np.maximum(amount - excess, 0), limit); total_paid = net_claim(claims, excess, limit).sum()."],
 "typed2": ["Work out one payment, repeat it, and let the last one take the rest.", "each = round(annual / payments, 2); return [each] * (payments - 1) + [round(annual - each * (payments - 1), 2)]."],
 "modules1": ["Band the age with // 10 * 10, then look it up in the module's table.", "rate_for: RATES[age // 10 * 10]; premium: rate_for(age) * cover / 1000; total = sum(premium(a, c) for a, c in zip(age, cover))."],
 "modules2": ["fullmatch for ids, try/except for amounts.", "bool(re.fullmatch(r'POL-\\d{6}', code.strip())); in valid_amount: try: return float(text) > 0 except ValueError: return False."],
 "linechart": ["The rate is one division; the chart is four lines.", "rate = lapses / inforce; ax.plot(np.arange(1, 25), rate), then set_title, set_xlabel and set_ylabel."],
 "testfix": ["One test per rule in the spec, with numbers that a broken build gets wrong.", "A claim under the excess (0), one far over the limit (the limit), 50500 with 1000 excess (49500) and pytest.raises(ValueError) for a negative claim."],
 "superoop": ["Each subclass only overrides rate; make is a dict lookup after a check.", "class Disability(Life): def rate(self, age): return super().rate(age) * 1.4; in make, raise ValueError when code isn't in the dict."],
 "seedpractice": ["One draw for every month and policy, then a running 'or' down the months.", "gone = np.logical_or.accumulate(rng.random((12, n)) < lapse_prob, axis=0); inforce = n - gone.sum(axis=1)."],
 "aggregate": ["Label every claim with its season, then add up by label.", "season = np.repeat(np.arange(sims), counts); totals = np.bincount(season, weights=sizes, minlength=sims)."],
 "mcci": ["Mean, sample sd and a square root: everything else follows.", "se = costs.std(ddof=1) / np.sqrt(sims); mean_cost ± 1.96 * se; int(np.ceil((1.96 * sd / target) ** 2))."],
 "bootstrap": ["All the resamples are one (B, n) draw; all the means are one .mean(axis=1).", "boot_means = rng.choice(claims, (B, len(claims))).mean(axis=1); np.percentile(boot_means, [2.5, 97.5])."],
 "fitmom": ["Two formulas and a normal CDF.", "sigma = np.sqrt(np.log(1 + var / mean**2)); mu = np.log(mean) - sigma**2 / 2; 1 - NormalDist(mu, sigma).cdf(np.log(limit))."],
 "trend": ["One groupby, one polyfit on the logs.", "avg = claims.groupby('year')['amount'].mean(); slope, b = np.polyfit(avg.index, np.log(avg), 1); np.exp(slope) - 1."],
 "chisq": ["The same formula works on one row or on all the simulated rows at once.", "stat = ((deaths - e) ** 2 / e).sum(); sim = ((D - e) ** 2 / e).sum(axis=1); p_value = (sim >= stat).mean()."],
 "supersim": ["Work per claim, add up per year with bincount, then compare columns.", "rec = np.minimum(np.maximum(x - retention, 0), xl_limit); gross = np.bincount(year, x, sims); net columns: gross, gross - xl_rec + xl_premium, (1 - qs_share) * gross + qs_premium."],
 "fraudflags": ["Each rule is a mask on the whole array; join them, then filter.", "flagged = (claim > 3 * avg_claim) | ((days_since_start < 60) & ~hospital)."],
 "unclaimed": ["One mask picks the unpaid deaths; every answer is that mask used once.", "u = died & ~paid, then benefit[u].sum(), days_since_death[u].max() and (u & (days_since_death > 365)).sum()."],
 "discounts": ["np.select picks a rate for every client at once.", "np.select([years >= 10, years >= 5, years >= 2], [0.15, 0.10, 0.05], 0.0)."],
 "describe": ["Every number on the dashboard is one numpy call.", "claims.mean(), np.median(claims), claims.std(), np.percentile(claims, [90, 99]) and (claims > 100_000).mean()."],
 "zscores": ["The whole column of z-scores is one line of array maths.", "z = (sales - sales.mean()) / sales.std(); then (z > 2).sum()."],
 "vecfn": ["Write the function with numpy operations, then call it once on the whole arrays.", "return premium * (1 - np.minimum(commission, 0.35)); net = net_premium(premiums, commission)."],
 "safeparse": ["One small function does the risky bit; the loop just counts.", "try: return float(text.replace(',', '')) / except ValueError: return None, then a comprehension over amounts."],
 "raisefn": ["Raise inside the function, catch outside it.", "Check age and cover first and raise ValueError; the loop wraps quote(a, c) in try/except."],
 "fixscript": ["Three fixes, no rewrite needed.", "paid.get(key, 0) + float(amount), and range(len(policies)) or just loop over policies."],
 "csvread": ["Read the rows once, then let numpy add up.", "rows = list(csv.DictReader(f)); make arrays of status and amount; masks do the rest."],
 "jsonread": ["One pass over the claims fills all three answers.", "json.load, then by_status[s] = by_status.get(s, 0) + 1 inside the same loop."],
 "writecsv": ["Total by region first, write after.", "Two dicts (totals and counts), then for r in sorted(tot): f.write(f\"{r},{cnt[r]},{tot[r]:.2f}\\n\")."],
 "datesdue": ["numpy has its own dates, and they work on whole arrays.", "(np.datetime64(today) - np.array(notified, dtype='datetime64[D]')).astype(int)."],
 "agecalc": ["One line per member does it.", "v.year - b.year - ((v.month, v.day) < (b.month, b.day))."],
 "graceperiod": ["Work out each limit once.", "limit = d + timedelta(days=30), then if/elif on the payment date."],
 "regexids": ["One pattern finds every way the reference is typed.", "re.search(r'POL[- ]?(\\d{6})', text, re.I), then 'POL-' + m.group(1)."],
 "regexphone": ["Strip, swap the country code, then one fullmatch.", "re.sub(r'[\\s\\-()]', '', text), then re.fullmatch(r'0[6-8]\\d{8}', t)."],
 "fstring": ["The format codes do all the spacing.", "f'{name:<12}{p:>14,.2f}', and the same for the Total line."],
 "statement": ["Dates format inside f-strings too.", "f'{name}: R{amount:,.2f} due {d:%d %B %Y}'."],
 "monthclose": ["One pass over the file, one decision per row.", "Skip other months first, then try/except the amount, then re.search the narrative."],
 "supertoolkit": ["Clean the lines first, then work with plain dicts.", "A set for repeats, try/except json.JSONDecodeError, two dicts of earliest and latest times, then sorted with a key."],
 "twoway": ["Work out the row and column arrays, then index the grid once.", "premium = rates[(age - 20) // 10, term // 5 - 1] * cover / 1000."],
 "scenarios": ["One column times one row is the whole table.", "projected = premium[:, None] * ((1 + growth) * (1 - lapse)) ** 5; totals = projected.sum(axis=0); worst = np.argmin(totals)."],
 "superlookup": ["Everything is a members-by-years grid: ages, rates, survival, contributions, discount.", "np.cumprod(1 - q, axis=1), np.hstack with a column of ones, then multiply the grids and .sum(axis=1)."],
 "supernumpy": ["Build the four masks once and reuse them for the decisions and the payouts.", "np.select for both, np.percentile(payout[payout > 0], 95), np.bincount(region, weights=payout, minlength=5)."],
 "compfilter": ["numpy can filter and multiply a whole array in a line each.", "p = np.array(premiums), then p[p > 5000] and p * 1.15."],
 "dictcomp": ["dict(zip(...)) builds a dictionary without a loop of your own, and a mask can pick the big ones first.", "k = p >= 1000 on an array of premiums, then dict(zip(ids[k], 12 * p[k]))."],
 "compnest": ["Two np.where calls pick every rate at once, and np.unique can count the bands.", "np.unique(bands, return_counts=True) gives the bands and their counts; zip them into a dict."],
 "superpy": ["The ledger has to be read in order, so it's one loop. Keep the work inside it small.", "Split each line once and strip each piece, look the policy up once with .get(), and let one if/elif chain decide."],
 "billing": ["numpy can add up a whole list in one call, so there's no loop at all.", "Look at np.sum. It takes the whole list."],
 "overdue": ["Turn days_late into a numpy array once, then ask questions of the whole array.", "A comparison like d > 30 gives True/False for every policy at once, and True counts as 1 when you add. Arrays also have .max()."],
 "biggest": ["You need the position of the biggest premium, and numpy can find it without a loop.", "Look at .argmax() on an array. It gives the index, and the index gives the premium."],
 "commission": ["Split each premium into the part up to R5 000 and the part above it, for every policy at once.", "np.minimum(a, 5000) is the first part and np.maximum(a - 5000, 0) is the second. Weight them and add the lot."],
 "monthend": ["Each answer is one numpy call on a whole array. The overdue premium uses a True/False mask.", "Make the mask d > 30 once, then use it to pick premiums with p[mask] before you add them up."],
 "brokers": ["pandas can group one list by another in one call.", "pd.Series(premiums).groupby(broker).sum(), then .idxmax()."],
 "doublepay": ["Put both lists in a DataFrame and let pandas spot the repeats.", "df.duplicated('ref') is True for every payment after a policy's first. Use it to pick rows, then .nunique() and .sum()."],
 "streaks": ["pandas' .str methods ask every string a question at once.", "s.str.contains('MMM') for lapses, and s.str.findall('M+') finds every run; .explode().str.len().max() measures the longest."],
 "reconcile": ["Tidy the whole statement as a pandas Series with .str methods, then group the amounts by reference.", "After .str.split(), .str[0] is the reference and .str[1] the amount. Reindex the totals on the billed references with fill_value=0."],
 "bankbal": ["A running total of every day at once is a cumulative sum.", "b = opening + np.cumsum(flows) is the balance after each day. Then b[-1], b.min() and (b < 0).sum()."],
 "agebands": ["Turn ages into an array once, then count with masks.", "(a < 30).sum() counts the young; get the middle band by subtracting."],
 "excess": ["np.clip does the excess and the limit for every claim at once.", "np.clip(c - 1000, 0, 50000).sum(), and (c > 1000).sum()."],
 "loyalty": ["Two masks and two np.where calls pick every client's bonus rate at once.", "np.where((y >= 5) & (c == 0), 0.10, np.where((y >= 3) & (c <= 1), 0.05, 0.0)) * p."],
 "claimq": ["A cumulative sum tells you how much the first k claims cost, for every k.", "c = np.cumsum(queue); the claims paid are the ones where c <= reserve."],
 "premfn": ["Write the function so it works on whole arrays, then call it once.", "Inside, np.where(age < 40, 1.2, np.where(age < 60, 2.5, 6.0)) picks every rate. np.asarray makes plain numbers work too."],
 "prodcount": ["pandas counts every value in one call.", "pd.Series(products).value_counts(), then .idxmax()."],
 "ratecard": ["pandas can look up every product's rate in one go with .map().", "pd.Series(product).map(rates).to_numpy() * np.array(cover) / 1000."],
 "newclients": ["np.isin asks 'is this in that list?' for every item at once.", "stays = np.isin(yesterday, today); the rest comes from counting and subtracting."],
 "polcodes": ["pandas .str.split can split every code into columns at once.", "pd.Series(codes).str.split(\"-\", expand=True) gives a column per part."],
 "instalfn": ["Write the function so it works on a whole array, then call it once for each answer.", "return np.asarray(annual) / frequency + fee works on one number and on arrays."],
 "helpers": ["Make the helpers work on whole arrays, so one call does the book.", "bmi returns np.asarray(weight) / np.asarray(height) ** 2, and np.where picks the loading for every BMI at once."],
 "names": ["pandas .str methods tidy every name at once.", "s.str.split().str.join(\" \").str.title(), then .nunique() and .value_counts().idxmax()."],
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

PLAIN_HINTS.update({
 "abovavg": ["sum() and len() give the average without a loop; one loop counts the rest.", "average = sum(premiums) / len(premiums), then one loop with an if counts the premiums above it."],
 "trimfn": ["Let sorted() and a slice do the trimming, and sum() the rest.", "One loop over sales.items() fills by_branch, and max(by_branch, key=by_branch.get) picks the winner."],
 "behindfn": ["A string method can strip the misses off the end for you.", "len(history) - len(history.rstrip(\"M\")) is the months behind, with no loop."],
 "territory": ["Count each postcode across all the agents in one dictionary.", "Then the shared ones are those counted twice or more, and set maths finds the uncovered leads."],
})
GOLD_HINTS.update({'abovavg': ['numpy knows the mean, and a comparison makes a mask you can add up.', 'a = np.array(premiums), then a.mean() and (a > average).sum().'], 'trimfn': ["One table with a column per branch lets you trim and average them all at once.", 'pd.DataFrame(sales) puts each branch in a column; sort each column, drop the first and last rows, then .mean() and .idxmax().'], 'behindfn': ["pandas' .str methods run a string method on every history at once.", 's = pd.Series(history); s.str.len() - s.str.rstrip("M").str.len()'], 'territory': ['pandas can unpack the dictionary of lists into one column and count every postcode at once.', 'pd.Series(areas).explode().value_counts(), then .isin() for the gaps and counts >= 2 for the shared ones.'], 'worstweek': ['A running total makes every seven-day sum one subtraction.', 'c = np.concatenate([[0], np.cumsum(daily)]), then weekly = c[7:] - c[:-7].'], 'pvfn': ['One return line with ** works on numbers and arrays alike.', 'values = pv(amount, rate, years) on the whole arrays at once.'], 'pensaudit': ['One lookup and one mask answer everything.', 'fair = pension * ax[age]; short = quoted < 0.98 * fair; then gap[short].sum() and gap.argmax().'], 'ratemoves': ['Subtract the grids first, then index the difference.', 'diff = new_rates - old_rates; change = diff[(age - 20) // 10, term // 5 - 1]; np.unravel_index(diff.argmax(), diff.shape).']})

# Starters are kept small on purpose: the player works out the approach. A starter names what the task wants back
# (a variable, a function's first line, a class) and nothing more. Only the def/class lines and "# file:" lines of
# the starter written with each task are kept. Billing's starter is the first-day tutorial, and the night batch is
# a broken script to fix, so those two keep theirs whole.
KEEP_STARTER = {"billing", "fixscript"}
TYPED = {"typed1", "typed2"}
def _slim(d):
    spec = engine.SPEC[d["id"]]
    out, named = [], set()
    for line in d["starter"].split("\n"):
        if line.startswith("# file: "):
            if out and out[-1] != "":
                out.append("")
            out.append(line)
        elif (line.startswith("def ") or line.startswith("class ")) and not (spec and spec[0][1] == "tests"):
            if d["id"] in TYPED:   # writing the hints is the task
                line = re.sub(r"\s*->\s*[^:]+:$", ":", line)
                line = re.sub(r"(\w+)\s*:\s*[\w\[\]., ]+?(\s*=\s*[^,)]+)?(?=[,)])", lambda m: m.group(1) + (m.group(2) or "").replace(" ", ""), line)
            out += [line, "    ...", ""]
            named.add(re.match(r"(?:def|class) (\w+)", line).group(1))
    if spec and spec[0][1] == "tests":
        out += ["# write your test_ functions here", ""]
    for name, kind in spec:
        if name in named or kind in ("func", "typed", "cls", "product", "office", "portfolio", "family", "modfile", "tests"):
            continue
        if kind == "file":
            out.append(f"# write {name}")
        else:
            out.append(f"{name} = ...")
    return "\n".join(out).strip("\n").replace("\n\n\n", "\n\n") + "\n"
for d in D:
    if d["id"] not in KEEP_STARTER:
        d["starter"] = _slim(d)

# Every task gets the `shock` variable if a pandemic can reach it.
for d in D:
    if d["id"] in engine.SHOCKED:
        d["inbox"].append(["shock", "mortality multiplier: 1.0 on a normal day, higher in a pandemic"])

GOLD_HINTS.update({
 "closeday": ["pandas' .str methods tidy and split every statement line at once, and groupby adds up each reference.", "s = pd.Series(statement).str.upper().str.replace(',', ' ').str.replace('R', '').str.split(); keep s.str.len() == 2, then np.select for the counts and .isin() for the hold list."],
 "debitday": ["Every output is one mask or one numpy call away; no loop needed.", "amount = np.where(go, debit_amount(premium, arrears), 0); filter amount[go] before the median and percentile."],
 "schemequote": ["One lookup, one grid and one bincount answer everything.", "np.bincount(grade, weights=premium, minlength=4) / np.bincount(grade, minlength=4) gives the grade means."],
 "bankclose": ["Keep the work per row to a few lines: one regex, one date, one call to bank_amount.", "Compile nothing per row, and build the summary and the file once, after the loop."],
 "recoveries": ["Chain the tidying into one .assign(), then merge once.", "pd.to_datetime(..., format='mixed').dt.year, then groupby for the products and pivot_table for the years."],
 "bookobject": ["Let pandas do the work inside the class: groupby for by(), assign for stressed().", "A dict comprehension over income_by_region.index fills loss_ratios with your own function."],
 "capital": ["Draw everything in a few big arrays: one grid of fake histories, one grid of counts, one array of sizes.", "np.repeat and np.bincount spread the sizes over simulation-months; cumsum along axis 1 runs the cash."],
})
GOLD_HINTS.update(DENSE_GOLD)
PLAIN_HINTS.update({
 "closeday": ["One pass over the statement and one over billed is all it takes.", "Call parse_line once per line; fill received, unknown_total and a set of references in the same loop."],
})

# The Efficient star: about as few ticks as the reference answer (`gold`, with numpy and friends),
# or, for stage 1 before numpy opens, the plain-Python answer: a + b*rows ticks (`eff_plain`).
for d in D:
    r = json.loads(engine.run_day(d["id"], 1, 300, FAST[d["id"]], "numpy,toolkit,pandas,matplotlib,pytest", False))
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
    if d["id"] in SEQ:
        a = json.loads(engine.run_day(d["id"], 5, 300, FAST[d["id"]], "numpy,toolkit,pandas,matplotlib,pytest", False))
        b = json.loads(engine.run_day(d["id"], 5, 3000, FAST[d["id"]], "numpy,toolkit,pandas,matplotlib,pytest", False))
        assert a["correct"] and b["correct"], d["id"]
        slope = (b["ticks"] - a["ticks"]) / max(1, b["rows"] - a["rows"])
        d["eff_lin"] = [round(a["ticks"] - slope * a["rows"], 2), round(slope, 4)]
    i = d["id"]
    d["rows_kind"] = ("fifth" if i in engine.ROWS_FIFTH else "cap" if i in engine.ROWS_CAP else "double" if i in engine.ROWS_DOUBLE
                      else "members" if i in engine.ROWS_MEMBERS else "claims" if i in engine.ROWS_CLAIMS else "all")

here = os.path.dirname(os.path.abspath(__file__))

stage_ids = lambda st: st["tasks"] + [st["boss"]] + ([st["super"]] if st.get("super") else [])
order = [t for st in STAGES for t in stage_ids(st)]
assert sorted(order) == sorted(d["id"] for d in D), "every task in exactly one stage"
D.sort(key=lambda d: order.index(d["id"]))
REFERENCE.sort(key=lambda sec: order.index(sec["after"]))
# Staff training: each Reference section has a course of worked examples, and finishing it trims the
# wages on the tasks of the idea it belongs to (the group that holds the task that opens the section).
assert set(COURSES) <= {sec["id"] for sec in REFERENCE}, set(COURSES) - {sec["id"] for sec in REFERENCE}
for sec in REFERENCE:
    st = next(st for st in STAGES if sec["after"] in stage_ids(st))
    sec["covers"] = next((list(ts) for _, ts in st.get("groups", []) if sec["after"] in ts), [sec["after"]])
    sec["course"] = COURSES.get(sec["id"], [])
for d in D:
    d["stage"] = next(i for i, st in enumerate(STAGES) if d["id"] in stage_ids(st))
    if any(st.get("super") == d["id"] for st in STAGES):
        d["super"] = True
    if any(st["boss"] == d["id"] for st in STAGES):
        d["boss"] = True
    if d["id"] in HARDER:
        d["harder"] = True
# A sensible beginner's answer must still make money. For tasks that are a loop by nature (all of stage 1,
# and the row-by-row tasks later on), a script three times as long as the clean answer, run on today's book,
# still has to clear its wages with a little to spare. Better scripts keep earning more, and stars still pay.
BEGINNER_X, BEGINNER_MARGIN = 3.0, 1.1
RATE_FLOOR = {}
for d in D:
    if d["stage"] != 0 and d["id"] not in SEQ:
        continue
    code = PLAIN[d["id"]] if d["stage"] == 0 else FAST[d["id"]]
    tl = "" if d["stage"] == 0 else ",".join(STAGES[d["stage"]]["tools"])
    r = json.loads(engine.run_day(d["id"], 5, 300, code, tl, False))
    assert r["correct"], d["id"]
    need = math.ceil(10 * ECON["wage"] * BEGINNER_X * BEGINNER_MARGIN * r["ticks"] / r["rows"]) / 10
    if need > d["rate"]:
        RATE_FLOOR[d["id"]] = (d["rate"], need)
        d["rate"] = need
print("beginner fee floor raised:", ", ".join(f"{k} {a}->{b}" for k, (a, b) in RATE_FLOOR.items()))
LINE_OF = {t: k for k, (_, ids) in LINES.items() for t in ids.split()}
assert set(LINE_OF) <= {d["id"] for d in D}, "every line task exists"
for d in D:
    if d["id"] in LINE_OF:
        d["line"] = LINE_OF[d["id"]]


def _sig2(x):
    from math import floor, log10
    p = 10 ** (floor(log10(x)) - 1)
    return int(round(x / p) * p)


def line_fee(line, stage, book):
    """What one line's tasks open by `stage` (counting from 1) earn in a day at `book` policies."""
    return sum(d["rate"] * engine.rows_for(d["id"], book) for d in D if d.get("line") == line and d["stage"] < stage)


for line, name, s1, s2, boss, blurb in ACQUISITIONS:
    for tier, st, factor in ((1, s1, 1.5), (2, s2, 2.0)):
        fee = line_fee(line, st, ACQ_BOOK[st])
        it = {"id": f"acq_{line}{tier}", "kind": "port", "cat": "acq", "name": f"{name} {'I' * tier}",
              "price": _sig2(ACQ_DAYS[tier] * 0.5 * fee), "needs": f"stage:{st}", "line": line, "factor": factor,
              "blurb": (blurb + " " if tier == 1 else "") +
                       f"Every task on the {LINES[line][0].lower()} line gets {'half as many rows again' if tier == 1 else 'twice its usual rows'}"
                       f"{'' if tier == 1 else ' (up from one and a half times)'}, so it earns that much more and its loops run that much longer. "
                       "Those tasks also join the month-end rush."}
        if tier == 2:
            it["after"] = f"acq_{line}1"
        elif boss:
            it["boss"] = boss
        SHOP.append(it)
# Acquisitions open partway through their stage too, like the other upgrades ("into" in SHOP above).
for _id, _n in {"acq_brokers1": 4, "acq_pensions1": 4, "acq_brokers2": 4, "acq_pensions2": 4, "acq_group2": 8, "acq_reinsurance2": 5}.items():
    next(it for it in SHOP if it["id"] == _id)["into"] = _n
# Prices tuned with tools/calibrate.py: each costs a set number of minutes of what a middling office
# earns when the item opens (see MINUTES there), so there's always something worth saving for.
TUNED_PRICES = {
    "book3000": 750_000,
    "book10000": 200_000_000,
    "book30000": 1_200_000_000,
    "juniors2": 1_000_000,
    "juniors3": 6_000_000,
    "overtime": 4_000_000,
    "overtime2": 20_000_000,
    "express": 120_000_000,
    "express2": 200_000_000,
    "express3": 400_000_000,
    "legal": 2_000_000,
    "legal2": 5_000_000,
    "drplan": 2_000_000,
    "drplan2": 12_000_000,
    "training2": 3_000_000,
    "goldclients": 60_000_000,
    "goldclients2": 250_000_000,
    "goldclients3": 750_000_000,
    "espresso": 4_000_000_000,
    "garden": 12_000_000_000,
    "jet": 50_000_000_000,
    "acq_brokers1": 12_000_000,
    "acq_brokers2": 150_000_000,
    "acq_pensions1": 75_000_000,
    "acq_pensions2": 150_000_000,
    "acq_group1": 100_000_000,
    "acq_group2": 400_000_000,
    "acq_reinsurance1": 150_000_000,
    "acq_reinsurance2": 400_000_000,
}
for it in SHOP:
    it["price"] = TUNED_PRICES.get(it["id"], it["price"])
json.dump({"desks": D, "stages": STAGES, "old_bosses": OLD_BOSSES, "refund_perks": REFUND_PERKS, "shop": SHOP, "shop_cats": SHOP_CATS, "econ": ECON, "lines": {k: v[0] for k, v in LINES.items()}, "contracts": CONTRACTS, "models": MODELS, "lessons": LESSONS, "intros": INTROS, "reference": REFERENCE, "events": EVENTS}, open(os.path.join(here, "desks.json"), "w"), indent=1, ensure_ascii=False)
print("desks.json:", len(D), "desks,", len(SHOP), "shop items")
