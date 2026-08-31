# ⚡ Electricity Markets Lab

An interactive Streamlit companion to an Electricity Markets / Energy Economics course
(based on TU Berlin's Energy Economics lecture series). Turns the theory from the slides
into simulators you can drag, click and break, plus a couple of games to make the learning
stick.

Pair this app with the companion **Beginner's Study Guide** (`pages/0_Study_Guide.py`,
backed by `assets/electricity_markets_primer.pdf`) for the explanations, formulas and
glossary behind every page.

## Sources & credits

The theory, worked examples and exam-style questions in this app are adapted from two
lecture series by **Prof. Tom Brown**:

- *Energy Economics*, Winter Semester 2025-6, with Philipp Glaum: Chair of Digital
  Transformation in Energy Systems, Institute of Energy Technology, TU Berlin. Graphics
  and text are © Tom Brown, 2021-25, licensed under
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) unless otherwise stated in the
  original slides.
- *Electricity Markets*, Summer Semester 2016, with Mirko Schäfer: Frankfurt Institute for
  Advanced Studies (FIAS). Graphics and text are © Tom Brown and Mirko Schäfer, 2016,
  licensed under
  [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) unless otherwise stated
  in the original slides. The `9_Transmission_Shadow_Prices.py` page reproduces this
  course's `em_course-Exercises_2.ipynb` Pyomo/GLPK programming exercise; the
  `18_PTDF_Network_Trainer.py` page reproduces the 3-node network, reactances, line
  capacities and worked PTDF matrix from this course's 3rd Exercise Sheet (Exercise 3).

The source lecture slides and exercise sheets themselves are **not redistributed in this
repository** (see `.gitignore`): this app reimplements the underlying models and questions
as original Streamlit code, it does not embed the original PDFs, LaTeX, or figures. The
one exception is `assets/electricity_markets_primer.pdf`, the Beginner's Study Guide: an
original companion document written for this app (not a copy of any lecture slide deck),
distributed alongside it. Anyone adapting this app further should keep attribution to the
original lecture series and respect the CC BY / CC BY-SA licence terms above.

The `10_Multi_Zone_Market_Simulator.py` page separately reproduces PyPSA's ["Simple
Electricity Market Examples"](https://docs.pypsa.org/stable/examples/simple-electricity-market-examples/),
credited again in that section below.

## What's inside

**Start here**

- `0_Study_Guide.py`: the Beginner's Study Guide, embedded and jumpable by topic, with a
  "where to practice each idea" grid linking every one of its 13 topics to the matching
  simulator (Introduction and The Future are scene-setting, with no numbers to interact
  with, and stay linked back to the guide itself; every other topic has a dedicated page).
- `1_Energy_Balances.py`: the units and quantities every later page assumes. An energy unit
  converter (J / Wh / toe / tce families), a capacity-factor and full-load-hours calculator
  benchmarked against typical technologies, a Sankey of the primary → final → useful energy
  chain, a heat-pump-versus-gas-boiler comparison of the primary energy behind one energy
  service, and the two rival conventions for booking renewable electricity into a primary
  energy balance (which differ by a factor of ≈2.6 on identical wind farms). Ends with a
  five-part self-check graded live against the numbers you set.

**Simulators: build intuition**

- `1_Merit_Order_Simulator.py`: stack generators by marginal cost, move demand and
  wind/solar output, and watch the clearing price form. Shows the merit-order effect.
- `2_Market_Clearing_Calculator.py`: build linear supply & demand curves and solve for
  price, quantity, consumer/producer surplus, taxes, subsidies, price floors and ceilings.
- `3_LCOE_and_Investment.py`: turn capex/opex assumptions into LCOE, NPV and IRR, the
  way a project investor would. Ends with a graded stress test: redo the appraisal for a
  project whose full-load hours fall 30% and whose hurdle rate rises 2 points, and see
  whether it still clears the bar.
- `11_Screening_Curves.py`: plot each technology's annual cost against full-load hours,
  find the utilisation levels where the cheapest choice switches, and read the optimal
  generation mix off an approximated system load duration curve.
- `4_Elasticity_Explorer.py`: see why electricity demand is (mostly) inelastic and what
  that implies for pricing power and revenue.
- `12_Cournot_Duopoly.py`: two generators choosing quantity, each aware their own output
  moves the price. Reaction-function chart, a "play firm 1" panel that proves you can't
  beat the Nash equilibrium, and a competition/Cournot/monopoly welfare comparison.
- `5_Congestion_Sandbox.py`: connect two regional markets with a limited transmission
  line and watch congestion rent appear as capacity is squeezed. Ends with a graded
  exercise (solve the same market with the interconnector derated to half its capacity)
  checked against a value computed live from whatever parameters are in the boxes.
- `13_Tariff_Design.py`: build a retail bill from wholesale energy, network charges and
  taxes/levies, see why a flat per-kWh tariff isn't cost-reflective against a peaky vs. a
  steady consumer, and watch the "utility death spiral" emerge as self-consumption rises.
- `14_Renewables_Support.py`: run one generator's hour-by-hour output through a feed-in
  tariff, a German-style market premium, a contract for difference and green certificates,
  and see how each scheme changes not just revenue but the incentive to chase high prices.
- `15_Carbon_Market_Simulator.py`: set a Pigouvian carbon tax against a real three-option
  marginal abatement cost curve, or run a cap-and-trade between two firms with different
  MAC curves and watch the Coase theorem hold regardless of the initial allocation.
- `16_Gas_Double_Marginalisation.py`: play a pipeline operator pricing gas to a
  monopolist importer; see why two independent monopolies stacked in a supply chain earn
  less, combined, than if they'd simply cooperated, and charge consumers more.
- `17_Hedging_Payoff_Builder.py`: build futures, put/call option and swap payoff diagrams
  for a generator or a consumer, then compare expected profit and risk (variance) across
  a set of price scenarios.

**Play: learn by doing**

- `6_Power_Trader_Game.py`: run a 200 MW CCGT + 150 MW wind portfolio through 10 rounds
  of day-ahead bidding. Learn, by trial and error, why bidding your true marginal cost is
  the weakly dominant strategy in a uniform-price auction.
- `7_Quiz_Challenge.py`: 66 exam-style multiple-choice questions across all 13 topics
  in the course, 15 per round, shuffled every playthrough, with a streak counter, instant
  explanations, and a ranked "what to study first" summary at the end.
- `8_Practice_Problems.py`: 5 auto-graded exercises adapted from the course's problem sets
  (tax incidence, merit order, LCOE, congestion, Hotelling's Rule). Each part has its own
  answer box, checked instantly against the correct value computed from the problem's
  current numbers; hit "New numbers" for a randomised replay, or expand the full worked
  solution any time.

**Solved as real optimisation problems**

- `9_Transmission_Shadow_Prices.py`: reproduces the course's `em_course-Exercises_2.ipynb`
  programming exercise (two generators sharing a transmission line, solved with Pyomo/GLPK
  in the original notebook) as an interactive linear program, generalised to any number of
  generators, with every constraint's KKT multiplier (shadow price) explained.
- `18_PTDF_Network_Trainer.py`: reproduces the FIAS course's 3rd Exercise Sheet (a 3-node
  meshed network with given reactances, line capacities and a worked Power Transfer
  Distribution Factor matrix): propose net injections at each bus and check line-by-line
  thermal feasibility from real power-flow physics, not just a simple two-node model.
- `10_Multi_Zone_Market_Simulator.py`: reproduces PyPSA's ["Simple Electricity Market
  Examples"](https://docs.pypsa.org/stable/examples/simple-electricity-market-examples/)
  (a 3-zone Southern African power pool model): merit order, transmission-constrained
  price separation, market splitting across a mesh network, price-sensitive industrial
  demand, variable wind over time, and storage arbitrage. Each with its own visualisation
  and every parameter editable. Solved live with `scipy.optimize.linprog`, no PyPSA or
  commercial-solver dependency required.

**Review & classroom**

- `20_Capstone_Case_Study.py`: one continuous story, following a single fictional
  country (Syldavia, borrowed from the course's own Feed-In Tariff exercise) through
  every stage of the course, with the same numbers carried from section to section.
  Three sliders drive the whole thing; every section links back to its own dedicated
  page to go deeper.
- `19_Instructor_Mode.py`: since the app has no login or server-side database, a
  "class view" works by export and upload instead of a shared account. Students export a
  small results file from the app's local save data; an instructor uploads however many
  they collect to see a roster, assignment completion rates, the most commonly missed
  parts on each Practice Problem, and class-wide quiz weak spots.

## Running it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL Streamlit prints (usually `http://localhost:8501`). Use the sidebar to
navigate between pages.

## Suggested learning order

0. **Study Guide**: read topics 01-04 at least, they're load-bearing for everything after
1. **Merit Order Simulator**: the core mental model of an electricity market
2. **Market Clearing Calculator**: the maths behind it, surplus, tax, subsidy
3. **Elasticity Explorer**: why electricity behaves differently to other goods
4. **LCOE & Investment Calculator**: how a generator decides whether to get built
5. **Congestion Sandbox**: what happens when markets aren't perfectly connected
6. **Practice Problems**: pen-and-paper reps on the numbers above
7. **Power Trader Game**: put it all together under pressure
8. **Quiz Challenge**: check what stuck
9. **Transmission Shadow Prices**, **Multi-Zone Market Simulator** and **PTDF Network
   Trainer**, once the intuition is solid, see the same ideas solved properly as linear
   programs and real network physics, with shadow prices, nodal pricing and feasibility
10. **Tariff Design**, **Renewables Support Schemes**, **Carbon Market Simulator**, **Gas
    Double Marginalisation** and **Hedging Payoff Builder**: the topics beyond the core
    supply-and-demand loop, retail pricing, subsidies, externalities, vertical market
    power, and risk management
11. **Capstone Case Study**: once every page above makes sense on its own, see them all
    pull together in one continuous, running example

## Project structure

```
electricity-markets-lab/
├── app.py                              # landing page
├── pages/                              # one file per Streamlit page
├── assets/
│   └── electricity_markets_primer.pdf  # the Beginner's Study Guide
├── data/
│   ├── quiz_questions.py               # question bank for the Quiz Challenge
│   ├── ui_helpers.py                   # shared equation rendering, grading + study-plan logic
│   ├── dispatch_engine.py              # small LP economic-dispatch engine (scipy-based)
│   └── progress_store.py               # local-file progress persistence (no login, no server)
├── tests/
│   └── test_lab.py                     # smoke tests + pinned worked-example regressions
├── CHANGELOG.md                        # running log of what's shipped, in progress, planned
├── ROADMAP.md                          # the development plan this changelog works from
├── requirements.txt
├── requirements-dev.txt                # adds pytest, for the test suite
└── .streamlit/config.toml              # theme
```

## Running the tests

```bash
pip install -r requirements-dev.txt
python -m pytest            # note: `python -m`, so the tests run against this
                            # environment's Streamlit rather than a system-wide pytest
```

`tests/test_lab.py` renders every page through Streamlit's own `AppTest` harness and pins
the worked examples this app reproduces from the course, so a refactor cannot silently
invalidate a "verified against the lecture" claim: Lecture 9's two-node congestion numbers,
the `Exercises_2` notebook's shadow prices, the FIAS exercise sheet's PTDF matrix, and each
page's graded self-check. It also checks the quiz bank's structure, that every quiz topic
resolves to a page that exists, and that every `st.page_link` target in the repo is real.

## Notes

- All simulators are self-contained and deterministic given their inputs, except the Power
  Trader Game and Quiz Challenge, which use randomness seeded per session/round so replays
  don't repeat exactly.
- **Progress persists across restarts**, but only locally: the Quiz Challenge, Practice
  Problems and Power Trader Game each save their results to `.streamlit/progress.json`
  (already gitignored) via `data/progress_store.py`. There's no login and no server-side
  database, by design: it's one save-game slot per machine, not a multi-user account
  system. The landing page shows a "Welcome back" summary when a save file exists, with a
  one-click reset.
- `dispatch_engine.py` builds a small linear program (buses, generators, loads, links,
  storage) and solves it with `scipy.optimize.linprog`; nodal prices come straight from the
  solver's dual values on each bus's power-balance constraint. It was validated by
  reproducing every published number from PyPSA's own example docs before being wired into
  the Multi-Zone Market Simulator page.
- `graded_check()` in `ui_helpers.py` returns which specific labelled parts a student got
  wrong, not just a correct/total count. Practice Problems' answer-box labels (e.g. "a)
  Q*") are stable across randomised replays, which is what makes Instructor Mode's
  "most commonly missed parts" view meaningful across many students' saved results.
- No external data or API calls: everything runs offline once dependencies are installed.
