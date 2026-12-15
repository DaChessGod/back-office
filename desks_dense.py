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
