import streamlit as st

st.set_page_config(page_title="Practice Problems", page_icon="📝", layout="wide")

st.title("📝 Practice Problems")

st.markdown(
    """
Worked exercises adapted from the course's problem sets. Try each one on paper (or in your
head) before expanding the solution: the point is to struggle a little first. These
complement the interactive simulators: work through the numbers here, then go verify your
intuition on the matching simulator page.
"""
)

# ---------------------------------------------------------------------------------------
st.header("1. Market clearing with a per-unit tax")
st.markdown(
    r"""
Demand and supply for a regional power market are given by:

$$p_D(Q) = 28 - 4Q \qquad p_S(Q) = 1 + 5Q$$

The government introduces a **per-unit tax of t = 9 €/MWh**, collected from producers.

**a)** Find the free-market equilibrium (no tax): price, quantity, consumer surplus (CS),
producer surplus (PS).

**b)** Find the new equilibrium quantity, the price consumers pay, and the price producers
keep, once the tax is introduced.

**c)** Compute the government's tax revenue and the deadweight loss (DWL) from the tax.
"""
)
with st.expander("💡 Show solution"):
    st.markdown(
        r"""
**a) Free market:** set $p_D(Q) = p_S(Q)$: $28 - 4Q = 1 + 5Q \Rightarrow Q^* = 3$,
$p^* = 16$. $CS = 0.5 \cdot 4 \cdot 3^2 = 18$. $PS = 0.5 \cdot 5 \cdot 3^2 = 22.5$.

**b) With the tax:** the tax drives a wedge between what consumers pay and what producers
keep: consumers still face $p_D(Q)$, but producers only keep $p_D(Q) - t$, so the new
equilibrium solves $p_D(Q) = p_S(Q) + t$:
$28 - 4Q = 1 + 5Q + 9 \Rightarrow 18 = 9Q \Rightarrow Q_t = 2$.
Consumer price $p_c = 28 - 4(2) = 20$. Producer price $p_p = p_c - t = 11$
(check: $1 + 5(2) = 11$ ✓).

**c)** Tax revenue $= t \cdot Q_t = 9 \times 2 = 18$. New $CS = 0.5\cdot4\cdot2^2=8$,
new $PS = 0.5\cdot5\cdot2^2=10$. Total welfare with tax $= CS+PS+\text{Revenue} = 36$,
versus $CS+PS=40.5$ without. **DWL $= 40.5 - 36 = 4.5$.**

Go reproduce this exactly on the **Market Clearing Calculator** page (it's the built-in
"Try this" example there), set $a_D=28, b_D=4, a_S=1, b_S=5$, policy = per-unit tax,
amount = 9.
"""
    )

# ---------------------------------------------------------------------------------------
st.header("2. Merit order and the renewables effect")
st.markdown(
    r"""
A system has the following plants available, in order of marginal cost:

| Plant | Capacity (GW) | Marginal cost (€/MWh) |
|---|---|---|
| Wind | 10 | 0 |
| Nuclear | 8 | 15 |
| Lignite | 12 | 25 |
| Hard Coal | 10 | 45 |
| Gas CCGT | 15 | 65 |

**a)** System demand is 30 GW. What is the clearing price, and which plant is marginal?

**b)** Now wind output rises to 18 GW (more capacity, or a windier day: same idea) while
demand stays at 30 GW. What happens to the clearing price? This is the **merit order
effect**.
"""
)
with st.expander("💡 Show solution"):
    st.markdown(
        """
**a)** Stack in order: Wind (0 to 10 GW), Nuclear (10 to 18 GW), Lignite (18 to 30 GW): cumulative
capacity reaches exactly 30 GW at the top of Lignite. The marginal plant is **Lignite**,
clearing price **25 €/MWh**.

**b)** With 18 GW of wind: Wind (0 to 18), Nuclear (18 to 26), and only 4 GW of Lignite needed
(26 to 30 GW) to meet demand. The marginal plant is still **Lignite**, so the price is still
**25 €/MWh** in this case, but if wind had risen further (say to 23 GW), Nuclear would
become marginal at **15 €/MWh**. This is the merit order effect: cheap renewables push
expensive fossil plants **down and off** the stack, lowering the clearing price, even
though renewables themselves bid at zero.

Try both scenarios on the **Merit Order Simulator** page directly.
"""
    )

# ---------------------------------------------------------------------------------------
st.header("3. LCOE and the investment decision")
st.markdown(
    r"""
A 100 MW onshore wind farm costs **1,240 €/kW** to build, has fixed O&M of **35 €/kW/a**,
zero marginal cost, a 25-year lifetime, and runs at **2,600 full load hours/year**. The
investor's hurdle rate is **6%**.

**a)** Compute the annual energy production, the Present Value Factor, and the LCOE.

**b)** If the investor can secure a fixed price of **65 €/MWh** for the whole lifetime
(e.g. via a PPA), is the project worth building?
"""
)
with st.expander("💡 Show solution"):
    st.markdown(
        r"""
**a)** $I_0 = 1240 \times 100{,}000 = 124{,}000{,}000$ €. $B = 35 \times 100{,}000 =
3{,}500{,}000$ €/a. $Q = 2600 \times 100 = 260{,}000$ MWh/a.
$PVF(6\%,25) = \frac{1-(1.06)^{-25}}{0.06} \approx 12.78$.
Annuity factor $a = 1/12.78 \approx 0.0783$.
$LCOE = \frac{124{,}000{,}000 \times 0.0783 + 3{,}500{,}000}{260{,}000} + 0
\approx \frac{9{,}709{,}000+3{,}500{,}000}{260{,}000} \approx 50.8$ €/MWh.

**b)** At a guaranteed 65 €/MWh, revenue clearly exceeds LCOE of ≈51 €/MWh, so **NPV is
positive**: worth building. Plug the same numbers into the **LCOE & Investment
Calculator** page to check the exact NPV and IRR.
"""
    )

# ---------------------------------------------------------------------------------------
st.header("4. Two-node congestion")
st.markdown(
    r"""
Two regions are connected by a transmission line. Region 1: $P_1(Q_1)=10+0.01Q_1$,
demand $Q_1^B = 500$ MW. Region 2: $P_2(Q_2)=13+0.02Q_2$, demand $Q_2^B=1500$ MW.

**a)** If the line has **zero capacity**, find each region's price.

**b)** If the line has **infinite capacity**, find the common price and the flow.

**c)** If the line capacity is capped at **K = 400 MW**, find the flow, both prices, and
the congestion rent earned by the transmission owner.
"""
)
with st.expander("💡 Show solution"):
    st.markdown(
        """
**a)** No trade possible: $Q_1=500 \\Rightarrow P_1 = 10+0.01(500)=15$ €/MWh.
$Q_2=1500 \\Rightarrow P_2 = 13+0.02(1500)=43$ €/MWh. Region 2 is far more expensive: there's a strong incentive to trade.

**b)** Equalise prices with total demand 2000 MW fixed: solving
$10+0.01Q_1 = 13+0.02(2000-Q_1)$ gives $Q_1\\approx1433$, $Q_2\\approx567$,
common price $\\approx24.33$ €/MWh, flow from 1→2 $\\approx933$ MW.

**c)** The unconstrained flow (933 MW) exceeds K=400 MW, so the line is congested:
flow is capped at exactly 400 MW. $Q_1 = 500+400=900 \\Rightarrow P_1=19$ €/MWh.
$Q_2 = 1500-400=1100 \\Rightarrow P_2=35$ €/MWh. **Congestion rent** $=(35-19)\\times400=
6{,}400$ €/h, collected by whoever owns transmission rights on the interconnector.

Reproduce all three cases on the **Congestion Sandbox** page: its defaults are exactly
these numbers.
"""
    )

# ---------------------------------------------------------------------------------------
st.header("5. Hotelling's Rule for an exhaustible resource")
st.markdown(
    r"""
A gas field has extraction cost of **0 €/MWh** (for simplicity) and the resource owner
can choose when to sell each unit. The discount rate is **5%**. Today's price is
**20 €/MWh**.

**a)** According to Hotelling's Rule, what price should the resource command in 10 years,
assuming the owner is indifferent between extracting now versus later?

**b)** What does this imply about the *scarcity rent* over time, and why does a resource
owner never want price to grow faster or slower than the discount rate?
"""
)
with st.expander("💡 Show solution"):
    st.markdown(
        r"""
**a)** Hotelling's Rule says the price of an exhaustible resource (net of extraction cost,
i.e. the **scarcity rent**) must grow at exactly the discount rate for the owner to be
indifferent about *when* to extract: $p_t = p_0 (1+r)^t$.
$p_{10} = 20 \times (1.05)^{10} \approx 20 \times 1.629 \approx 32.6$ €/MWh.

**b)** If price grew **faster** than r%, every owner would want to wait (hold reserves in
the ground, since the resource appreciates faster than money in the bank). Supply today
would dry up, pushing today's price up until the growth rate falls back to r%. If price
grew **slower** than r%, everyone would extract and sell immediately, crashing today's
price. Only growth at exactly r% is an equilibrium. This is why scarcity rent is often
called the "user cost" of extraction: it's the opportunity cost of not saving the resource
for later.
"""
    )

st.divider()
st.caption(
    "These problems are adapted from the course's exercise sheets (market clearing/tax "
    "incidence, merit order, LCOE, congestion, and resource economics): see the Beginner's "
    "Study Guide for the underlying theory behind each one."
)
