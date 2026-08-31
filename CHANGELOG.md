# Changelog

All notable changes to the Electricity Markets Lab are recorded here. This file is the
first thing to read at the start of a working session: it is the running record of what
has been built, what is in progress, and what is planned next.

The format is loosely based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).
This project has no versioned releases; entries are grouped by date (`YYYY-MM-DD`).

## [Unreleased]

### Planned

The authoritative plan is **`ROADMAP.md`**. Q1-Q4 are complete and closed. Q5 is in
progress: its shipped items are recorded under 2026-08-31 below, and the two still open are
Merit Order's soft on-ramp (lead with the idea, formulas behind a toggle) and extending the
new perturbed-case self-check pattern to the remaining simulators behind a shared
`self_check()` helper. `ROADMAP.md` also now carries a full twelve-month plan for Q5-Q8
(durability, then assessment, then real data, then correctness & distribution).

### In progress

- _Nothing currently in progress._

## 2026-08-31

### Added

- **Energy Balances** (`pages/1_Energy_Balances.py`, Q5): the last course topic without an
  interactive page of its own, and the one a beginner needs first. An energy-unit converter
  across the joule, watt-hour, toe and tce families; a capacity-factor / full-load-hours
  calculator that works from either end (generation or CF) and benchmarks the result against
  nine technologies; a Sankey of the primary → final → useful energy chain with live
  transformation and end-use efficiencies; a heat-pump-versus-gas-boiler comparison of the
  primary energy behind one identical energy service, with the break-even COP derived as
  η_boiler/η_grid; and the two rival conventions for booking renewable electricity into a
  primary energy balance (physical energy content vs. partial substitution), which differ by
  a factor of ≈2.6 on physically identical wind farms. Ends with a five-part self-check
  graded live against the numbers currently set on the page.
  Numbered `1_` deliberately: Streamlit sorts pages by `(number, filename)`, so sharing the
  prefix with Merit Order puts Energy Balances ahead of it in the nav without renumbering
  the other twenty pages and rewriting every inbound `page_link`.
- **Graded self-checks on LCOE and Congestion Sandbox** (Q5, closing the last open Q1
  item). Both pages already display the answer they teach, so a Practice-Problems-style
  answer box would have graded nothing but reading comprehension. Each instead poses a
  perturbed case the page's own tables don't show, computed live from whatever is in the
  controls: LCOE re-runs the appraisal with full-load hours down 30% and the hurdle rate up
  2 points (which flips the default project from "build it" to "don't"), and Congestion
  re-solves the market with the interconnector derated to half its capacity, including
  whether the line still binds at all.
- **Test suite** (`tests/test_lab.py`, `conftest.py`, `requirements-dev.txt`, Q5): 37 tests,
  run with `python -m pytest`. Renders every page through Streamlit's `AppTest`; pins every
  worked example the app claims to reproduce (Lecture 9's two-node congestion numbers, the
  `Exercises_2` notebook's λ = €13/MWh and €14,500 profit, the FIAS exercise sheet's PTDF
  matrix, both new self-checks and the Energy Balances page's defaults); checks the quiz
  bank's structure and that every quiz topic resolves to a page that exists; covers
  `graded_check()`'s tolerance and wrong-label reporting and the progress store's round-trip
  and corrupt-file fallback; and walks every `st.page_link` target in the repo, which is the
  exact failure mode a page rename would otherwise cause.
- **Four new Energy Balances quiz questions** (62 → 66): a capacity-factor calculation, a
  chain-efficiency inversion, the heat-pump break-even COP, and why replacing coal with wind
  can *shrink* a country's measured primary energy.

### Changed

- `TOPIC_STUDY_MAP`'s "Energy Balances" entry now points at the new page instead of back at
  the Study Guide, so quiz remediation and the Study Guide's own "where to practice each
  idea" grid both route there. Introduction and The Future remain guide-only by design:
  they are scene-setting topics with nothing to compute.
- `app.py`: Energy Balances added to the simulator list, given its own "start here" link
  under the Study Guide, and inserted at position 1 in the suggested learning order (the
  rest renumbered). Quiz count updated 62 → 66.
- `README.md`: new "Running the tests" section, `tests/` and `requirements-dev.txt` in the
  project structure, Energy Balances documented under "Start here", and the LCOE and
  Congestion entries updated with their new graded exercises.

### Verified

- Both new self-checks were graded against hand-computed answers before shipping: the
  Congestion derated case (K = 200 MW → Q₁ = 700 MW, P₁ = 17 €/MWh, P₂ = 39 €/MWh, rent
  4400 €/h) and the LCOE stress case (Q = 70 MWh/a, PVF = 10.594, LCOE = 136.45 €/MWh,
  NPV = −34,446 €, verdict "don't build"). Both are now pinned in `tests/test_lab.py`.
- Energy Balances' own numbers checked by hand: 100 MW at 219 GWh/a → CF 25%, FLH 2190 h/a;
  a 40%/75% chain → 30% overall, 3.33 PJ of primary per PJ of useful; COP 3.5 on a
  45%-efficient grid against a 90% boiler → 43% primary-energy saving, break-even COP 2.00;
  250 TWh of renewables → 8.5% of primary energy under the physical-content convention
  versus 19.7% under partial substitution.
- All 22 pages plus the landing page render without exception under `AppTest`, which is now
  a test rather than a manual pass.

### Known limitations

- `AppTest` cannot run a page standalone if that page calls `st.page_link`: it raises
  `KeyError: 'url_pathname'` because the page registry only exists when the harness starts
  from `app.py`. This is a harness limitation, not an app bug (it predates this change and
  affects every page in the app). The test suite therefore always enters via `app.py` and
  `switch_page`, and says so in its module docstring.
- The exhaustive line-by-line verification of every page against the source `ee-25/*.tex`
  decks and `electricity_markets/Ex_*` solutions is still not done, and is now scheduled as
  Q8. It is blocked in this checkout: both folders are gitignored and are not present in the
  repository.

## 2026-08-28

### Added

- **Tariff Design** (`pages/13_Tariff_Design.py`, closes Q1): a retail-bill cost-stack
  builder, a flat-vs-time-of-use cross-subsidy comparison (steady vs. peaky consumer),
  and a numeric "utility death spiral" model (network charge per kWh rising as
  market-wide self-consumption grows). Cross-linked from Congestion Sandbox and Merit
  Order. No lecture formula existed for any of this (a qualitative/policy topic in the
  source deck); all three models are original, built to operationalise the lecture's
  stated principles (cost-reflectiveness, the death spiral).
- **Renewables Support Schemes** (`pages/14_Renewables_Support.py`, Q2): one generator's
  hour-by-hour output run through a feed-in tariff, German-style market premium, contract
  for difference and green certificates, using the lecture's own market-value formula.
  Surfaced that FIT and CfD revenue are numerically identical here (`K·G`), now called
  out explicitly as an operational-not-financial distinction rather than left unexplained.
  `TOPIC_STUDY_MAP`'s "Renewables Support" entry now points here instead of reusing the
  LCOE page's price field.
- **Carbon Market Simulator** (`pages/15_Carbon_Market_Simulator.py`, Q3): the lecture's
  own three-option marginal-abatement-cost worked example driven by a tax slider
  (verified: reproduces the lecture's own implied adoption thresholds at €10/100/200 per
  tCO₂ exactly), plus a two-firm cap-and-trade model whose total cost is verified
  invariant to the initial permit allocation split (the Coase theorem, live).
  `TOPIC_STUDY_MAP`'s "Carbon Markets" entry now points here.
- **Gas Double Marginalisation** (`pages/16_Gas_Double_Marginalisation.py`, Q3): the
  lecture's two-stage monopoly-importer/monopoly-pipeline game, a "play the producer"
  panel (mirroring Cournot's "play firm 1"), and a three-way welfare comparison (perfect
  competition / cooperative single monopoly / non-cooperative double marginalisation).
  `TOPIC_STUDY_MAP`'s "Gas Markets" entry now points here instead of the Study Guide.
- **Hedging Payoff Builder** (`pages/17_Hedging_Payoff_Builder.py`, Q3): futures and
  put/call option payoff diagrams for a generator or consumer position, built from the
  lecture's own P&L formulas, plus an expected-value/risk (variance) comparison across
  user-set price scenarios.
- **PTDF Network Trainer** (`pages/18_PTDF_Network_Trainer.py`, Q3): a general N-bus PTDF
  calculator (derived from line susceptances via the bus admittance matrix, not
  hard-coded), defaulted to and verified against the FIAS course's 3rd Exercise Sheet's
  exact 3-node network and its given PTDF matrix. Lets you set net injections per bus and
  checks every line's thermal feasibility live.

### Changed

- **Generalised Transmission Shadow Prices** (`pages/9_Transmission_Shadow_Prices.py`,
  Q3): the fixed 2-generator example is now an editable N-generator fleet table (`st.
  data_editor`), with a new explicit KKT-conditions section (stationarity, complementary
  slackness, μᵢ and λ labelled per generator, numerically checked). The original
  2-generator numbers stay as the default fleet, and the "verified against the notebook"
  box still passes unchanged (re-verified: q₁=300, q₂=700, profit=€14,500, λ=€13, μ₁=€5,
  μ₂=€0).
- Added cross-link `page_link`s between related pages: Congestion Sandbox → Tariff Design
  & PTDF Network Trainer; Merit Order → Carbon Market Simulator; LCOE → Renewables
  Support Schemes; Power Trader Game → Hedging Payoff Builder (this last one also backs a
  claim the page had been making — "futures don't distort real-time incentives" — that
  had no supporting page to link to before today).
- `README.md` and `app.py`: page list, suggested learning order, project structure and
  Sources & credits (added the FIAS 3rd Exercise Sheet, used by the PTDF page) updated
  for all six additions above.

### Verified

- All 19 pages (13 pre-existing + 6 new) smoke-tested via Streamlit's `AppTest` harness
  through the real multipage `app.py` entry point (individual-file `AppTest` runs
  understate `st.page_link` support outside that context and were not used as the final
  check). Every new page's core formulas were additionally checked against a hand
  computation or the source lecture/exercise's own worked answer before shipping (see
  the `ROADMAP.md` "Shipped so far" entries for the specific numbers each one reproduces).

### Added — Q4: progress persistence

- **`data/progress_store.py`**: a small local-file (`.streamlit/progress.json`, already
  gitignored) progress store — `load()`/`save_all()`/`get()`/`set_key()`/`reset()`. One
  save-game slot per machine; no login, no server-side database, consistent with the
  app's existing "no external API calls" design.
- **Quiz Challenge**: saves attempts, best streak, best score, and per-topic miss/seen
  counts pooled across every round ever played on this machine, on top of the existing
  per-round `study_plan()`. New `all_time_weak_spots()` in `data/ui_helpers.py` (shares
  its ranking logic with `study_plan()` via a new `_render_ranked_topics()` helper)
  renders the pooled view on the end screen; the sidebar shows the all-time line too.
- **Practice Problems**: `pp_score` now loads from the saved file instead of starting
  empty, so a returning session shows "you'd already solved N/5" and picks up exactly
  where it left off; every `report_score()` call re-saves.
- **Power Trader Game**: saves games played, best cumulative profit, best benchmark
  ratio, and times the truthful-bidding benchmark was beaten; shown in the sidebar and
  on the game-over screen.
- **Landing page (`app.py`)**: a "Welcome back" summary card (only shown once a save
  file exists) rolling up all three, plus a one-click "Reset my progress" button.

### Verified — Q4 persistence

- Full playthroughs scripted via `AppTest` for all three: a complete 15-question quiz
  round (twice, to confirm cross-round merging: attempts 1→2, best streak/score take the
  max, topic counts sum correctly); a Practice Problems "Check" click (confirmed the
  save file, the reload restore message, and the running score summary); a full
  10-round Power Trader game (confirmed `games_played`, `best_profit` and
  `times_beat_benchmark` all land correctly). Also confirmed the landing page's
  "Welcome back" card renders from a populated save file and its reset button empties it.

### Fixed — Q4: mobile pass

Verified with real Playwright screenshots at a 390×844 (iPhone-class) viewport across
the landing page and six representative pages, not just `AppTest` (which never renders
actual pixels, so it can't catch a layout or chart-rendering bug). Two genuine bugs
found and fixed this way, both invisible to any exception-based test:

- **Merit Order Simulator**: the equation-derivation `st.tabs()` labels ("① Weather →
  available capacity", etc.) were long enough to force horizontal tab-scrolling on a
  narrow screen, with only a small `›` arrow hinting more tabs existed. Shortened to
  "① Weather" / "② CO₂ price" / "③ Demand", with the fuller description moved into a
  `st.caption()` inside each tab body.
- **Multi-Zone Market Simulator and Transmission Shadow Prices**: both had a bar-chart
  legend positioned *above* the plot (`legend=dict(orientation="h", y>1)`), which shares
  that vertical band with Plotly's mode-bar toolbar; on a narrow viewport the two
  visibly overlapped into an unreadable jumble. Moved both to the below-plot position
  (`y<0`) already used by every other chart in the app.
- Also angled the x-axis tick labels (`tickangle`) on three bar charts with long
  category names (Renewables Support's scheme-revenue chart, Cournot's and Gas Double
  Marginalisation's market-structure comparisons), which were truncating to ellipses at
  390px width.
- Migrated all 59 occurrences of the soon-to-be-removed `use_container_width=True` to
  `width='stretch'` across every page: clears every deprecation warning in the app and
  is the officially recommended API going forward for responsive-width components.

### Added — Q4: Instructor Mode

- **`pages/19_Instructor_Mode.py`**: since the app has no login or server, a "class
  view" works by export and upload instead of a shared account. A "For students" tab
  packages whatever's in the local `progress_store` (quiz, practice problems, power
  trader) plus a typed name into a downloadable `.json`; a "For instructors" tab accepts
  multiple uploads, an optional subset of Practice Problems as "the assignment," and
  renders a roster, per-problem attempted/solved completion counts, a ranked
  "most commonly missed parts" list per assigned problem, and class-pooled quiz weak
  spots (reusing `TOPIC_STUDY_MAP`'s ranking approach).
- **`graded_check()`** in `data/ui_helpers.py` now also returns which labelled parts
  were wrong, not just a correct/total count (all 5 Practice Problems' call sites and
  `report_score()` updated to persist per-part `wrong` labels alongside the score). Part
  labels (e.g. "a) Q*") are stable across randomised replays, which is what makes
  cross-student "commonly missed parts" aggregation meaningful in Instructor Mode.
- Verified end-to-end via `AppTest`'s `file_uploader.upload()`: two synthetic student
  result files uploaded together produced the correct roster, correct per-problem
  attempted/solved counts, correctly ranked "most commonly missed parts" (confirmed a
  part missed by both students ranks above one missed by only one), and correctly
  pooled class-wide quiz topic misses. Also verified the malformed-file path (a
  non-JSON upload shows an error, no crash) and the download button's disabled-until-
  named-entered state.

### Added — Q4: Capstone Case Study

- **`pages/20_Capstone_Case_Study.py`**: one continuous story, following a single
  fictional country ("Syldavia," borrowed from the FIAS course's own Feed-In Tariff
  exercise) through merit order, LCOE/NPV for a new wind farm, its support-scheme
  choice, screening curves, the carbon-price policy debate, a gas-import
  double-marginalisation backdrop, cross-border congestion with a neighbour
  ("Borduria"), hedging the new plant's revenue, and the retail tariff a household
  actually pays, three sliders (demand, carbon price, wind capacity) driving numbers
  that carry forward through every section, each ending with a link back to its own
  dedicated page. Fixed a genuine, silent bug while screenshotting it: the merit-order
  chart's `add_shape()` rectangles don't auto-scale Plotly's axes the way a trace does,
  so without an explicit `range=`, the chart rendered as an empty 0-4 box despite the
  underlying numbers (shown correctly in the text below it) being right — caught only
  by looking at a real screenshot, not by any exception-based test. Also reworked the
  cross-border congestion section so its "no-trade" local price is derived directly
  from section 1's own computed clearing price rather than an unrelated fixed number,
  so the "same numbers carried through" claim in the intro actually holds.
- Verified with a full parameter sweep (demand × carbon price × wind capacity × line
  capacity, all at their range extremes) via `AppTest`, clean throughout, plus the
  mobile screenshot pass described above.

## 2026-08-27

### Added

- **Cournot Duopoly simulator** (`pages/12_Cournot_Duopoly.py`): two generators choosing
  quantity, reaction-function chart, a "play firm 1" panel, and a
  competition / Cournot / monopoly welfare comparison. Caught and fixed a real game-theory
  bug while screenshotting it: the first version let firm 2 dynamically best-respond to
  firm 1, which actually computes the **Stackelberg leader** quantity (peaking at 800 MW)
  rather than proving Nash-equilibrium optimality (533 MW). Fixed by holding firm 2 at its
  fixed simultaneous-equilibrium output; the Stackelberg distinction is now an explanatory
  aside instead of a silent error.
- **Beginner's Study Guide page** (`pages/0_Study_Guide.py`, first in the nav): embeds
  `assets/electricity_markets_primer.pdf`, rendered page-by-page via `pypdfium2` (Chrome's
  built-in PDF viewer doesn't activate inside Streamlit's sandboxed component iframe —
  confirmed standalone vs. inside Streamlit across headless and headed Chrome, hence
  images instead), jumpable by topic, with a "where to practice each idea" grid linking
  all 13 course topics to their matching simulator.
- **Screening Curves & Generation Mix** (`pages/11_Screening_Curves.py`): technology
  annual-cost curves against full-load hours, switch-over utilisation levels, and the
  optimal mix read off an approximated load duration curve. Cross-linked from the LCOE
  page. Caught and fixed a capacity-stacking bug: baseload capacity was floored at
  "minimum demand" instead of zero, undercounting total built capacity by 30 GW against an
  80 GW peak.
- `data/ui_helpers.py`: shared `TOPIC_STUDY_MAP`, `equation()` renderer, `graded_check()`
  and `study_plan()` helpers, so the Study Guide and Quiz remediation share one source of
  truth.

### Changed

- Rebuilt **Practice Problems** (`pages/8_Practice_Problems.py`): per-part answer boxes,
  instant grading against values computed from the problem's current numbers (not
  hardcoded), "New numbers" randomised replay, and expandable worked solutions. Verified
  with Streamlit's `AppTest` harness plus a headless-browser pass; grading math
  cross-checked by hand against the original solutions.
- Normalised line endings to CRLF across the repo.
- Cleared remaining en-dashes / dash punctuation from prose.

### Fixed

- README's "Sources & credits" section added: both lecture series, correct authors,
  institutions, and CC licences, with a note that source PDFs/LaTeX aren't redistributed.
- Landing page and README no longer claim Practice Problems content that was never built
  (Cournot, KKT, hedging). Quiz question count corrected: 55 → 62 (the bank had grown past
  the hardcoded copy).
- Quiz remediation for Introduction, Energy Balances, Gas Markets and The Future now links
  to the Study Guide instead of "review the lecture slides" (never shipped). Also fixed a
  pre-existing bug: `TOPIC_STUDY_MAP`'s study-priority ordering didn't match the course's
  actual sequence — Energy Balances (lecture 2) was ranked 10th of 12, so the quiz's "what
  to study first" list could recommend it dead last.

## 2026-08-25

### Changed

- Wired every displayed equation to its page's controls so formulas update live.
- Added worked solutions throughout.

## 2026-08-24

### Added

- Initial app: landing page plus Merit Order Simulator, Market Clearing Calculator,
  LCOE & Investment, Elasticity Explorer, Congestion Sandbox, Power Trader Game,
  Quiz Challenge.
- **Transmission Shadow Prices** (`pages/9_Transmission_Shadow_Prices.py`): the course's
  Pyomo/GLPK exercise reimplemented as an interactive LP.
- **Multi-Zone Market Simulator** (`pages/10_Multi_Zone_Market_Simulator.py`) plus
  `data/dispatch_engine.py`: a scipy `linprog` economic-dispatch engine reproducing
  PyPSA's "Simple Electricity Market Examples".

### Fixed

- Broken equation rendering (multiple `$$...$$` blocks in one `st.markdown` collapsing
  into a single formula); simulators made more interactive.
