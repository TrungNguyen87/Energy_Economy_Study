import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="Merit Order Simulator", page_icon="📊", layout="wide")

st.title("📊 Merit Order Simulator")

st.markdown(
    """
The **merit order** is what you get when you line up every generator in a market from
*cheapest marginal cost* to *most expensive*. As demand rises, the market has to call on
more and more expensive plants to meet it — and (in a competitive market) **every
generator gets paid the marginal cost of the last, most expensive plant needed**: the
**market clearing price**.

Set up your fleet below, choose how much wind and solar are blowing/shining, and drag the
demand slider to see the price move.
"""
)

st.latex(r"p^{*} = c_{\text{marginal plant}}(\text{last GW needed to meet demand})")
st.caption(
    "**p\\*** = the market clearing price. **Marginal plant** = the *most expensive* plant "
    "still needed to cover the last GW of demand — everyone dispatched gets paid this same "
    "price, however cheap they actually are (their profit is the gap = **contribution margin**)."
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
        use_container_width=True,
        key="fleet_editor",
    )
    st.session_state.fleet = edited

    st.subheader("2. Weather")
    wind_cf = st.slider("Wind availability (capacity factor)", 0.0, 1.0, 0.6, 0.05)
    solar_cf = st.slider("Solar availability (capacity factor)", 0.0, 1.0, 0.3, 0.05)

    st.subheader("3. Demand")
    demand = st.slider("System demand (GW)", 0.0, 80.0, 45.0, 1.0)

    co2_price = st.slider(
        "CO₂ price (€/tCO₂) — shifts fossil marginal costs up",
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
    st.plotly_chart(fig, use_container_width=True)

    if clearing_price is None and demand >= total_capacity:
        st.error(
            f"⚠️ Demand ({demand:.0f} GW) exceeds total available capacity "
            f"({total_capacity:.1f} GW) — this is **load shedding** territory. "
            "In real markets the price would jump to the Value of Lost Load (VOLL), "
            "often thousands of €/MWh."
        )
    elif clearing_price is not None:
        st.success(f"**Market clearing price: {clearing_price:.1f} €/MWh** — set by the "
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
    st.dataframe(show.round(2), use_container_width=True, hide_index=True)

with st.expander("💡 What should I notice? (click to reveal hints)"):
    st.markdown(
        """
- **Drag wind/solar availability to 0, then back to 1.** Notice the whole supply stack
  shifts right and the clearing price falls — this is the **merit order effect**.
  Zero-marginal-cost renewables push expensive plants out of the market.
- **Raise the CO₂ price.** Lignite and coal move right (get more expensive) faster than
  gas, because they emit more CO₂ per MWh. At a high enough CO₂ price, gas can overtake
  coal in the merit order (`ee-4-electricity_markets`, "What CO₂ price to switch gas and
  lignite?" — try to find that crossover yourself!).
- **Push demand right up near total capacity.** Watch what happens to the price as you
  approach the last, most expensive plant (a peaker) — small increases in demand cause
  large price increases. This is why electricity prices can spike so violently.
- Every dispatched generator is paid the **same clearing price**, regardless of its own
  cost — the difference between the price and its marginal cost is its **contribution
  margin**, which it uses to pay off its fixed costs.
        """
    )
