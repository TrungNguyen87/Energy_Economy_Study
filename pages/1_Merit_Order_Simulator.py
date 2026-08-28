import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Merit Order Simulator", page_icon="📊", layout="wide")

st.title("📊 Merit Order Simulator")

st.markdown(
    """
The **merit order** is what you get when you line up every generator in a market from
*cheapest marginal cost* to *most expensive*. As demand rises, the market has to call on
more and more expensive plants to meet it, and (in a competitive market) **every
generator gets paid the marginal cost of the last, most expensive plant needed**: the
**market clearing price**.

Set up your fleet below, choose how much wind and solar are blowing/shining, and drag the
demand slider to see the price move.
"""
)

st.subheader("The model in three equations")
st.caption(
    "Each of the three sliders below feeds exactly one of these equations. Nothing else is "
    "going on: change a slider and you are changing one of these inputs."
)

m1, m2, m3 = st.columns(3)
with m1:
    st.markdown("**① Weather → what is available**")
    st.latex(r"\hat{P}_i = P_i^{\mathrm{nom}} \times CF_i")
    st.caption(
        "The **Weather** sliders set $CF_i$, the capacity factor of wind and solar. A 20 GW "
        "wind fleet at $CF=0.6$ can only offer 12 GW into this hour. Every other technology "
        "has $CF=1$ here, so its available capacity is its nameplate capacity."
    )
with m2:
    st.markdown("**② CO₂ price → what it costs to run**")
    st.latex(r"c_i^{\mathrm{eff}} = c_i + e_i \times p_{CO_2}")
    st.caption(
        "The **CO₂ price** slider sets $p_{CO_2}$. Each technology has its own emission "
        "intensity $e_i$ in tCO₂/MWh, so a carbon price raises dirty plants' costs faster "
        "than clean ones. This is what can re-order the stack."
    )
with m3:
    st.markdown("**③ Demand → who sets the price**")
    st.latex(r"p^{*} = c_m^{\mathrm{eff}}, \quad m = \min\Big\{k: \sum_{i \le k}\hat{P}_i \ge D\Big\}")
    st.caption(
        "The **Demand** slider sets $D$. Sort plants by $c^{\\mathrm{eff}}$, add up capacity "
        "until you reach $D$, and the plant you stop on is the marginal plant $m$. Its cost "
        "is the price *everyone* gets paid."
    )

with st.expander("What each symbol means"):
    st.markdown(
        """
| Symbol | Meaning |
|---|---|
| $P_i^{\\mathrm{nom}}$ | Plant $i$'s nameplate capacity in GW, the "Capacity" column in your fleet table. |
| $CF_i$ | Capacity factor: the fraction of nameplate actually available this hour. Set by the weather sliders for wind and solar. |
| $\\hat{P}_i$ | Available capacity: what plant $i$ can actually offer into this hour. |
| $c_i$ | Plant $i$'s fuel and O&M marginal cost in €/MWh, before any carbon price. |
| $e_i$ | Emission intensity in tCO₂ per MWh of electricity. Zero for wind, solar and nuclear. |
| $p_{CO_2}$ | The CO₂ price in €/tCO₂. |
| $c_i^{\\mathrm{eff}}$ | Effective marginal cost: what it actually costs to run plant $i$ once carbon is priced. |
| $D$ | System demand in GW. Treated as perfectly inelastic, a vertical line on the chart. |
| $m$ | The marginal plant: the last and most expensive one needed to meet $D$. |
| $p^{*}$ | The market clearing price in €/MWh, paid to every dispatched generator. |
        """
    )

DEFAULT_FLEET = pd.DataFrame(
    [
        {"Technology": "Wind", "Capacity (GW)": 20.0, "Marginal cost (€/MWh)": 0.0},
        {"Technology": "Solar", "Capacity (GW)": 15.0, "Marginal cost (€/MWh)": 0.0},
        {"Technology": "Nuclear", "Capacity (GW)": 8.0, "Marginal cost (€/MWh)": 16.0},
        {"Technology": "Lignite", "Capacity (GW)": 12.0, "Marginal cost (€/MWh)": 25.0},
        {"Technology": "Hard Coal", "Capacity (GW)": 10.0, "Marginal cost (€/MWh)": 45.0},
        {"Technology": "Gas CCGT", "Capacity (GW)": 15.0, "Marginal cost (€/MWh)": 65.0},
        {"Technology": "Gas OCGT", "Capacity (GW)": 8.0, "Marginal cost (€/MWh)": 110.0},
    ]
)

if "fleet" not in st.session_state:
    st.session_state.fleet = DEFAULT_FLEET.copy()

left, right = st.columns([1.1, 1.5])

with left:
    st.subheader("1. Your fleet")
    st.caption(
        "Edit capacities and marginal costs directly in the table (double-click a cell). "
        "Wind and Solar rows are scaled by the weather sliders below."
    )
    edited = st.data_editor(
        st.session_state.fleet,
        num_rows="dynamic",
        width='stretch',
        key="fleet_editor",
    )
    st.session_state.fleet = edited

    st.subheader("2. Weather")
    wind_cf = st.slider("Wind availability (capacity factor)", 0.0, 1.0, 0.6, 0.05)
    solar_cf = st.slider("Solar availability (capacity factor)", 0.0, 1.0, 0.3, 0.05)

    st.subheader("3. Demand")
    demand = st.slider("System demand (GW)", 0.0, 80.0, 45.0, 1.0)

    co2_price = st.slider(
        "CO₂ price (€/tCO₂): shifts fossil marginal costs up",
        0, 200, 0, 5,
        help="Roughly: lignite +0.9 t/MWh, hard coal +0.8 t/MWh, CCGT +0.35 t/MWh, "
             "OCGT +0.55 t/MWh. Nuclear, wind and solar are unaffected.",
    )

EMISSION_FACTORS = {
    "Lignite": 0.90,
    "Hard Coal": 0.80,
    "Gas CCGT": 0.35,
    "Gas OCGT": 0.55,
}

fleet = st.session_state.fleet.copy()
fleet = fleet.dropna(subset=["Technology"])
fleet["Available capacity (GW)"] = fleet["Capacity (GW)"]
fleet.loc[fleet["Technology"] == "Wind", "Available capacity (GW)"] = (
    fleet.loc[fleet["Technology"] == "Wind", "Capacity (GW)"] * wind_cf
)
fleet.loc[fleet["Technology"] == "Solar", "Available capacity (GW)"] = (
    fleet.loc[fleet["Technology"] == "Solar", "Capacity (GW)"] * solar_cf
)

fleet["Effective marginal cost (€/MWh)"] = fleet.apply(
    lambda r: r["Marginal cost (€/MWh)"] + EMISSION_FACTORS.get(r["Technology"], 0.0) * co2_price,
    axis=1,
)

fleet = fleet.sort_values("Effective marginal cost (€/MWh)").reset_index(drop=True)
fleet["Cumulative capacity (GW)"] = fleet["Available capacity (GW)"].cumsum()
fleet["Start (GW)"] = fleet["Cumulative capacity (GW)"] - fleet["Available capacity (GW)"]

total_capacity = fleet["Available capacity (GW)"].sum()

# Determine clearing price & dispatch
dispatched = fleet[fleet["Start (GW)"] < demand].copy()
if len(dispatched):
    marginal_unit = dispatched.iloc[-1]
    remaining = demand - marginal_unit["Start (GW)"]
    dispatched.loc[dispatched.index[-1], "Dispatched (GW)"] = min(
        remaining, marginal_unit["Available capacity (GW)"]
    )
    dispatched.loc[dispatched.index[:-1], "Dispatched (GW)"] = dispatched.loc[
        dispatched.index[:-1], "Available capacity (GW)"
    ]
    if demand >= total_capacity:
        clearing_price = None  # blackout / load shedding
    else:
        clearing_price = marginal_unit["Effective marginal cost (€/MWh)"]
else:
    clearing_price = 0.0 if demand <= 0 else None

with right:
    st.subheader("Supply stack & market clearing")

    colors = {
        "Wind": "#22c55e", "Solar": "#facc15", "Nuclear": "#8b5cf6",
        "Lignite": "#78350f", "Hard Coal": "#44403c", "Gas CCGT": "#f97316",
        "Gas OCGT": "#ef4444",
    }

    # Build the merit-order supply curve as a staircase of rectangles (one per plant)
    fig = go.Figure()
    for _, row in fleet.iterrows():
        if row["Available capacity (GW)"] <= 0:
            continue
        fig.add_shape(
            type="rect",
            x0=row["Start (GW)"], x1=row["Cumulative capacity (GW)"],
            y0=0, y1=row["Effective marginal cost (€/MWh)"],
            fillcolor=colors.get(row["Technology"], "#64748b"),
            opacity=0.85, line=dict(width=1, color="white"),
        )
        fig.add_annotation(
            x=(row["Start (GW)"] + row["Cumulative capacity (GW)"]) / 2,
            y=row["Effective marginal cost (€/MWh)"] + max(fleet["Effective marginal cost (€/MWh)"]) * 0.03,
            text=row["Technology"], showarrow=False, font=dict(size=10),
        )

    fig.add_vline(x=demand, line=dict(color="#2563eb", width=3, dash="dash"))
    fig.add_annotation(x=demand, y=max(fleet["Effective marginal cost (€/MWh)"], default=100) * 1.05,
                        text=f"Demand = {demand:.0f} GW", showarrow=False, font=dict(color="#2563eb"))

    if clearing_price is not None:
        fig.add_hline(y=clearing_price, line=dict(color="#dc2626", width=2, dash="dot"))
        fig.add_annotation(
            x=total_capacity * 0.02, y=clearing_price,
            text=f"Clearing price ≈ {clearing_price:.1f} €/MWh",
            showarrow=False, font=dict(color="#dc2626"), xanchor="left", yshift=10,
        )

    fig.update_xaxes(title="Cumulative capacity (GW)", range=[0, max(total_capacity, demand) * 1.05])
    fig.update_yaxes(title="Marginal cost (€/MWh)",
                      range=[0, max(fleet["Effective marginal cost (€/MWh)"].max() * 1.2, 50)])
    fig.update_layout(height=480, showlegend=False, margin=dict(t=30, b=10))
    st.plotly_chart(fig, width='stretch')

    if clearing_price is None and demand >= total_capacity:
        st.error(
            f"⚠️ Demand ({demand:.0f} GW) exceeds total available capacity "
            f"({total_capacity:.1f} GW). This is **load shedding** territory. "
            "In real markets the price would jump to the Value of Lost Load (VOLL), "
            "often thousands of €/MWh."
        )
    elif clearing_price is not None:
        st.success(f"**Market clearing price: {clearing_price:.1f} €/MWh**, set by the "
                    f"marginal (most expensive dispatched) plant: **{dispatched.iloc[-1]['Technology']}**.")

st.divider()
st.subheader("Dispatch & revenue table")

if len(dispatched):
    show = dispatched[
        ["Technology", "Available capacity (GW)", "Dispatched (GW)",
         "Effective marginal cost (€/MWh)"]
    ].copy()
    if clearing_price is not None:
        show["Revenue (€/h, ×1000 for GW)"] = (show["Dispatched (GW)"] * clearing_price).round(1)
        show["Contribution margin (€/MWh)"] = (clearing_price - show["Effective marginal cost (€/MWh)"]).round(1)
    st.dataframe(show.round(2), width='stretch', hide_index=True)

st.divider()
st.subheader("How today's numbers were produced")
st.caption(
    "Every line below is computed from the sliders you set above. Move a slider and this "
    "whole derivation recalculates, so you can watch which step your change travels through."
)

t1, t2, t3 = st.tabs(["① Weather", "② CO₂ price", "③ Demand"])

WEATHER_CF = {"Wind": wind_cf, "Solar": solar_cf}

with t1:
    st.caption("Weather → available capacity")
    st.latex(r"\hat{P}_i = P_i^{\mathrm{nom}} \times CF_i")
    st.markdown(f"With **wind at {wind_cf:.0%}** and **solar at {solar_cf:.0%}** of nameplate:")
    any_weather = False
    for _, r in fleet.iterrows():
        tech = r["Technology"]
        if tech in WEATHER_CF:
            any_weather = True
            st.latex(
                rf"\hat{{P}}_{{\mathrm{{{tech}}}}} = {r['Capacity (GW)']:g} \times "
                rf"{WEATHER_CF[tech]:.2f} = \mathbf{{{r['Available capacity (GW)']:.2f}}}\ \mathrm{{GW}}"
            )
    if not any_weather:
        st.info("No Wind or Solar rows in your fleet, so the weather sliders have nothing to act on.")
    st.markdown(
        f"Everything else keeps its full nameplate capacity. Total capacity offered into "
        f"this hour: **{total_capacity:.2f} GW**."
    )
    if wind_cf < 0.2 or solar_cf < 0.2:
        st.info(
            "You have set a low-renewables hour. This is the *Dunkelflaute* case: little wind, "
            "little sun, and the whole stack shifts left so expensive plants have to run."
        )

with t2:
    st.caption("CO₂ price → effective cost")
    st.latex(r"c_i^{\mathrm{eff}} = c_i + e_i \times p_{CO_2}")
    if co2_price == 0:
        st.markdown(
            "The CO₂ price is currently **0 €/t**, so this step changes nothing: every plant's "
            "effective cost equals its fuel and O&M cost. Raise the slider to see the stack "
            "re-order."
        )
    else:
        st.markdown(f"With the CO₂ price at **{co2_price} €/t**:")
    for _, r in fleet.iterrows():
        tech = r["Technology"]
        e = EMISSION_FACTORS.get(tech, 0.0)
        if e > 0:
            st.latex(
                rf"c^{{\mathrm{{eff}}}}_{{\mathrm{{{tech}}}}} = {r['Marginal cost (€/MWh)']:g} + "
                rf"{e:g} \times {co2_price:g} = \mathbf{{{r['Effective marginal cost (€/MWh)']:.1f}}}"
                rf"\ \mathrm{{€/MWh}}"
            )
    st.caption(
        "Wind, solar and nuclear have $e_i = 0$, so a carbon price never moves them. That "
        "asymmetry is the entire point of carbon pricing."
    )
    st.markdown("**Switching point.** Two plants swap places in the merit order when their "
                "effective costs are equal, which happens at the CO₂ price:")
    st.latex(r"p_{CO_2}^{\mathrm{switch}} = \frac{c_1 - c_2}{e_2 - e_1}")
    st.caption(
        "For the default lignite (25 €/MWh, 0.90 t/MWh) and gas CCGT (65 €/MWh, 0.35 t/MWh): "
        "$(65-25)/(0.90-0.35) \\approx 73$ €/t. Above roughly that price, gas becomes cheaper "
        "to run than lignite. Drag the CO₂ slider past it and watch the two blocks swap."
    )

with t3:
    st.caption("Demand → clearing price")
    st.latex(r"p^{*} = c_m^{\mathrm{eff}}, \quad m = \min\Big\{k: \sum_{i \le k}\hat{P}_i \ge D\Big\}")
    st.markdown(
        f"Sorted cheapest first, capacity is added up until it reaches demand of "
        f"**{demand:.0f} GW**:"
    )
    ladder = fleet[["Technology", "Effective marginal cost (€/MWh)",
                    "Available capacity (GW)", "Cumulative capacity (GW)"]].copy()
    ladder["Status"] = [
        "MARGINAL, sets the price" if (row["Start (GW)"] < demand <= row["Cumulative capacity (GW)"])
        else ("running (infra-marginal)" if row["Cumulative capacity (GW)"] <= demand
              else "not needed this hour")
        for _, row in fleet.iterrows()
    ]
    st.dataframe(ladder.round(2), width='stretch', hide_index=True)

    if clearing_price is not None and len(dispatched):
        mu = dispatched.iloc[-1]
        st.latex(
            rf"\sum \hat{{P}} \ \text{{reaches}}\ {demand:.0f}\ \mathrm{{GW}}\ \text{{inside}}\ "
            rf"\mathbf{{{mu['Technology']}}} \;\Rightarrow\; p^{{*}} = "
            rf"\mathbf{{{clearing_price:.1f}}}\ \mathrm{{€/MWh}}"
        )
        st.markdown("Each running plant then earns a **contribution margin** of $p^{*} - c_i^{\\mathrm{eff}}$:")
        for _, r in dispatched.iterrows():
            cm = clearing_price - r["Effective marginal cost (€/MWh)"]
            st.latex(
                rf"\text{{{r['Technology']}}}:\quad {clearing_price:.1f} - "
                rf"{r['Effective marginal cost (€/MWh)']:.1f} = \mathbf{{{cm:.1f}}}\ \mathrm{{€/MWh}}"
            )
        st.caption(
            "The marginal plant always earns exactly zero margin. That is what makes it "
            "marginal: it is indifferent between running and not."
        )
    else:
        st.warning(
            f"Demand of {demand:.0f} GW is not met by the {total_capacity:.2f} GW available, "
            "so no plant is marginal. There is no market price in this state, only rationing."
        )

st.page_link("pages/15_Carbon_Market_Simulator.py",
              label="→ Related: see how the CO₂ price on this page might get set in the first place: Carbon Market Simulator")

with st.expander("💡 What should I notice? (click to reveal hints)"):
    st.markdown(
        """
- **Drag wind/solar availability to 0, then back to 1.** Notice the whole supply stack
  shifts right and the clearing price falls: this is the **merit order effect**.
  Zero-marginal-cost renewables push expensive plants out of the market.
- **Raise the CO₂ price.** Lignite and coal move right (get more expensive) faster than
  gas, because they emit more CO₂ per MWh. At a high enough CO₂ price, gas can overtake
  coal in the merit order (`ee-4-electricity_markets`, "What CO₂ price to switch gas and
  lignite?": try to find that crossover yourself!).
- **Push demand right up near total capacity.** Watch what happens to the price as you
  approach the last, most expensive plant (a peaker): small increases in demand cause
  large price increases. This is why electricity prices can spike so violently.
- Every dispatched generator is paid the **same clearing price**, regardless of its own
  cost. The difference between the price and its marginal cost is its **contribution
  margin**, which it uses to pay off its fixed costs.
        """
    )
