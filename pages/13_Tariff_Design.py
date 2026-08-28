import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Tariff Design", page_icon="🧾", layout="wide")

st.title("🧾 Tariff Design")

st.markdown(
    """
Every other page in this app is about **wholesale** prices: what generators get paid.
This page is about the other half of the story: how the wholesale price, the cost of the
grid, and taxes and levies get turned into the number on a **retail bill**. Four
principles should guide a good tariff (Lévêque, 2010): **non-discriminatory**,
**cost-reflective**, **cost-recovering**, and **transparent**. The lecture's own verdict:
the first and third are mostly met today; the second and fourth still have room to
improve. This page builds three small numeric models that show exactly where a flat,
volumetric, per-kWh tariff (the default almost everywhere) falls short of
cost-reflectiveness, and why.
"""
)

st.divider()
st.subheader("1. What's actually on a household bill")
st.caption(
    "Germany's own retail price breakdown (BDEW, 2025): energy is a small share of the "
    "total; regulated network charges and state-induced taxes/levies dominate. Build a "
    "bill from the three components and see the split."
)

b1, b2, b3 = st.columns(3)
with b1:
    annual_kwh = st.number_input("Annual consumption (kWh/a)", value=3500.0, step=100.0,
                                   help="The lecture's own example household size.")
    energy_ct = st.slider("Wholesale energy cost (ct/kWh)", 0.0, 20.0, 8.0, 0.5)
with b2:
    network_ct = st.slider("Network charge (ct/kWh)", 0.0, 20.0, 10.5, 0.5)
with b3:
    tax_ct = st.slider("Taxes & levies (ct/kWh)", 0.0, 20.0, 13.0, 0.5)

total_ct = energy_ct + network_ct + tax_ct
bill = total_ct / 100 * annual_kwh

fig_bill = go.Figure(go.Bar(
    y=["Your bill"], x=[energy_ct], name="Energy", orientation="h", marker_color="#2563eb",
))
fig_bill.add_trace(go.Bar(y=["Your bill"], x=[network_ct], name="Network charge",
                            orientation="h", marker_color="#f59e0b"))
fig_bill.add_trace(go.Bar(y=["Your bill"], x=[tax_ct], name="Taxes & levies",
                            orientation="h", marker_color="#64748b"))
fig_bill.update_layout(barmode="stack", height=180, margin=dict(t=10, b=10),
                        xaxis_title="ct/kWh", legend=dict(orientation="h", y=-0.4))
st.plotly_chart(fig_bill, use_container_width=True)

st.metric("Total retail price", f"{total_ct:.1f} ct/kWh", f"€{bill:,.0f}/year for {annual_kwh:,.0f} kWh")
st.caption(
    f"Energy is only **{energy_ct/total_ct:.0%}** of the bill at these defaults; network "
    "charges and taxes/levies make up the rest. That's why a household barely notices a "
    "wholesale price swing that a large industrial buyer feels immediately: for them, "
    "energy is a much bigger share of a much bigger bill, and many are exempted from parts "
    "of the taxes and levies."
)

st.divider()
st.subheader("2. Flat tariffs aren't cost-reflective: two consumers, same rate")
st.caption(
    "Grid and generation costs are higher in system-peak hours than off-peak: more plants "
    "have to run, more of the network is loaded. A **flat, volumetric** tariff charges "
    "every kWh the same price regardless of when it was used; a **time-of-use (ToU)** "
    "tariff charges the hours differently. Compare two consumers with identical total "
    "consumption but very different *shapes*."
)

equation(
    r"\text{Bill}_{\text{flat}} = \bar p \cdot E \qquad "
    r"\text{Bill}_{\text{ToU}} = p_{\text{off}} E_{\text{off}} + p_{\text{peak}} E_{\text{peak}}",
    {
        r"\bar p": "the flat, system-average price (€/kWh): same for every consumer, every hour.",
        "E": r"a consumer's total energy over the period, $E = E_{\text{off}}+E_{\text{peak}}$.",
        r"p_{\text{off}}, p_{\text{peak}}": "the true off-peak and peak-hour cost (€/kWh) of serving that hour.",
        r"E_{\text{off}}, E_{\text{peak}}": "how much of that consumer's own energy falls in each period.",
    },
)

t1, t2, t3 = st.columns(3)
with t1:
    peak_frac_hours = st.slider("Peak hours as a share of the day", 0.05, 0.5, 0.25, 0.05)
with t2:
    p_off = st.number_input("Off-peak cost (ct/kWh)", value=15.0, step=1.0)
with t3:
    p_peak = st.number_input("Peak cost (ct/kWh)", value=35.0, step=1.0)

# System-average (flat) price: cost-weighted average across the day, same for everyone.
p_flat = p_off * (1 - peak_frac_hours) + p_peak * peak_frac_hours

st.markdown("**Two consumer shapes, same total energy:**")
E_total = 100.0  # normalise to 100 kWh/day for the comparison
profiles = {
    "Steady industrial load (flat all day)": peak_frac_hours,  # same share in peak as hours available
    "Peaky residential + EV (charges right at system peak)": min(0.75, peak_frac_hours + 0.5),
}

rows = []
for label, peak_share_of_energy in profiles.items():
    E_peak = E_total * peak_share_of_energy
    E_off = E_total - E_peak
    bill_flat = p_flat / 100 * E_total
    bill_tou = (p_off * E_off + p_peak * E_peak) / 100
    cost_caused = bill_tou  # by construction, ToU bill = actual cost caused
    rows.append((label, E_peak, bill_flat, bill_tou, bill_flat - cost_caused))

st.markdown(
    "| Consumer | Energy in peak hours | Bill under flat tariff | Bill under ToU (= cost caused) | Flat tariff's cross-subsidy |\n"
    "|---|---|---|---|---|\n"
    + "\n".join(
        f"| {label} | {ep:.0f}/{E_total:.0f} kWh | €{bf:.2f} | €{bt:.2f} | "
        f"{'consumer **overpays**' if diff > 0 else 'consumer **underpays**'} €{abs(diff):.2f} |"
        for label, ep, bf, bt, diff in rows
    )
)
st.caption(
    "Under the flat tariff both consumers pay the same **€/kWh**, so the peaky consumer "
    "(whose energy lands disproportionately in expensive peak hours) is charged *less* "
    "than the cost they actually cause, and the steady consumer is charged *more*: a "
    "cross-subsidy from steady to peaky load. A ToU (or dynamic, spot-linked) tariff "
    "closes this gap exactly, which is why the lecture calls flat tariffs a source of "
    "**perverse incentives** for EVs, heat pumps and home batteries to charge at the worst "
    "possible time for the grid."
)

st.divider()
st.subheader("3. Self-consumption and the utility death spiral")
st.caption(
    "A prosumer with rooftop solar covers part of their own demand instead of buying it "
    "from the grid. The problem: the grid's **fixed** costs (poles, wires, substations) "
    "don't shrink just because fewer kWh flow through them. If those costs are recovered "
    "purely per-kWh, the €/kWh network charge has to rise on a shrinking base, which pushes "
    "*even more* customers to self-consume: a feedback loop the lecture calls the "
    "**utility death spiral**."
)

equation(
    r"\text{Network charge} = \frac{F}{N \cdot D \cdot (1 - s)}",
    {
        "F": "the network operator's total fixed cost to recover (€/year), independent of consumption.",
        "N": "number of customers on the network.",
        "D": "average annual demand per customer (kWh/a) before any self-consumption.",
        "s": "the market-wide share of demand now met by self-consumption instead of the grid.",
    },
)

d1, d2, d3 = st.columns(3)
with d1:
    N_customers = st.number_input("Customers on the network", value=10_000, step=1000)
    D_demand = st.number_input("Demand per customer (kWh/a)", value=3500.0, step=100.0)
with d2:
    F_fixed = st.number_input("Fixed network cost to recover (€/a)", value=3_000_000.0, step=100_000.0,
                               format="%.0f")
with d3:
    s_market = st.slider("Market-wide self-consumption share", 0.0, 0.9, 0.2, 0.05)

s_grid = np.linspace(0, 0.9, 200)
charge_per_kwh = F_fixed / (N_customers * D_demand * (1 - s_grid)) * 100  # ct/kWh
charge_now = F_fixed / (N_customers * D_demand * (1 - s_market)) * 100

fig_spiral = go.Figure()
fig_spiral.add_trace(go.Scatter(x=s_grid * 100, y=charge_per_kwh, mode="lines",
                                  line=dict(color="#dc2626", width=3)))
fig_spiral.add_trace(go.Scatter(x=[s_market * 100], y=[charge_now], mode="markers",
                                  marker=dict(size=12, color="#111827"), name="Current setting"))
fig_spiral.update_xaxes(title="Market-wide self-consumption share (%)")
fig_spiral.update_yaxes(title="Network charge (ct/kWh)")
fig_spiral.update_layout(height=360, margin=dict(t=20), showlegend=False)
st.plotly_chart(fig_spiral, use_container_width=True)

own_share = st.slider("Your own self-consumption share (rooftop PV covering this % of your demand)",
                       0.0, 0.9, 0.5, 0.05)
grid_kwh_you = D_demand * (1 - own_share)
bill_non_adopter = (energy_ct + charge_now) / 100 * D_demand + tax_ct / 100 * D_demand
bill_adopter = (energy_ct + charge_now) / 100 * grid_kwh_you + tax_ct / 100 * grid_kwh_you

m1, m2, m3 = st.columns(3)
m1.metric("Network charge at this market adoption", f"{charge_now:.2f} ct/kWh")
m2.metric("Non-adopter's bill (energy+network+tax)", f"€{bill_non_adopter:,.0f}/a")
m3.metric("Your bill at your own adoption share", f"€{bill_adopter:,.0f}/a",
          f"−€{bill_non_adopter - bill_adopter:,.0f} vs. non-adopter")

st.caption(
    "Drag **market-wide self-consumption** up and watch the network charge climb for "
    "*everyone still on the grid*, adopters and non-adopters alike, even though no "
    "individual customer changed a thing: that's the externality at the heart of the death "
    "spiral. Then drag **your own** self-consumption share and see how much of that rising "
    "charge you personally dodge by generating more of your own power."
)

st.divider()
with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Push peak hours to a small share of the day (say 10%) and widen the peak/off-peak gap.**
  The flat tariff's cross-subsidy in section 2 gets bigger: a short, sharp peak is exactly
  what a flat tariff hides worst, and exactly why grid operators most want ToU or dynamic
  pricing for EV charging and heat pumps.
- **In section 3, push market-wide self-consumption toward 80-90%.** The network charge
  curve is a rectangular hyperbola: it explodes as the grid-kWh base it must be recovered
  from shrinks to nearly nothing. This is why some regulators are moving toward partly
  **capacity-based** (per-kW) network charges instead of pure per-kWh charges: a customer's
  peak draw on the network doesn't disappear just because their *annual* grid energy did.
- **Compare this page to the Congestion Sandbox and Merit Order Simulator.** Those pages
  are about the wholesale price that lands on a bill's "energy" slice; this page is about
  how the other two-thirds of a typical bill get built and recovered. Real tariff reform
  usually has to fix both.
        """
    )

st.caption(
    "Source: TU Berlin Energy Economics, Lecture 9a (Tariff Design). This page turns the "
    "lecture's qualitative principles (cost-reflectiveness, the utility death spiral) into "
    "a numeric model you can play with; the lecture itself doesn't give a single tariff "
    "formula, since real-world tariffs are a regulatory choice, not a unique optimum."
)
