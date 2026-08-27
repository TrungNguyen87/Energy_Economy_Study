import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Screening Curves", page_icon="📐", layout="wide")

st.title("📐 Screening Curves & Generation Mix")

st.markdown(
    """
LCOE collapses a technology's whole cost structure into one €/MWh number, but that number
only means something once you've assumed how many hours a year the plant runs. A
**screening curve** keeps full-load hours (FLH) as the free variable instead: it plots
annual cost per kW of capacity *as a function of utilisation*, so you can see which
technology is cheapest **at every utilisation level**, not just one.
"""
)

equation(
    r"\text{Annual cost per kW} = \underbrace{I_0\!\cdot\! a(r,T) + B}_{\text{fixed, paid regardless of output}}"
    r"\; + \; \underbrace{o \cdot \tfrac{FLH}{1000}}_{\text{variable, scales with output}}",
    {
        r"I_0\cdot a(r,T)": "capex annualised over the plant's life, same annuity factor as the LCOE page.",
        "B": "fixed O&M (€/kW/a): paid whether the plant runs or not.",
        "o": "marginal/variable cost (€/MWh): fuel and carbon.",
        "FLH": "full-load hours this year: 0 (never runs) to 8,760 (runs every hour).",
    },
)

st.caption(
    "Every technology is a straight line in (FLH, annual cost) space: a high intercept "
    "and shallow slope favours high utilisation (baseload), a low intercept and steep "
    "slope favours low utilisation (peaking). The **lower envelope** of all the lines is "
    "the cheapest way to serve any given utilisation level, and where two lines cross is "
    "exactly where the cheaper choice switches."
)

DEFAULT_TECHS = pd.DataFrame(
    [
        {"Technology": "Gas OCGT", "Lifetime (a)": 30, "Capex (€/kW)": 400, "Fixed O&M (€/kW/a)": 15, "Marginal cost (€/MWh)": 54},
        {"Technology": "Gas CCGT", "Lifetime (a)": 30, "Capex (€/kW)": 800, "Fixed O&M (€/kW/a)": 20, "Marginal cost (€/MWh)": 37},
        {"Technology": "Hard Coal", "Lifetime (a)": 40, "Capex (€/kW)": 1200, "Fixed O&M (€/kW/a)": 30, "Marginal cost (€/MWh)": 32},
        {"Technology": "Nuclear", "Lifetime (a)": 50, "Capex (€/kW)": 3000, "Fixed O&M (€/kW/a)": 6, "Marginal cost (€/MWh)": 16},
    ]
)

COLORS = {
    "Gas OCGT": "#ef4444", "Gas CCGT": "#f97316", "Hard Coal": "#44403c",
    "Nuclear": "#8b5cf6", "Lignite": "#78350f", "Wind Onshore": "#22c55e", "Solar PV": "#facc15",
}
FALLBACK_COLORS = ["#0ea5e9", "#14b8a6", "#a855f7", "#f43f5e", "#84cc16"]

if "screening_techs" not in st.session_state:
    st.session_state.screening_techs = DEFAULT_TECHS.copy()

left, right = st.columns([1.1, 1.5])

with left:
    st.subheader("1. Your candidate technologies")
    st.caption("Same cost structure as the LCOE page: edit freely, add or remove rows.")
    edited = st.data_editor(
        st.session_state.screening_techs, num_rows="dynamic", use_container_width=True, key="tech_editor",
    )
    st.session_state.screening_techs = edited

    hurdle_rate = st.slider("Shared hurdle rate / WACC, r (%)", 0.0, 20.0, 6.0, 0.5) / 100

techs = st.session_state.screening_techs.dropna(subset=["Technology"]).reset_index(drop=True)

def annuity_factor(r, T):
    if r <= 0:
        return 1.0 / T
    pvf = (1 - (1 + r) ** (-T)) / r
    return 1.0 / pvf

techs["Annual fixed cost (€/kW/a)"] = techs.apply(
    lambda row: row["Capex (€/kW)"] * annuity_factor(hurdle_rate, row["Lifetime (a)"]) + row["Fixed O&M (€/kW/a)"],
    axis=1,
)

FLH_GRID = np.linspace(0, 8760, 877)
cost_matrix = np.array([
    row["Annual fixed cost (€/kW/a)"] + row["Marginal cost (€/MWh)"] * FLH_GRID / 1000
    for _, row in techs.iterrows()
])

if len(techs) == 0 or cost_matrix.size == 0:
    st.warning("Add at least one technology to see the screening curve.")
    st.stop()

winner_idx = np.argmin(cost_matrix, axis=0)
winner_names = techs["Technology"].values[winner_idx]

# collapse into contiguous (technology, flh_start, flh_end) segments along the lower envelope
segments = []
seg_start = 0
for i in range(1, len(FLH_GRID) + 1):
    if i == len(FLH_GRID) or winner_idx[i] != winner_idx[seg_start]:
        segments.append((techs["Technology"].iloc[winner_idx[seg_start]], FLH_GRID[seg_start], FLH_GRID[i - 1]))
        seg_start = i

with right:
    st.subheader("2. The screening curve: cheapest line wins at every FLH")
    fig = go.Figure()
    for i, (_, row) in enumerate(techs.iterrows()):
        color = COLORS.get(row["Technology"], FALLBACK_COLORS[i % len(FALLBACK_COLORS)])
        fig.add_trace(go.Scatter(
            x=FLH_GRID, y=cost_matrix[i], mode="lines", name=row["Technology"],
            line=dict(color=color, width=2.5),
        ))
    for _, flh_start, _ in segments[1:]:
        fig.add_vline(x=flh_start, line=dict(color="#94a3b8", dash="dot", width=1))

    fig.update_xaxes(title="Full-load hours (h/a)", range=[0, 8760])
    fig.update_yaxes(title="Annual cost (€/kW/a)")
    fig.update_layout(height=440, legend=dict(orientation="h", y=-0.2), margin=dict(t=20))
    st.plotly_chart(fig, use_container_width=True)

    st.markdown("**Who wins which utilisation band:**")
    band_cols = st.columns(len(segments)) if len(segments) <= 5 else [st.container()] * 1
    for j, (tech_name, flh_start, flh_end) in enumerate(segments):
        color = COLORS.get(tech_name, "#64748b")
        target = band_cols[j] if len(segments) <= 5 else st
        with target:
            st.markdown(
                f'<div style="border-left:4px solid {color};padding-left:8px;">'
                f'<b>{tech_name}</b><br><span style="font-size:0.85em;color:#64748b;">'
                f'{flh_start:.0f}–{flh_end:.0f} h/a</span></div>',
                unsafe_allow_html=True,
            )

if len(segments) >= 2:
    t1, flh1_start, flh1_end = segments[0]
    t2, flh2_start, flh2_end = segments[1]
    idx1 = techs.index[techs["Technology"] == t1][0]
    idx2 = techs.index[techs["Technology"] == t2][0]
    a1, o1 = techs.loc[idx1, "Annual fixed cost (€/kW/a)"], techs.loc[idx1, "Marginal cost (€/MWh)"]
    a2, o2 = techs.loc[idx2, "Annual fixed cost (€/kW/a)"], techs.loc[idx2, "Marginal cost (€/MWh)"]
    st.caption(
        f"💡 Worked crossover: **{t1}** and **{t2}** cost the same at "
        rf"$FLH = 1000 \times ({a2:.0f}-{a1:.0f})/({o1:g}-{o2:g}) \approx {flh1_end:.0f}$ h/a "
        f"— matches the boundary in the chart above."
    )

st.divider()
st.subheader("3. Map it onto a system: how much of each to build")
st.caption(
    "Approximate your system's residual load duration curve (demand sorted from the "
    "busiest hour of the year to the quietest) with two numbers and a shape, then read "
    "each technology's optimal capacity straight off it: exactly the DIW/lecture "
    "screening-curve-meets-duration-curve construction."
)

d1, d2, d3 = st.columns(3)
peak = d1.number_input("Peak demand (GW)", value=80.0, step=5.0, min_value=0.1)
base = d2.number_input("Minimum demand (GW)", value=30.0, step=5.0, min_value=0.0, max_value=peak - 0.1)
shape = d3.slider("Curve shape (higher = peakier)", 0.5, 4.0, 2.0, 0.1,
                   help="Duration curve = base + (peak-base) × (1 - fraction of year)^shape.")

fractions = np.linspace(0, 1, 400)
duration_curve = base + (peak - base) * (1 - fractions) ** shape

def duration_at_flh(flh):
    x = np.clip(flh / 8760, 0, 1)
    return base + (peak - base) * (1 - x) ** shape

capacities = []
for j, (tech_name, flh_start, flh_end) in enumerate(segments):
    # Capacity stacks from 0 (bottom, always-needed load) up to peak: the cheapest
    # (highest-FLH) technology must cover the whole always-on floor, not just the slice
    # above `base`, or the sum of all capacities would fall short of peak demand.
    upper = duration_at_flh(flh_start) if j > 0 else peak
    lower = duration_at_flh(flh_end) if j < len(segments) - 1 else 0.0
    capacities.append((tech_name, max(upper - lower, 0.0)))

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=fractions * 8760, y=duration_curve, mode="lines",
                           line=dict(color="#1e293b", width=2.5), name="Duration curve"))
for tech_name, flh_start, flh_end in segments:
    color = COLORS.get(tech_name, "#64748b")
    mask = (fractions * 8760 >= flh_start) & (fractions * 8760 <= flh_end)
    fig2.add_trace(go.Scatter(
        x=fractions[mask] * 8760, y=duration_curve[mask], mode="lines", fill="tozeroy",
        line=dict(color=color, width=0), fillcolor=color, opacity=0.5, name=tech_name, showlegend=False,
    ))
fig2.update_xaxes(title="Hours of the year, sorted busiest first")
fig2.update_yaxes(title="Demand (GW)", range=[0, peak * 1.05])
fig2.update_layout(height=380, margin=dict(t=20))
st.plotly_chart(fig2, use_container_width=True)

cap_df = pd.DataFrame(capacities, columns=["Technology", "Suggested capacity (GW)"])
st.dataframe(cap_df.round(2), use_container_width=True, hide_index=True)
st.caption(
    f"Total capacity built: {sum(c for _, c in capacities):.1f} GW, matching the {peak:.0f} GW "
    "peak exactly: this simple model has zero reserve margin by construction. Real systems "
    "build extra on top of this theoretical minimum for outages and forecast error."
)

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Raise the hurdle rate.** Capital-heavy technologies (nuclear) get punished hardest:
  their line's intercept climbs fast, and the crossover with cheaper-capex, higher-fuel-cost
  plants shifts left, shrinking baseload's share of the mix.
- **There is no single "best" technology.** Nuclear has the lowest marginal cost but the
  highest fixed cost of the four defaults: optimal only if it runs enough hours to spread
  that fixed cost thin. Gas OCGT is the opposite: only worth building if it barely runs
  at all.
- **Make the duration curve peakier** (raise the shape slider). Less area under the curve
  needs baseload at all: a system with sharp, rare demand spikes ends up needing capacity
  it barely uses, which is exactly the "missing money" problem from the Study Guide's
  topic 08.
- Cross-check this against the **LCOE & Investment Calculator**: plug one technology's
  numbers in there with the FLH from its winning band here, and its LCOE should sit right
  around what a generator earning the market price in that band could expect to recover.
        """
    )
