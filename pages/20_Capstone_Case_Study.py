import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Capstone Case Study", page_icon="🎓", layout="wide")

st.title("🎓 Capstone: Running Syldavia's Power System")

st.markdown(
    """
Every other page in this app takes one idea and lets you break it in isolation. This page
does the opposite: **one continuous story**, following a single fictional country
(Syldavia, borrowed from the course's own Feed-In Tariff exercise) through every stage of
the course, with the *same* numbers carried from section to section. Three sliders drive
the whole story; everything else is one thread. Each section ends with a link back to the
dedicated page where you can pull that thread on its own.
"""
)

st.divider()
st.subheader("The setting")
st.markdown(
    """
**Syldavia** is a small country with an old, coal-heavy power system, one gas plant that
depends entirely on imported fuel through a single foreign-owned pipeline, and a
transmission line to its larger neighbour, **Borduria**. The government wants to hit a
renewables target without blowing up electricity bills, so it's considering its first
big wind farm.
"""
)

FLEET = [
    ("Hydro (existing)", 200.0, 5.0, 0.0, "#0e7c86"),
    ("Coal", 800.0, 40.0, 0.85, "#44403c"),
    ("Gas CCGT (imported fuel)", 400.0, 55.0, 0.35, "#f97316"),
]

st.markdown("**Existing fleet**")
st.markdown(
    "| Plant | Capacity | Marginal cost | Emission intensity |\n|---|---|---|---|\n"
    + "\n".join(f"| {n} | {c:.0f} MW | €{m:.0f}/MWh | {e:.2f} tCO₂/MWh |" for n, c, m, e, _ in FLEET)
)

st.divider()
st.subheader("Three levers for the whole story")
c1, c2, c3 = st.columns(3)
with c1:
    demand = st.slider("Peak demand (MW)", 900, 1500, 1200, 25)
with c2:
    carbon_price = st.slider("Carbon price (€/tCO₂)", 0, 150, 80, 5)
with c3:
    wind_mw = st.slider("Proposed wind farm capacity (MW)", 0, 500, 300, 25)

st.divider()
st.subheader("1. Merit order: who sets Syldavia's price today?")

fleet = FLEET + [("New wind farm", wind_mw, 0.0, 0.0, "#22c55e")] if wind_mw > 0 else FLEET
rows = sorted(
    [(n, c, m + e * carbon_price, col) for n, c, m, e, col in fleet],
    key=lambda r: r[2],
)
cum = 0.0
marginal_plant, price_star = None, None
for name, cap, eff_cost, _ in rows:
    cum += cap
    if cum >= demand and marginal_plant is None:
        marginal_plant, price_star = name, eff_cost

fig = go.Figure()
cum = 0.0
for name, cap, eff_cost, col in rows:
    fig.add_shape(type="rect", x0=cum, x1=cum + cap, y0=0, y1=eff_cost, fillcolor=col, opacity=0.85,
                  line=dict(width=1, color="white"))
    fig.add_annotation(x=cum + cap / 2, y=eff_cost + 3, text=name, showarrow=False, font=dict(size=10))
    cum += cap
fig.add_vline(x=demand, line=dict(color="#2563eb", width=3, dash="dash"))
if price_star is not None:
    fig.add_hline(y=price_star, line=dict(color="#dc2626", width=2, dash="dot"))
total_capacity = sum(cap for _, cap, _, _ in rows)
max_cost = max((eff_cost for _, _, eff_cost, _ in rows), default=50.0)
# add_shape() rectangles don't auto-scale the axes (unlike a trace), so the range must be
# set explicitly or the chart renders as an empty 0-4 default: caught only by actually
# looking at a screenshot, not by any exception-based test.
fig.update_xaxes(title="Cumulative capacity (MW)", range=[0, max(total_capacity, demand) * 1.05])
fig.update_yaxes(title="Effective marginal cost (€/MWh)", range=[0, max_cost * 1.2])
fig.update_layout(height=340, margin=dict(t=20), showlegend=False)
st.plotly_chart(fig, width="stretch")

if marginal_plant:
    st.success(f"**Clearing price: €{price_star:.0f}/MWh**, set by **{marginal_plant}** "
               f"(demand {demand:.0f} MW, carbon price €{carbon_price}/t).")
else:
    st.error("Demand exceeds total capacity: load shedding. Syldavia needs more capacity, not just cheaper carbon.")

st.page_link("pages/1_Merit_Order_Simulator.py", label="→ Go deeper: Merit Order Simulator")

st.divider()
st.subheader("2. Should Syldavia build the wind farm? LCOE and NPV")

WIND_CAPEX_PER_KW, WIND_FOM_PER_KW, WIND_FLH, WIND_LIFETIME, WIND_WACC = 1300.0, 30.0, 2800.0, 25, 0.06
I0 = WIND_CAPEX_PER_KW * wind_mw * 1000
B = WIND_FOM_PER_KW * wind_mw * 1000
Q = WIND_FLH * wind_mw
pvf = (1 - (1 + WIND_WACC) ** (-WIND_LIFETIME)) / WIND_WACC if WIND_WACC else WIND_LIFETIME
lcoe = (I0 / pvf + B) / Q if Q > 0 else float("nan")
revenue_price = price_star if price_star is not None else 0.0
npv = -I0 + (revenue_price * Q - B) * pvf if Q > 0 else -I0

equation(
    r"LCOE = \frac{I_0/\text{PVF} + B}{Q} \qquad NPV = -I_0 + (p\cdot Q - B)\cdot \text{PVF}",
    {"I_0": "upfront capex (€).", "B": "annual fixed O&M (€/a).", "Q": "annual output (MWh/a).",
     "p": "the price the plant expects to realise (€/MWh); here, today's merit-order clearing price."},
)

if wind_mw == 0:
    st.info("Set the wind capacity slider above 0 MW to run the investment case.")
else:
    m1, m2, m3 = st.columns(3)
    m1.metric("LCOE", f"€{lcoe:.1f}/MWh")
    m2.metric("Assumed achieved price", f"€{revenue_price:.0f}/MWh")
    m3.metric("NPV over 25 years", f"€{npv/1e6:,.1f}M", "worth building ✅" if npv > 0 else "not worth it at this price ❌")
    st.caption(
        f"At today's merit-order price, LCOE {'beats' if lcoe < revenue_price else 'exceeds'} the "
        f"achieved price by €{abs(revenue_price - lcoe):.1f}/MWh. As more wind is built, it "
        "cannibalises its own price (the merit-order effect from section 1), which is exactly "
        "why a merchant wind farm's revenue case gets harder the more of it gets built."
    )

st.page_link("pages/3_LCOE_and_Investment.py", label="→ Go deeper: LCOE & Investment Calculator")
st.page_link("pages/11_Screening_Curves.py",
              label="→ Go deeper: where wind fits system-wide, not just for one plant: Screening Curves")

st.divider()
st.subheader("3. How should the wind farm actually get paid?")
st.markdown(
    f"""
Merchant revenue at €{revenue_price:.0f}/MWh is volatile: it falls exactly when more wind
is built (section 1), which is when the developer needs revenue most to repay its loan.
Syldavia's energy ministry is choosing between a **feed-in tariff**, a **market premium**,
and a **contract for difference**, each set near the plant's own LCOE of
€{lcoe:.0f}/MWh (if a capacity was chosen above) as the strike price, so the plant is
viable but not overpaid.
"""
)
st.page_link("pages/14_Renewables_Support.py", label="→ Go deeper: Renewables Support Schemes")

st.divider()
st.subheader("4. Carbon price: tax, or cap-and-trade?")
st.markdown(
    f"""
The €{carbon_price}/tCO₂ price from the slider above didn't just move section 1's chart:
it's a real policy choice with two implementations. A **Pigouvian tax** fixes that price
and lets Syldavia's actual emissions fall out of the mix of plants running; a
**cap-and-trade** scheme would instead fix the emissions volume and let the price be
discovered by trading, which could easily land above or below €{carbon_price}/t depending
on how tight the cap is set.
"""
)
st.page_link("pages/15_Carbon_Market_Simulator.py", label="→ Go deeper: Carbon Market Simulator")

st.divider()
st.subheader("5. The gas behind the CCGT plant: a double-marginalisation risk")
st.markdown(
    """
Syldavia's Gas CCGT plant depends entirely on gas imported through one pipeline, owned by
a foreign monopolist, and resold domestically by a single import company. Two monopolies
stacked on top of each other, exactly the course's double-marginalisation problem: each
one marking up independently leaves Syldavia's gas price **higher**, and the two
companies' **combined** profit **lower**, than if they simply agreed a transfer price.
This is exactly why the CCGT plant's marginal cost (€55/MWh above) already sits well above
its underlying fuel cost.
"""
)
st.page_link("pages/16_Gas_Double_Marginalisation.py", label="→ Go deeper: Gas Double Marginalisation")

st.divider()
st.subheader("6. Trading with Borduria: congestion at the border")

# Tie Syldavia's own local supply curve directly to section 1's actual clearing price,
# so this section carries forward the same number rather than introducing a new one:
# a1 is set so that, at half of today's demand served locally, price = today's clearing price.
a1_base = price_star if price_star is not None else 60.0
b1 = 0.03
a1 = a1_base - b1 * demand * 0.5
a2, b2 = a1_base + 25.0, 0.02   # Borduria: a fixed premium over Syldavia's own price today

K = st.slider("Syldavia ↔ Borduria interconnector capacity (MW)", 0, 800, 300, 25)
total_d = demand
Q1_inf = np.clip((a2 - a1 + b2 * total_d) / (b1 + b2), 0, total_d)
F_inf = Q1_inf - total_d * 0.5  # Syldavia normally covers half its own demand locally, absent trade
if abs(F_inf) <= K:
    rent = 0.0
    note = "unconstrained: prices converge, no congestion rent."
else:
    F_K = np.sign(F_inf) * K
    p1_K = a1 + b1 * (total_d * 0.5 + F_K)
    p2_K = a2 - b2 * F_K
    rent = abs(p1_K - p2_K) * abs(F_K)
    note = f"binding: the line earns a congestion rent of €{rent:,.0f}/h."
st.markdown(
    f"Absent trade, Syldavia's own price today is €{a1_base:.0f}/MWh (from section 1); "
    f"Borduria's is assumed €{a2:.0f}/MWh. With this interconnector capacity, the border is **{note}**"
)
st.page_link("pages/5_Congestion_Sandbox.py", label="→ Go deeper: Two-Node Congestion Sandbox")
st.page_link("pages/9_Transmission_Shadow_Prices.py",
              label="→ Go deeper: what a shadow price actually is, N generators behind a line")
st.page_link("pages/18_PTDF_Network_Trainer.py",
              label="→ Go deeper: if Syldavia had a third neighbour, flows would split by the PTDF")

st.divider()
st.subheader("7. Hedging the wind farm's revenue")
st.markdown(
    f"""
Whatever support scheme Syldavia picks in section 3, the plant's owner still faces a
choice familiar from the trading lecture: sell merchant and ride the price, or lock in
€{lcoe:.0f}/MWh (roughly its own LCOE) with a future or a swap, giving up the upside of a
price spike in exchange for bankable, financeable revenue.
"""
)
st.page_link("pages/17_Hedging_Payoff_Builder.py", label="→ Go deeper: Hedging Payoff Builder")

st.divider()
st.subheader("8. What Syldavian households actually pay")
st.markdown(
    f"""
None of the above is what shows up on a household's bill. Today's wholesale price of
€{price_star if price_star else 0:.0f}/MWh is only the energy slice; network charges and
taxes/levies (largely independent of everything above) usually make up the majority of a
retail tariff, and whether that tariff is flat or time-varying decides who actually pays
for the peaks this whole case study has been about.
"""
)
st.page_link("pages/13_Tariff_Design.py", label="→ Go deeper: Tariff Design")

st.divider()
st.subheader("9. Prove you could actually run this")
st.markdown("Syldavia's grid touches every idea in the course. Test what stuck:")
l1, l2, l3 = st.columns(3)
with l1:
    st.page_link("pages/6_Power_Trader_Game.py", label="🎮 Power Trader Game")
with l2:
    st.page_link("pages/7_Quiz_Challenge.py", label="❓ Quiz Challenge")
with l3:
    st.page_link("pages/8_Practice_Problems.py", label="📝 Practice Problems")

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Drag wind capacity up and watch sections 1 and 2 fight each other.** More wind pushes
  the clearing price down (merit-order effect), which makes the wind farm's *own* merchant
  revenue case in section 2 *worse*, exactly the tension real energy ministries face when
  scaling up renewables: success at the system level erodes the next project's economics,
  which is precisely why support schemes (section 3) exist at all.
- **Push the carbon price to 150 while wind is at 0.** Coal's effective cost climbs past
  gas, re-ordering the stack, exactly the CO₂-switch mechanic from the Merit Order page,
  but now it's also visibly the thing making the wind investment case in section 2 better
  without building any more wind.
- **This page recomputes everything from three sliders and one interconnector slider.**
  Every number is a real formula from elsewhere in this app, not scripted narrative text:
  change an input and the whole story updates in front of you.
        """
    )

st.caption(
    "Syldavia and its Feed-In Tariff are borrowed from the course's own 3rd Exercise Sheet "
    "(T. Brown & M. Schäfer, 2016); Borduria is a nod to the same fictional-Balkans "
    "tradition (Hergé's Tintin). Every number on this page is computed live from the "
    "sliders above, using the same formulas as the dedicated pages it links to."
)
