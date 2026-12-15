# def insure(): (formerly Back Office; v4: bosses, stars, crises, a classes/charts/tests stage, a tour, an office shop)

A browser game for practising numpy and pandas. Each desk gets a fresh random inbox every day;
a correct script earns its fee, a wrong one is fined and the desk jams. Every tick costs clerk wages.
37 tasks sit in six stages (STAGES in make_desks.py): plain Python, numpy, lookups, pandas,
classes/charts/tests, simulation. Getting `need` tasks of a stage working opens its boss (a new, harder
problem using the stage's ideas); beating the boss opens the next stage. The first pass pays a 5-day bonus.
Tasks in HARDER are optional stretch tasks (shown as "harder") and pay more; they include the old bosses.
OLD_BOSSES lets saves that beat an old boss keep that stage done.
Each boss covers every idea in its stage, mixed together, plus older ones (closeday, debitday, schemequote,
bankclose, recoveries, bookobject, capital). The bosses before them sit in their groups as harder tasks;
OLD_BOSSES values are lists.

- Stars: Unaided (no "Show one way"), Efficient (close to the best ticks with the tools open now; plain
  Python in stage 1 before numpy, from eff_plain) and Sturdy (passes 3 unseen days, one tiny). 1.5 days' fees each, or a quarter
  of a real minute of the rest of the office's income, whichever is more.
- First-pass bonus: 5 days' fees (super boss 40), or at least first_pass_minutes of what the rest of the
  office earns a real minute (task 0.5, boss 8, super 20), so bosses keep up with passive income.
  SUPERS=1 tools/simulate_economy.py logs each reward in seconds of idle income.
- Shop: books, staff, speed, crisis protection, bonuses and office items (SHOP, SHOP_CATS), opened by stage,
  in a drawer from the header with Events. "into" opens an upgrade partway through its stage, after that many
  passes from that stage on, so there's something to save for all through a stage. Upgrades come in tiers
  ("after" names the tier before). Saves that owned an old one-step upgrade get its price back once
  (REFUND_PERKS, save.perks2).
- Balance: tools/balance.py plays 19 kinds of player through the whole game (plain loops, whole arrays, a mix;
  quick, slow, core tasks only; shop, contract, acquisition, model and training paths; idling), counting how
  long the browser takes to run every script each day (tools/runtime.json, from tools/runtime.py).
  tools/calibrate.py prices each upgrade so it pays for itself in 35-60 minutes for the player it helps most
  (TUNED_PRICES in make_desks.py). `python tools/balance.py items "steady, mix"` lists every item's wait and payback.
- Contracts (CONTRACTS): 1-3 slots from stages 2/4/6; a bonus (share of the covered tasks' fees) on each
  day the standard holds. tests/test_contracts.py.
- Acquisitions (kind "port"): a portfolio multiplies one line's rows (1.5x then 2x) and joins the month-end
  rush; "Try it first" runs tomorrow's inbox with it. tests/test_acquisitions.py.
- Operating models (MODELS, ECON model_*): Standard, Lean (day x0.8, closing x0.6) and High throughput
  (rows x1.2, closing x1.5, each tick slows the day 3x). Open at stage 3; switching costs 5 days of office
  takings and locks for 20 shift days; "Try it first" compares R a minute. Risk controlled was tried in the
  sim and dropped because it never paid more than Standard. MODEL=lean tools/simulate_economy.py plays one.
  tests/test_models.py checks every task's fast answer at the model's rows.
- Crises (EVENTS in make_desks.py, EVENT_DESKS in engine.py): data glitch (None values), pandemic
  (shock = 1.5 on mortality desks), duplicate rows, rush (5x rows). They start at random from day 6
  and last 2 to 3 days; scripts that don't handle them fail on the floor.
- Stage 5: Product dataclass, Office class with step(), matplotlib chart (shown on the office wall),
  pytest desk where the player's tests must catch four mutant versions of instalment().
- Tour: 7 steps, shown on the first visit and after an old save is upgraded; Tour button replays it. A new game in another slot skips it if any slot has seen it.
- Save slots: the Saves button opens three slots, each showing stage, money, day and when it was last played, with Play, New game and Delete. Slot 1 keeps the original storage key (backoffice.v2), so older saves land there unchanged. The picker also opens on load once two or more slots are in use.
- Saves: localStorage "backoffice.v2", now v4. v2 and v3 saves migrate; stages already open stay open.

Files:
- engine.py: the Python engine (runs in Pyodide and locally): daily inboxes, events, tick counting, checks, scratchpad, charts.
- make_desks.py: the desks, stages, events and economy. Run it to write desks.json.
- lessons.py: the lesson steps for each desk. tests/test_lessons.py runs every example, answer and check.
- tests/test_no_pandas.py: runs stages 1 to 3 (tasks, lessons and scratchpad suggestions) with pandas blocked, as the browser does before stage 4 loads it. tests/test_tries.py checks every task has scratchpad suggestions that run.
- app.html: the page template. build.py inlines engine.py + desks.json into index.html.
- tests/solutions.py: loop, fast, wrong, plain and crisis-proof scripts for every task. tests/test_desks.py checks them all.
- v1/, v2.1/, v3/: earlier versions, kept for reference.
- Browser test (jsdom): /home/user/jt/run5.mjs, not kept in this folder.

Rebuild: python make_desks.py && python build.py && python tests/test_desks.py && python tests/test_lessons.py && python tests/test_no_pandas.py
Live at https://dachessgod.github.io/def-insure/ (repo DaChessGod/def-insure, index.html copied in).
