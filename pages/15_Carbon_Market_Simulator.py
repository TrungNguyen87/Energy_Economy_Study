import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Carbon Market Simulator", page_icon="🌍", layout="wide")

st.title("🌍 Carbon Markets: Pigouvian Tax vs. Cap-and-Trade")

st.markdown(
    """
CO₂ emissions are a **negative externality**: the firm that emits doesn't pay the cost
climate damage imposes on everyone else, so left alone it emits more than is socially
optimal. There are two classic ways for a government to make firms internalise that cost:
tax the emissions directly (a **Pigouvian tax**), or cap the total volume and let firms
trade permits for it (**cap-and-trade**). This page runs both against the same numbers so
you can see exactly how they differ and where they agree.
"""
)

st.divider()
st.subheader("1. A firm decides how much to abate: the Pigouvian tax")

equation(
    r"\max_{Em}\ \Pi(Em) - \lambda\cdot Em \qquad\Rightarrow\qquad \frac{d\Pi}{dEm} = \lambda \ \Leftrightarrow\ MAC(Em) = \lambda",
    {
        "Em": "the firm's emissions (tCO₂/a). What it's choosing, by choosing how much to abate.",
        r"\lambda": "the carbon tax (€/tCO₂), set by government.",
        "MAC(Em)": "marginal abatement cost: what it costs the firm to cut the next tonne, given how much it's already cut.",
    },
)
st.caption(
    "A profit-maximising firm abates until the cost of cutting the next tonne exactly "
    "equals the tax: cheaper cuts than that happen, more expensive ones don't."
)

st.markdown(
    "**The lecture's own worked example.** A firm emits 100,000 tCO₂/a: 50,000 from a coal "
    "furnace (100 GWh_th/a of coal at €10/MWh_th) and 50,000 from a coal generator "
    "(50 GWh_el/a). It has three abatement options:"
)
st.markdown(
    """
| Option | Abatement | Net annual cost | MAC (€/tCO₂) |
|---|---|---|---|
| Insulate the furnace (uses 20 GWh_th/a less coal) | 10,000 t | €50,000 − €200,000 = **−€150,000** (a saving!) | **−15** |
| Replace the coal generator with solar+battery | 50,000 t | €3.0M − €2.0M = **+€1.0M** | **20** |
| Switch the furnace's remaining 80 GWh_th/a to green H₂ | 40,000 t | €7.2M − €0.8M = **+€6.4M** | **160** |
"""
)

lam = st.slider("Carbon tax λ (€/tCO₂)", -20, 200, 30, 5)

options = [
    ("Insulate furnace", 10_000, -15.0, -150_000.0),
    ("Solar+battery for generator", 50_000, 20.0, 1_000_000.0),
    ("Green H₂ for furnace", 40_000, 160.0, 6_400_000.0),
]
BASELINE_EM = 100_000

adopted = [o for o in options if o[2] <= lam]
abated = sum(o[1] for o in adopted)
abatement_cost = sum(o[3] for o in adopted)
remaining_em = BASELINE_EM - abated
tax_paid = lam * remaining_em
total_cost = abatement_cost + tax_paid
cost_no_action = lam * BASELINE_EM

fig = go.Figure()
sorted_opts = sorted(options, key=lambda o: o[2])
cum = 0.0
for name, vol, mac, _ in sorted_opts:
    color = "#16a34a" if mac <= lam else "#e2e8f0"
    fig.add_shape(type="rect", x0=cum, x1=cum + vol, y0=0, y1=mac,
                  fillcolor=color, opacity=0.85, line=dict(width=1, color="white"))
    fig.add_annotation(x=cum + vol / 2, y=mac + (5 if mac >= 0 else -12), text=name,
                        showarrow=False, font=dict(size=10))
    cum += vol
fig.add_hline(y=lam, line=dict(color="#dc2626", width=2, dash="dot"),
              annotation_text=f"Tax λ = €{lam}/tCO₂", annotation_position="top right")
fig.add_hline(y=0, line=dict(color="#94a3b8", width=1))
fig.update_xaxes(title="Cumulative abatement (tCO₂/a), cheapest option first")
fig.update_yaxes(title="Marginal abatement cost (€/tCO₂)")
fig.update_layout(height=380, margin=dict(t=30))
st.plotly_chart(fig, use_container_width=True)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Options adopted", f"{len(adopted)} of 3")
m2.metric("Emissions abated", f"{abated:,.0f} t")
m3.metric("Remaining emissions", f"{remaining_em:,.0f} t")
m4.metric("Total firm cost", f"€{total_cost:,.0f}",
          f"€{total_cost - cost_no_action:+,.0f} vs. paying tax on all 100,000 t and abating nothing")

st.caption(
    "**Green bars** are options worth doing at this tax rate (MAC ≤ λ); **grey bars** aren't "
    "(yet). Notice insulation has a *negative* MAC: it saves money even at λ=0, which is "
    "the classic 'low-hanging fruit' that markets sometimes leave on the tree without a "
    "price signal at all. Drag the tax past €20/t and the solar+battery switch joins in; "
    "past €160/t, even the green-hydrogen furnace conversion becomes worth it."
)

st.divider()
st.subheader("2. Cap-and-trade: two firms find the cheapest way to hit one shared target")

equation(
    r"MAC_1(r_1) = k_1 r_1, \quad MAC_2(r_2) = k_2 r_2 \qquad\text{Trade } \delta \text{ until}\qquad "
    r"k_1(r_1^0+\delta) = k_2(r_2^0-\delta)",
    {
        r"r_i": "firm $i$'s actual abatement (tCO₂/a) after trading.",
        r"r_i^0": "firm $i$'s abatement *before* trading: what its initial allowance alone requires.",
        r"k_i": "firm $i$'s abatement-cost steepness: how fast its marginal cost rises (€/t per t abated).",
        r"\delta": "tonnes of abatement **traded**: firm 1 abates $\\delta$ more, firm 2 abates $\\delta$ less (and buys $\\delta$ of firm 1's spare permits).",
    },
)
st.caption(
    "The regulator fixes the **total** required abatement $R=r_1^0+r_2^0$ (that's the cap); "
    "trading only decides **which firm** does the abating. Equilibrium is where both "
    "firms' marginal abatement costs are equal: past that point neither firm gains from "
    "trading another permit."
)

c1, c2, c3 = st.columns(3)
with c1:
    k1 = st.number_input("Firm 1's cost steepness k₁ (€/t per t)", value=0.002, step=0.0005, format="%.4f")
    k2 = st.number_input("Firm 2's cost steepness k₂ (€/t per t)", value=0.001, step=0.0005, format="%.4f")
with c2:
    R_total = st.number_input("Total required abatement, R (tCO₂/a)", value=100_000.0, step=5_000.0)
with c3:
    split = st.slider("Firm 1's share of the *initial* allocation", 0.0, 1.0, 0.5, 0.05,
                       help="How much of R each firm must abate before any trading. Slide this and watch "
                            "the total cost-with-trade stay put: that's the Coase theorem.")

r1_0 = split * R_total
r2_0 = (1 - split) * R_total
k1 = max(k1, 1e-6)
k2 = max(k2, 1e-6)
delta = (k2 * r2_0 - k1 * r1_0) / (k1 + k2)
r1 = r1_0 + delta
r2 = r2_0 - delta
price = k1 * r1

cost_no_trade = 0.5 * k1 * r1_0 ** 2 + 0.5 * k2 * r2_0 ** 2
cost_trade = 0.5 * k1 * r1 ** 2 + 0.5 * k2 * r2 ** 2
savings = cost_no_trade - cost_trade

r_max = max(r1_0, r2_0, r1, r2, 1.0) * 1.3
rs = np.linspace(0, r_max, 200)
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=rs, y=k1 * rs, mode="lines", name="Firm 1's MAC", line=dict(color="#2563eb", width=3)))
fig2.add_trace(go.Scatter(x=rs, y=k2 * rs, mode="lines", name="Firm 2's MAC", line=dict(color="#dc2626", width=3)))
fig2.add_trace(go.Scatter(x=[r1_0], y=[k1 * r1_0], mode="markers", name="Firm 1, before trade",
                           marker=dict(size=10, color="#2563eb", symbol="x")))
fig2.add_trace(go.Scatter(x=[r2_0], y=[k2 * r2_0], mode="markers", name="Firm 2, before trade",
                           marker=dict(size=10, color="#dc2626", symbol="x")))
fig2.add_trace(go.Scatter(x=[r1], y=[k1 * r1], mode="markers", name="Firm 1, after trade",
                           marker=dict(size=13, color="#2563eb")))
fig2.add_trace(go.Scatter(x=[r2], y=[k2 * r2], mode="markers", name="Firm 2, after trade",
                           marker=dict(size=13, color="#dc2626")))
fig2.add_hline(y=price, line=dict(color="#111827", dash="dot"),
               annotation_text=f"Certificate price ≈ €{price:.2f}/t", annotation_position="bottom right")
fig2.update_xaxes(title="Abatement (tCO₂/a)")
fig2.update_yaxes(title="Marginal abatement cost (€/tCO₂)")
fig2.update_layout(height=400, margin=dict(t=20), legend=dict(orientation="h", y=-0.25))
st.plotly_chart(fig2, use_container_width=True)

m1, m2, m3, m4 = st.columns(4)
m1.metric("Traded volume δ", f"{delta:,.0f} t")
m2.metric("Certificate price", f"€{price:.2f}/t")
m3.metric("Cost without trading", f"€{cost_no_trade:,.0f}")
m4.metric("Cost with trading", f"€{cost_trade:,.0f}", f"−€{savings:,.0f} saved")

st.info(
    f"**The Coase theorem, live**: drag the initial-allocation slider from one extreme to "
    f"the other. Total required abatement (R = {R_total:,.0f} t) doesn't change, and "
    f"neither does the **total cost with trading** (€{cost_trade:,.0f}): only how much "
    f"each individual firm pays, and who buys from whom, changes. As long as there's a "
    f"working market for the permits, it genuinely doesn't matter *how* the initial "
    f"allowances were handed out for the system to reach the cost-minimising outcome."
)

st.divider()
st.subheader("3. Pigouvian tax vs. cap-and-trade")
st.markdown(
    """
| | Pigouvian Tax | Cap-and-Trade |
|---|---|---|
| **Price** | Set by government | Determined implicitly by MAC and the cap |
| **Volume** | Determined implicitly by MAC and price | Set by government |
| **Benefit** | Price certainty for industry | Targets the CO₂ volume precisely |
| **Drawback** | Can under- or overshoot the volume target | Can lead to price volatility |
"""
)
st.caption(
    "Both instruments reach the same efficient outcome **if** the regulator picks a tax "
    "equal to the price a cap would have produced, or a cap equal to the volume a tax "
    "would have produced, and if there's no uncertainty about the MAC curve. In practice "
    "regulators rarely know the MAC curve precisely, which is exactly why this choice "
    "matters: a cap-and-trade system like the EU ETS locks in the volume and lets the "
    "price move (occasionally a lot, hence the Market Stability Reserve); a carbon tax "
    "locks in the price and lets abatement volume respond to circumstances."
)

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **In section 1, set the tax to exactly €20/tCO₂**, right at the solar+battery option's
  MAC. This is the knife-edge case: the firm is exactly indifferent, which is precisely
  what "marginal abatement cost equals the tax" means at the boundary.
- **In section 2, make the two firms very different** (e.g. k₁=0.005, k₂=0.0005). Nearly
  all the abatement should end up happening at firm 2 (the cheap abater), and the savings
  from trading should be large: that's the whole point of a market for permits, letting
  cheap abatement happen wherever it actually is.
- **Compare this page's carbon price to the Merit Order Simulator's CO₂ slider.** That
  page shows what a given carbon price does to the *electricity* merit order; this page
  shows how that price itself might get set, and what the alternative (a hard volume cap)
  would imply instead.
        """
    )

st.caption(
    "Source: TU Berlin Energy Economics, Lecture 12 (Carbon Markets). The Pigouvian tax "
    "formula, the three-option MAC worked example, the cap-and-trade equilibrium condition "
    "and the tax-vs-cap-and-trade comparison table are all taken directly from the lecture."
)
