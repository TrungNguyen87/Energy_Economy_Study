import streamlit as st

from data import progress_store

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

progress = progress_store.load()
if progress:
    quiz, pp, game = progress.get("quiz", {}), progress.get("practice_problems", {}), progress.get("power_trader", {})
    with st.container(border=True):
        st.markdown("#### 💾 Welcome back")
        bits = []
        if quiz.get("attempts"):
            bits.append(f"**Quiz Challenge**: {quiz['attempts']} round(s), best streak "
                        f"{quiz.get('best_streak', 0)}, best score {quiz.get('best_pct', 0):.0f}%")
        if pp:
            n_solved = sum(1 for v in pp.values() if v["score"][0] == v["score"][1])
            bits.append(f"**Practice Problems**: {n_solved}/5 fully solved")
        if game.get("games_played"):
            bits.append(f"**Power Trader Game**: {game['games_played']} game(s), best profit "
                        f"{game.get('best_profit', 0):,.0f} €, beat the benchmark "
                        f"{game.get('times_beat_benchmark', 0)}×")
        for b in bits:
            st.markdown(f"- {b}")
        st.caption(
            "Saved locally to `.streamlit/progress.json` on this machine, not to any account "
            "or server: nothing here is shared with anyone else running this app elsewhere."
        )
        if st.button("🗑️ Reset my progress"):
            progress_store.reset()
            st.rerun()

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
st.page_link("pages/1_Energy_Balances.py", label="⚖️ Then get the units straight: Energy Balances", icon="⚖️")

col1, col2 = st.columns(2)

with col1:
    st.subheader("🧪 Simulators: build intuition")
    st.markdown(
        """
- **Energy Balances**: the vocabulary everything else assumes. Convert between PJ, TWh and
  Mtoe, turn a capacity into full-load hours, follow primary energy down the chain to the
  heat in a room, and see why "share of primary energy" depends on who is counting.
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
- **Tariff Design**: build a retail bill from energy, network and tax components, see why
  flat tariffs aren't cost-reflective, and watch the "utility death spiral" play out.
- **Renewables Support Schemes**: run one generator's output through a feed-in tariff,
  market premium, contract for difference and green certificates, and see how each one
  changes not just revenue but *incentives*.
- **Transmission Shadow Prices**: an N-generator KKT/shadow-price solver behind a shared
  line, with every Lagrange multiplier labelled live (generalises the course's 2-generator
  Pyomo/GLPK exercise).
- **Multi-Zone Market Simulator**: a real linear-programming market model (à la PyPSA)
  across up to three zones, with variable wind, storage, and price-sensitive demand.
- **Carbon Market Simulator**: set a Pigouvian carbon tax against a real marginal
  abatement cost curve, or run a cap-and-trade between two firms and watch the Coase
  theorem play out live.
- **Gas Double Marginalisation**: play a pipeline operator pricing gas to a monopolist
  importer, and see why two monopolies stacked in a supply chain are worse than one.
- **Hedging Payoff Builder**: build futures, put/call option and swap payoff diagrams for
  a generator or a consumer, then compare expected profit and risk across a price
  distribution.
- **PTDF Network Trainer**: a 3-node meshed network solved with real power-flow physics;
  propose a trade and check whether it's actually feasible line by line.
        """
    )

with col2:
    st.subheader("🎮 Play: learn by doing")
    st.markdown(
        """
- **Power Trader Game**: run a power plant portfolio for 10 rounds. Bid too high and
  you don't get dispatched; bid below cost and you lose money on every MWh. Beat the
  market.
- **Quiz Challenge**: 66 exam-style questions pulled straight from the course (15 per
  round), shuffled every run, with a streak counter and instant explanations.
- **Practice Problems**: 5 auto-graded exercises adapted from the course's exercise
  sheets (tax incidence, merit order, LCOE, congestion, Hotelling's Rule). Type your
  answer into each part, get instant right/wrong feedback, then hit **New numbers**
  for a fresh version once you've got it.
- **Capstone Case Study**: one continuous story, following a single fictional country
  through every stage of the course with the same numbers carried from section to
  section, three sliders driving the whole thing.
- **Instructor Mode**: students export a small results file, an instructor uploads
  however many they collect to see class-wide completion rates and the most commonly
  missed parts, no login or server required.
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
1. **Energy Balances** (units, capacity factors and the energy chain: every page after this
   one quotes prices per MWh, so it pays to know exactly what a MWh is)
2. **Merit Order Simulator** (the core mental model of an electricity market)
3. **Market Clearing Calculator** (the maths behind it: surplus, tax, subsidy)
4. **Elasticity Explorer** (why electricity behaves differently to other goods)
5. **LCOE & Investment Calculator** (how a generator decides whether to get built)
6. **Power Trader Game** (put it all together under pressure)
7. **Quiz Challenge** (check what stuck)
8. **Transmission Shadow Prices**, **Multi-Zone Market Simulator** and **PTDF Network
   Trainer** (once you're comfortable with the ideas, see them solved properly as linear
   programs and real network physics)
9. **Tariff Design**, **Renewables Support Schemes**, **Carbon Market Simulator**, **Gas
   Double Marginalisation** and **Hedging Payoff Builder** (the topics beyond the core
   supply-and-demand loop: retail pricing, subsidies, externalities, vertical market
   power, and risk)
10. **Capstone Case Study** (once every page above makes sense on its own, see them all
    pull together in one running example)

Have fun, and remember that in real electricity markets, the stakes are usually higher
than your score here, but the logic is exactly the same.
"""
)
