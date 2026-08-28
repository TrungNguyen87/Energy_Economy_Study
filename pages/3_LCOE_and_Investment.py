import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="LCOE & Investment Calculator", page_icon="📈", layout="wide")

st.title("📈 LCOE & Investment Calculator")

st.markdown(
    r"""
Every generation investment decision boils down to comparing money spent **now** against
money earned **over the plant's lifetime**, but a euro next year is worth less than a
euro today. This page implements the core formulas from Lecture 6 (Financial Management):
"""
)

equation(
    r"PVF(r,T) = \sum_{t=1}^{T}\frac{1}{(1+r)^t} = \frac{1}{r}\left[1-\frac{1}{(1+r)^T}\right]"
    r"\qquad a(r,T) = \frac{1}{PVF(r,T)}",
    {
        "PVF(r,T)": "Present Value Factor: how many 'euros-per-year-forever' one euro paid *today* is worth, given rate *r* over *T* years.",
        "r": "discount rate / hurdle rate (your minimum acceptable return, i.e. WACC).",
        "T": "project lifetime, in years.",
        "a(r,T)": "annuity factor: the inverse of PVF; turns a one-off lump sum into an equivalent constant yearly payment.",
    },
)

equation(
    r"NPV = -I_0 + (U - V - B)\cdot PVF(r,T) \qquad "
    r"LCOE = \frac{1}{Q}\Big(I_0\cdot a(r,T) + B\Big) + o",
    {
        "I_0": "upfront investment (capex), in €.",
        "U": "yearly revenue (energy sold × price), in €/a.",
        "V": "yearly variable/fuel cost, in €/a.",
        "B": "yearly fixed O&M cost, in €/a.",
        "Q": "yearly energy production, in MWh/a.",
        "o": "variable cost per unit of output, in €/MWh.",
        "NPV": "Net Present Value: total profit today, in €. Positive = worth building.",
        "LCOE": "Levelised Cost Of Electricity: the break-even price, in €/MWh.",
    },
)

c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Investment")
    capacity_kw = st.number_input("Capacity (kW)", value=100.0, min_value=0.01, step=10.0)
    capex_per_kw = st.number_input("Investment cost I₀ (€/kW)", value=800.0, step=50.0)
    lifetime = st.slider("Lifetime T (years)", 1, 60, 20)
with c2:
    st.subheader("Operation")
    fom_per_kw = st.number_input("Fixed O&M, B (€/kW/a)", value=20.0, step=5.0)
    marginal_cost = st.number_input("Variable/marginal cost, o (€/MWh)", value=0.0, step=1.0)
    flh = st.slider("Full load hours (h/a)", 0, 8760, 1000, 50,
                     help="FLH = capacity factor × 8760. Wind ≈ 2000-3500, Solar ≈ 900-1200, "
                          "Nuclear ≈ 6500-8000, CCGT ≈ 3000-5000.")
with c3:
    st.subheader("Finance & revenue")
    hurdle_rate = st.slider("Hurdle rate / WACC, r (%)", 0.0, 20.0, 5.0, 0.25) / 100
    market_price = st.number_input("Expected achieved price / FIT (€/MWh)", value=90.0, step=5.0,
                                     help="A flat stand-in for whatever support scheme applies. See the "
                                          "Renewables Support Schemes page for FIT vs. premium vs. CfD "
                                          "vs. green certificates, hour by hour.")

I0 = capex_per_kw * capacity_kw          # €
B = fom_per_kw * capacity_kw             # €/a
Q = flh * capacity_kw / 1000             # MWh/a (kW->MW conversion via /1000)
V_per_a = marginal_cost * Q              # €/a
U_per_a = market_price * Q               # €/a

PVF = (1 - (1 + hurdle_rate) ** (-lifetime)) / hurdle_rate if hurdle_rate > 0 else lifetime
annuity_factor = 1 / PVF

NPV = -I0 + (U_per_a - V_per_a - B) * PVF
LCOE = (I0 * annuity_factor + B) / Q + marginal_cost if Q > 0 else float("nan")
annual_cf = U_per_a - V_per_a - B
annualised_investment = I0 * annuity_factor

st.divider()
m1, m2, m3, m4 = st.columns(4)
m1.metric("Annual production Q", f"{Q:.0f} MWh/a")
m2.metric("LCOE", f"{LCOE:.1f} €/MWh")
m3.metric("NPV", f"{NPV:.0f} €", delta="Worthwhile ✅" if NPV > 0 else "Not worthwhile ❌")
m4.metric("Annuity of I₀", f"{annualised_investment:.0f} €/a")

st.caption(
    f"Present Value Factor PVF({hurdle_rate*100:.2f}%, {lifetime}a) = {PVF:.2f}   |   "
    f"Annuity factor a(r,T) = {annuity_factor:.4f}   |   "
    f"Cashflow before capex, per year = {annual_cf:.0f} €/a"
)

# --- IRR via bisection ---
def npv_at_rate(r):
    if r <= -0.999:
        return np.inf
    pvf = (1 - (1 + r) ** (-lifetime)) / r if r != 0 else lifetime
    return -I0 + (U_per_a - V_per_a - B) * pvf

irr = None
lo, hi = -0.99, 5.0
f_lo, f_hi = npv_at_rate(lo), npv_at_rate(hi)
if f_lo * f_hi < 0:
    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = npv_at_rate(mid)
        if f_lo * f_mid <= 0:
            hi, f_hi = mid, f_mid
        else:
            lo, f_lo = mid, f_mid
    irr = (lo + hi) / 2

st.subheader("Internal Rate of Return (IRR)")
if irr is not None:
    st.write(f"The IRR, the hurdle rate at which NPV = 0, is **{irr*100:.2f}%**. "
             f"{'Since this is above your hurdle rate, the project clears the bar.' if irr > hurdle_rate else 'Since this is below your hurdle rate, the project does not clear the bar.'}")
else:
    st.write("No IRR found in the searched range (cash flows may never be positive, or are always positive).")

st.divider()
st.subheader("Step-by-step solution")
st.caption(
    "The five steps every investment appraisal goes through, with your inputs substituted "
    "at every line. Change any input above and the whole derivation redoes itself."
)

st.markdown("##### Step 1. Turn the per-kW inputs into whole-project quantities")
st.caption(
    "The inputs are quoted per kW because that is how technology costs are published. "
    "The formulas need project totals, so scale everything by the capacity first."
)
st.latex(rf"I_0 = {capex_per_kw:.0f}\ €/kW \times {capacity_kw:.0f}\ kW = \mathbf{{{I0:.0f}}}\ €")
st.latex(rf"B = {fom_per_kw:.0f}\ €/kW/a \times {capacity_kw:.0f}\ kW = \mathbf{{{B:.0f}}}\ €/a")
st.latex(
    rf"Q = \frac{{{flh:.0f}\ h/a \times {capacity_kw:.0f}\ kW}}{{1000}} "
    rf"= \mathbf{{{Q:.0f}}}\ MWh/a"
)
st.latex(rf"U = {market_price:.1f}\ €/MWh \times {Q:.0f}\ MWh/a = \mathbf{{{U_per_a:.0f}}}\ €/a")
st.latex(rf"V = {marginal_cost:.1f}\ €/MWh \times {Q:.0f}\ MWh/a = \mathbf{{{V_per_a:.0f}}}\ €/a")

st.markdown("##### Step 2. Work out what a stream of future euros is worth today")
if hurdle_rate > 0:
    st.latex(
        rf"PVF(r,T) = \frac{{1 - (1+r)^{{-T}}}}{{r}} = "
        rf"\frac{{1 - (1 + {hurdle_rate:.4f})^{{-{lifetime}}}}}{{{hurdle_rate:.4f}}} "
        rf"= \mathbf{{{PVF:.3f}}}"
    )
else:
    st.latex(rf"PVF(0,T) = T = \mathbf{{{PVF:.3f}}} \quad\text{{(at a zero discount rate, a euro "
             rf"in year {lifetime} is worth a euro today)}}")
st.latex(rf"a(r,T) = \frac{{1}}{{PVF}} = \frac{{1}}{{{PVF:.3f}}} = \mathbf{{{annuity_factor:.4f}}}")
st.caption(
    f"Read PVF as: one euro received every year for {lifetime} years is worth {PVF:.2f} euros "
    f"today at a {hurdle_rate*100:.2f}% discount rate. The annuity factor runs the other way, "
    f"spreading the upfront {I0:.0f} € into an equivalent yearly charge."
)

st.markdown("##### Step 3. Levelise the cost, so it can be compared to a price")
if Q > 0:
    st.latex(
        rf"LCOE = \frac{{I_0 \cdot a(r,T) + B}}{{Q}} + o = "
        rf"\frac{{{I0:.0f} \times {annuity_factor:.4f} + {B:.0f}}}{{{Q:.0f}}} + {marginal_cost:.1f}"
    )
    st.latex(
        rf"= \frac{{{annualised_investment:.0f} + {B:.0f}}}{{{Q:.0f}}} + {marginal_cost:.1f} "
        rf"= \mathbf{{{LCOE:.2f}}}\ €/MWh"
    )
    st.caption(
        f"That {LCOE:.2f} €/MWh is the price at which this project exactly breaks even, "
        f"including a {hurdle_rate*100:.2f}% return on the capital. Sell above it and you beat "
        "your hurdle rate, sell below it and you do not."
    )
else:
    st.warning("Full load hours are zero, so the plant produces nothing and LCOE is undefined. "
               "You cannot levelise a cost over zero output.")

st.markdown("##### Step 4. Net it all off against the upfront cost")
st.latex(
    rf"NPV = -I_0 + (U - V - B) \cdot PVF = -{I0:.0f} + ({U_per_a:.0f} - {V_per_a:.0f} "
    rf"- {B:.0f}) \times {PVF:.3f}"
)
st.latex(rf"= -{I0:.0f} + {annual_cf:.0f} \times {PVF:.3f} = \mathbf{{{NPV:.0f}}}\ €")

st.markdown("##### Step 5. Decide")
d1, d2 = st.columns(2)
with d1:
    if Q > 0:
        gap = market_price - LCOE
        st.metric("Price versus LCOE", f"{market_price:.1f} vs {LCOE:.2f} €/MWh",
                   f"{gap:+.2f} €/MWh margin")
with d2:
    if irr is not None:
        st.metric("IRR versus hurdle rate", f"{irr*100:.2f}% vs {hurdle_rate*100:.2f}%",
                   f"{(irr - hurdle_rate)*100:+.2f} pp")

if NPV > 0:
    st.success(
        f"**Build it.** NPV is positive at {NPV:.0f} €, the achieved price of "
        f"{market_price:.1f} €/MWh clears the break-even LCOE, and the return beats the "
        "hurdle rate. These three tests always agree with each other: they are the same "
        "inequality written three ways."
    )
else:
    st.error(
        f"**Do not build it, at these assumptions.** NPV is {NPV:.0f} €. Either the achieved "
        "price is too low, the plant runs too few hours to spread its fixed costs, or the "
        "required return is too high for something this capital-heavy."
    )

with st.expander("What to try next"):
    st.markdown(
        """
- **Drag full load hours down.** $Q$ sits in the denominator of LCOE, so the same fixed
  costs now spread over less energy and the break-even price climbs steeply. This is why a
  capacity factor matters as much as a capital cost.
- **Drag the hurdle rate up.** $PVF$ shrinks, so the annuity factor $a = 1/PVF$ grows, the
  annualised investment grows with it, and LCOE rises. Capital-heavy, low-FLH technologies
  such as solar are punished far harder by this than fuel-heavy ones such as gas.
- **Reproduce the lecture's PV example.** Find the hurdle rate where NPV flips sign and
  compare it to the IRR printed above. They are the same number, which is the definition
  of IRR.
        """
    )
    st.page_link(
        "pages/11_Screening_Curves.py",
        label="→ One technology's LCOE at one FLH is a point. See the whole curve on Screening Curves & Generation Mix",
    )

st.divider()
st.subheader("NPV sensitivity to the discount rate")
rates = np.linspace(0.001, 0.20, 60)
npvs = [npv_at_rate(r) for r in rates]
fig = go.Figure()
fig.add_trace(go.Scatter(x=rates * 100, y=npvs, mode="lines", line=dict(color="#2563eb", width=3)))
fig.add_hline(y=0, line=dict(color="#94a3b8", dash="dash"))
if irr is not None:
    fig.add_vline(x=irr * 100, line=dict(color="#dc2626", dash="dot"))
    fig.add_annotation(x=irr * 100, y=max(npvs) * 0.9, text=f"IRR = {irr*100:.1f}%", showarrow=False,
                        font=dict(color="#dc2626"))
fig.add_vline(x=hurdle_rate * 100, line=dict(color="#059669", dash="dot"))
fig.update_xaxes(title="Discount rate (%)")
fig.update_yaxes(title="NPV (€)")
fig.update_layout(height=380, margin=dict(t=20))
st.plotly_chart(fig, use_container_width=True)

st.caption("💡 Notice how sensitive NPV is to the discount rate. The same project can flip from "
           "worthwhile to worthless as the hurdle rate rises, exactly as in the PV plant example "
           "from the lecture (worthwhile at 5%, not worthwhile at 8%).")

st.divider()
st.subheader("Reference: typical technology parameters (projected 2020, DIW)")
ref = pd.DataFrame(
    [
        {"Technology": "Hard Coal", "Lifetime (a)": 40, "Capex (€/kW)": 1200, "Fixed O&M (€/kW/a)": 30, "Marginal cost (€/MWh)": 32},
        {"Technology": "Gas OCGT", "Lifetime (a)": 30, "Capex (€/kW)": 400, "Fixed O&M (€/kW/a)": 15, "Marginal cost (€/MWh)": 54},
        {"Technology": "Gas CCGT", "Lifetime (a)": 30, "Capex (€/kW)": 800, "Fixed O&M (€/kW/a)": 20, "Marginal cost (€/MWh)": 37},
        {"Technology": "Nuclear", "Lifetime (a)": 50, "Capex (€/kW)": 3000, "Fixed O&M (€/kW/a)": 6, "Marginal cost (€/MWh)": 16},
        {"Technology": "Wind Onshore", "Lifetime (a)": 25, "Capex (€/kW)": 1240, "Fixed O&M (€/kW/a)": 35, "Marginal cost (€/MWh)": 0},
        {"Technology": "Solar PV", "Lifetime (a)": 25, "Capex (€/kW)": 750, "Fixed O&M (€/kW/a)": 25, "Marginal cost (€/MWh)": 0},
    ]
)
st.dataframe(ref, use_container_width=True, hide_index=True)
st.caption("Source: DIW Data Documentation (2013), as used in the lecture slides. Try plugging these "
           "into the calculator above with realistic full-load hours to reproduce LCOE crossing points "
           "from the screening-curve lecture.")

st.page_link("pages/14_Renewables_Support.py",
              label="→ Related: unpack the 'expected achieved price / FIT' field above into FIT vs. "
                    "premium vs. CfD vs. green certificates: Renewables Support Schemes")
