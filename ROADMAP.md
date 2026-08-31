# Electricity Markets Lab — Review & Roadmap

*Review & development plan, originally published 27 Aug 2026, extended 28 Aug 2026 as Q2
and Q3 shipped, and again 31 Aug 2026 as Q5 opened. Saved locally from the published artifact at
<https://claude.ai/code/artifact/5c3d75c3-c9ca-4ec7-aac5-7fd8c2dace00> for local
log-checking against `CHANGELOG.md`.*

A cold read of the app as a total beginner would experience it, checked against every
lecture and exercise sheet in `ee-25/` and `electricity_markets/`, plus what's shipped so
far and what's next over the coming year.

**At a glance (31 Aug 2026):** 22 Streamlit pages · 27 lectures reviewed · 31 exercise
problems reviewed · 66 quiz questions · 37 automated tests · 12 new pages shipped since
the original review. Q1-Q4 are complete and closed; Q5 is in progress, and a fresh
twelve-month plan (Q5-Q8) is set out at the end of this document.

## Source materials, mapped

Both source folders are by **Prof. Tom Brown**: *Energy Economics* (TU Berlin, WiSe
2025/26, with Philipp Glaum, CC BY 4.0) and *Electricity Markets* (FIAS, SS 2016, with
Mirko Schäfer, CC BY-SA 4.0). Mapping all 13 ee-25 lecture topics against the current
pages shows a clear pattern: the microeconomics-and-dispatch core is built out extremely
well, and everything further from "supply meets demand" is thin or missing.

| Lecture topic | Interactive today? | Where |
|---|---|---|
| Introduction | In guide | Study Guide topic 01; no dedicated simulator (scene-setting) |
| Energy Balances | Strong | Energy Balances (units, capacity factor, primary-to-useful chain, accounting conventions) |
| Microeconomic Basics | Strong | Market Clearing Calculator, Elasticity Explorer |
| Electricity Markets | Strong | Merit Order Simulator, Cournot Duopoly |
| Energy Trading | Strong | Power Trader Game (bidding) + Hedging Payoff Builder (futures/options/swaps) |
| Financial Management | Strong | LCOE & Investment Calculator (NPV, IRR, annuity) |
| Investment in Generation | Strong | LCOE Calculator + Screening Curves & Generation Mix |
| Renewables Support | Strong | Renewables Support Schemes (FIT vs. premium vs. CfD vs. green certificates) |
| The Electricity Grid | Strong | Congestion Sandbox, N-generator Shadow Prices/KKT, Multi-Zone Simulator, PTDF Network Trainer |
| Tariff Design | Strong | Tariff Design (own page: cost stack, ToU vs. flat, death spiral) |
| Resource Management | Partial | One Practice Problem (Hotelling's Rule) |
| Gas Markets | Strong | Gas Double Marginalisation |
| Carbon Markets | Strong | Carbon Market Simulator (Pigouvian tax + cap-and-trade), plus the Merit Order CO₂ slider |
| The Future | In guide | Study Guide topic 13; no dedicated simulator (forward-looking) |

## Cold read: playing it with zero prior knowledge

The build quality is genuinely high: consistent "equation → symbol table → live
derivation → hint" scaffolding on every simulator, and cross-links so tight that a
Practice Problem tells you exactly which sliders reproduce it. But a few things would
stop a true beginner cold.

**What works**

- **The Merit Order page is a model page.** Three equations, one slider each, a symbol
  glossary, and a "derivation" tab that recomputes in front of you. This is the page to
  imitate everywhere else.
- **Quiz remediation closes the loop.** Miss a question and it deep-links straight to the
  page that teaches it, then ranks "what to study first" by miss count. Genuinely
  adaptive, not just a score.
- **Power Trader teaches by consequence.** Bid away from true cost and you feel it in
  your P&L, not just read about it. The strongest "learn by doing" page in the app.
- **Every worked example reproduces on a live page.** Practice Problems and simulator
  defaults use identical numbers, so "try this yourself" is a literal instruction, not a
  vague suggestion.
- **Zero setup.** No login, no external API, no data files. `pip install` and
  `streamlit run` and a beginner is in the app in under a minute.

**What still trips up a beginner**

- ~~Nothing persists.~~ **Fixed 28 Aug** (Q4): `data/progress_store.py` saves quiz,
  practice and game results to a local file, restored on the next run.
- **Merit Order still opens on equations first.** The Study Guide now sits ahead of it in
  the nav and covers the concept in prose first, but the simulator page itself still
  leads with three LaTeX formulas rather than a soft on-ramp.
- ~~Tariff design has no home.~~ **Fixed 28 Aug**: `pages/13_Tariff_Design.py`.
- ~~Renewables support is one slider, not a page.~~ **Fixed 28 Aug**:
  `pages/14_Renewables_Support.py`.
- ~~Energy Balances still has no dedicated page.~~ **Fixed 31 Aug** (Q5):
  `pages/1_Energy_Balances.py`, deliberately numbered to sit second in the nav, right
  after the Study Guide and ahead of Merit Order, because it is the vocabulary every
  later page assumes. With it, all 13 lecture topics that have numbers to interact with
  now have an interactive page.
- **The app has had no automated tests until now.** Every "verified against the lecture"
  claim below was a one-off manual check; nothing stopped a later refactor from silently
  invalidating one. Partly addressed 31 Aug (see `tests/test_lab.py` below), and the
  remaining coverage is Q5/Q8 work.

## Shipped so far

Concrete, tested changes already in the working tree:

- **gitignore**: `ee-25/` and `electricity_markets/` excluded.
- **README**: new "Sources & credits" section — both lecture series, correct authors,
  institutions, and CC licences, with a note that source PDFs/LaTeX aren't redistributed.
- **Practice Problems rebuilt**: every part gets its own answer box, an instant
  right/wrong check against a value computed live from the problem's current numbers (not
  hardcoded), a "New numbers" button for a randomised replay, and the full derivation
  still available on demand. Verified with Streamlit's `AppTest` harness plus a real
  headless-browser pass; grading math cross-checked by hand against the original
  solutions.
- **Fix**: landing page and README no longer claim Practice Problems content that was
  never built (Cournot, KKT, hedging). Quiz question count corrected: 55 → 62 (the bank
  had grown past the hardcoded copy).
- **New page — Beginner's Study Guide** (`pages/0_Study_Guide.py`, first in the nav): the
  13-topic primer PDF, rendered page-by-page via `pypdfium2` with a topic-jump selector
  and Prev/Next paging, plus a "where to practice each idea" grid linking every topic to
  its matching simulator. Rendering as images rather than an embedded PDF viewer was
  deliberate: Chrome's built-in PDF viewer doesn't activate inside Streamlit's sandboxed
  component iframe, confirmed by testing the identical technique standalone (worked)
  versus inside Streamlit (silently didn't) across headless and real, headed Chrome.
- **Fix**: quiz remediation for Introduction, Energy Balances, Gas Markets and The Future
  now links to the Study Guide instead of "review the lecture slides" (which were never
  shipped). Also fixed a real pre-existing bug: `TOPIC_STUDY_MAP`'s study-priority
  ordering didn't match the course's actual sequence — Energy Balances (lecture 2) was
  ranked 10th of 12, so the quiz's "what to study first" list could recommend it dead
  last.
- **New page — Screening Curves & Generation Mix** (`pages/11_Screening_Curves.py`):
  plots every technology's annual cost against full-load hours, finds the lower envelope
  and its crossover points algebraically, then maps those onto an adjustable system
  load-duration curve to read off the optimal capacity mix. Cross-linked from the LCOE
  page. A real bug in the capacity-stacking arithmetic (baseload capacity floored at
  "minimum demand" instead of zero, undercounting total built capacity by 30 GW against
  an 80 GW peak) was caught by hand-checking that total capacity should never fall short
  of peak demand, and fixed.
- **New page — Cournot Duopoly** (`pages/12_Cournot_Duopoly.py`): two generators choosing
  quantity instead of price, a live reaction-function chart, a "play firm 1" panel
  proving the Nash equilibrium can't be beaten, and a competition/Cournot/monopoly
  welfare comparison. A genuine game-theory bug surfaced while screenshotting it: the
  first version let firm 2 dynamically best-respond to whatever firm 1 played, which
  actually computes the **Stackelberg leader** quantity (visibly peaking at 800 MW, not
  the labelled 533 MW equilibrium) rather than proving Nash-equilibrium optimality. Fixed
  by holding firm 2 at its fixed simultaneous-equilibrium output, with the Stackelberg
  distinction folded into an explanatory aside instead of left as a silent error.
- **Correction**: the Q2 roadmap originally listed a standalone multi-period storage
  dispatch page. Turned out one already exists: Multi-Zone Market Simulator's Example 6
  already covers storage arbitrage in full (dispatch, state of charge, with/without price
  comparison, cost savings). Building a second one would have been redundant, so it's
  dropped from the roadmap.
- **New page — Tariff Design** (`pages/13_Tariff_Design.py`, closes Q1): a cost-stack
  bill builder, a flat-vs-ToU cross-subsidy comparison between a steady and a peaky
  consumer, and a numeric model of the "utility death spiral" (network charge per kWh
  rising as market-wide self-consumption grows). The lecture gives no formula for any of
  this (it's a qualitative/policy topic), so all three models are this page's own,
  built to operationalise the lecture's stated principles.
- **New page — Renewables Support Schemes** (`pages/14_Renewables_Support.py`, Q2): one
  generator's hour-by-hour output run through FIT, German-style market premium, CfD and
  green certificates, using the lecture's own market-value formula. Surfaced a genuinely
  useful teaching point along the way: FIT and CfD revenue are numerically identical
  (`K·G`) here, since both guarantee a fixed €/MWh; the difference is operational (a FIT
  generator never touches the wholesale market; a CfD generator does, settling a swap on
  top), which the page now calls out explicitly rather than leaving as an unexplained
  coincidence. `TOPIC_STUDY_MAP`'s "Renewables Support" entry now points here instead of
  reusing the LCOE page's price field.
- **Generalised — Transmission Shadow Prices** (`pages/9_Transmission_Shadow_Prices.py`,
  Q3): the 2-generator fixed example is now an editable N-generator fleet table, with an
  explicit KKT-conditions section (stationarity, complementary slackness, μᵢ and λ
  labelled per generator). The original 2-generator numbers are kept as the default and
  the "verified against the notebook" box still passes unchanged; verified the general
  LP against those exact numbers (q₁=300, q₂=700, profit=€14,500, λ=€13, μ₁=€5, μ₂=€0)
  before shipping.
- **New page — Carbon Market Simulator** (`pages/15_Carbon_Market_Simulator.py`, Q3):
  the lecture's own three-option marginal-abatement-cost worked example (furnace
  insulation, solar+battery, green hydrogen) driven by a tax slider, reproducing its
  implied adoption thresholds exactly (verified: only insulation adopted at €10/t; +
  solar/battery at €100/t; all three at €200/t); plus a two-firm cap-and-trade model
  whose total cost-with-trade is verified invariant to the initial permit allocation
  split, a live demonstration of the Coase theorem.
- **New page — Gas Double Marginalisation** (`pages/16_Gas_Double_Marginalisation.py`,
  Q3): the lecture's two-stage monopoly-importer/monopoly-pipeline game, with a "play the
  producer" panel (mirroring the Cournot page's "play firm 1") and a three-way welfare
  comparison (perfect competition / cooperative single monopoly / non-cooperative double
  marginalisation). `TOPIC_STUDY_MAP`'s "Gas Markets" entry now points here instead of
  the Study Guide.
- **New page — Hedging Payoff Builder** (`pages/17_Hedging_Payoff_Builder.py`, Q3):
  futures and put/call option payoff diagrams for a generator or consumer position, built
  from the lecture's own P&L formulas, plus an expected-value/variance comparison across
  user-set price scenarios. Also retroactively backs a claim the Power Trader Game page
  had been making without any supporting page: "a future doesn't distort real-time
  incentives" now links straight to the section that proves it.
- **New page — PTDF Network Trainer** (`pages/18_PTDF_Network_Trainer.py`, Q3): a general
  N-bus PTDF calculator (derived from each line's susceptance, not hard-coded), defaulted
  to the FIAS course's 3rd Exercise Sheet's exact 3-node network; verified the computed
  PTDF matrix matches the exercise's own given answer exactly before shipping. Lets you
  set net injections at each bus and checks every line's thermal feasibility live.
- **Progress persistence** (`data/progress_store.py`, Q4): Quiz Challenge, Practice
  Problems and Power Trader Game each now save their results to a local
  `.streamlit/progress.json` (already gitignored), restored on the next run. Deliberately
  a local file, not an "account": this app has no login and no server, and a lightweight
  account system would be new infrastructure this project doesn't otherwise need. The
  landing page shows a "Welcome back" summary with a one-click reset. Verified with full
  scripted playthroughs of all three (quiz round ×2 to check cross-round merging, a
  Practice Problems check, a full 10-round trading game).
- **Mobile pass**: verified with real Playwright screenshots at a 390×844 mobile
  viewport (not just `AppTest`, which never renders actual pixels) across the landing
  page and six representative pages. Found and fixed two genuine bugs invisible to any
  exception-based test: Merit Order's derivation tabs truncating on a narrow screen, and
  two bar-chart legends (Multi-Zone, Shadow Prices) overlapping Plotly's own toolbar.
  Also angled long x-axis labels on three charts and migrated all 59 uses of the
  soon-to-be-removed `use_container_width=True` to `width='stretch'`.
- **Instructor Mode** (`pages/19_Instructor_Mode.py`): export/upload class dashboard, no
  login or server required — students download a small results file, an instructor
  uploads however many they collect. Required teaching `graded_check()` to also return
  *which* labelled parts were missed (not just a score), since Practice Problems' part
  labels are stable across randomised replays. Verified end-to-end with two synthetic
  student uploads via `AppTest`'s `file_uploader.upload()`.
- **New page — Energy Balances** (`pages/1_Energy_Balances.py`, Q5): the last course
  topic without an interactive page of its own. An energy-unit converter across the
  joule, watt-hour, toe and tce families; a capacity-factor / full-load-hours calculator
  benchmarked against nine technologies; a Sankey of the primary → final → useful chain
  with live conversion efficiencies; a heat-pump-versus-gas-boiler comparison of the
  primary energy behind one identical energy service (with the break-even COP derived as
  η_boiler/η_grid); and the two rival conventions for booking renewable electricity into
  a primary energy balance, which differ by a factor of ≈2.6 on physically identical wind
  farms. Ends with a five-part self-check graded live. Numbered `1_` so it sorts ahead of
  Merit Order: Streamlit orders pages by `(number, filename)`, so the shared prefix is
  deliberate and needed no renumbering of the other twenty pages. `TOPIC_STUDY_MAP`'s
  "Energy Balances" entry now points here instead of back at the Study Guide.
- **`graded_check()` rolled out to LCOE and Congestion** (Q5, closing the last Q1
  carryover): both pages already displayed the answer they were teaching, so a "type your
  answer" box copying Practice Problems verbatim would have graded nothing but reading
  comprehension. Each instead poses a *perturbed* case the page's own tables don't show,
  computed live from whatever is currently in the controls: the LCOE page stress-tests the
  project at 30% fewer full-load hours and a 2-point higher hurdle rate (which flips the
  default project from build to don't-build); the Congestion page re-solves the market
  with the interconnector derated to half its capacity, including whether the line still
  binds at all. Both verified against hand-computed answers.
- **Quiz bank 62 → 66** (Q5): four Energy Balances questions covering the new page's
  content (a capacity-factor calculation, a chain-efficiency inversion, the heat-pump
  break-even COP, and why replacing coal with wind can *shrink* measured primary energy).
- **Test suite** (`tests/test_lab.py`, Q5): 37 tests, run with `python -m pytest`. Every
  page is rendered through Streamlit's `AppTest`; each worked example this app claims to
  reproduce is pinned (Lecture 9's two-node numbers, the `Exercises_2` notebook's
  λ = €13/MWh and €14,500 profit, the FIAS sheet's PTDF matrix, and each graded
  self-check); and the data layer's contracts are checked directly (quiz-bank structure,
  every quiz topic resolving to a page that exists, `graded_check()`'s tolerance and
  wrong-label reporting, the progress store's round-trip and its corrupt-file fallback).
  A link-integrity test walks every `st.page_link` target in the repo, which is the exact
  failure mode a page rename would otherwise cause. Pages must be entered via `app.py` and
  `switch_page`: run standalone under `AppTest`, any page with a `page_link` raises
  `KeyError: 'url_pathname'`, which is a harness limitation rather than an app bug and is
  documented in the test module so the next person doesn't chase it.
- **Capstone Case Study** (`pages/20_Capstone_Case_Study.py`): one continuous story
  (fictional Syldavia, from the FIAS course's own FIT exercise) threading merit order,
  investment, support schemes, screening curves, carbon policy, gas double
  marginalisation, cross-border congestion, hedging and tariff design into one running
  example. Caught a genuine, silent bug while screenshotting it: `add_shape()`
  rectangles don't auto-scale Plotly's axes, so the merit-order chart rendered as an
  empty box despite correct underlying numbers, until an explicit `range=` was added.

## Making the rest of the exercises interactive

The Practice Problems rebuild established a reusable shape: `graded_check()` in
`data/ui_helpers.py` takes a list of `(label, student_answer, live_computed_correct_answer,
unit)` and renders per-part pass/fail — any future page can import it. `Ex_1`–`Ex_6` held
six more topics worth the same treatment; all six are now done or dropped as redundant:

| Topic | Source | Proposed interactive form | Effort |
|---|---|---|---|
| ~~Screening curves / generation mix~~ | Ex_4 Q4, Ex_6 Q8 | ✅ Shipped — `pages/11_Screening_Curves.py`, cross-linked from the LCOE page | Done |
| ~~Cournot duopoly~~ | Ex_5 Q3 | ✅ Shipped — `pages/12_Cournot_Duopoly.py`: reaction functions, a "beat the equilibrium" panel, welfare comparison | Done |
| ~~Multi-period dispatch with storage~~ | Ex_5 Q5 | Already covered — Multi-Zone Simulator's Example 6. Dropped. | — |
| ~~KKT shadow prices, general N~~ | Ex_1 Q4, Ex_2 Q2, Ex_6 Q3 | ✅ Shipped — generalised `pages/9_Transmission_Shadow_Prices.py` to an N-generator fleet table with an explicit KKT-conditions section (μᵢ, λ) | Done |
| ~~Hedging: caps, floors, swaps~~ | Ex_5 Q2, Ex_6 Q5, Lecture 5/9 | ✅ Shipped — `pages/17_Hedging_Payoff_Builder.py`: futures + put/call payoff diagrams, expected-value/risk comparison | Done |
| ~~PTDF / network flow feasibility~~ | Ex_3 Q3 | ✅ Shipped — `pages/18_PTDF_Network_Trainer.py`: general N-bus PTDF solver, defaulted to and verified against Ex_3's exact 3-node network | Done |
| ~~Double marginalisation (gas)~~ | Lecture 11 (Gas Markets) | ✅ Shipped — `pages/16_Gas_Double_Marginalisation.py`: two-stage monopoly importer/pipeline game, Nash vs. cooperative outcome compared | Done |

## Development roadmap, year one (Q1-Q4) — complete

Each quarter closed a gap identified above, in the order a beginner actually hits them.
All four are done; the plan for the next twelve months follows in the section after this.

**Q1 · Foundations — fix the on-ramp**

- ✅ ~~Resolve the Study Guide reference~~ — wired in as `pages/0_Study_Guide.py`, first
  in the nav
- ✅ ~~Cover the 4 dead-end topics~~ — Introduction, Energy Balances, Gas Markets and The
  Future all now resolve to a real Study Guide section
- ✅ ~~Tariff design still has no home~~ — shipped as `pages/13_Tariff_Design.py`
- Roll `graded_check()` out to the LCOE and Congestion pages' own "try this" boxes — still
  open, low priority (nice-to-have consistency, not a content gap)

**Q2 · New simulators I — fill the biggest content gaps**

- ✅ ~~Screening-curve / generation-mix tool~~ — shipped as `pages/11_Screening_Curves.py`
- ✅ ~~Cournot duopoly simulator~~ — shipped as `pages/12_Cournot_Duopoly.py`
- ~~Multi-period storage dispatch page~~ — dropped, already covered by the Multi-Zone
  Simulator's Example 6
- ✅ ~~Renewables support-scheme comparator~~ — shipped as `pages/14_Renewables_Support.py`
  (FIT vs. premium vs. CfD vs. green certificates; auction framed as how the strike price
  itself gets set, not a fifth payment formula)

**Q3 · New simulators II — the harder mechanics**

- ✅ ~~Generalised N-generator KKT / shadow-price solver~~ — shipped in
  `pages/9_Transmission_Shadow_Prices.py`
- ✅ ~~Hedging & options payoff builder~~ — shipped as `pages/17_Hedging_Payoff_Builder.py`
- ✅ ~~PTDF network-flow trainer~~ — shipped as `pages/18_PTDF_Network_Trainer.py`
- ✅ ~~Carbon market simulator~~ — shipped as `pages/15_Carbon_Market_Simulator.py`
  (Pigouvian tax + cap-and-trade, own page instead of a single slider)
- ✅ ~~Double marginalisation (gas)~~ — shipped as
  `pages/16_Gas_Double_Marginalisation.py` (added to this quarter's scope once
  in-progress; wasn't in the original Q3 list but fits the same "harder mechanics" theme
  and was one of the six remaining `Ex_1`-`Ex_6` topics)

**Q4 · Retention & polish — make it stick across sessions** *(complete as of 2026-08-28)*

- ✅ ~~Persist quiz/practice/game progress across restarts~~ — shipped as
  `data/progress_store.py` (local file, not an account system — see "Shipped so far")
- ✅ ~~Mobile pass on multi-column layouts~~ — verified with real mobile-viewport
  screenshots, not just `AppTest`; found and fixed two genuine layout bugs (tab-label
  truncation, a chart legend overlapping Plotly's toolbar) plus a broad
  `use_container_width` → `width=` migration
- ✅ ~~Instructor mode: assign a problem set, see common wrong answers across a class~~ —
  shipped as `pages/19_Instructor_Mode.py` (export/upload, not a shared account)
- ✅ ~~Full-course capstone: one long-form review mixing every simulator's numbers into a
  single case study~~ — shipped as `pages/20_Capstone_Case_Study.py`

## Development roadmap, year two (Q5-Q8)

Q1-Q4 closed the content gaps: every lecture topic with numbers in it now has a page, and
every page has a verified worked example. The next year is about a different problem. The
app is now 22 pages and about 8,000 lines with, until this quarter, no automated tests and no
way for anyone but its author to know whether a change broke a number. Year two makes the
lab **durable** (it stays correct as it grows), **gradeable** (an instructor can actually
run a course on it) and **portable** (it works on data other than the examples it ships
with), in that order, because each depends on the one before it.

**Working rules carried over from year one.** These are constraints on every item below,
not aspirations: no login, no server, no external API or network call at runtime; every
number on a page either derives from a source the README credits or is explicitly labelled
as this app's own model; one `st.latex()` per formula with a plain-language symbol legend
underneath; every new page cross-links to the pages either side of it in the learning
order; nothing ships without its worked example pinned in `tests/`.

**Q5 · Close the last content gap, and make correctness durable** *(in progress)*

- ✅ ~~Energy Balances page~~ — shipped as `pages/1_Energy_Balances.py`, so all 13 lecture
  topics that have numbers to interact with now have a page
- ✅ ~~Roll `graded_check()` out to LCOE and Congestion~~ — the last Q1 carryover, closed
- ✅ ~~Automated test suite~~ — `tests/test_lab.py`, 37 tests pinning every reproduced
  worked example, run with `python -m pytest`
- ✅ ~~Quiz bank grown to cover the new page~~ — 62 → 66 questions
- ⬜ **Merit Order's soft on-ramp** — the one open complaint left from the original cold
  read. The app's flagship page still opens on three LaTeX formulas. Lead instead with the
  one-sentence idea and a single pre-set example, and put the formulas behind a "show the
  maths" toggle that is *on* by default for anyone who has already visited the page (the
  progress store already knows).
- ⬜ **A self-check on every simulator** — the perturbed-case pattern built this quarter for
  LCOE and Congestion generalises to Market Clearing, Screening Curves, Cournot, Carbon,
  Hedging, PTDF and Multi-Zone. Extract it into a `self_check()` helper in
  `data/ui_helpers.py` rather than copying the block eight times, and have it write results
  to a new `self_checks` key in the progress store (deliberately separate from
  `practice_problems`, whose "n/5 solved" shape is depended on by the landing page and
  Instructor Mode).

**Q6 · Assessment: make the lab something a course can be run on**

Instructor Mode currently proves the export/upload idea works, but an instructor re-picks
the assignment by hand every session and every student sees different randomised numbers,
so nothing is comparable across a class.

- ⬜ **Assignment codes.** A short shareable string encoding {which problems, which random
  seed, a label}. The instructor generates one, students paste it in, Practice Problems
  seeds its randomisation from it, and the export file carries it. Same numbers for the
  whole class, still no server. This is the roadmap's oldest unaddressed Instructor Mode
  limitation.
- ⬜ **Seeded, reproducible randomisation.** `controls()` in Practice Problems currently
  calls `np.random.default_rng()` with no seed, so "New numbers" can never be reproduced,
  which is what blocks grading. Thread a seed through it (the assignment code's, or an
  explicit one), and pin a seeded problem's expected answers in `tests/`.
- ⬜ **Aggregate self-checks in Instructor Mode**, once Q5 persists them: which simulator
  self-check does a class fail most, ranked like the quiz's weak spots already are.
- ⬜ **Exam mode**: a timed, fixed-length mix of quiz questions and practice parts producing
  one score and one exportable result, for use as an actual assessment rather than practice.

**Q7 · Beyond the worked example: real data and a second story**

Everything in the app is a small hand-built example, which is why it is comprehensible, and
also why a student can finish it without ever meeting a messy real dataset.

- ⬜ **A second capstone**, shaped differently from Syldavia: a real published national
  system's numbers (generation mix, demand, interconnection) carried through the same
  sections. The point is to test whether the "same numbers all the way through" pattern
  survives contact with data that wasn't designed to be tidy.
- ⬜ **Bring your own plant list.** A CSV upload on Merit Order and Screening Curves, with a
  documented schema and a shipped example file, so a student can stack their own country's
  fleet. Everything stays local: the file never leaves the browser session.
- ⬜ **A real load-duration curve** in `data/`, shipped as a small CSV, replacing the
  approximated curve the Screening Curves page currently generates, with the approximation
  kept as the default so the page still works as a teaching device.
- ⬜ **Resource Management is still the thinnest topic** (one Practice Problem on Hotelling's
  Rule, no page). It is the last "Partial" row in the table at the top of this document, and
  a Hotelling page with a live extraction-path chart would close it.

**Q8 · Correctness, access and distribution**

- ⬜ **The line-by-line source verification pass.** Proposed in the superseded 2026-08-28
  draft and never done: check every page's formulas, defaults and worked examples against
  the underlying `ee-25/*.tex` decks and `electricity_markets/Ex_*` solutions, page by
  page, rather than the per-page spot checks each item above records. **Blocked**: both
  source folders are gitignored and are not in the repository, so this needs a checkout
  with the course materials present. Everything else in Q8 can proceed without them.
- ⬜ **Run the tests on every push** (GitHub Actions, `python -m pytest`). A suite nobody
  runs decays; this is what makes Q5's work permanent rather than a snapshot.
- ⬜ **Accessibility pass**: the charts lean on red/green pairs (pass/fail verdicts, the
  congestion and MAC charts), which is the most common form of colour-blindness. Move to a
  colour-safe palette and stop encoding any verdict in colour alone.
- ⬜ **Distribution**: pin `requirements.txt` to tested versions and publish a deployed
  instance, so a student with no Python can use the lab from a link. Everything about the
  app already supports this: no login, no server-side state, nothing to configure.

**Definition of done for the year.** Every page carries a graded self-check; a class's
results are comparable because everyone got the same numbers; at least one page runs on
real published data; the test suite runs in CI on every push; and the source-verification
pass is either complete or explicitly recorded as blocked with the reason above.

## Open items — resolved 2026-08-28

- **Priority order inside Q2/Q3.** Settled as: Tariff Design (closes Q1) → Renewables
  support-scheme comparator (Q2) → N-generator KKT generalisation → Carbon market
  simulator → Gas double-marginalisation game → Hedging & options payoff builder → PTDF
  network-flow trainer. Rationale: finish the on-ramp first, then build outward from the
  grid/dispatch machinery already in the app (KKT reuses the existing Shadow Prices LP;
  PTDF is both the largest effort and the least novel-source-covered, so it goes last,
  informed by the payoff-chart and network-UI patterns built along the way).
- **Tariff design's home.** Settled as a **dedicated page** (`pages/13_Tariff_Design.py`),
  not bundled into Congestion Sandbox: retail tariff structure (cost recovery, ToU vs.
  flat vs. peak-demand charges, self-consumption/utility-death-spiral economics) is a
  distinct topic from wholesale transmission congestion, and this app already has
  precedent for a topic getting its own page without one of the Study Guide's 13 numbered
  sections (Screening Curves, Cournot Duopoly). Cross-linked from Congestion Sandbox and
  Merit Order rather than merged into either.

---

Electricity Markets Lab is built on lecture and exercise material by Prof. Tom Brown
(TU Berlin, with Philipp Glaum; FIAS, with Mirko Schäfer), CC BY 4.0 / CC BY-SA 4.0. This
report reflects the repository as of 27 Aug 2026.
