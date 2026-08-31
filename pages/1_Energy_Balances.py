"""Energy Balances: units, capacity factors and the primary-to-useful energy chain.

Lecture 2 of the Energy Economics course, and the last course topic in this app that had
no page of its own. Everything here is deliberately upstream of the market pages: before
merit order can mean anything, a reader has to be fluent in "is that a MW or a MWh?",
"how many hours a year does this thing actually run?" and "how much coal had to be dug up
for the heat in this room?".
"""

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation, graded_check

st.set_page_config(page_title="Energy Balances", page_icon="⚖️", layout="wide")

st.title("⚖️ Energy Balances")

st.markdown(
    """
Every other page in this app puts a price on energy. This one makes sure you know **what
is being priced**. Three things trip up almost everyone starting the course, and all three
are on this page:

1. **Power is not energy.** A 1 MW plant is not "1 MWh": it is a *rate*, and only becomes
   energy once you multiply by time.
2. **A generator's nameplate capacity says almost nothing about its output.** Two 100 MW
   plants can produce a factor of eight different energy in a year.
3. **The energy you use is far less than the energy that was dug up for you.** Every
   conversion in the chain leaks, which is why "efficiency" is an energy *quantity*
   question long before it is a cost question.
"""
)

st.page_link("pages/0_Study_Guide.py", label="📖 The prose version of this page: Study Guide, topic 02 (Energy balances)")

st.divider()

# =========================================================================================
# 1. Power vs. energy, and the units zoo
# =========================================================================================
st.header("1. Power vs. energy")

equation(
    r"E = P \cdot t \qquad\Longleftrightarrow\qquad P = \frac{E}{t}",
    {
        "E": "energy: a quantity, measured in joules (J) or watt-hours (Wh). This is what you buy.",
        "P": "power: a rate of energy flow, measured in watts (W). This is what a plant is rated at.",
        "t": "time, in seconds (for joules) or hours (for watt-hours).",
    },
)

st.markdown(
    "One watt sustained for one hour is one watt-hour, and one watt is one joule per "
    "second, so the whole units zoo collapses into a single conversion:"
)
st.latex(r"1\ \mathrm{Wh} = 1\ \mathrm{W} \times 3600\ \mathrm{s} = 3600\ \mathrm{J}"
         r"\qquad 1\ \mathrm{kWh} = 3.6\ \mathrm{MJ}")

# Everything is stored internally in joules; each entry is "how many joules is one of these".
UNITS: dict[str, float] = {
    "J": 1.0,
    "kJ": 1e3,
    "MJ": 1e6,
    "GJ": 1e9,
    "TJ": 1e12,
    "PJ": 1e15,
    "Wh": 3600.0,
    "kWh": 3.6e6,
    "MWh": 3.6e9,
    "GWh": 3.6e12,
    "TWh": 3.6e15,
    "toe (tonne of oil equivalent)": 41.868e9,
    "Mtoe": 41.868e15,
    "tce (tonne of coal equivalent)": 29.3076e9,
    "kcal": 4184.0,
}

st.subheader("Unit converter")
st.caption(
    "Energy statistics are published in whatever unit the publishing body prefers: the IEA "
    "works in Mtoe, national balances in PJ, power engineers in TWh. They are all the same "
    "physical quantity, so being able to move between them is the whole skill of reading an "
    "energy balance."
)

u1, u2 = st.columns(2)
with u1:
    conv_value = st.number_input("Amount", value=1.0, step=1.0, format="%g")
with u2:
    conv_from = st.selectbox("Unit", list(UNITS), index=list(UNITS).index("TWh"))

def fmt_amount(x: float) -> str:
    """4 significant figures, with thousands separators for anything a reader can hold in
    their head, and scientific notation only once the number stops being readable. Plain
    ``%g`` flips to exponent notation at a million, which turns the useful line
    '1 TWh = 1,000,000 MWh' into the much less useful '1e+06 MWh'."""
    if x == 0:
        return "0"
    if 1e-3 <= abs(x) < 1e9:
        decimals = max(0, 3 - int(np.floor(np.log10(abs(x)))))
        text = f"{x:,.{decimals}f}"
        return text.rstrip("0").rstrip(".") if decimals else text
    return f"{x:.4g}"


joules = conv_value * UNITS[conv_from]
conv_df = pd.DataFrame(
    [{"Unit": name, "Value": joules / factor} for name, factor in UNITS.items() if name != conv_from]
)
conv_df["Value"] = conv_df["Value"].map(fmt_amount)
cc1, cc2, cc3 = st.columns(3)
rows = conv_df.to_dict("records")
third = (len(rows) + 2) // 3
for col, chunk in zip((cc1, cc2, cc3), (rows[:third], rows[third:2 * third], rows[2 * third:])):
    with col:
        for row in chunk:
            st.markdown(f"**{row['Value']}** {row['Unit']}")

st.info(
    f"💡 **{conv_value:g} {conv_from}** is a *quantity of energy*. Sustained over a full year "
    f"(8760 h) it would correspond to an average power of "
    f"**{fmt_amount(joules / 3600 / 8760 / 1e6)} MW**: divide energy by time to get back to a rate."
)

st.divider()

# =========================================================================================
# 2. Capacity factor and full load hours
# =========================================================================================
st.header("2. Capacity factor and full-load hours")

st.markdown(
    """
A plant's **capacity** is what it could do if it ran flat out every hour of the year. Its
**generation** is what it actually did. The ratio between the two is the single most
important number about a generation technology after its cost, and it is the number that
connects this page to the LCOE and screening-curve pages.
"""
)

equation(
    r"CF = \frac{E}{P_{\max}\cdot 8760\,\mathrm{h}} \qquad "
    r"FLH = CF \cdot 8760\,\mathrm{h} = \frac{E}{P_{\max}}",
    {
        "CF": "capacity factor: average output as a fraction of nameplate capacity (0 to 1).",
        "E": "energy actually generated over the year, in MWh.",
        "P_{\\max}": "nameplate (installed) capacity, in MW.",
        "FLH": "full-load hours: the number of hours the plant *would* have run at full output to produce the same energy.",
        "8760\\,\\mathrm{h}": "hours in a (non-leap) year: 365 × 24.",
    },
)

TECHS = {
    "Nuclear": 0.85,
    "Lignite": 0.70,
    "Hard coal": 0.40,
    "Gas CCGT": 0.40,
    "Gas OCGT": 0.08,
    "Wind onshore": 0.25,
    "Wind offshore": 0.42,
    "Solar PV": 0.12,
    "Run-of-river hydro": 0.50,
}

k1, k2 = st.columns(2)
with k1:
    st.subheader("Your plant")
    cap_mw = st.number_input("Installed capacity Pₘₐₓ (MW)", value=100.0, min_value=0.1, step=10.0)
    mode = st.radio(
        "What do you know?",
        ["Annual generation E", "Capacity factor CF"],
        horizontal=True,
        help="The two are the same information: pick whichever end you happen to have.",
    )
    if mode == "Annual generation E":
        gen_gwh = st.number_input("Annual generation E (GWh/a)", value=219.0, min_value=0.0, step=10.0)
        gen_mwh = gen_gwh * 1000
        cf = gen_mwh / (cap_mw * 8760)
    else:
        cf = st.slider("Capacity factor CF", 0.0, 1.0, 0.25, 0.01)
        gen_mwh = cf * cap_mw * 8760
        gen_gwh = gen_mwh / 1000
    flh = cf * 8760

with k2:
    st.subheader("What that means")
    mm1, mm2 = st.columns(2)
    mm1.metric("Capacity factor", f"{cf*100:.1f} %")
    mm2.metric("Full-load hours", f"{flh:,.0f} h/a")
    mm1.metric("Annual generation", f"{gen_gwh:,.1f} GWh/a")
    mm2.metric("Average power output", f"{gen_mwh/8760:,.1f} MW")
    if cf > 1:
        st.error(
            "A capacity factor above 100% means the plant generated more than its nameplate "
            "capacity allows for a whole year. Check the units: GWh and MWh differ by 1000."
        )
    else:
        closest = min(TECHS, key=lambda t: abs(TECHS[t] - cf))
        st.caption(
            f"At CF = {cf*100:.1f}%, this plant behaves most like **{closest}** "
            f"(typically ≈ {TECHS[closest]*100:.0f}%)."
        )

st.latex(
    rf"CF = \frac{{{gen_mwh:,.0f}\ \mathrm{{MWh}}}}{{{cap_mw:,.0f}\ \mathrm{{MW}} \times 8760\ \mathrm{{h}}}}"
    rf" = \mathbf{{{cf:.3f}}} \qquad FLH = {cf:.3f} \times 8760 = \mathbf{{{flh:,.0f}}}\ \mathrm{{h/a}}"
)

fig_cf = go.Figure()
names = list(TECHS)
fig_cf.add_trace(go.Bar(
    x=names, y=[TECHS[t] * 100 for t in names],
    marker_color="#93c5fd", name="Typical",
    hovertemplate="%{x}: %{y:.0f}%<extra></extra>",
))
fig_cf.add_hline(
    y=min(cf, 1.0) * 100, line=dict(color="#dc2626", dash="dot"),
    annotation_text=f"your plant: {cf*100:.0f}%", annotation_position="top left",
)
fig_cf.update_yaxes(title="Capacity factor (%)", range=[0, 100], automargin=True)
fig_cf.update_xaxes(tickangle=-35)
fig_cf.update_layout(height=380, margin=dict(t=30, b=10), showlegend=False)
st.plotly_chart(fig_cf, width="stretch")

st.caption(
    "Typical European values, rounded. Note that a low capacity factor is not automatically "
    "a bad thing: an open-cycle gas turbine at 8% is doing exactly the job it was built for "
    "(covering the few hundred most expensive hours of the year), while a nuclear plant at "
    "8% would be a financial catastrophe. Which is which depends on the cost structure, "
    "which is what the screening-curve page is about."
)

# Full width, not side by side: page_link truncates its label to the column it sits in.
st.page_link(
    "pages/3_LCOE_and_Investment.py",
    label="→ Full-load hours are the single biggest driver of LCOE: try yours on the LCOE & Investment Calculator",
)
st.page_link(
    "pages/11_Screening_Curves.py",
    label="→ Which technology wins at which full-load hours: Screening Curves & Generation Mix",
)

st.divider()

# =========================================================================================
# 3. The energy chain: primary -> final -> useful -> services
# =========================================================================================
st.header("3. From primary energy to an energy service")

st.markdown(
    """
Energy balances (the ones published by the IEA, Eurostat or a national statistics office)
track the same energy through four stages. Each arrow between them loses something:
"""
)

equation(
    r"E_{\text{final}} = \eta_{\text{tr}}\,E_{\text{primary}} \qquad "
    r"E_{\text{useful}} = \eta_{\text{use}}\,E_{\text{final}} \qquad "
    r"\eta_{\text{total}} = \eta_{\text{tr}}\cdot\eta_{\text{use}}",
    {
        "E_{\\text{primary}}": "primary energy: energy as found in nature (coal in the ground, wind through a rotor plane, uranium ore).",
        "E_{\\text{final}}": "final energy: energy as delivered to and paid for by the consumer (electricity at the meter, petrol in the tank).",
        "E_{\\text{useful}}": "useful energy: what comes out of your appliance (heat in the room, motion of the car).",
        "\\eta_{\\text{tr}}": "transformation efficiency: power stations, refineries, grid losses.",
        "\\eta_{\\text{use}}": "end-use efficiency: the boiler, engine or motor in your building.",
        "\\eta_{\\text{total}}": "overall chain efficiency: the fraction of the dug-up energy that does the job you wanted.",
    },
)
st.caption(
    "The fourth stage, the **energy service** itself (a warm room, a delivered tonne-kilometre, "
    "a lit office), has no energy unit at all: it is the thing you actually wanted, and two "
    "chains delivering the same service can consume wildly different primary energy. That is "
    "the entire argument for electrification, and section 4 below makes it numerically."
)

e1, e2, e3 = st.columns(3)
with e1:
    primary_in = st.number_input("Primary energy input (PJ)", value=100.0, min_value=0.1, step=10.0)
with e2:
    eta_tr = st.slider("Transformation efficiency η_tr", 0.05, 1.0, 0.40, 0.01,
                       help="A coal plant is ≈ 0.40, a modern CCGT ≈ 0.60, a refinery ≈ 0.90, "
                            "and (by the accounting convention in section 5) wind and solar are 1.0.")
with e3:
    eta_use = st.slider("End-use efficiency η_use", 0.05, 1.0, 0.75, 0.01,
                        help="An incandescent bulb is ≈ 0.05, a petrol engine ≈ 0.25, "
                             "an electric motor ≈ 0.90, a gas boiler ≈ 0.90.")

final_e = primary_in * eta_tr
useful_e = final_e * eta_use
eta_total = eta_tr * eta_use
loss_tr = primary_in - final_e
loss_use = final_e - useful_e

sk1, sk2, sk3, sk4 = st.columns(4)
sk1.metric("Primary", f"{primary_in:,.1f} PJ")
# Plain ASCII minus: Streamlit reads the sign off the delta string to pick the arrow, and a
# Unicode minus makes a loss render as an upward (positive) delta.
sk2.metric("Final", f"{final_e:,.1f} PJ", delta=f"-{loss_tr:,.1f} PJ lost")
sk3.metric("Useful", f"{useful_e:,.1f} PJ", delta=f"-{loss_use:,.1f} PJ lost")
sk4.metric("Overall efficiency", f"{eta_total*100:.1f} %")

# Node positions are left to Plotly: pinning x/y pushed the labels on top of their own
# nodes and links, which made the two loss branches unreadable.
sankey = go.Figure(go.Sankey(
    node=dict(
        pad=30, thickness=20,
        label=["Primary energy", "Final energy", "Useful energy",
               "Transformation losses", "End-use losses"],
        color=["#1e3a8a", "#2563eb", "#16a34a", "#f87171", "#fca5a5"],
    ),
    link=dict(
        source=[0, 0, 1, 1],
        target=[1, 3, 2, 4],
        value=[final_e, loss_tr, useful_e, loss_use],
        color=["#bfdbfe", "#fecaca", "#bbf7d0", "#fecaca"],
        hovertemplate="%{source.label} → %{target.label}: %{value:.1f} PJ<extra></extra>",
    ),
))
sankey.update_layout(height=400, margin=dict(t=25, b=15, l=15, r=15),
                     font=dict(size=13, color="#1f2937"))
st.plotly_chart(sankey, width="stretch")

st.latex(
    rf"\eta_{{\text{{total}}}} = {eta_tr:.2f} \times {eta_use:.2f} = \mathbf{{{eta_total:.3f}}}"
    rf"\qquad E_{{\text{{useful}}}} = {primary_in:,.1f} \times {eta_total:.3f} "
    rf"= \mathbf{{{useful_e:,.1f}}}\ \mathrm{{PJ}}"
)
st.caption(
    f"Run it backwards and the point lands harder: to deliver **1 PJ** of useful energy "
    f"through this chain you must extract **{1/eta_total:,.2f} PJ** of primary energy. "
    "Efficiency improvements at the *end* of the chain are worth the most, because they are "
    "multiplied by every loss upstream of them."
)

st.divider()

# =========================================================================================
# 4. Same service, two chains
# =========================================================================================
st.header("4. Same service, two chains: why electrification saves energy")

st.markdown(
    """
Heating a room is an *energy service*. You can buy it by burning gas in the room, or by
running a heat pump on electricity that was generated somewhere else. The second chain has
more conversion steps and a worse-looking transformation efficiency, and still usually
wins, because a heat pump does not *make* heat: it moves it, and can deliver several units
of heat per unit of electricity.
"""
)

equation(
    r"E^{\text{boiler}}_{\text{primary}} = \frac{Q}{\eta_{\text{boiler}}} \qquad "
    r"E^{\text{HP}}_{\text{primary}} = \frac{Q}{COP \cdot \eta_{\text{grid}}} \qquad "
    r"COP^{*} = \frac{\eta_{\text{boiler}}}{\eta_{\text{grid}}}",
    {
        "Q": "the energy service: useful heat delivered to the room, in MWh.",
        "\\eta_{\\text{boiler}}": "gas boiler efficiency (modern condensing boilers reach ≈ 0.90-0.95).",
        "COP": "coefficient of performance: heat delivered per unit of electricity consumed.",
        "\\eta_{\\text{grid}}": "efficiency of turning primary energy into delivered electricity, including generation and network losses.",
        "COP^{*}": "break-even COP: above this, the heat pump uses less primary energy than the boiler.",
    },
)

h1, h2, h3 = st.columns(3)
with h1:
    heat_demand = st.number_input("Heat demand Q (MWh/a)", value=20.0, min_value=0.1, step=1.0)
with h2:
    eta_boiler = st.slider("Gas boiler efficiency η_boiler", 0.5, 1.0, 0.90, 0.01)
with h3:
    cop = st.slider("Heat pump COP", 1.0, 6.0, 3.5, 0.1,
                    help="A real air-source heat pump averages ≈ 3 over a heating season; "
                         "a ground-source one ≈ 4.")

eta_grid = st.slider("Electricity chain efficiency η_grid", 0.05, 1.0, 0.45, 0.01,
                     help="Primary energy in, delivered electricity out. A fossil-heavy grid "
                          "is ≈ 0.40; under the accounting convention of section 5, wind and "
                          "solar electricity counts at 1.0, so a renewable grid pushes this up.")

boiler_primary = heat_demand / eta_boiler
hp_elec = heat_demand / cop
hp_primary = hp_elec / eta_grid
cop_star = eta_boiler / eta_grid
saving_pct = (boiler_primary - hp_primary) / boiler_primary * 100

r1, r2, r3 = st.columns(3)
r1.metric("Boiler: primary energy", f"{boiler_primary:,.1f} MWh/a")
r2.metric("Heat pump: primary energy", f"{hp_primary:,.1f} MWh/a",
          delta=f"{-saving_pct:.0f}%", delta_color="inverse")
r3.metric("Break-even COP", f"{cop_star:.2f}",
          delta="heat pump wins ✅" if cop > cop_star else "boiler wins ❌")

fig_chain = go.Figure()
fig_chain.add_trace(go.Bar(
    name="Useful heat delivered", x=["Gas boiler", "Heat pump"],
    y=[heat_demand, heat_demand], marker_color="#16a34a",
))
fig_chain.add_trace(go.Bar(
    name="Energy lost along the chain", x=["Gas boiler", "Heat pump"],
    y=[boiler_primary - heat_demand, max(hp_primary - heat_demand, 0.0)], marker_color="#f87171",
))
fig_chain.update_layout(
    barmode="stack", height=340, margin=dict(t=30, b=10),
    yaxis_title="Primary energy (MWh/a)",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
)
st.plotly_chart(fig_chain, width="stretch")

st.latex(
    rf"E^{{\text{{boiler}}}}_{{\text{{primary}}}} = \frac{{{heat_demand:,.1f}}}{{{eta_boiler:.2f}}} "
    rf"= \mathbf{{{boiler_primary:,.1f}}}\ \mathrm{{MWh}} \qquad "
    rf"E^{{\text{{HP}}}}_{{\text{{primary}}}} = \frac{{{heat_demand:,.1f}}}{{{cop:.1f} \times {eta_grid:.2f}}} "
    rf"= \mathbf{{{hp_primary:,.1f}}}\ \mathrm{{MWh}}"
)

if cop > cop_star:
    st.success(
        f"At COP {cop:.1f} the heat pump delivers the same {heat_demand:,.1f} MWh of heat for "
        f"**{saving_pct:.0f}% less primary energy**, even though its electricity is generated at "
        f"only {eta_grid*100:.0f}% efficiency. The break-even is COP = "
        f"η_boiler / η_grid = {cop_star:.2f}."
    )
else:
    st.warning(
        f"At COP {cop:.1f} the heat pump is *below* the break-even COP of {cop_star:.2f}, so on "
        f"these assumptions it burns more primary energy than the boiler. Push the grid "
        "efficiency or the COP up and watch the verdict flip: this is exactly why heat-pump "
        "policy and grid decarbonisation are argued about together."
    )

st.divider()

# =========================================================================================
# 5. How renewables get counted
# =========================================================================================
st.header("5. The accounting trap: how renewable electricity enters a primary energy balance")

st.markdown(
    """
A wind turbine has no fuel. So when a statistician adds it to a national *primary* energy
balance, they have to invent a number, and there are two established conventions that
disagree by a factor of roughly two and a half. Neither is wrong; they answer different
questions, and headlines quoting "renewables are only X% of energy" almost never say which
one they used.
"""
)

conv1, conv2 = st.columns(2)
with conv1:
    with st.container(border=True):
        st.markdown("**A · Physical energy content (fictive efficiency)**")
        st.caption(
            "Used by the IEA and Eurostat. Wind, solar and hydro electricity is booked as "
            "primary energy 1-to-1 (an implied 100% efficiency), because the electricity *is* "
            "the physical energy captured. Nuclear is booked at an assumed thermal efficiency "
            "(≈33%), because its heat is measurable."
        )
with conv2:
    with st.container(border=True):
        st.markdown("**B · Partial substitution**")
        st.caption(
            "Used by BP/Energy Institute's Statistical Review, among others. Renewable "
            "electricity is booked as the fossil primary energy that *would* have been burnt "
            "to generate it, i.e. divided by the average fossil generation efficiency. This "
            "asks 'how much fossil fuel is this displacing?' instead."
        )

b1, b2, b3 = st.columns(3)
with b1:
    fossil_pj = st.number_input("Fossil & other primary energy (PJ/a)", value=9000.0, min_value=0.0, step=100.0,
                                help="Everything that already has a physical fuel input: coal, oil, gas, "
                                     "biomass, whether burnt for electricity, heat or transport.")
with b2:
    ren_twh = st.number_input("Renewable electricity generated (TWh/a)", value=250.0, min_value=0.0, step=10.0)
with b3:
    nuc_twh = st.number_input("Nuclear electricity generated (TWh/a)", value=60.0, min_value=0.0, step=10.0)

s1, s2 = st.columns(2)
with s1:
    eta_nuclear = st.slider("Assumed nuclear thermal efficiency", 0.20, 0.50, 0.33, 0.01)
with s2:
    eta_fossil_gen = st.slider("Average fossil generation efficiency (method B)", 0.20, 0.60, 0.38, 0.01)

PJ_PER_TWH = 3.6

ren_pj = ren_twh * PJ_PER_TWH
nuc_pj_A = nuc_twh * PJ_PER_TWH / eta_nuclear
ren_pj_A = ren_pj                                   # counted 1-to-1
ren_pj_B = ren_pj / eta_fossil_gen                  # counted as displaced fossil fuel

total_A = fossil_pj + ren_pj_A + nuc_pj_A
total_B = fossil_pj + ren_pj_B + nuc_pj_A
share_A = ren_pj_A / total_A * 100 if total_A else 0.0
share_B = ren_pj_B / total_B * 100 if total_B else 0.0

m1, m2, m3 = st.columns(3)
m1.metric("Renewable share, method A", f"{share_A:.1f} %")
m2.metric("Renewable share, method B", f"{share_B:.1f} %",
          delta=f"{share_B - share_A:+.1f} pp vs A")
m3.metric("Same physical wind farms", f"{ren_twh:,.0f} TWh",
          delta="identical in both", delta_color="off")

st.latex(
    rf"\text{{A: }} \frac{{{ren_pj:,.0f}}}{{{fossil_pj:,.0f} + {ren_pj_A:,.0f} + {nuc_pj_A:,.0f}}} "
    rf"= \mathbf{{{share_A:.1f}\%}} \qquad "
    rf"\text{{B: }} \frac{{{ren_pj:,.0f}/{eta_fossil_gen:.2f}}}"
    rf"{{{fossil_pj:,.0f} + {ren_pj_B:,.0f} + {nuc_pj_A:,.0f}}} = \mathbf{{{share_B:.1f}\%}}"
)

fig_acc = go.Figure()
for label, ren_val, total_val in [("Method A\n(physical content)", ren_pj_A, total_A),
                                   ("Method B\n(partial substitution)", ren_pj_B, total_B)]:
    fig_acc.add_trace(go.Bar(name=label, x=["Renewable primary", "Total primary"],
                              y=[ren_val, total_val]))
fig_acc.update_layout(
    barmode="group", height=340, margin=dict(t=30, b=10),
    yaxis_title="PJ/a",
    legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="left", x=0),
)
st.plotly_chart(fig_acc, width="stretch")

st.info(
    f"💡 The same {ren_twh:,.0f} TWh of wind and solar is worth **{ren_pj_A:,.0f} PJ** under "
    f"method A and **{ren_pj_B:,.0f} PJ** under method B, a factor of "
    f"{1/eta_fossil_gen:.2f}×, purely from the accounting convention. Method A is also why "
    "a country that closes a coal plant and replaces it with wind appears to *shrink* its "
    "primary energy consumption: the 60% of the coal's energy that used to be thrown away as "
    "waste heat disappears from the statistics along with the plant."
)

st.divider()

# =========================================================================================
# 6. Check yourself
# =========================================================================================
st.header("6. Check yourself")

st.caption(
    "Five questions, all computed live from the numbers you set above: change any slider "
    "and the correct answers change with it. Work them out on paper first, then check. "
    "Answers are accepted within 3%."
)

q1c, q2c, q3c = st.columns(3)
ans_flh = q1c.number_input("a) Your plant's full-load hours (h/a)", value=None, key="eb_flh")
ans_cf = q2c.number_input("b) Its capacity factor (%)", value=None, key="eb_cf")
ans_pj = q3c.number_input("c) Its annual generation, in TJ", value=None, key="eb_tj")
q4c, q5c = st.columns(2)
ans_backwards = q4c.number_input(
    "d) Primary energy needed for 1 PJ of useful energy in section 3's chain (PJ)",
    value=None, key="eb_back",
)
ans_share = q5c.number_input("e) Renewable primary share under method A (%)", value=None, key="eb_share")

if st.button("✅ Check my answers", key="eb_check"):
    graded_check([
        ("a) full-load hours", ans_flh, flh, " h/a"),
        ("b) capacity factor", ans_cf, cf * 100, " %"),
        ("c) generation in TJ", ans_pj, gen_mwh * 3.6e9 / 1e12, " TJ"),
        ("d) primary for 1 PJ useful", ans_backwards, 1 / eta_total, " PJ"),
        ("e) renewable share, method A", ans_share, share_A, " %"),
    ])

with st.expander("💡 Show the working"):
    st.markdown(
        rf"""
**a)** $FLH = CF \times 8760 = {cf:.3f} \times 8760 = {flh:,.0f}$ h/a. Equivalently
$E / P_{{\max}} = {gen_mwh:,.0f}\,\text{{MWh}} / {cap_mw:,.0f}\,\text{{MW}}$: the hours cancel
out of the units, which is the quickest way to remember this one.

**b)** $CF = E / (P_{{\max}} \cdot 8760) = {gen_mwh:,.0f} / ({cap_mw:,.0f} \times 8760)
= {cf:.3f} = {cf*100:.1f}\%$.

**c)** {gen_mwh:,.0f} MWh $\times\ 3.6\times10^{{9}}$ J/MWh $= {gen_mwh*3.6e9:.4g}$ J
$= {gen_mwh*3.6e9/1e12:,.4g}$ TJ. (1 MWh = 3.6 GJ, so MWh → TJ is simply $\times 0.0036$.)

**d)** Run the chain backwards: $E_{{\text{{primary}}}} = E_{{\text{{useful}}}} /
\eta_{{\text{{total}}}} = 1 / ({eta_tr:.2f} \times {eta_use:.2f}) = {1/eta_total:,.2f}$ PJ.

**e)** Method A books renewable electricity 1-to-1: {ren_twh:,.0f} TWh $\times$ 3.6
$= {ren_pj:,.0f}$ PJ, over a total of {total_A:,.0f} PJ (fossil {fossil_pj:,.0f} + renewable
{ren_pj_A:,.0f} + nuclear {nuc_twh:,.0f} TWh / {eta_nuclear:.2f} $\times$ 3.6 =
{nuc_pj_A:,.0f}), giving {share_A:.1f}%.
"""
    )

st.divider()

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Every price on every other page is a price per unit of energy.** A €/MWh number is
  meaningless until you know how many MWh the thing produces, which is section 2's job.
- **Capacity factor is a technology's personality, not a quality score.** Peakers are
  supposed to have low ones. What matters is whether the cost structure matches the
  running pattern, which is exactly the trade-off the screening-curve page draws.
- **Efficiency gains compound backwards up the chain.** One unit of useful energy saved at
  the appliance saves 1/η_total units of primary energy at the mine, so end-use efficiency
  is the highest-leverage place to intervene.
- **Electrification can raise electricity demand while lowering total energy demand.**
  Section 4 is that claim in numbers: the heat pump consumes electricity the boiler did
  not, and still needs less primary energy overall.
- **Never quote a "share of primary energy" without saying which convention.** Section 5's
  two methods differ by a factor of ≈2.6 on identical physical wind farms.
        """
    )

st.page_link("pages/1_Merit_Order_Simulator.py",
             label="→ Next: now that the units are solid, see how these MWh get priced: Merit Order Simulator")
st.page_link("pages/7_Quiz_Challenge.py",
             label="→ Test it: the Quiz Challenge has an Energy Balances topic")
