# ⚡ Electricity Markets Lab

An interactive Streamlit companion to an Electricity Markets / Energy Economics course
(based on TU Berlin's Energy Economics lecture series). Turns the theory from the slides
into simulators you can drag, click and break, plus a couple of games to make the learning
stick.

Pair this app with the companion **Beginner's Study Guide** (delivered alongside this
repo) for the explanations, formulas and glossary behind every page.

## What's inside

**Simulators — build intuition**

- `1_Merit_Order_Simulator.py` — stack generators by marginal cost, move demand and
  wind/solar output, and watch the clearing price form. Shows the merit-order effect.
- `2_Market_Clearing_Calculator.py` — build linear supply & demand curves and solve for
  price, quantity, consumer/producer surplus, taxes, subsidies, price floors and ceilings.
- `3_LCOE_and_Investment.py` — turn capex/opex assumptions into LCOE, NPV and IRR, the
  way a project investor would.
- `4_Elasticity_Explorer.py` — see why electricity demand is (mostly) inelastic and what
  that implies for pricing power and revenue.
- `5_Congestion_Sandbox.py` — connect two regional markets with a limited transmission
  line and watch congestion rent appear as capacity is squeezed.

**Play — learn by doing**

- `6_Power_Trader_Game.py` — run a 200 MW CCGT + 150 MW wind portfolio through 10 rounds
  of day-ahead bidding. Learn, by trial and error, why bidding your true marginal cost is
  the weakly dominant strategy in a uniform-price auction.
- `7_Quiz_Challenge.py` — 55 exam-style multiple-choice questions across all 13 topics
  in the course, 15 per round, shuffled every playthrough, with a streak counter, instant
  explanations, and a ranked "what to study first" summary at the end.
- `8_Practice_Problems.py` — worked exercises adapted from the course's problem sets, with
  hidden step-by-step solutions.

**Solved as real optimisation problems**

- `9_Transmission_Shadow_Prices.py` — reproduces the course's `em_course-Exercises_2.ipynb`
  programming exercise (two generators sharing a transmission line, solved with Pyomo/GLPK
  in the original notebook) as an interactive linear program, with every constraint's
  shadow price explained.
- `10_Multi_Zone_Market_Simulator.py` — reproduces PyPSA's ["Simple Electricity Market
  Examples"](https://docs.pypsa.org/stable/examples/simple-electricity-market-examples/)
  (a 3-zone Southern African power pool model): merit order, transmission-constrained
  price separation, market splitting across a mesh network, price-sensitive industrial
  demand, variable wind over time, and storage arbitrage — each with its own visualisation
  and every parameter editable. Solved live with `scipy.optimize.linprog`, no PyPSA or
  commercial-solver dependency required.

## Running it locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

Then open the URL Streamlit prints (usually `http://localhost:8501`). Use the sidebar to
navigate between pages.

## Suggested learning order

1. **Merit Order Simulator** — the core mental model of an electricity market
2. **Market Clearing Calculator** — the maths behind it: surplus, tax, subsidy
3. **Elasticity Explorer** — why electricity behaves differently to other goods
4. **LCOE & Investment Calculator** — how a generator decides whether to get built
5. **Congestion Sandbox** — what happens when markets aren't perfectly connected
6. **Practice Problems** — pen-and-paper reps on the numbers above
7. **Power Trader Game** — put it all together under pressure
8. **Quiz Challenge** — check what stuck
9. **Transmission Shadow Prices** and **Multi-Zone Market Simulator** — once the intuition
   is solid, see the same ideas solved properly as linear programs, with real shadow
   prices and nodal pricing

## Project structure

```
electricity-markets-lab/
├── app.py                              # landing page
├── pages/                              # one file per Streamlit page
├── data/
│   ├── quiz_questions.py               # question bank for the Quiz Challenge
│   ├── ui_helpers.py                   # shared equation rendering + quiz study-plan logic
│   └── dispatch_engine.py              # small LP economic-dispatch engine (scipy-based)
├── requirements.txt
└── .streamlit/config.toml              # theme
```

## Notes

- All simulators are self-contained and deterministic given their inputs, except the Power
  Trader Game and Quiz Challenge, which use randomness seeded per session/round so replays
  don't repeat exactly.
- `dispatch_engine.py` builds a small linear program (buses, generators, loads, links,
  storage) and solves it with `scipy.optimize.linprog`; nodal prices come straight from the
  solver's dual values on each bus's power-balance constraint. It was validated by
  reproducing every published number from PyPSA's own example docs before being wired into
  the Multi-Zone Market Simulator page.
- No external data or API calls — everything runs offline once dependencies are installed.
