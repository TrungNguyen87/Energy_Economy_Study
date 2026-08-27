import streamlit as st

st.set_page_config(
    page_title="Electricity Markets Lab",
    page_icon="⚡",
    layout="wide",
)

st.title("⚡ Electricity Markets Lab")
st.caption(
    "An interactive companion to the Electricity Markets / Energy Economics course "
    "(based on TU Berlin's Energy Economics lecture series)."
)

st.markdown(
    """
Welcome! This little app turns the theory from the lecture slides into things you can
**drag, click and break**. Nobody understands merit order by reading about it: you
understand it by moving a demand curve and watching the price jump.

### How to use this lab

Use the sidebar (**›** at the top-left if it's collapsed) to jump between pages:
"""
)

st.page_link("pages/0_Study_Guide.py", label="📖 Start here: the Beginner's Study Guide", icon="📖")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🧪 Simulators: build intuition")
    st.markdown(
        """
- **Merit Order Simulator**: stack up generators by cost, move demand, watch the
  clearing price and the *merit order effect* of renewables.
- **Market Clearing Calculator**: build your own supply & demand curves and solve
  for price, volume, consumer/producer surplus, taxes and subsidies.
- **LCOE & Investment Calculator**: turn capex/opex into a levelised cost and an
  NPV/IRR verdict, the way an investor would.
- **Screening Curves & Generation Mix**: plot every technology's annual cost against
  utilisation, find where the cheapest choice switches, and read the optimal capacity
  mix off a system's load duration curve.
- **Elasticity Explorer**: see why electricity demand is (mostly) inelastic, and what
  that means for pricing power.
- **Cournot Duopoly**: two generators picking output instead of price, each aware their
  own quantity moves the market. See where the Nash equilibrium sits between competition
  and monopoly, and try (and fail) to beat it.
- **Two-Node Congestion Sandbox**: connect two markets with a limited transmission
  line and watch congestion rent appear.
- **Transmission Shadow Prices**: reproduces the course's Pyomo/GLPK programming
  exercise: two generators sharing a line, and what each constraint's shadow price means.
- **Multi-Zone Market Simulator**: a real linear-programming market model (à la PyPSA)
  across up to three zones, with variable wind, storage, and price-sensitive demand.
        """
    )

with col2:
    st.subheader("🎮 Play: learn by doing")
    st.markdown(
        """
- **Power Trader Game**: run a power plant portfolio for 10 rounds. Bid too high and
  you don't get dispatched; bid below cost and you lose money on every MWh. Beat the
  market.
- **Quiz Challenge**: 62 exam-style questions pulled straight from the course (15 per
  round), shuffled every run, with a streak counter and instant explanations.
- **Practice Problems**: 5 auto-graded exercises adapted from the course's exercise
  sheets (tax incidence, merit order, LCOE, congestion, Hotelling's Rule). Type your
  answer into each part, get instant right/wrong feedback, then hit **New numbers**
  for a fresh version once you've got it.
        """
    )

st.divider()

st.markdown(
    """
### Why this exists

The lecture covers a lot of ground: microeconomics, electricity market design, grids,
trading, finance, resource economics, gas, carbon markets. The single idea that ties
almost all of it together is the **supply and demand intersection**, so most pages let you
poke at exactly that, from a different angle each time.

If you're brand new to the material, a sensible order is:

0. **Study Guide** (read topics 01-04 at least: they're load-bearing for everything after)
1. **Merit Order Simulator** (the core mental model of an electricity market)
2. **Market Clearing Calculator** (the maths behind it: surplus, tax, subsidy)
3. **Elasticity Explorer** (why electricity behaves differently to other goods)
4. **LCOE & Investment Calculator** (how a generator decides whether to get built)
5. **Power Trader Game** (put it all together under pressure)
6. **Quiz Challenge** (check what stuck)
7. **Transmission Shadow Prices** and **Multi-Zone Market Simulator** (once you're
   comfortable with the ideas, see them solved properly as linear programs)

Have fun, and remember that in real electricity markets, the stakes are usually higher
than your score here, but the logic is exactly the same.
"""
)
