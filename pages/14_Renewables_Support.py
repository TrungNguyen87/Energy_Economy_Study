import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Renewables Support Schemes", page_icon="🌱", layout="wide")

st.title("🌱 Renewables Support Schemes")

st.markdown(
    """
Wind and solar have (near) zero marginal cost, so once built they'd happily run at any
market price above zero, including negative prices. That makes it hard for them to recover
their **capital** cost from the wholesale market alone, especially once enough of them are
built to depress the price in their own high-output hours (the "cannibalisation" effect).
Governments therefore layer a **support scheme** on top of the market price. This page
builds the same hour-by-hour market you've seen elsewhere in this app, then runs one
generator's output through four different support schemes to see how each one changes
both **how much** the generator earns and **what it's incentivised to do**.
"""
)

st.divider()
st.subheader("1. A day in the market: price and your plant's output")

equation(
    r"MV = \frac{\sum_t p_t\, g_t}{\sum_t g_t}",
    {
        "MV": "the reference generator's market value: its output-weighted average price.",
        "p_t": "the market price in hour $t$ (the 'duck curve': depressed at midday, spikes in the evening).",
        "g_t": "the reference technology's generation in hour $t$, used by the TSO to compute MV each month.",
    },
)
st.caption(
    "This is exactly how German TSOs calculate the monthly **market premium**: not from "
    "*your* plant's own output, but from a reference profile for the whole technology "
    "class. That gap between 'your plant' and 'the reference' is where the real strategy "
    "in this page lives."
)

p1, p2, p3 = st.columns(3)
with p1:
    base_price = st.slider("Base price (€/MWh)", 0.0, 100.0, 40.0, 5.0)
    evening_peak = st.slider("Evening peak height (€/MWh)", 0.0, 100.0, 45.0, 5.0)
with p2:
    midday_dip = st.slider("Midday solar-glut dip (€/MWh)", 0.0, 60.0, 35.0, 5.0)
    G_total = st.number_input("Your plant's total daily output (MWh)", value=100.0, step=10.0)
with p3:
    tilt = st.slider("Your plant's east-west tilt (0 = due south, 1 = fully east-west)", 0.0, 1.0, 0.0, 0.05,
                      help="Tilting panels east-west spreads output toward the morning/evening price "
                           "spikes instead of the midday trough, at the cost of some total energy in "
                           "reality (ignored here to isolate the timing effect).")

hours = np.arange(24)
price = base_price + evening_peak * np.exp(-((hours - 19) ** 2) / (2 * 2.0 ** 2)) \
    - midday_dip * np.exp(-((hours - 13) ** 2) / (2 * 3.0 ** 2))
price = np.clip(price, 2.0, None)

daylight = (hours >= 6) & (hours <= 18)
g_south_raw = np.clip(np.sin(np.pi * (hours - 6) / 12), 0, None)
g_ew_raw = (np.exp(-((hours - 8) ** 2) / (2 * 2.5 ** 2)) + np.exp(-((hours - 17) ** 2) / (2 * 2.5 ** 2))) * daylight

g_south = g_south_raw / g_south_raw.sum() * G_total          # the TSO's reference profile
g_ew = g_ew_raw / g_ew_raw.sum() * G_total                    # a fully east-west plant, same total energy
g_own = (1 - tilt) * g_south + tilt * g_ew                    # your plant: a blend of the two

MV_reference = float(np.sum(price * g_south) / G_total)
market_revenue_own = float(np.sum(price * g_own))
own_avg_price = market_revenue_own / G_total

fig_day = go.Figure()
fig_day.add_trace(go.Scatter(x=hours, y=price, mode="lines", name="Price (€/MWh)",
                              line=dict(color="#dc2626", width=3), yaxis="y2"))
fig_day.add_trace(go.Bar(x=hours, y=g_south, name="Reference (south-facing) output",
                          marker_color="#94a3b8", opacity=0.6))
fig_day.add_trace(go.Bar(x=hours, y=g_own, name="Your plant's output", marker_color="#16a34a", opacity=0.85))
fig_day.update_layout(
    height=380, margin=dict(t=20), barmode="overlay",
    xaxis_title="Hour of day",
    yaxis=dict(title="Generation (MWh)"),
    yaxis2=dict(title="Price (€/MWh)", overlaying="y", side="right"),
    legend=dict(orientation="h", y=-0.25),
)
st.plotly_chart(fig_day, width='stretch')

m1, m2 = st.columns(2)
m1.metric("Reference market value, MV", f"€{MV_reference:.1f}/MWh")
m2.metric("Your plant's own average price", f"€{own_avg_price:.1f}/MWh",
          f"{own_avg_price - MV_reference:+.1f} vs. reference")
st.caption(
    "Drag the tilt slider up: your plant's own average price climbs **above** the reference "
    "market value, because east-west orientation shifts output away from the midday glut "
    "and toward the evening price spike. Whether that gap is worth anything to you depends "
    "entirely on which support scheme you're under."
)

st.divider()
st.subheader("2. Four ways to get paid")

equation(
    r"\text{FIT: } R = K\cdot G \qquad "
    r"\text{Premium: } R = \sum_t p_t g_t + \max(0,\ K-MV)\cdot G \qquad "
    r"\text{CfD: } R = \sum_t\big[p_t g_t + (K-p_t)g_t\big] = K\cdot G \qquad "
    r"\text{Green cert.: } R = \sum_t p_t g_t + p_{GC}\cdot G",
    {
        "R": "the generator's total revenue over the day (€).",
        "K": "the strike price / feed-in tariff rate (€/MWh), typically set by a competitive auction.",
        "G": r"your plant's total output, $G=\sum_t g_t$ (MWh).",
        "MV": "the reference market value from section 1 (€/MWh); the premium is a **floor**, never negative.",
        "p_{GC}": "the tradeable green-certificate price (€/MWh), set by the market for a renewables quota.",
    },
)

s1, s2 = st.columns(2)
with s1:
    K_strike = st.number_input("Strike price / FIT rate, K (€/MWh)", value=float(round(MV_reference + 10)), step=5.0)
with s2:
    gc_price = st.number_input("Green certificate price (€/MWh)", value=15.0, step=5.0)

premium_topup = max(0.0, K_strike - MV_reference)
revenue = {
    "Market only (no support)": market_revenue_own,
    "Feed-in tariff (FIT)": K_strike * G_total,
    "Market premium (German-style floor)": market_revenue_own + premium_topup * G_total,
    "Contract for Difference (CfD)": K_strike * G_total,
    "Green certificates": market_revenue_own + gc_price * G_total,
}

fig_rev = go.Figure(go.Bar(
    x=list(revenue.keys()), y=list(revenue.values()),
    marker_color=["#94a3b8", "#2563eb", "#f59e0b", "#7c3aed", "#16a34a"],
    text=[f"€{v:,.0f}" for v in revenue.values()], textposition="outside",
))
fig_rev.update_layout(height=420, margin=dict(t=20, b=90), yaxis_title="Revenue over the day (€)",
                       xaxis=dict(tickangle=-30))
st.plotly_chart(fig_rev, width='stretch')

st.markdown(
    f"""
| Scheme | Revenue | Effective price (€/MWh) | Still exposed to *when* you generate? |
|---|---|---|---|
| Market only | €{revenue['Market only (no support)']:,.0f} | €{own_avg_price:.1f} | Fully |
| Feed-in tariff | €{revenue['Feed-in tariff (FIT)']:,.0f} | €{K_strike:.1f} | Not at all: never touches the market |
| Market premium | €{revenue['Market premium (German-style floor)']:,.0f} | €{revenue['Market premium (German-style floor)']/G_total:.1f} | Yes: top-up is fixed, so your own timing sets your revenue |
| CfD | €{revenue['Contract for Difference (CfD)']:,.0f} | €{K_strike:.1f} | Not at all: settled on your own output vs. your own price, hour by hour |
| Green certificates | €{revenue['Green certificates']:,.0f} | €{revenue['Green certificates']/G_total:.1f} | Fully: certificate price is a flat add-on |
"""
)

st.info(
    "**Notice FIT and CfD give exactly the same revenue here.** That's not a coincidence: "
    "both guarantee precisely *K* €/MWh for every MWh generated, so mathematically they're "
    "identical. The difference is entirely operational, not financial: a FIT generator "
    "**never sells into the wholesale market at all** (the offtaker, usually the grid "
    "operator, just pays the fixed rate); a CfD generator **still sells into the market at "
    "the real price** and separately settles a top-up-or-clawback swap on that same output. "
    "That's why CfDs (unlike most FITs) leave real-time dispatch signals intact and scale to "
    "markets where the state doesn't want to be the buyer of last resort."
)

st.caption(
    "Only the **market premium** and **green certificates** reward you for the tilt slider "
    "in section 1: both add a fixed top-up to your *actual* market revenue, so beating the "
    "reference (or just the average price) is extra profit that's yours to keep. Under a "
    "**FIT** or **CfD**, that same tilt earns you nothing extra: your revenue is pinned to "
    "$K\\cdot G$ either way. This is exactly the lecture's point about the German market "
    "premium: it's designed to nudge generators toward **market integration**, producing "
    "when the market wants power, not just whenever the wind blows.",
)

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Push the midday dip up and the evening peak up together** (a sharper duck curve, like a
  grid with lots of existing solar). The gap between "market only" revenue and the
  reference MV grows, and so does the payoff from tilting your own plant east-west.
- **Set the strike price K below the reference MV.** The market premium top-up drops to
  zero (it's a floor: `max(0, K-MV)`), so market-premium revenue collapses to plain market
  revenue, while FIT and CfD revenue fall only to `K·G`, which can still beat the market if
  K is set generously.
- **Auctions** (mentioned in the lecture, e.g. Germany's EEG 2017 rules for onshore
  wind/solar over 750 kW/150 kW) don't add a fifth payment formula: they're how **K itself**
  gets set, via competing bids, instead of being fixed administratively. A well-run auction
  should converge K toward each technology's true cost of capital.
- Compare this page's "market only" bar to the **LCOE & Investment Calculator**: that page's
  "expected achieved price / FIT" field is exactly this page's *K*, just without the
  hour-by-hour market detail. Come back here once you want to see *why* a flat number there
  might over- or under-state what a real plant would actually collect.
        """
    )

st.caption(
    "Source: TU Berlin Energy Economics, Lecture 8 (Renewables Support). Market-value "
    "formula, FIT-vs-premium mechanics and the auction/quota framing are taken directly "
    "from the lecture; the hour-by-hour price and generation shapes are an illustrative "
    "model built for this page, not lecture data."
)
