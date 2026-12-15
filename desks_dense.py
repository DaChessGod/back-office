"""Extra practice tasks for the later stages, so every stage is as full as the first.
Run from make_desks.py (which defines desk); hints and locks are merged in there."""

DENSE_GOLD, DENSE_NEEDS, DENSE_HARDER = {}, {}, set()

# ---------------------------------------------------------------- stage 3: lookups and broadcasting
desk("bandfees", "Commission bands", 0.9, "Looking up a band with np.searchsorted",
 "<p>Brokers earn commission on a sliding scale: the bigger the premium, the smaller the percentage. "
 "<code>edges</code> holds where each band starts and <code>rates</code> the commission for that band, so a premium from <code>edges[1]</code> up to just under <code>edges[2]</code> earns <code>rates[1]</code>. A premium exactly on an edge belongs to the band that starts there.</p>"
 "<ul><li><code>band</code>: every premium's band number, from 0.</li>"
 "<li><code>commission</code>: every premium times its band's rate.</li>"
 "<li><code>total</code>: all the commission added up.</li></ul>",
 [["premium", "numpy array of premiums, in rand"], ["edges", "numpy array: where each band starts"], ["rates", "numpy array: commission rate for each band"]],
 [["band", "band number per premium"], ["commission", "commission per premium"], ["total", "total commission"]],
 "band = ...\ncommission = ...\ntotal = ...\n",
 "<p><code>np.searchsorted(edges, premium, side=\"right\")</code> says, for every premium, how many edges are at or below it. Take 1 off and that's the band.</p>"
 "<p>Once you have <code>band</code>, <code>rates[band]</code> is a lookup like <code>qx[age]</code>.</p>")
DENSE_GOLD["bandfees"] = ["One searchsorted call finds every band, and one lookup finds every rate.", "band = np.searchsorted(edges, premium, side='right') - 1; commission = premium * rates[band]."]

desk("loyaltyidx", "Loyalty discounts", 0.8, "A lookup with a capped index: np.minimum",
 "<p>Long-standing clients get a discount off their premium. <code>discount_by_year[y]</code> is the discount after <code>y</code> years, as a fraction. The table stops at 10 years: anyone with more than 10 years gets the 10-year discount.</p>"
 "<ul><li><code>discount</code>: every client's discount.</li>"
 "<li><code>new_premium</code>: every premium after its discount.</li>"
 "<li><code>saved</code>: how much the clients save between them.</li></ul>",
 [["years", "numpy array: years each client has been with us"], ["premium", "numpy array of premiums"], ["discount_by_year", "numpy array, 11 entries: discount after 0 to 10 years"]],
 [["discount", "discount per client"], ["new_premium", "premium after the discount"], ["saved", "total saved"]],
 "discount = ...\nnew_premium = ...\nsaved = ...\n",
 "<p>Indexing with 25 when the table only goes to 10 raises an IndexError. Cap the index first: <code>np.minimum(years, 10)</code> turns every number above 10 into 10 and leaves the rest alone.</p>")
DENSE_GOLD["loyaltyidx"] = ["Cap the years, then look them up: one line.", "discount = discount_by_year[np.minimum(years, 10)]."]

desk("sexrates", "Men and women", 0.9, "Two-way lookup with two index arrays: qx[sex, age]",
 "<p>The mortality table now has two rows: row 0 for men and row 1 for women. Work out next year's expected death claims, the same sum as Valuation, but with each policy looked up on its own row.</p>"
 "<ul><li><code>expected</code>: qx for each policy's sex and age, times its sum assured, all added up.</li>"
 "<li><code>men_expected</code>: the same total for men only.</li>"
 "<li><code>women_share</code>: women's part of <code>expected</code>, as a fraction.</li></ul>",
 [["age", "numpy array of ages"], ["sex", "numpy array: 0 for men, 1 for women"], ["sum_assured", "numpy array of cover"], ["qx", "numpy array, 2 rows (men, women) by 121 ages"]],
 [["expected", "expected claims"], ["men_expected", "expected claims, men"], ["women_share", "women's share"]],
 "expected = ...\nmen_expected = ...\nwomen_share = ...\n",
 "<p>Give a 2D array two index arrays of the same length and numpy pairs them up: <code>qx[sex, age]</code> is <code>qx[sex[0], age[0]]</code>, <code>qx[sex[1], age[1]]</code> and so on.</p>"
 "<p>A mask like <code>sex == 0</code> then picks the men's figures out of the result.</p>")
DENSE_GOLD["sexrates"] = ["One two-way lookup gives every policy's expected claim; masks split it.", "e = qx[sex, age] * sum_assured; e[sex == 0].sum() and e[sex == 1].sum() / e.sum()."]

desk("claimgrid", "Claims grid", 0.8, "Counting into a grid: np.bincount and reshape",
 "<p>The claims manager wants a grid of today's claims: one row per region (0 to 4) and one column per product (0 to 3), with the number of claims in each cell.</p>"
 "<ul><li><code>counts</code>: the 5 by 4 grid of claim counts.</li>"
 "<li><code>busiest_region</code>: the region (row) with the most claims.</li>"
 "<li><code>busiest_product</code>: the product (column) with the most claims.</li></ul>",
 [["region", "numpy array: region number, 0 to 4"], ["product", "numpy array: product number, 0 to 3"]],
 [["counts", "5 by 4 grid of counts"], ["busiest_region", "row with the most claims"], ["busiest_product", "column with the most claims"]],
 "counts = ...\nbusiest_region = ...\nbusiest_product = ...\n",
 "<p>Give every cell its own number: <code>region * 4 + product</code> runs from 0 to 19. <code>np.bincount(cells, minlength=20)</code> counts how often each number appears, and <code>.reshape(5, 4)</code> folds those 20 counts into the grid.</p>"
 "<p>Then <code>.sum(axis=1)</code> gives a total per row and <code>.sum(axis=0)</code> a total per column.</p>")
DENSE_GOLD["claimgrid"] = ["bincount and reshape build the grid; axis sums find the busiest row and column.", "counts = np.bincount(region * 4 + product, minlength=20).reshape(5, 4)."]

desk("ratereview", "Rate review", 1.0, "Changing part of a 2D table with slices",
 "<p>The pricing committee is raising term rates for older clients. In the rate grid (rows are age bands from the 20s to the 60s, columns are terms of 5, 10, 15 and 20 years), every rate in the rows for the 50s and 60s goes up by <code>increase</code> (1.1 means 10% more). No rate may end up above <code>cap</code>, so anything over it comes down to <code>cap</code>. Leave <code>rates</code> itself as it was.</p>"
 "<ul><li><code>new_rates</code>: the new 5 by 4 grid.</li>"
 "<li><code>premium</code>: every policy's premium on the new grid (rate per R1 000 times cover over 1 000, rows and columns found as in Term rates).</li>"
 "<li><code>extra</code>: how much more premium the book brings in on the new grid than on the old one.</li></ul>",
 [["age", "numpy array of ages"], ["term", "numpy array: 5, 10, 15 or 20"], ["cover", "numpy array of cover"], ["rates", "the 5 by 4 grid of rates per R1 000"], ["increase", "the factor for older rows"], ["cap", "the highest rate allowed"]],
 [["new_rates", "the new grid"], ["premium", "premium per policy on the new grid"], ["extra", "extra premium in total"]],
 "new_rates = ...\npremium = ...\nextra = ...\n",
 "<p><code>rates.copy()</code> makes a copy you can change. A slice of a 2D array picks a block: <code>grid[3:, :]</code> is rows 3 and 4, every column. You can assign to it: <code>grid[3:, :] = grid[3:, :] * 1.1</code>.</p>"
 "<p><code>np.minimum(grid, cap)</code> caps every cell in one go.</p>")
DENSE_GOLD["ratereview"] = ["Copy, change one block with a slice, cap the whole grid.", "new_rates[3:, :] *= increase; new_rates = np.minimum(new_rates, cap); then index both grids with the same row and column arrays."]

desk("discgrid", "Rate sensitivity", 1.4, "Broadcasting a table of factors, then looking up columns",
 "<p>Annuities-certain pay <code>payment</code> at the end of each year for <code>term</code> years. Their value depends on the interest rate, so the investment team wants every annuity valued at five rates at once.</p>"
 "<ul><li><code>factors</code>: a 5 by 31 table. Row r, column t is the value of R1 a year for t years at <code>rates[r]</code>: v + v&sup2; + &hellip; + v<sup>t</sup>, with v = 1/(1 + rate). Column 0 is 0.</li>"
 "<li><code>pv</code>: a table with one row per annuity and one column per rate: payment times the factor for its term.</li>"
 "<li><code>spread</code>: the book's total value at the lowest rate (the first) minus at the highest (the last).</li></ul>",
 [["rates", "numpy array of 5 interest rates, lowest first"], ["payment", "numpy array: yearly payment"], ["term", "numpy array: years left, 1 to 30"]],
 [["factors", "5 by 31 table of annuity factors"], ["pv", "value per annuity at each rate"], ["spread", "total at the lowest rate minus at the highest"]],
 "factors = ...\npv = ...\nspread = ...\n",
 "<p><code>(1 + rates[:, None]) ** -np.arange(31)</code> broadcasts into a table of v<sup>t</sup>, one row per rate. <code>np.cumsum(..., axis=1)</code> adds along each row; take 1 off for the v<sup>0</sup> at the start.</p>"
 "<p><code>factors[:, term]</code> picks one column per annuity (shape 5 by n); <code>.T</code> turns it round to n by 5.</p>")
DENSE_GOLD["discgrid"] = ["One broadcast and one cumsum build the table; one column lookup values the book.", "factors = np.cumsum((1 + rates[:, None]) ** -np.arange(31), axis=1) - 1; pv = payment[:, None] * factors[:, term].T."]
DENSE_HARDER.add("discgrid")

desk("coveropts", "Cover options", 1.2, "Broadcasting a column against a row, then a 2D mask",
 "<p>Every applicant gets quotes for four levels of cover. A quote is <code>qx[age] &times; cover &times; loading</code>. Each applicant has a monthly budget, and can afford a cover if its quote is no more than the budget.</p>"
 "<ul><li><code>premium</code>: one row per applicant, one column per cover option.</li>"
 "<li><code>affordable</code>: for each cover option, how many applicants can afford it.</li>"
 "<li><code>best_cover</code>: each applicant's biggest affordable cover, or 0 if none.</li></ul>",
 [["age", "numpy array of ages"], ["budget", "numpy array: what each applicant can pay"], ["qx", "the mortality table"], ["covers", "numpy array of 4 cover options, smallest first"], ["loading", "the loading factor"]],
 [["premium", "n by 4 table of quotes"], ["affordable", "applicants per option"], ["best_cover", "biggest affordable cover per applicant"]],
 "premium = ...\naffordable = ...\nbest_cover = ...\n",
 "<p><code>qx[age][:, None] * covers</code> is a column times a row: a table. Compare it with <code>budget[:, None]</code> and you get a table of True and False.</p>"
 "<p>Add the mask down each column for <code>affordable</code>. For <code>best_cover</code>, <code>np.where(mask, covers, 0)</code> keeps the affordable covers, and the biggest in each row is the answer.</p>")
DENSE_GOLD["coveropts"] = ["One table of quotes and one table of True and False answer all three.", "ok = premium <= budget[:, None]; ok.sum(axis=0); np.where(ok, covers, 0).max(axis=1)."]

desk("nearest", "Nearest branch", 1.3, "Broadcasting distances: every client against every branch",
 "<p>Clients are being assigned to their nearest branch. Every client and every branch has a position on a map (x and y, in kilometres), and distance is the straight line: &radic;(dx&sup2; + dy&sup2;).</p>"
 "<ul><li><code>nearest</code>: the number (0 to 7) of each client's nearest branch.</li>"
 "<li><code>per_branch</code>: how many clients each of the 8 branches gets.</li>"
 "<li><code>farthest</code>: the longest distance any client has to their nearest branch.</li></ul>",
 [["client_x", "numpy array"], ["client_y", "numpy array"], ["branch_x", "numpy array of 8 branches"], ["branch_y", "numpy array of 8 branches"]],
 [["nearest", "nearest branch per client"], ["per_branch", "clients per branch"], ["farthest", "longest distance to a nearest branch"]],
 "nearest = ...\nper_branch = ...\nfarthest = ...\n",
 "<p><code>client_x[:, None] - branch_x</code> is a table: one row per client, one column per branch. Build the distance table from two of those.</p>"
 "<p><code>.argmin(axis=1)</code> finds the column of the smallest value in each row. <code>np.bincount(nearest, minlength=8)</code> counts the clients per branch.</p>")
DENSE_GOLD["nearest"] = ["One distance table answers everything.", "d = np.sqrt((client_x[:, None] - branch_x) ** 2 + (client_y[:, None] - branch_y) ** 2); d.argmin(axis=1); d.min(axis=1).max()."]

desk("survcurve", "Survival curves", 1.2, "Running products along an axis: np.cumprod",
 "<p>For each policyholder, the actuaries want the chance of being alive after each of the next 20 years. After one year it's (1 &minus; qx[age]); after two it's that times (1 &minus; qx[age + 1]); and so on.</p>"
 "<ul><li><code>survival</code>: one row per policyholder, 20 columns: the chance of being alive after 1, 2, &hellip;, 20 years.</li>"
 "<li><code>expected_years</code>: each row added up, the expected number of those 20 years they live through.</li>"
 "<li><code>n_likely</code>: how many have more than a 90% chance of being alive after 20 years.</li></ul>",
 [["age", "numpy array of ages"], ["qx", "the mortality table"]],
 [["survival", "n by 20 table"], ["expected_years", "row totals"], ["n_likely", "how many above 90% at year 20"]],
 "survival = ...\nexpected_years = ...\nn_likely = ...\n",
 "<p>Build the grid of ages as in Quotes, look it up, take <code>1 - </code> that. Then <code>np.cumprod(table, axis=1)</code> is a running product along each row: exactly the survival to each year.</p>"
 "<p><code>survival[:, -1]</code> is the last column.</p>")
DENSE_GOLD["survcurve"] = ["One grid, one cumprod.", "survival = np.cumprod(1 - qx[age[:, None] + np.arange(20)], axis=1)."]

desk("paygrid", "Payment grid", 1.1, "Totals along each axis of a table",
 "<p>The collections team has a table of the year's premiums received: one row per policy, one column per month (January is column 0). A missed month shows as 0.</p>"
 "<ul><li><code>per_policy</code>: each policy's total for the year.</li>"
 "<li><code>per_month</code>: each month's total across all policies.</li>"
 "<li><code>n_missed3</code>: how many policies missed 3 or more months.</li>"
 "<li><code>worst_month</code>: the month (0 to 11) that brought in the least.</li></ul>",
 [["paid", "numpy array, one row per policy and 12 columns"]],
 [["per_policy", "total per policy"], ["per_month", "total per month"], ["n_missed3", "policies with 3+ missed months"], ["worst_month", "month with the least"]],
 "per_policy = ...\nper_month = ...\nn_missed3 = ...\nworst_month = ...\n",
 "<p><code>.sum(axis=1)</code> adds along each row (one answer per policy); <code>.sum(axis=0)</code> adds down each column (one answer per month).</p>"
 "<p><code>paid == 0</code> is a table of True and False; add it along the rows to count each policy's missed months.</p>")
DENSE_GOLD["paygrid"] = ["Every answer is one sum along the right axis.", "paid.sum(axis=1), paid.sum(axis=0), ((paid == 0).sum(axis=1) >= 3).sum()."]

desk("annuityval", "Annuity costs", 1.4, "Mixed practice: broadcasting, cumprod and discounting",
 "<p>Pensioners get <code>pension</code> at the end of every year they're alive, for up to 30 years. The cost of R1 a year is the chance of being alive at the end of each year, times v<sup>t</sup> = (1 + interest)<sup>&minus;t</sup>, added up over t = 1 to 30.</p>"
 "<ul><li><code>annuity</code>: every pensioner's value of R1 a year.</li>"
 "<li><code>total_cost</code>: pension times annuity, added up.</li>"
 "<li><code>share_over_10</code>: the fraction of pensioners whose annuity is worth more than 10.</li></ul>",
 [["age", "numpy array of ages"], ["pension", "numpy array: yearly pension"], ["qx", "the mortality table"], ["interest", "the interest rate"]],
 [["annuity", "value of R1 a year per pensioner"], ["total_cost", "cost of the whole book"], ["share_over_10", "fraction worth more than 10"]],
 "annuity = ...\ntotal_cost = ...\nshare_over_10 = ...\n",
 "<p>Survival to the end of years 1 to 30 is a cumprod, as in Survival curves. The discount factors are a row: <code>(1 + interest) ** -np.arange(1, 31)</code>.</p>"
 "<p>Multiply the table by the row and add along each row.</p>")
DENSE_GOLD["annuityval"] = ["One survival table times one row of discount factors.", "s = np.cumprod(1 - qx[age[:, None] + np.arange(30)], axis=1); annuity = (s * (1 + interest) ** -np.arange(1, 31)).sum(axis=1)."]
DENSE_HARDER.add("annuityval")
DENSE_NEEDS.update({"bandfees": ["valuation"], "loyaltyidx": ["valuation"], "sexrates": ["twoway"], "claimgrid": ["twoway"],
                    "ratereview": ["twoway"], "discgrid": ["quotes"], "coveropts": ["quotes"], "nearest": ["quotes"],
                    "survcurve": ["quotes"], "paygrid": ["survcurve"], "annuityval": ["survcurve", "discgrid"]})

# ---------------------------------------------------------------- stage 2: numpy arrays and masks
desk("minprem", "Minimum premium", 0.6, "A floor on a whole array: np.maximum",
 "<p>Some policies price out so cheaply that they cost more to administer than they bring in. From today, no policy may pay less than <code>minimum</code> a month. Anything below it is raised to <code>minimum</code>, and every charged premium is rounded to whole rand.</p>"
 "<ul><li><code>charged</code>: every premium after the floor, rounded to whole rand.</li>"
 "<li><code>n_floored</code>: how many premiums were below the minimum.</li>"
 "<li><code>uplift</code>: how much more the book collects in total (charged minus the original premiums).</li></ul>",
 [["premium", "numpy array of monthly premiums, in rand"], ["minimum", "the lowest premium allowed, a single number"]],
 [["charged", "premium after the floor, whole rand"], ["n_floored", "how many were raised"], ["uplift", "extra collected"]],
 "charged = ...\nn_floored = ...\nuplift = ...\n",
 "<p><code>np.maximum(premium, minimum)</code> keeps each premium or the minimum, whichever is bigger. <code>np.round</code> with no second argument rounds to whole numbers.</p>"
 "<p>Count with a mask: <code>(premium &lt; minimum).sum()</code>. Work out the uplift from the rounded figures, so it matches what's actually charged.</p>")
DENSE_GOLD["minprem"] = ["np.maximum sets the floor for every premium at once; a mask counts the ones it moved.", "charged = np.round(np.maximum(premium, minimum)); uplift = (charged - premium).sum()."]

desk("referrals", "Medical referrals", 0.7, "Combining several conditions with & | ~",
 "<p>Underwriting sends an application for a medical exam when any of these hold:</p>"
 "<ul><li>the applicant is 50 or older and wants more than R1 500 000 of cover,</li>"
 "<li>their BMI is 38 or more,</li>"
 "<li>they're diabetic and not under 30.</li></ul>"
 "<p>Work out:</p>"
 "<ul><li><code>refer</code>: True or False for every applicant.</li>"
 "<li><code>n_refer</code>: how many are referred.</li>"
 "<li><code>refer_cover</code>: the total cover asked for by referred applicants.</li></ul>",
 [["age", "numpy array of ages"], ["sum_assured", "numpy array of cover asked for"], ["bmi", "numpy array of BMIs"], ["diabetic", "numpy array of True/False"]],
 [["refer", "True where the applicant is referred"], ["n_refer", "number referred"], ["refer_cover", "cover of referred applicants"]],
 "refer = ...\nn_refer = ...\nrefer_cover = ...\n",
 "<p>Build each rule as its own mask in brackets, then join them: <code>&amp;</code> for and, <code>|</code> for or, <code>~</code> for not.</p>"
 "<p>\"Not under 30\" is <code>~(age &lt; 30)</code>, which is the same as <code>age &gt;= 30</code>. Either is fine.</p>")
DENSE_GOLD["referrals"] = ["Three masks joined with | make the referral list; it then picks out the cover.", "refer = ((age >= 50) & (sum_assured > 1_500_000)) | (bmi >= 38) | (diabetic & (age >= 30))."]

desk("riskclass", "Risk classes", 0.7, "Masks that split a book into groups that don't overlap",
 "<p>Every applicant goes into exactly one risk class:</p>"
 "<ul><li><b>Rated</b>: smokers, and anyone with a BMI of 35 or more.</li>"
 "<li><b>Preferred</b>: non-smokers under 40 with a BMI under 30.</li>"
 "<li><b>Standard</b>: everyone else.</li></ul>"
 "<p>Work out <code>n_preferred</code>, <code>n_standard</code> and <code>n_rated</code>, and <code>rated_share</code>: the fraction of applicants who are rated.</p>",
 [["age", "numpy array of ages"], ["smoker", "numpy array of True/False"], ["bmi", "numpy array of BMIs"]],
 [["n_preferred", "preferred count"], ["n_standard", "standard count"], ["n_rated", "rated count"], ["rated_share", "fraction rated"]],
 "n_preferred = ...\nn_standard = ...\nn_rated = ...\nrated_share = ...\n",
 "<p>Make a mask for rated and one for preferred. A preferred applicant is a non-smoker with a BMI under 30, so they can never be rated too.</p>"
 "<p>Standard is whoever is in neither: <code>~rated &amp; ~preferred</code>, or just the total minus the other two. The mean of a True/False mask is the fraction that's True.</p>")
DENSE_GOLD["riskclass"] = ["Two masks give two classes, and the third is whatever's left.", "rated = smoker | (bmi >= 35); preferred = ~smoker & (age < 40) & (bmi < 30); rated.mean()."]

desk("outliers", "Outlier claims", 0.8, "Percentiles as a rule: the IQR test",
 "<p>The claims team flags unusually large claims for a second look. Their rule: work out the 25th and 75th percentiles of today's claims (q1 and q3). The gap between them is the IQR. Any claim above <code>q3 + 1.5 * IQR</code> is an outlier.</p>"
 "<ul><li><code>limit</code>: that cut-off.</li>"
 "<li><code>n_outliers</code>: how many claims are above it.</li>"
 "<li><code>typical_mean</code>: the average of the claims that aren't outliers.</li>"
 "<li><code>outlier_share</code>: the outliers' share of the total amount claimed.</li></ul>",
 [["claims", "numpy array of claim amounts, in rand"]],
 [["limit", "the outlier cut-off"], ["n_outliers", "claims above it"], ["typical_mean", "mean of the rest"], ["outlier_share", "outliers' share of the total"]],
 "limit = ...\nn_outliers = ...\ntypical_mean = ...\noutlier_share = ...\n",
 "<p><code>np.percentile(claims, [25, 75])</code> gives both percentiles at once, and <code>q1, q3 = ...</code> unpacks them.</p>"
 "<p>Then a mask <code>claims &gt; limit</code> does the rest: <code>claims[~mask]</code> is everything else.</p>")
DENSE_GOLD["outliers"] = ["Two percentiles make the limit; one mask splits the claims.", "q1, q3 = np.percentile(claims, [25, 75]); limit = q3 + 1.5 * (q3 - q1); out = claims > limit."]

desk("taxfn", "Lump sum tax", 1.0, "A function with brackets: np.clip inside def",
 "<p>Retirement lump sums are taxed in brackets:</p>"
 "<ul><li>the first R550 000 is free,</li>"
 "<li>18% on the part from R550 000 to R770 000,</li>"
 "<li>27% on the part from R770 000 to R1 155 000,</li>"
 "<li>36% on anything above R1 155 000.</li></ul>"
 "<p>So R800 000 pays 18% of 220 000 plus 27% of 30 000. (The real tables have more detail; these are the office's numbers.)</p>"
 "<ul><li><code>lump_tax(amount)</code>: a function that returns the tax. It must work on one number and on a whole array.</li>"
 "<li><code>tax</code>: the tax on every one of today's lump sums.</li>"
 "<li><code>total_tax</code>: all of it added up.</li>"
 "<li><code>n_free</code>: how many lump sums are R550 000 or less.</li></ul>",
 [["amount", "numpy array of lump sums, in rand"]],
 [["lump_tax", "function: tax on an amount or an array of amounts"], ["tax", "tax per lump sum"], ["total_tax", "total tax"], ["n_free", "how many pay no tax"]],
 "def lump_tax(amount):\n    ...\n\ntax = ...\ntotal_tax = ...\nn_free = ...\n",
 "<p>Work out how much of the amount falls in each bracket. The part in the 18% bracket is <code>amount - 550_000</code>, but never below 0 and never above 220 000: that's <code>np.clip(amount - 550_000, 0, 220_000)</code>.</p>"
 "<p>An <code>if</code> inside the function won't work on a whole array. <code>np.clip</code> and <code>np.maximum</code> do.</p>")
DENSE_GOLD["taxfn"] = ["Clip the amount into each bracket and add the pieces; that works on one number or many.", "0.18 * np.clip(a - 550_000, 0, 220_000) + 0.27 * np.clip(a - 770_000, 0, 385_000) + 0.36 * np.maximum(a - 1_155_000, 0)."]

desk("topclaims", "Top ten claims", 0.9, "Sorting and ranking: np.argsort",
 "<p>The reinsurer wants the ten biggest claims of the day, biggest first, and where they sit in today's list so the team can pull the files.</p>"
 "<ul><li><code>top10</code>: the ten biggest claim amounts, biggest first.</li>"
 "<li><code>top10_pos</code>: their positions in <code>claims</code>, in the same order.</li>"
 "<li><code>top10_share</code>: what fraction of the day's total those ten make up.</li></ul>",
 [["claims", "numpy array of claim amounts, in rand"]],
 [["top10", "ten biggest claims, biggest first"], ["top10_pos", "their positions"], ["top10_share", "their share of the total"]],
 "top10 = ...\ntop10_pos = ...\ntop10_share = ...\n",
 "<p><code>np.argsort(claims)</code> gives the positions in order from the smallest claim to the biggest. <code>[::-1]</code> turns it round and <code>[:10]</code> keeps the first ten.</p>"
 "<p>Then <code>claims[top10_pos]</code> looks the amounts up.</p>")
DENSE_GOLD["topclaims"] = ["One argsort ranks every claim; reverse it and keep ten.", "top10_pos = np.argsort(claims)[::-1][:10]; top10 = claims[top10_pos]."]

desk("brokercodes", "Broker league", 1.0, "Totals per code: np.unique and np.bincount with weights",
 "<p>Every policy came in through a broker, shown by a broker code. Sales want a league table.</p>"
 "<ul><li><code>n_brokers</code>: how many different brokers brought in business today.</li>"
 "<li><code>top5</code>: the codes of the five brokers with the most premium, biggest first.</li>"
 "<li><code>top5_share</code>: those five brokers' share of today's premium.</li></ul>",
 [["broker", "numpy array of broker codes (whole numbers)"], ["premium", "numpy array of premiums"]],
 [["n_brokers", "number of brokers"], ["top5", "five codes with the most premium"], ["top5_share", "their share"]],
 "n_brokers = ...\ntop5 = ...\ntop5_share = ...\n",
 "<p><code>codes, where = np.unique(broker, return_inverse=True)</code> gives the codes once each, and for every policy the position of its code in <code>codes</code>.</p>"
 "<p><code>np.bincount(where, weights=premium)</code> then adds up the premium for each position. Rank those totals with argsort, as in Top ten claims.</p>")
DENSE_GOLD["brokercodes"] = ["unique with return_inverse numbers the codes; bincount with weights totals them; argsort ranks them.", "codes, where = np.unique(broker, return_inverse=True); totals = np.bincount(where, weights=premium)."]

desk("paretoclaims", "Big few, small many", 0.9, "Sorting plus running totals: np.sort and np.cumsum",
 "<p>A handful of claims usually makes up most of the money. Sort today's claims from biggest to smallest and work out the running share of the total.</p>"
 "<ul><li><code>running_share</code>: the running total of the sorted claims divided by the grand total, so it ends at 1.</li>"
 "<li><code>n_half</code>: the fewest claims that together make up at least half of the total.</li>"
 "<li><code>share_of_claims</code>: <code>n_half</code> as a fraction of the number of claims.</li></ul>",
 [["claims", "numpy array of claim amounts"]],
 [["running_share", "running share of the sorted claims"], ["n_half", "fewest claims making half the total"], ["share_of_claims", "n_half as a fraction"]],
 "running_share = ...\nn_half = ...\nshare_of_claims = ...\n",
 "<p><code>np.sort(claims)[::-1]</code> is biggest first; <code>np.cumsum</code> of that, divided by the total, is the running share.</p>"
 "<p>Count how many running shares are still under 0.5. The next claim is the one that takes it to half, so add 1.</p>")
DENSE_GOLD["paretoclaims"] = ["Sort, running total, then count the steps before it reaches half.", "s = np.cumsum(np.sort(claims)[::-1]) / claims.sum(); n_half = (s < 0.5).sum() + 1."]

DENSE_NEEDS.update({
    "minprem": ["indexation"],
    "referrals": ["underwriting"], "riskclass": ["underwriting"],
    "outliers": ["describe"],
    "taxfn": ["vecfn", "describe"],
    "topclaims": ["describe"], "brokercodes": ["topclaims"], "paretoclaims": ["topclaims"],
})
DENSE_HARDER.update({"brokercodes", "taxfn"})

# ---------------------------------------------------------------- stage 4: f-strings and sorting
desk("fstrcodes", "Renewal notices", 0.8, "f-strings: zero padding, signs and percentages",
 "<p>Every client whose policy renews this month gets a one-line notice with their new premium and how much it moved. Each line looks like this:</p>"
 "<pre>POL-004211  R1,250.00  +6.0%</pre>"
 "<ul><li>the policy number after <code>POL-</code>, padded with zeros to 6 digits;</li>"
 "<li>two spaces, then the new premium after an R, with thousands commas and 2 decimals;</li>"
 "<li>two spaces, then the change from the old premium as a percentage with its sign and 1 decimal (no change shows as <code>+0.0%</code>).</li></ul>"
 "<p><code>notices</code> is every line joined with line breaks, in the order the policies came. <code>n_up</code> is how many premiums went up.</p>",
 [["policy_no", "a list of policy numbers, as whole numbers"], ["old", "a list of last year's premiums"], ["new", "a list of this year's premiums"]],
 [["notices", "one string, a line per policy"], ["n_up", "how many premiums went up"]],
 "lines = []\nfor p, o, n in zip(policy_no, old, new):\n    ...\nnotices = ...\nn_up = ...\n",
 "<p><code>{p:06d}</code> pads a whole number with zeros to 6 digits. <code>{x:+.1%}</code> shows a fraction as a percentage with 1 decimal and always puts a sign in front.</p>"
 "<p>The change is <code>(n - o) / o</code>: the percent format multiplies by 100 for you.</p>")
DENSE_GOLD["fstrcodes"] = ["One f-string per policy does all the formatting.", "f\"POL-{p:06d}  R{n:,.2f}  {(n - o) / o:+.1%}\" in a comprehension, joined with \"\\n\"."]
DENSE_NEEDS["fstrcodes"] = ["fstring"]

desk("fstrtable", "Lapse table", 1.0, "Practice: count with a dictionary, then print a lined-up table",
 "<p>The retention team wants today's lapses as a small table, one row per product in alphabetical order, with a header row and an <code>All</code> row at the bottom:</p>"
 "<pre>Product         Policies  Lapsed    Rate\nCredit life           31       5   16.1%\nDisability            66       3    4.5%\n...\nAll                  300      34   11.3%</pre>"
 "<ul><li>the product name left-aligned in 14 characters;</li>"
 "<li>the number of policies right-aligned in 10, with thousands commas;</li>"
 "<li>the number lapsed right-aligned in 8, with commas;</li>"
 "<li>lapsed over policies as a percentage with 1 decimal, right-aligned in 8.</li></ul>"
 "<p>The header row uses the same widths. Put the whole table in <code>table</code>, and the product with the highest lapse rate in <code>worst</code>.</p>",
 [["product", "a list: each policy's product"], ["lapsed", "a list of True or False: did that policy lapse"]],
 [["table", "the table, one string with a line per row"], ["worst", "the product with the highest lapse rate"]],
 "policies = {}\nlapses = {}\n...\nrows = []\n...\ntable = \"\\n\".join(rows)\nworst = ...\n",
 "<p>Count first, in one pass: two dictionaries keyed by product. <code>sorted(policies)</code> gives the products in alphabetical order.</p>"
 "<p>Text and numbers take the same width codes: <code>{'Rate':&gt;8}</code> and <code>{0.161:&gt;8.1%}</code> both fill 8 characters on the right.</p>")
DENSE_GOLD["fstrtable"] = ["One counting pass, then one f-string per product.", "Count into two dicts in one loop, then f\"{p:<14}{n:>10,}{l:>8,}{l / n:>8.1%}\" for each sorted product."]
DENSE_NEEDS["fstrtable"] = ["fstring"]
DENSE_HARDER.add("fstrtable")

desk("sortkey", "Arrears queue", 0.8, "Sorting by anything: key= and lambda",
 "<p>The collections team phones the policies that are behind on their premiums, worst first. A policy is worse the more days late it is; when two are equally late, the bigger premium goes first.</p>"
 "<ul><li><code>queue</code>: every policy number, in the order the team should phone them.</li>"
 "<li><code>cheapest_late</code>: of the policies more than 30 days late, the one with the smallest premium.</li>"
 "<li><code>top_value</code>: the premiums of the first 10 policies in the queue, added up.</li></ul>",
 [["policy_ids", "a list of policy numbers"], ["days_late", "a list: how many days late each one is"], ["premium", "a list: each one's monthly premium"]],
 [["queue", "policy numbers, worst first"], ["cheapest_late", "the smallest premium among those over 30 days late"], ["top_value", "total premium of the first 10"]],
 "rows = list(zip(policy_ids, days_late, premium))\nqueue = ...\ncheapest_late = ...\ntop_value = ...\n",
 "<p><code>sorted(rows, key=lambda r: r[1])</code> sorts the rows by their second item. A key that gives back a tuple, like <code>(r[1], r[2])</code>, sorts by the first value and settles ties with the second.</p>"
 "<p><code>reverse=True</code> puts the biggest first, and <code>min(..., key=...)</code> picks the smallest by the same kind of rule.</p>")
DENSE_GOLD["sortkey"] = ["One sort with a tuple key, one min with a key.", "q = sorted(rows, key=lambda r: (r[1], r[2]), reverse=True); min([r for r in rows if r[1] > 30], key=lambda r: r[2])."]

desk("sortbroker", "Broker league table", 0.8, "Practice: sorting a dictionary's items by their values",
 "<p>Every month the brokers are ranked by the premium they brought in. Each sale today is one row: who sold it, and its premium.</p>"
 "<ul><li><code>top3</code>: the names of the three brokers with the most premium, biggest first.</li>"
 "<li><code>gap</code>: how much more premium the top broker brought in than the second.</li>"
 "<li><code>quietest</code>: the broker with the least premium.</li></ul>",
 [["broker", "a list: who sold each policy"], ["premium", "a list: each sale's premium"]],
 [["top3", "three broker names, biggest first"], ["gap", "top total minus second total"], ["quietest", "the broker with the least premium"]],
 "totals = {}\n...\ntop3 = ...\ngap = ...\nquietest = ...\n",
 "<p>Add up a total per broker in a dictionary first. <code>totals.items()</code> gives (name, total) pairs, so <code>key=lambda kv: kv[1]</code> sorts them by the total.</p>")
DENSE_GOLD["sortbroker"] = ["Total in one pass, then one sort of the items.", "league = sorted(totals.items(), key=lambda kv: kv[1], reverse=True); top3 from its first three names."]
DENSE_NEEDS["sortbroker"] = ["sortkey"]

desk("sortnames", "Client index", 0.8, "Practice: sorting text by a key you build",
 "<p>The printed client index is sorted by surname, then by first name, ignoring capitals, so <code>de Villiers</code> sits among the D's. Every name is a first name, a space, then the surname, and a surname can have spaces in it (<code>van der Merwe</code>).</p>"
 "<ul><li><code>ordered</code>: the names, sorted that way.</li>"
 "<li><code>index</code>: the same names in the same order, written surname first: <code>van der Merwe, Pieter</code>.</li></ul>",
 [["clients", "a list of names, like \"Pieter van der Merwe\""]],
 [["ordered", "the names sorted by surname, then first name"], ["index", "each name as \"Surname, First\", in that order"]],
 "def index_key(name):\n    ...\n\nordered = ...\nindex = ...\n",
 "<p><code>name.split(\" \", 1)</code> splits at the first space only, so you get the first name and the whole surname. A key function can give back a tuple: <code>(surname.lower(), first.lower())</code>.</p>"
 "<p>You can hand <code>key=</code> a function you wrote with <code>def</code>, not just a lambda.</p>")
DENSE_GOLD["sortnames"] = ["One sort with a key function, one comprehension for the index.", "key=lambda n: (n.split(' ', 1)[1].lower(), n.split(' ', 1)[0].lower()), then f\"{last}, {first}\" for each."]
DENSE_NEEDS["sortnames"] = ["sortkey"]

# ---------------------------------------------------------------- stage 5 extras: pandas
desk("pdquery", "Claims triage", 1.0, "Practice: picking rows with isin and between",
 "<p>The claims manager is worried about two products this week, listed in <code>focus</code>. A claim is <b>urgent</b> when its product is one of those and it has been open between 30 and 90 days, both ends included: old enough to be stuck, young enough to save.</p>"
 "<ul><li><code>n_urgent</code>: how many claims are urgent;</li>"
 "<li><code>urgent_total</code>: their amounts added up;</li>"
 "<li><code>urgent_ids</code>: their claim ids as a list, biggest amount first, so the assessors start at the top.</li></ul>",
 [["claims", "DataFrame: claim_id, product, region, amount, days_open"], ["focus", "a list of two products"]],
 [["n_urgent", "how many urgent claims"], ["urgent_total", "their amounts added up"], ["urgent_ids", "their ids, biggest amount first"]],
 "urgent = claims[...]\nn_urgent = ...\nurgent_total = ...\nurgent_ids = ...\n",
 "<p><code>col.isin(focus)</code> is True where the value is anywhere in the list, and <code>col.between(30, 90)</code> is True from 30 to 90, both ends in. Join two masks with <code>&amp;</code>, each in brackets if you write them out.</p>"
 "<p><code>.tolist()</code> turns a column into a plain list.</p>")
DENSE_GOLD["pdquery"] = ["Two masks joined with &, then one sort.", "u = claims[claims['product'].isin(focus) & claims['days_open'].between(30, 90)]; u.sort_values('amount', ascending=False)['claim_id'].tolist()."]
DENSE_NEEDS["pdquery"] = ["bigcover"]

desk("pdcut", "Premium bands", 1.6, "Practice: putting numbers into bands with pd.cut",
 "<p>The board pack shows how many policies fall in each premium band. The band edges are in <code>edges</code> and their names in <code>labels</code>: a premium of exactly 500 goes in the band that <i>starts</i> at 500, not the one that ends there.</p>"
 "<ul><li><code>band_counts</code>: how many policies in each band, as a Series with every label in order, including any band with none;</li>"
 "<li><code>share_low</code>: the share of policies in the first two bands.</li></ul>",
 [["policies", "DataFrame: policy_id, premium"], ["edges", "band edges, smallest first (the last is infinity)"], ["labels", "one name per band"]],
 [["band_counts", "policies per band, every band, in order"], ["share_low", "share in the first two bands"]],
 "band = pd.cut(policies[\"premium\"], ...)\nband_counts = ...\nshare_low = ...\n",
 "<p><code>pd.cut(col, edges, labels=labels)</code> puts each value in a band. By default a band includes its right edge; <code>right=False</code> makes it include the left edge instead.</p>"
 "<p><code>.value_counts(sort=False)</code> on the bands keeps them in order and lists empty ones with 0.</p>")
DENSE_GOLD["pdcut"] = ["One pd.cut with right=False, then one count.", "band = pd.cut(policies['premium'], edges, labels=labels, right=False); counts = band.value_counts(sort=False); counts.iloc[:2].sum() / len(policies)."]
DENSE_NEEDS["pdcut"] = ["bigcover"]

desk("gbtransform", "Share of region", 1.2, "Practice: groupby with transform, a group answer on every row",
 "<p>Each regional manager wants to see which policies carry their region. For every policy, in the same order as the table:</p>"
 "<ul><li><code>share</code>: its premium over the total premium of its region;</li>"
 "<li><code>n_above_avg</code>: how many policies have a premium above the average premium of their own region;</li>"
 "<li><code>top_share</code>: for each region, the biggest single share (a Series by region).</li></ul>",
 [["policies", "DataFrame: policy_id, region, premium"]],
 [["share", "premium over its region's total, row by row"], ["n_above_avg", "how many beat their region's average"], ["top_share", "the biggest share in each region"]],
 "g = policies.groupby(\"region\")[\"premium\"]\nshare = ...\nn_above_avg = ...\ntop_share = ...\n",
 "<p><code>.sum()</code> on a groupby gives one row per region. <code>.transform(\"sum\")</code> gives the region's total on <i>every</i> row instead, lined up with the table, so you can divide straight away.</p>"
 "<p>You can group a column by another Series: <code>share.groupby(policies[\"region\"]).max()</code>.</p>")
DENSE_GOLD["gbtransform"] = ["transform puts each group's answer on its rows.", "share = premium / g.transform('sum'); (premium > g.transform('mean')).sum(); share.groupby(policies['region']).max()."]
DENSE_NEEDS["gbtransform"] = ["reports"]

desk("pdconcat", "Branch uploads", 1.2, "Practice: stacking tables with concat, then keeping the latest row",
 "<p>The branches send their new business in several files during the day, all with the same columns. <code>uploads</code> is the list of those tables, oldest file first. When a policy moved to another branch, it shows up again in a later file with its new branch and premium, and the later row is the right one.</p>"
 "<ul><li><code>n_rows</code>: how many rows in all the files together;</li>"
 "<li><code>n_policies</code>: how many different policies;</li>"
 "<li><code>premium_by_branch</code>: the premium per branch, using only each policy's latest row.</li></ul>",
 [["uploads", "a list of DataFrames, each with policy_id, branch, premium"]],
 [["n_rows", "rows in all files"], ["n_policies", "different policies"], ["premium_by_branch", "premium per branch, latest row of each policy"]],
 "allrows = pd.concat(...)\nn_rows = ...\nlatest = ...\nn_policies = ...\npremium_by_branch = ...\n",
 "<p><code>pd.concat(list_of_tables, ignore_index=True)</code> stacks tables on top of each other, in list order, with fresh row numbers.</p>"
 "<p><code>.drop_duplicates(\"policy_id\", keep=\"last\")</code> keeps only the last row of each policy, which here is the newest.</p>")
DENSE_GOLD["pdconcat"] = ["One concat, one drop_duplicates, one groupby.", "allrows = pd.concat(uploads, ignore_index=True); latest = allrows.drop_duplicates('policy_id', keep='last'); latest.groupby('branch')['premium'].sum()."]
DENSE_NEEDS["pdconcat"] = ["experience"]

desk("fillgroup", "Missing ages", 1.2, "Practice: filling gaps with a group's own median",
 "<p>Some application forms came in without an age. Funeral clients are usually older than Disability clients, so filling every gap with one overall average would be wrong. Fill each missing age with the <b>median age of that policy's product</b>, worked out from the ages we do have.</p>"
 "<ul><li><code>ages</code>: every policy's age after filling, in table order;</li>"
 "<li><code>n_filled</code>: how many ages were missing;</li>"
 "<li><code>mean_age</code>: the average of the filled ages column.</li></ul>",
 [["policies", "DataFrame: policy_id, product, age (blank where missing)"]],
 [["ages", "ages with the gaps filled"], ["n_filled", "how many were missing"], ["mean_age", "average age after filling"]],
 "med = ...\nages = ...\nn_filled = ...\nmean_age = ...\n",
 "<p><code>.median()</code> skips the blanks, so <code>policies.groupby(\"product\")[\"age\"].transform(\"median\")</code> gives each row its product's median.</p>"
 "<p><code>col.fillna(other_col)</code> fills each gap with the value in the same row of the other column.</p>")
DENSE_GOLD["fillgroup"] = ["One transform, one fillna.", "ages = policies['age'].fillna(policies.groupby('product')['age'].transform('median')); policies['age'].isna().sum()."]
DENSE_NEEDS["fillgroup"] = ["cleanup", "gbtransform"]

desk("crosstab", "Claims by cause", 1.2, "Practice: counting pairs with pd.crosstab",
 "<p>Underwriting wants to know whether some regions have more accident claims than others. Each claim has a region and a cause (Natural, Illness, Accident or Other).</p>"
 "<ul><li><code>counts</code>: a table of how many claims for each region (rows) and cause (columns);</li>"
 "<li><code>shares</code>: the same table, but each row as shares of that region's claims, so every row adds up to 1;</li>"
 "<li><code>accident_share</code>: the Accident column of <code>shares</code>.</li></ul>",
 [["claims", "DataFrame: claim_id, region, cause"]],
 [["counts", "claims per region and cause"], ["shares", "each row as shares of that region"], ["accident_share", "share of accident claims per region"]],
 "counts = pd.crosstab(...)\nshares = ...\naccident_share = ...\n",
 "<p><code>pd.crosstab(rows, cols)</code> counts how often each pair turns up: a pivot table that counts.</p>"
 "<p><code>normalize=\"index\"</code> divides each row by its own total.</p>")
DENSE_GOLD["crosstab"] = ["Two crosstabs, or one crosstab divided by its row sums.", "pd.crosstab(claims['region'], claims['cause']); the same with normalize='index'; shares['Accident']."]
DENSE_NEEDS["crosstab"] = ["pivot"]

desk("rolling", "Sales trend", 1.7, "Time series: rolling windows",
 "<p>New-business premium jumps around from day to day: weekends are quiet and Fridays are busy. The sales director wants the <b>7-day rolling average</b>, which smooths out the week.</p>"
 "<ul><li><code>trend</code>: the average of each day and the 6 days before it, starting from the 7th day (the first 6 days don't have a full week behind them);</li>"
 "<li><code>best_day</code>: the date where the trend was highest (the first one, if it ties);</li>"
 "<li><code>n_above</code>: on how many of those days the day's premium beat its trend.</li></ul>",
 [["sales", "DataFrame: date (text, one row per day, in order), premium"]],
 [["trend", "7-day rolling average, from day 7"], ["best_day", "the date with the highest trend"], ["n_above", "days that beat their trend"]],
 "tr = sales[\"premium\"].rolling(...)\ntrend = ...\nbest_day = ...\nn_above = ...\n",
 "<p><code>col.rolling(7).mean()</code> averages each value with the 6 before it. The first 6 come out blank (NaN); <code>.dropna()</code> or <code>.iloc[6:]</code> leaves them out.</p>"
 "<p><code>.idxmax()</code> gives the row label of the biggest value, and <code>sales.loc[label, \"date\"]</code> looks up its date.</p>")
DENSE_GOLD["rolling"] = ["One rolling mean; a mask and idxmax do the rest.", "tr = sales['premium'].rolling(7).mean(); tr.dropna(); sales.loc[tr.idxmax(), 'date']; (sales['premium'] > tr).sum() (NaN compares as False)."]
DENSE_NEEDS["rolling"] = ["reports"]

desk("resample", "Monthly collections", 1.2, "Practice: dates as the index, and resample by month",
 "<p>Finance wants the premium collected per calendar month. The payments feed arrives in no particular order, and some months may have no payments at all.</p>"
 "<ul><li><code>monthly</code>: the total per month, from the first month with a payment to the last, oldest first, with 0 for a month with none;</li>"
 "<li><code>busiest_month</code>: the month with the most collected, written like <code>2026-03</code>;</li>"
 "<li><code>n_months</code>: how many months that is from first to last.</li></ul>",
 [["payments", "DataFrame: date (text, in no order), amount"]],
 [["monthly", "total per month, oldest first, 0 for empty months"], ["busiest_month", "the biggest month, as YYYY-MM"], ["n_months", "months from first to last"]],
 "p = payments.copy()\np[\"date\"] = pd.to_datetime(p[\"date\"])\nm = ...\nmonthly = ...\nbusiest_month = ...\nn_months = ...\n",
 "<p><code>.set_index(\"date\")</code> makes the dates the row labels. Then <code>.resample(\"MS\").sum()</code> groups by month (MS means the month's start) and fills in empty months with 0. It sorts the dates for you.</p>"
 "<p>A date label has <code>.strftime(\"%Y-%m\")</code>, just like a Python date.</p>")
DENSE_GOLD["resample"] = ["Dates as the index, then one resample.", "m = p.set_index('date')['amount'].resample('MS').sum(); m.idxmax().strftime('%Y-%m'); len(m)."]
DENSE_NEEDS["resample"] = ["rolling", "pdates"]

desk("fundpeak", "Fund peaks", 1.2, "Practice: running maximums and drawdowns",
 "<p>Policyholders in the balanced fund ask how far it has fallen from its best. The <b>drawdown</b> on a day is the unit price over the highest unit price so far, less 1: 0 at a new high, and negative below it.</p>"
 "<ul><li><code>peak</code>: the highest unit price up to and including each day;</li>"
 "<li><code>drawdown</code>: each day's drawdown;</li>"
 "<li><code>worst_drawdown</code>: the most negative drawdown;</li>"
 "<li><code>worst_day</code>: the date it happened (the first one, if it ties).</li></ul>",
 [["fund", "DataFrame: date (text, in order), unit_price"]],
 [["peak", "highest unit price so far, each day"], ["drawdown", "price over peak, less 1"], ["worst_drawdown", "the most negative drawdown"], ["worst_day", "its date"]],
 "peak = ...\ndrawdown = ...\nworst_drawdown = ...\nworst_day = ...\n",
 "<p><code>col.cummax()</code> is the biggest value so far on each row, the running cousin of <code>cumsum</code>. <code>col.expanding().max()</code> does the same thing, the long way round.</p>"
 "<p><code>.idxmin()</code> gives the row label of the smallest value.</p>")
DENSE_GOLD["fundpeak"] = ["One cummax, one division.", "peak = fund['unit_price'].cummax(); dd = fund['unit_price'] / peak - 1; dd.min(); fund.loc[dd.idxmin(), 'date']."]
DENSE_NEEDS["fundpeak"] = ["rolling"]
DENSE_HARDER.update({"fillgroup", "pdconcat", "resample"})

# ---------------------------------------------------------------- stage 6 extras: classes, hints, dataclasses, tests
desk("propclass", "Premium properties", 3.0, "Practice: @property and a setter that checks its value",
 "<p>Underwriting keeps asking the same two questions about every policy: what's its annual premium, and what's its rate per R1 000 of cover? Build a class that answers both without anyone calling a method.</p>"
 "<ul><li><code>Policy(monthly, sum_assured)</code> keeps both.</li>"
 "<li><code>p.annual</code> is the monthly premium times 12, and <code>p.rate</code> is the annual premium per R1 000 of sum assured. Both are <b>properties</b>: read with no brackets, and always up to date if the premium changes.</li>"
 "<li>Setting <code>p.monthly</code> to a negative number raises <code>ValueError</code>; any other value is stored.</li></ul>"
 "<p>Then, for today's <code>book</code>: <code>n_high</code>, how many policies have a rate above <code>limit</code>, and <code>total_annual</code>, the annual premium of the whole book.</p>",
 [["book", "DataFrame: policy_id, monthly_premium, sum_assured"], ["limit", "the highest rate per R1 000 before a review"]],
 [["Policy", "the class"], ["n_high", "policies with a rate above the limit"], ["total_annual", "annual premium of the book"]],
 "class Policy:\n    def __init__(self, monthly, sum_assured):\n        ...\n\nn_high = ...\ntotal_annual = ...\n",
 "<p><code>@property</code> on the line above <code>def annual(self):</code> lets you write <code>p.annual</code>. A setter is a second method with the same name under <code>@monthly.setter</code>; keep the real value in <code>self._monthly</code>.</p>")
DENSE_GOLD["propclass"] = ["Two properties and a setter; the book's answers are whole-column sums.", "@property def annual(self): return self.monthly * 12; @monthly.setter checks the sign and stores self._monthly."]
DENSE_NEEDS["propclass"] = ["policyclass"]

desk("dunders", "Claim register", 3.0, "Practice: __repr__, __eq__, __hash__ and __lt__",
 "<p>The claims feed resends some claims, and the register should treat a resent claim as the same one. Build <code>Claim(claim_id, amount)</code> so Python's own tools just work on it:</p>"
 "<ul><li><code>repr(c)</code> is <code>Claim('C00001', 1250.00)</code>: the id in quotes and the amount with 2 decimals;</li>"
 "<li>two claims are equal (<code>==</code>) when they have the same id, and a <code>set</code> of claims keeps one per id;</li>"
 "<li><code>a &lt; b</code> compares amounts, so <code>max</code> and <code>sorted</code> work.</li></ul>"
 "<p>Then make a Claim for every row: <code>n_unique</code>, how many different claims there are, and <code>biggest</code>, the repr of the biggest one.</p>",
 [["claim_ids", "a list of claim ids (some repeat)"], ["amounts", "a list of amounts"]],
 [["Claim", "the class"], ["n_unique", "different claims"], ["biggest", "repr of the biggest claim"]],
 "class Claim:\n    def __init__(self, claim_id, amount):\n        ...\n\nclaims = [...]\nn_unique = ...\nbiggest = ...\n",
 "<p>Methods with double underscores are hooks Python calls for you: <code>repr()</code> calls <code>__repr__</code>, <code>==</code> calls <code>__eq__</code>, <code>&lt;</code> calls <code>__lt__</code>, and a set calls <code>__hash__</code>.</p>"
 "<p>If you write <code>__eq__</code>, write <code>__hash__</code> too, hashing the same thing you compare: <code>hash(self.claim_id)</code>.</p>")
DENSE_GOLD["dunders"] = ["Four short dunders, then len(set(...)) and max(...).", "__eq__ and __hash__ both use claim_id, __lt__ uses amount; n_unique = len(set(claims)); biggest = repr(max(claims))."]
DENSE_NEEDS["dunders"] = ["policyclass"]
DENSE_HARDER.add("dunders")

desk("classfactory", "Upload loader", 3.0, "Practice: @classmethod constructors and @staticmethod helpers",
 "<p>Branches send policies as text lines like <code>POL-000123;Life;350.50</code>. Build a <code>Policy</code> class that can make itself from a line:</p>"
 "<ul><li><code>Policy(policy_id, product, premium)</code> keeps all three;</li>"
 "<li><code>Policy.from_line(line)</code> is a <b>classmethod</b> that splits the line and gives back a Policy, with the premium as a number;</li>"
 "<li><code>Policy.valid_code(code)</code> is a <b>staticmethod</b>: True when the code is exactly <code>POL-</code> and six digits.</li></ul>"
 "<p>Then, for today's <code>lines</code>: <code>n_loaded</code>, how many have a valid code, and <code>total</code>, their premium added up.</p>",
 [["lines", "a list of text lines: id;product;premium"]],
 [["Policy", "the class"], ["n_loaded", "lines with a valid code"], ["total", "their premium"]],
 "class Policy:\n    def __init__(self, policy_id, product, premium):\n        ...\n\nn_loaded = ...\ntotal = ...\n",
 "<p><code>@classmethod</code> gets the class itself as its first argument, called <code>cls</code>, so <code>return cls(pid, product, float(prem))</code> makes a new one.</p>"
 "<p><code>@staticmethod</code> gets no <code>self</code> or <code>cls</code>: it's a plain function that lives on the class. <code>re.fullmatch(r\"POL-\\d{6}\", code)</code> checks the whole code.</p>")
DENSE_GOLD["classfactory"] = ["Build every Policy with from_line, then filter with valid_code.", "ps = [Policy.from_line(l) for l in lines]; ok = [p for p in ps if Policy.valid_code(p.policy_id)]; len(ok), sum(p.premium for p in ok)."]
DENSE_NEEDS["classfactory"] = ["policyclass", "regexids"]

desk("typed3", "Rate lookup", 2.0, "Practice: type hints for dictionaries and for 'maybe None'",
 "<p>Not every product code is in today's rate table. Write <code>find_rate(table, code)</code>: the rate for that code, or <code>None</code> when the table doesn't have it. Give it full type hints, including the dictionary's key and value types and the fact that it can give back None, and a docstring.</p>"
 "<p>Then use it on today's applications: <code>n_missing</code>, how many have a code with no rate, and <code>total_premium</code>, rate times cover over 1 000 for the rest.</p>",
 [["table", "a dict: product code to rate per R1 000"], ["codes", "each application's product code"], ["cover", "each application's cover"]],
 [["find_rate", "your typed function"], ["n_missing", "applications with no rate"], ["total_premium", "premium of the ones that have a rate"]],
 "def find_rate(table, code):\n    ...\n\nn_missing = ...\ntotal_premium = ...\n",
 "<p><code>dict[str, float]</code> says what a dictionary holds. <code>float | None</code> says \"a float, or None\"; older code writes it as <code>Optional[float]</code>.</p>"
 "<p>Check a None with <code>is None</code>, not <code>== None</code>.</p>")
DENSE_GOLD["typed3"] = ["One .get in the function; one pass over the applications.", "def find_rate(table: dict[str, float], code: str) -> float | None: return table.get(code); then skip the Nones."]
DENSE_NEEDS["typed3"] = ["typed1"]

desk("dataclass1", "Quote cards", 3.0, "Dataclasses: classes that write their own __init__",
 "<p>The quoting team wants a tidy record for every quote. Make <code>Quote</code> a <b>dataclass</b> with four fields, in this order: <code>code</code> (text), <code>age</code> (whole number), <code>cover</code> (number) and <code>smoker</code> (True or False, <code>False</code> if not given).</p>"
 "<p>Give it a method <code>premium()</code>: the rate for the age's 10-year band times cover over 1 000, with 25% more for smokers. The rates are in <code>rates</code>; an age under 20 uses the 20 band and 60 or over uses the 60 band.</p>"
 "<p>Then make a Quote for every application: <code>total_premium</code>, their premiums added up, and <code>n_over</code>, how many come to more than R1 000.</p>",
 [["applications", "DataFrame: code, age, cover, smoker"], ["rates", "a dict: band (20, 30, ... 60) to rate per R1 000"]],
 [["Quote", "the dataclass"], ["total_premium", "every quote's premium added up"], ["n_over", "quotes over R1 000"]],
 "from dataclasses import dataclass\n\n@dataclass\nclass Quote:\n    ...\n\ntotal_premium = ...\nn_over = ...\n",
 "<p>Under <code>@dataclass</code>, each field is a line like <code>age: int</code>, and <code>smoker: bool = False</code> gives a default. Python writes <code>__init__</code>, <code>__repr__</code> and <code>__eq__</code> for you.</p>"
 "<p>A band is <code>min(max(age // 10 * 10, 20), 60)</code>.</p>")
DENSE_GOLD["dataclass1"] = ["Four field lines and one method; one comprehension for the quotes.", "@dataclass class Quote: code: str; age: int; cover: float; smoker: bool = False, then premium() looks up the band."]
DENSE_NEEDS["dataclass1"] = ["policyclass", "typed1"]

desk("dataclass2", "Rate bands", 3.0, "Practice: frozen and ordered dataclasses",
 "<p>The age bands of the rate table must never change once they're loaded, and the table should print in order. Make <code>Band</code> a dataclass with fields <code>lo</code>, <code>hi</code> and <code>rate</code>, that is <b>frozen</b> (changing a field raises an error) and <b>ordered</b> (bands compare by <code>lo</code>, then <code>hi</code>, then <code>rate</code>). Give it <code>covers(age)</code>: True when <code>lo &lt;= age &lt; hi</code>.</p>"
 "<p>Today's table has a band missing. For today's ages: <code>n_uncovered</code>, how many ages no band covers, and <code>total_rate</code>, the covering band's rate added up over the rest.</p>",
 [["bands", "a list of (lo, hi, rate) tuples, in no order"], ["ages", "a list of ages"]],
 [["Band", "the dataclass"], ["n_uncovered", "ages with no band"], ["total_rate", "rates of the covering bands, added up"]],
 "from dataclasses import dataclass\n\n@dataclass(...)\nclass Band:\n    ...\n\ntable = sorted(Band(*b) for b in bands)\nn_uncovered = ...\ntotal_rate = ...\n",
 "<p><code>@dataclass(frozen=True, order=True)</code> switches both on. With <code>order=True</code>, <code>sorted</code> works on Bands with no key.</p>")
DENSE_GOLD["dataclass2"] = ["Sort the bands once, then one search per age.", "For each age, next((b.rate for b in table if b.covers(a)), None), then count the Nones and add up the rest."]
DENSE_NEEDS["dataclass2"] = ["dataclass1"]

desk("dcfield", "Claim files", 3.0, "Practice: field(default_factory=list) and __post_init__",
 "<p>Every claim gets a file that collects its payments. Make <code>ClaimFile</code> a dataclass with a <code>claim_id</code> and a list of <code>payments</code> that starts empty for every new file. Give it <code>add(amount)</code>, which adds a payment, and <code>total()</code>, the payments added up. A file with an empty claim id raises <code>ValueError</code> as soon as it's made.</p>"
 "<p>Then put today's payments into files, one per claim: <code>n_files</code>, how many files, and <code>biggest_file</code>, the claim id of the file with the biggest total.</p>",
 [["pay_ids", "a list: each payment's claim id"], ["pay_amounts", "a list: each payment's amount"]],
 [["ClaimFile", "the dataclass"], ["n_files", "how many claim files"], ["biggest_file", "claim id with the biggest total"]],
 "from dataclasses import dataclass, field\n\n@dataclass\nclass ClaimFile:\n    ...\n\nfiles = {}\nn_files = ...\nbiggest_file = ...\n",
 "<p>Never write <code>payments: list = []</code>: every file would share one list. <code>payments: list[float] = field(default_factory=list)</code> gives each its own.</p>"
 "<p>A dataclass calls <code>__post_init__(self)</code> straight after its own <code>__init__</code>: the place to check values and raise.</p>")
DENSE_GOLD["dcfield"] = ["One dict of files, one add per payment, one max.", "files.setdefault(c, ClaimFile(c)).add(a) for each payment; max(files.values(), key=lambda f: f.total()).claim_id."]
DENSE_NEEDS["dcfield"] = ["dataclass1"]
DENSE_HARDER.add("dcfield")

desk("testparam", "Commission tests", 2.0, "Practice: one test for many cases with @pytest.mark.parametrize",
 "<p>The broker system's <code>commission(premium, year)</code> is rebuilt every day, and some builds are broken. The spec:</p>"
 "<ul><li>50% of the premium in year 1, 10% in years 2 to 5, and nothing from year 6 on;</li>"
 "<li>rounded to the cent: <code>commission(333.33, 2)</code> is <code>33.33</code>;</li>"
 "<li>a negative premium raises <code>ValueError</code>.</li></ul>"
 "<p>Write tests that pass on a correct build and catch every broken one. The reviewer runs them against a correct build and five broken ones.</p>",
 [["commission", "today's build (often broken)"], ["pytest", "pytest.raises and pytest.mark.parametrize"]],
 [["test_...", "your test functions"]],
 "import pytest\n\n@pytest.mark.parametrize(\"year, rate\", [(1, 0.5)])\ndef test_rates(year, rate):\n    assert commission(1000, year) == 1000 * rate\n",
 "<p>The edges are where builds break: year 1, year 5 and year 6. One parametrized test covers all of them in a few lines.</p>"
 "<p>A rounding test needs a premium whose commission has more than 2 decimals before rounding.</p>")
DENSE_NEEDS["testparam"] = ["testfix"]
DENSE_GOLD["testparam"] = ["One parametrized test for the year edges, plus one each for rounding and the error.", "@pytest.mark.parametrize(\"year, rate\", [(1, 0.5), (5, 0.1), (6, 0.0)]); commission(333.33, 2) == 33.33; pytest.raises(ValueError)."]

# ---- stage 7: simulation and statistics
desk("simmix", "Claim mix", 6.0, "Practice: rng.choice with probabilities, and rng.exponential",
 "<p>The household book has five kinds of claim, each with its own chance (<code>probs</code>) and its own average size (<code>mean_size</code>). Planning wants a simulated batch of the next <code>n_claims</code> claims.</p>"
 "<p>To match planning, use one generator and draw in this order: first every claim's kind with <code>rng.choice(5, n_claims, p=probs)</code> (a position in <code>types</code>), then every size with <code>rng.exponential(1.0, n_claims)</code> times its kind's <code>mean_size</code>.</p>"
 "<p>Report how many claims of each kind, the total cost of each kind, and the name of the kind that costs the most.</p>",
 [["types", "the five kinds, as text"], ["probs", "numpy array: each kind's chance"], ["mean_size", "numpy array: each kind's average size"], ["seed", "today's seed"], ["n_claims", "claims to simulate"]],
 [["n_by_type", "claims of each kind (5 numbers, in the order of types)"], ["cost_by_type", "total cost of each kind"], ["top_type", "the kind that costs the most"]],
 "rng = np.random.default_rng(seed)\nkind = rng.choice(5, n_claims, p=probs)\nsize = ...\nn_by_type = ...\ncost_by_type = ...\ntop_type = ...\n",
 "<p><code>p=</code> gives <code>rng.choice</code> a chance for each option; they must add up to 1. <code>rng.exponential(1.0, n)</code> draws sizes that average 1, so multiplying by <code>mean_size[kind]</code> scales each claim to its kind.</p>"
 "<p><code>np.bincount</code> counts, and with <code>weights=</code> it adds up.</p>")
DENSE_GOLD["simmix"] = ["Two draws, two bincounts, one argmax.", "size = rng.exponential(1.0, n_claims) * mean_size[kind]; np.bincount(kind, weights=size, minlength=5); types[cost.argmax()]."]
DENSE_NEEDS["simmix"] = ["seedpractice"]

desk("nbcounts", "Storm season", 8.0, "Practice: the negative binomial, for counts that bunch up",
 "<p>Storm claims bunch up: a bad season is much worse than a Poisson says, because one storm brings many claims. Actuaries use the <b>negative binomial</b> instead. With parameters <code>r</code> and <code>p</code> it has the same mean as a Poisson with mean <code>lam</code>, but a bigger variance.</p>"
 "<p>Use one generator: first <code>rng.negative_binomial(r, p, sims)</code>, then <code>rng.poisson(lam, sims)</code>. Report the negative binomial's mean and variance (<code>ddof=1</code>), and each model's chance of more than <code>threshold</code> claims.</p>",
 [["r", "negative binomial r"], ["p", "negative binomial p"], ["lam", "the Poisson mean (the same mean)"], ["threshold", "a bad season's claim count"], ["seed", "today's seed"], ["sims", "seasons to simulate"]],
 [["mean_nb", "mean of the negative binomial seasons"], ["var_nb", "their variance (ddof=1)"], ["p_over_nb", "negative binomial: share over the threshold"], ["p_over_po", "Poisson: share over the threshold"]],
 "rng = np.random.default_rng(seed)\nnb = rng.negative_binomial(r, p, sims)\npo = ...\nmean_nb = ...\nvar_nb = ...\np_over_nb = ...\np_over_po = ...\n",
 "<p>A Poisson's variance equals its mean. Compare <code>var_nb</code> with <code>mean_nb</code>: the gap is the bunching, and it shows up in the tail.</p>"
 "<p>The order of the two draws matters, because they share one generator.</p>")
DENSE_GOLD["nbcounts"] = ["Two draws and four one-line summaries.", "nb.mean(), nb.var(ddof=1), (nb > threshold).mean() and (po > threshold).mean()."]
DENSE_NEEDS["nbcounts"] = ["aggregate"]

desk("propci", "Lapse rate range", 6.0, "Practice: a confidence interval for a proportion, and NormalDist().inv_cdf",
 "<p>The board will see this year's lapse rate, and it wants a range, not one number. <code>lapsed</code> has a 1 for every policy that lapsed and a 0 for the rest.</p>"
 "<ul><li>The lapse rate p&#770; is the share of 1s; its standard error is &radic;(p&#770;(1 &minus; p&#770;) / n).</li>"
 "<li>For 95%, go z standard errors either side, where z is the normal's 97.5th percentile: <code>NormalDist().inv_cdf(0.975)</code> (about 1.96).</li>"
 "<li>To get the half-width down to <code>margin</code> you'd need z&sup2; p&#770;(1 &minus; p&#770;) / margin&sup2; policies, rounded up.</li></ul>",
 [["lapsed", "numpy array: 1 if the policy lapsed, else 0"], ["margin", "the half-width the board would like"]],
 [["p_hat", "the lapse rate"], ["se", "its standard error"], ["ci_low", "bottom of the 95% interval"], ["ci_high", "top of the 95% interval"], ["n_needed", "policies needed for the margin (a whole number)"]],
 "from statistics import NormalDist\n\nz = NormalDist().inv_cdf(0.975)\np_hat = ...\nse = ...\nci_low = ...\nci_high = ...\nn_needed = ...\n",
 "<p><code>statistics.NormalDist()</code> is the standard normal distribution. Its <code>inv_cdf(prob)</code> gives the z that has that much probability below it, and <code>cdf(z)</code> goes the other way.</p>"
 "<p>The mean of 0s and 1s is the share of 1s.</p>")
DENSE_GOLD["propci"] = ["Five one-line formulas.", "p_hat = lapsed.mean(); se = np.sqrt(p_hat * (1 - p_hat) / len(lapsed)); int(np.ceil(z**2 * p_hat * (1 - p_hat) / margin**2))."]
DENSE_NEEDS["propci"] = ["mcci"]

desk("mlefit", "Pick the claim model", 8.0, "Practice: maximum likelihood, log-likelihood and AIC",
 "<p>Two candidate models for claim sizes, fitted by <b>maximum likelihood</b> (the parameters that make the data most likely):</p>"
 "<ul><li><b>Lognormal:</b> &mu; is the mean of ln(x) and &sigma; is the standard deviation of ln(x), numpy's usual <code>.std()</code>. Its log-likelihood adds up &minus;ln x &minus; ln &sigma; &minus; &frac12; ln(2&pi;) &minus; (ln x &minus; &mu;)&sup2; / (2&sigma;&sup2;) over the claims.</li>"
 "<li><b>Exponential:</b> the rate is 1 / mean. Its log-likelihood is n ln(rate) &minus; rate &times; (sum of the claims).</li></ul>"
 "<p>Compare them with <b>AIC</b> = 2k &minus; 2 &times; log-likelihood, where k is the number of parameters (2 for the lognormal, 1 for the exponential). The smaller AIC wins: <code>best</code> is <code>\"lognormal\"</code> or <code>\"exponential\"</code>.</p>",
 [["claims", "numpy array: claim sizes"]],
 [["mu", "lognormal mu"], ["sigma", "lognormal sigma"], ["rate", "exponential rate"], ["aic_lognormal", "the lognormal's AIC"], ["aic_exponential", "the exponential's AIC"], ["best", "the model with the smaller AIC"]],
 "lx = np.log(claims)\nmu = ...\nsigma = ...\nrate = ...\nll_lognormal = ...\nll_exponential = ...\naic_lognormal = ...\naic_exponential = ...\nbest = ...\n",
 "<p>Each log-likelihood is one array expression and a <code>.sum()</code>. <code>np.pi</code> is &pi;.</p>"
 "<p>AIC charges 2 for every extra parameter, so a model only wins if it fits enough better to pay for it.</p>")
DENSE_GOLD["mlefit"] = ["Two fits, two summed log-likelihoods, two AICs.", "mu, sigma = lx.mean(), lx.std(); ll = (-lx - np.log(sigma) - 0.5*np.log(2*np.pi) - (lx - mu)**2 / (2*sigma**2)).sum(); aic = 2k - 2*ll."]
DENSE_NEEDS["mlefit"] = ["fitmom"]

desk("permtest", "Did the new process help?", 8.0, "Testing: a permutation test",
 "<p>Claims now go through a new process, and the claims team says it settles them faster. <code>old</code> and <code>new</code> hold days to settle for the same number of claims each way. Is the difference real, or luck?</p>"
 "<p>A <b>permutation test</b> asks: if the process made no difference, the labels \"old\" and \"new\" would be arbitrary. So shuffle them and see how big a difference luck makes.</p>"
 "<ul><li><code>diff</code> = mean of <code>new</code> minus mean of <code>old</code>.</li>"
 "<li>Put the two together: <code>pooled = np.concatenate([old, new])</code>. For each of <code>sims</code> shuffles, put <code>pooled</code> in a random order, call the first <code>len(old)</code> \"old\" and the rest \"new\", and take the same difference.</li>"
 "<li>To match the reviewers, shuffle with sort keys: <code>keys = np.random.default_rng(seed).random((sims, len(pooled)))</code>, one row per shuffle, and <code>pooled[keys[i].argsort()]</code> is shuffle i.</li>"
 "<li>The p-value is the share of shuffled differences at least as far from 0 as <code>diff</code> (compare sizes with <code>abs</code>). Under 0.05 the verdict is <code>\"real\"</code>, otherwise <code>\"chance\"</code>.</li></ul>",
 [["old", "numpy array: days to settle, old process"], ["new", "numpy array: days to settle, new process"], ["seed", "today's seed"], ["sims", "shuffles"]],
 [["diff", "mean of new minus mean of old"], ["sim_diffs", "the difference for each shuffle"], ["p_value", "share of shuffles at least as extreme"], ["verdict", "\"real\" if p_value < 0.05, else \"chance\""]],
 "pooled = np.concatenate([old, new])\nk = len(old)\nkeys = np.random.default_rng(seed).random((sims, len(pooled)))\ndiff = ...\nsim_diffs = ...\np_value = ...\nverdict = ...\n",
 "<p><code>keys.argsort(axis=1)</code> shuffles every row at once, and <code>pooled[that]</code> gives a (sims, n) table of shuffles. Then slice the columns: <code>[:, :k]</code> and <code>[:, k:]</code>.</p>"
 "<p>A loop over the shuffles works too, just slower.</p>")
DENSE_GOLD["permtest"] = ["One argsort shuffles every row; two column slices give every difference.", "sh = pooled[keys.argsort(axis=1)]; sim_diffs = sh[:, k:].mean(axis=1) - sh[:, :k].mean(axis=1); (np.abs(sim_diffs) >= abs(diff)).mean()."]
DENSE_NEEDS["permtest"] = ["chisq", "bootstrap"]

desk("varback", "VaR backtest", 6.0, "Testing: counting VaR breaches, math.comb and a binomial tail",
 "<p>The market risk team forecast a 99% Value at Risk (<code>var99</code>) every day for the last 250 days. A day whose <code>loss</code> is bigger than that day's VaR is an <b>exception</b>. A right model has a 1% chance of one each day.</p>"
 "<ul><li>Count the exceptions; <code>expected</code> is 250 &times; 0.01.</li>"
 "<li>The p-value is the chance of at least that many exceptions if the model is right. The chance of exactly i is C(250, i) 0.01<sup>i</sup> 0.99<sup>250&minus;i</sup>, and <code>math.comb(n, i)</code> is C(n, i). Add those up for i from the count to 250, or, with far fewer terms, take 1 minus the sum for i below the count.</li>"
 "<li>The regulator's zones: <code>\"green\"</code> for up to 4 exceptions, <code>\"amber\"</code> for 5 to 9, <code>\"red\"</code> for 10 or more.</li></ul>",
 [["loss", "numpy array: each day's loss, R million"], ["var99", "numpy array: each day's 99% VaR forecast"]],
 [["n_exceptions", "days the loss beat the VaR"], ["expected", "exceptions a right model expects"], ["p_value", "chance of at least that many if the model is right"], ["zone", "\"green\", \"amber\" or \"red\""]],
 "import math\n\nn = len(loss)\nn_exceptions = ...\nexpected = ...\np_value = ...\nzone = ...\n",
 "<p><code>1 - sum(... for i in range(n_exceptions))</code> adds only a handful of terms. Mind the edge: \"at least\" includes the count itself, so the sum you take away stops just below it.</p>"
 "<p>An <code>if</code>/<code>elif</code>/<code>else</code> picks the zone.</p>")
DENSE_GOLD["varback"] = ["A mask's sum, a short sum for the complement, one if/elif.", "k = int((loss > var99).sum()); 1 - sum(math.comb(n, i) * 0.01**i * 0.99**(n - i) for i in range(k))."]
DENSE_NEEDS["varback"] = ["chisq"]

desk("corrcoef", "Which lines move together?", 6.0, "Correlation: np.corrcoef and the correlation matrix",
 "<p>If two lines of business have bad months together, a bad month costs twice. Reinsurance wants to know which lines move together. <code>monthly</code> has 60 months of claims for five lines, one column each.</p>"
 "<ul><li><code>corr</code>: the 5 by 5 correlation matrix, lines in the order of the columns.</li>"
 "<li><code>top_pair</code>: the two different lines with the highest correlation, written like <code>\"Motor &amp; Home\"</code>, in column order.</li>"
 "<li><code>n_strong</code>: how many pairs of different lines have a correlation over 0.5 (count each pair once).</li></ul>",
 [["monthly", "DataFrame: one column per line, one row per month"]],
 [["corr", "the correlation matrix"], ["top_pair", "\"Line A & Line B\" with the highest correlation"], ["n_strong", "pairs with correlation over 0.5"]],
 "corr = ...\nnames = list(monthly.columns)\ntop_pair = ...\nn_strong = ...\n",
 "<p>The diagonal is always 1 (every line matches itself), and the matrix is symmetric, so only the part above the diagonal is news.</p>"
 "<p>Two loops over <code>i</code> and <code>j &gt; i</code> visit each pair once.</p>")
DENSE_GOLD["corrcoef"] = ["One call for the matrix, then the part above the diagonal.", "corr = np.corrcoef(monthly.values.T); iu = np.triu_indices(5, 1); corr[iu].argmax() and (corr[iu] > 0.5).sum()."]

desk("regress", "What drives motor claims?", 8.0, "Practice: multiple regression with np.linalg.lstsq",
 "<p>Pricing thinks a driver's claims cost depends on their age, their car's value (R'000) and how far they drive (thousand km a year). Fit</p>"
 "<p>claim_cost &asymp; b0 + b1 &times; age + b2 &times; car_value + b3 &times; km</p>"
 "<p>by <b>least squares</b>, the b's that make the squared errors smallest:</p>"
 "<ul><li>build <code>X</code> with a column of 1s, then age, car_value and km; <code>np.linalg.lstsq(X, y, rcond=None)[0]</code> gives the b's in that order;</li>"
 "<li><code>r2</code> = 1 &minus; (sum of squared errors) / (sum of squared differences from the mean cost);</li>"
 "<li><code>quote</code>: the fitted cost for <code>new_driver</code>.</li></ul>",
 [["policies", "DataFrame: age, car_value, km, claim_cost"], ["new_driver", "a dict: age, value, km"]],
 [["coef", "b0, b1, b2, b3"], ["r2", "the share of the variation the model explains"], ["quote", "the fitted cost for the new driver"]],
 "y = policies[\"claim_cost\"].values\nX = ...\ncoef = np.linalg.lstsq(X, y, rcond=None)[0]\nr2 = ...\nquote = ...\n",
 "<p><code>np.column_stack([np.ones(n), a, b, c])</code> puts arrays side by side as columns. <code>X @ coef</code> is every fitted cost at once: <code>@</code> multiplies a matrix by a vector.</p>"
 "<p>Solving <code>(X.T @ X) b = X.T @ y</code> with <code>np.linalg.solve</code> gives the same b's.</p>")
DENSE_GOLD["regress"] = ["One column_stack, one lstsq, one @ for the fit and one for the quote.", "X = np.column_stack([np.ones(len(y)), age, value, km]); res = y - X @ coef; quote = coef @ [1, age, value, km]."]
DENSE_NEEDS["regress"] = ["corrcoef", "trend"]

desk("corrsim", "Diversification", 9.0, "Practice: correlated simulation with a Cholesky factor",
 "<p>Capital for two lines together is less than for each alone, because their bad years don't always come at once. How much less depends on their correlation, <code>rho</code>.</p>"
 "<ul><li>Make correlated normals: <code>L = np.linalg.cholesky([[1, rho], [rho, 1]])</code>, then <code>z = rng.standard_normal((sims, 2)) @ L.T</code>.</li>"
 "<li>Line A's loss is e<sup>mu_a + sigma_a &times; z[:, 0]</sup>; line B's is e<sup>mu_b + sigma_b &times; z[:, 1]</sup>.</li>"
 "<li>The 1-in-200 loss of each (the 99.5th percentile) and of A + B together; the <code>benefit</code> is the two separate ones less the combined one.</li>"
 "<li>Also report <code>realised_corr</code>, the correlation between the two columns of <code>z</code>, to check the draw.</li></ul>",
 [["rho", "correlation between the lines"], ["mu_a", "line A's lognormal mu"], ["sigma_a", "line A's sigma"], ["mu_b", "line B's mu"], ["sigma_b", "line B's sigma"], ["seed", "today's seed"], ["sims", "years to simulate"]],
 [["realised_corr", "correlation of the two columns of z"], ["var_a", "line A's 1-in-200 loss"], ["var_b", "line B's"], ["var_total", "the 1-in-200 loss of A + B"], ["benefit", "var_a + var_b - var_total"]],
 "rng = np.random.default_rng(seed)\nL = np.linalg.cholesky([[1, rho], [rho, 1]])\nz = rng.standard_normal((sims, 2)) @ L.T\na = ...\nb = ...\nvar_a = ...\nvar_b = ...\nvar_total = ...\nbenefit = ...\nrealised_corr = ...\n",
 "<p><code>L @ L.T</code> gives back the correlation matrix: that's why multiplying independent normals by it makes correlated ones.</p>"
 "<p>Try <code>rho = 1</code> in the scratchpad: the benefit should be about 0.</p>")
DENSE_GOLD["corrsim"] = ["Four lines after the draw.", "a = np.exp(mu_a + sigma_a * z[:, 0]); np.quantile(a, 0.995) for each and for a + b; np.corrcoef(z[:, 0], z[:, 1])[0, 1]."]
DENSE_NEEDS["corrsim"] = ["corrcoef", "aggregate"]
DENSE_HARDER.update({"corrsim", "permtest"})
