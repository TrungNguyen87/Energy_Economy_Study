# ⚡ Electricity Markets Lab

An interactive Streamlit companion to an Electricity Markets / Energy Economics course
(based on TU Berlin's Energy Economics lecture series). Turns the theory from the slides
into simulators you can drag, click and break, plus a couple of games to make the learning
stick.

Pair this app with the companion **Beginner's Study Guide** (delivered alongside this
repo) for the explanations, formulas and glossary behind every page.

## What's inside

**Simulators — build intuition**

- `1_📊_Merit_Order_Simulator.py` — stack generators by marginal cost, move demand and
  wind/solar output, and watch the clearing price form. Shows the merit-order effect.
- `2_💰_Market_Clearing_Calculator.py` — build linear supply & demand curves and solve for
  price, quantity, consumer/producer surplus, taxes, subsidies, price floors and ceilings.
- `3_📈_LCOE_and_Investment.py` — turn capex/opex assumptions into LCOE, NPV and IRR, the
  way a project investor would.
- `4_🎯_Elasticity_Explorer.py` — see why electricity demand is (mostly) inelastic and what
  that implies for pricing power and revenue.
- `5_🔌_Congestion_Sandbox.py` — connect two regional markets with a limited transmission
  line and watch congestion rent appear as capacity is squeezed.

**Play — learn by doing**

- `6_🎮_Power_Trader_Game.py` — run a 200 MW CCGT + 150 MW wind portfolio through 10 rounds
  of day-ahead bidding. Learn, by trial and error, why bidding your true marginal cost is
  the weakly dominant strategy in a uniform-price auction.
- `7_❓_Quiz_Challenge.py` — 55 exam-style multiple-choice questions across all 13 topics
  in the course, 15 per round, shuffled every playthrough, with a streak counter and
  instant explanations.
- `8_📝_Practice_Problems.py` — five fully worked exercises (tax incidence, merit order,
  LCOE, congestion, Hotelling's Rule) adapted from the course's problem sets, with hidden
  step-by-step solutions.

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

## Project structure

```
electricity-markets-lab/
├── app.py                              # landing page
├── pages/                              # one file per Streamlit page
├── data/
│   └── quiz_questions.py               # question bank for the Quiz Challenge
├── requirements.txt
└── .streamlit/config.toml              # theme
```

## Notes

- All simulators are self-contained and deterministic given their inputs, except the Power
  Trader Game and Quiz Challenge, which use randomness seeded per session/round so replays
  don't repeat exactly.
- No external data or API calls — everything runs offline once dependencies are installed.
