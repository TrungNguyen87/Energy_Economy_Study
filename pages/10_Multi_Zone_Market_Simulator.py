import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.dispatch_engine import Network, solve
from data.ui_helpers import equation

st.set_page_config(page_title="Multi-Zone Market Simulator", page_icon="🌍", layout="wide")

st.title("🌍 Multi-Zone Market Simulator")

st.markdown(
    """
This page reproduces the six worked examples from PyPSA's
["Simple Electricity Market Examples"](https://docs.pypsa.org/stable/examples/simple-electricity-market-examples/)
— a small, well-known teaching model of the Southern African power pool (South Africa,
Mozambique, Eswatini) — with more explanation and more visualization than the original
notebook, and with every number editable so you can see *why* each result happens, not
just *that* it happens.

We don't depend on the PyPSA package itself (or a commercial solver like Gurobi): every
example below is solved live with a small linear program built on `scipy.optimize.linprog`
— the same "transport model" PyPSA uses for these examples (buses connected by
capacity-limited links, no impedance) — so the app stays lightweight and installable with
`pip install -r requirements.txt` alone. We validated it by reproducing every number from
the PyPSA docs exactly before writing this page.
"""
)

equation(
    r"\min \sum_{i,t} \text{cost}_i \cdot g_{i,t} \quad \text{s.t.} \quad "
    r"\sum(\text{generation} + \text{net imports}) = \text{load} \ \ \text{at every bus, every hour}",
    {
        "g_{i,t}": "output of generator $i$ in hour $t$ — what the solver chooses.",
        r"\text{cost}_i": "generator $i$'s marginal cost (€/MWh) — this is what's minimised.",
    },
)
st.caption(
    "Every bus's power-balance equation is an equality constraint. Its **shadow price** — "
    "exactly the mechanism from the previous page — is the **nodal (locational marginal) "
    "price** at that bus. That single idea explains every result on this page."
)

st.divider()

with st.expander("📋 Shared reference data (used across all six examples, from the PyPSA docs)"):
    ref1, ref2 = st.columns(2)
    with ref1:
        st.markdown("**Generator fleet**")
        st.dataframe(
            pd.DataFrame(
                [
                    {"Bus": "South Africa", "Technology": "Coal", "Capacity (MW)": 35000, "Cost (€/MWh)": 30},
                    {"Bus": "South Africa", "Technology": "Wind", "Capacity (MW)": 3000, "Cost (€/MWh)": 0},
                    {"Bus": "South Africa", "Technology": "Gas", "Capacity (MW)": 8000, "Cost (€/MWh)": 60},
                    {"Bus": "South Africa", "Technology": "Oil", "Capacity (MW)": 2000, "Cost (€/MWh)": 80},
                    {"Bus": "Mozambique", "Technology": "Hydro", "Capacity (MW)": 1200, "Cost (€/MWh)": 0},
                    {"Bus": "Eswatini", "Technology": "Hydro", "Capacity (MW)": 600, "Cost (€/MWh)": 0},
                ]
            ),
            use_container_width=True, hide_index=True,
        )
    with ref2:
        st.markdown("**Loads & transmission**")
        st.dataframe(
            pd.DataFrame(
                [
                    {"Item": "South Africa load", "Value": "42,000 MW"},
                    {"Item": "Mozambique load", "Value": "650 MW"},
                    {"Item": "Eswatini load", "Value": "250 MW"},
                    {"Item": "South Africa ↔ Mozambique line", "Value": "500 MW"},
                    {"Item": "South Africa ↔ Eswatini line", "Value": "250 MW"},
                    {"Item": "Mozambique ↔ Eswatini line", "Value": "100 MW"},
                ]
            ),
            use_container_width=True, hide_index=True,
        )

COLORS = {"Coal": "#44403c", "Wind": "#22c55e", "Gas": "#f97316", "Oil": "#ef4444",
          "Hydro": "#0e7c86", "HydroE": "#0e7c86", "HydroM": "#0891b2",
          "Industrial (served)": "#7c3aed", "PumpedHydro": "#eab308"}


def dispatch_chart(gens_t, avail=None, title="Dispatch"):
    fig = go.Figure()
    for name in gens_t.columns:
        fig.add_trace(go.Bar(x=gens_t.index.astype(str), y=gens_t[name], name=name,
                              marker_color=COLORS.get(name, "#64748b")))
    fig.update_layout(barmode="stack", height=360, margin=dict(t=40), title=title,
                       yaxis_title="MW", legend=dict(orientation="h", y=1.18))
    return fig


def price_metrics(price_row):
    cols = st.columns(len(price_row))
    for col, (bus, p) in zip(cols, price_row.items()):
        col.metric(f"Price @ {bus}", f"€{p:,.1f}/MWh")


def network_diagram(positions, links_info, prices):
    """links_info: list of (name, bus0, bus1, p_nom, flow)."""
    fig = go.Figure()
    for name, (x, y) in positions.items():
        p = prices.get(name, None)
        label = f"<b>{name}</b><br>€{p:.1f}/MWh" if p is not None else f"<b>{name}</b>"
        fig.add_trace(go.Scatter(
            x=[x], y=[y], mode="markers+text", text=[label], textposition="bottom center",
            marker=dict(size=46, color="#2563eb"), showlegend=False,
        ))
    for name, b0, b1, p_nom, flow in links_info:
        x0, y0 = positions[b0]
        x1, y1 = positions[b1]
        fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines",
                                  line=dict(width=max(2, 10 * abs(flow) / max(p_nom, 1)), color="#94a3b8"),
                                  showlegend=False, hoverinfo="skip"))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        arrow = "→" if flow >= 0 else "←"
        fig.add_annotation(x=mx, y=my + 0.12, text=f"{arrow} {abs(flow):,.0f} MW (cap {p_nom:,.0f})",
                            showarrow=False, font=dict(size=11, color="#334155"))
    fig.update_xaxes(visible=False, range=[-1.6, 1.6])
    fig.update_yaxes(visible=False, range=[-1.1, 1.1])
    fig.update_layout(height=260, margin=dict(t=10, b=10, l=10, r=10))
    return fig


st.subheader("Choose an example")
example = st.radio(
    "Pick one of the six PyPSA examples to explore:",
    [
        "1 · Single zone — merit order",
        "2 · Two zones + one link — price separation",
        "3 · Three zones, mesh network — market splitting",
        "4 · Single zone + price-sensitive industrial load",
        "5 · Single zone, variable wind (4-hour horizon)",
        "6 · Single zone, wind + storage (4-hour horizon)",
    ],
    label_visibility="collapsed",
)

st.divider()

# ============================================================ EXAMPLE 1
if example.startswith("1"):
    st.markdown(
        """
### Merit order, one bus, one hour

The simplest possible case: one market, four generators, one snapshot in time. The solver
just has to pick which plants run — and it will always pick the **cheapest ones first**
until demand is covered. This is the same merit-order logic as the **Merit Order
Simulator** page, but now solved as an honest optimisation rather than a hand-rolled
staircase.
        """
    )
    demand = st.slider("South Africa demand (MW)", 30000, 50000, 42000, 500)
    wind_cap = st.slider("Wind capacity (MW)", 0, 8000, 3000, 250)

    net = Network(buses=["South Africa"])
    net.add_generator("Coal", "South Africa", 35000, 30)
    net.add_generator("Wind", "South Africa", wind_cap, 0)
    net.add_generator("Gas", "South Africa", 8000, 60)
    net.add_generator("Oil", "South Africa", 2000, 80)
    net.add_load("Load", "South Africa", demand)
    r = solve(net)

    if r["status"] != "optimal":
        st.error(f"Infeasible: {r['status']} — demand exceeds total available capacity.")
    else:
        c1, c2 = st.columns([1, 1])
        with c1:
            st.plotly_chart(dispatch_chart(r["generators_t"]), use_container_width=True)
        with c2:
            price_metrics(r["marginal_price"].iloc[0])
            st.dataframe(r["generators_t"].T.rename(columns={0: "MW dispatched"}),
                         use_container_width=True)
            st.caption(f"Total system cost: €{r['objective']:,.0f}/h")

        st.info(
            f"The **price equals the marginal cost of the last generator dispatched**. "
            f"Push demand up past ~46,000 MW and Oil (€80/MWh) has to switch on — watch "
            f"the price jump from €60 to €80 in one step. Push wind capacity to 0 and "
            f"notice the price *doesn't* change (Gas is still marginal) — but push it high "
            f"enough and cheaper Wind can push Gas out of the mix entirely: the merit-order "
            f"effect, live in an optimiser instead of a hand-built staircase."
        )

# ============================================================ EXAMPLE 2
elif example.startswith("2"):
    st.markdown(
        """
### Two zones, one transmission link

Mozambique has cheap hydro (€0/MWh) but a small local market; South Africa has a huge
market but no generator cheaper than €30/MWh. A single 500 MW line connects them. Cheap
hydro should want to flow toward the expensive market — but only as much as the line
allows.
        """
    )
    K = st.slider("Transmission capacity, Mozambique ↔ South Africa (MW)", 0, 3000, 500, 50)
    hydro_cap = st.slider("Mozambique hydro capacity (MW)", 0, 3000, 1200, 100)

    net = Network(buses=["Mozambique", "South Africa"])
    net.add_generator("Hydro", "Mozambique", hydro_cap, 0)
    net.add_generator("Coal", "South Africa", 35000, 30)
    net.add_generator("Wind", "South Africa", 3000, 0)
    net.add_generator("Gas", "South Africa", 8000, 60)
    net.add_generator("Oil", "South Africa", 2000, 80)
    net.add_load("L1", "Mozambique", 650)
    net.add_load("L2", "South Africa", 42000)
    net.add_link("MZ-SA", "Mozambique", "South Africa", K)
    r = solve(net)

    flow = r["links_t"].iloc[0]["MZ-SA"] if r["status"] == "optimal" else 0
    prices = r["marginal_price"].iloc[0] if r["status"] == "optimal" else {}

    st.plotly_chart(
        network_diagram({"Mozambique": (-1, 0), "South Africa": (1, 0)},
                         [("MZ-SA", "Mozambique", "South Africa", K, flow)],
                         prices.to_dict() if len(prices) else {}),
        use_container_width=True,
    )

    c1, c2 = st.columns([1, 1])
    with c1:
        st.plotly_chart(dispatch_chart(r["generators_t"]), use_container_width=True)
    with c2:
        price_metrics(prices)
        st.dataframe(r["generators_t"].T.rename(columns={0: "MW dispatched"}),
                     use_container_width=True)

    st.info(
        "Drag the line capacity **down to 0**: the two markets fully separate — Mozambique "
        "clears at €0 (all its hydro is stranded above local demand) and South Africa stays "
        "at €60. Drag it **up past ~1,400 MW**: Mozambique can now export all its spare "
        "hydro, and once the line stops binding the two prices should actually **converge** "
        "— exactly the K→0 and K→∞ extremes from the **Congestion Sandbox** page, just with "
        "a proper multi-generator merit order behind each node instead of a single linear "
        "supply curve."
    )

# ============================================================ EXAMPLE 3
elif example.startswith("3"):
    st.markdown(
        """
### Three zones, a mesh network — market splitting

Add Eswatini into the mix: now there are three interconnected markets and three
transmission corridors forming a small mesh. This is "market splitting" in miniature —
the same mechanism that splits, say, Germany and France into separate price zones on the
real European power exchange whenever their interconnector is congested.
        """
    )
    c1, c2, c3 = st.columns(3)
    with c1:
        K_sa_mz = st.slider("SA ↔ Mozambique (MW)", 0, 2000, 500, 50)
    with c2:
        K_sa_es = st.slider("SA ↔ Eswatini (MW)", 0, 2000, 250, 50)
    with c3:
        K_mz_es = st.slider("Mozambique ↔ Eswatini (MW)", 0, 1000, 100, 25)

    net = Network(buses=["Eswatini", "Mozambique", "South Africa"])
    net.add_generator("HydroE", "Eswatini", 600, 0)
    net.add_generator("HydroM", "Mozambique", 1200, 0)
    net.add_generator("Coal", "South Africa", 35000, 30)
    net.add_generator("Wind", "South Africa", 3000, 0)
    net.add_generator("Gas", "South Africa", 8000, 60)
    net.add_generator("Oil", "South Africa", 2000, 80)
    net.add_load("LE", "Eswatini", 250)
    net.add_load("LM", "Mozambique", 650)
    net.add_load("LSA", "South Africa", 42000)
    net.add_link("SA-MZ", "South Africa", "Mozambique", K_sa_mz)
    net.add_link("SA-ES", "South Africa", "Eswatini", K_sa_es)
    net.add_link("MZ-ES", "Mozambique", "Eswatini", K_mz_es)
    r = solve(net)

    if r["status"] == "optimal":
        prices = r["marginal_price"].iloc[0]
        flows = r["links_t"].iloc[0]
        st.plotly_chart(
            network_diagram(
                {"Eswatini": (-1, -0.6), "Mozambique": (-1, 0.6), "South Africa": (1, 0)},
                [
                    ("SA-MZ", "South Africa", "Mozambique", K_sa_mz, -flows["SA-MZ"]),
                    ("SA-ES", "South Africa", "Eswatini", K_sa_es, -flows["SA-ES"]),
                    ("MZ-ES", "Mozambique", "Eswatini", K_mz_es, flows["MZ-ES"]),
                ],
                prices.to_dict(),
            ),
            use_container_width=True,
        )
        c1, c2 = st.columns([1, 1])
        with c1:
            st.plotly_chart(dispatch_chart(r["generators_t"]), use_container_width=True)
        with c2:
            price_metrics(prices)
            st.dataframe(r["generators_t"].T.rename(columns={0: "MW dispatched"}),
                         use_container_width=True)

        n_prices = prices.round(2).nunique()
        if n_prices == 1:
            st.success("All three zones share **one price** right now — the network isn't "
                       "congested anywhere, so this behaves like one big market.")
        else:
            st.warning(f"There are **{n_prices} different prices** across the three zones "
                       "right now — at least one line is congested, splitting the market. "
                       "This is exactly what European day-ahead market splitting does in "
                       "practice.")
    else:
        st.error(f"Infeasible: {r['status']}")

# ============================================================ EXAMPLE 4
elif example.startswith("4"):
    st.markdown(
        """
### A price-sensitive (elastic) load

Every earlier example treated demand as **fixed** — it must be served no matter the price
(this is standard for households, and is what makes electricity demand so inelastic in
practice, see the **Elasticity Explorer** page). But some large industrial consumers
genuinely have a **willingness to pay**: above some price, they'd rather curtail
production than buy power. We model that as a generator that's allowed to be *negative*
— PyPSA's own trick, `p_max_pu=0, p_min_pu=-1` — with its marginal cost set to the
consumer's willingness to pay.
        """
    )
    equation(
        r"-\bar{d} \le g_{\text{industrial}} \le 0, \qquad \text{cost}_{\text{industrial}} = w",
        {
            r"g_{\text{industrial}}": "the industrial 'generator' — negative means consuming.",
            r"\bar d": "the industrial load's maximum possible consumption (MW).",
            "w": "the industrial consumer's willingness to pay (€/MWh) — set as its marginal cost.",
        },
    )
    industrial_cap = st.slider("Industrial load, maximum possible (MW)", 0, 12000, 8000, 500)
    willingness = st.slider("Industrial willingness to pay (€/MWh)", 0, 120, 70, 5)

    net = Network(buses=["South Africa"])
    net.add_generator("Coal", "South Africa", 35000, 30)
    net.add_generator("Wind", "South Africa", 3000, 0)
    net.add_generator("Gas", "South Africa", 8000, 60)
    net.add_generator("Oil", "South Africa", 2000, 80)
    net.add_generator("Industrial", "South Africa", industrial_cap, willingness,
                       p_max_pu=0.0, p_min_pu=-1.0)
    net.add_load("Household load", "South Africa", 42000)
    r = solve(net)

    served = -r["generators_t"]["Industrial"].iloc[0]
    curtailed = industrial_cap - served
    plot_t = r["generators_t"].copy()
    plot_t["Industrial (served)"] = -plot_t["Industrial"]
    plot_t = plot_t.drop(columns=["Industrial"])

    c1, c2 = st.columns([1, 1])
    with c1:
        st.plotly_chart(dispatch_chart(plot_t), use_container_width=True)
    with c2:
        price_metrics(r["marginal_price"].iloc[0])
        st.metric("Industrial demand served", f"{served:,.0f} / {industrial_cap:,.0f} MW",
                   f"−{curtailed:,.0f} MW curtailed" if curtailed > 1 else "fully served ✅")

    if curtailed > 1:
        st.warning(
            f"The clearing price (€{r['marginal_price'].iloc[0,0]:.0f}/MWh) has risen above "
            f"the industrial consumer's willingness to pay (€{willingness}/MWh) — so it's "
            "cheaper for them to shut down part of their process than to keep buying power. "
            "This is **demand response** in action: elastic demand voluntarily leaving the "
            "market exactly when supply is tight, instead of a household paying whatever "
            "the price happens to be."
        )
    else:
        st.success("The clearing price stays at or below the industrial consumer's "
                   "willingness to pay, so all of their demand is served.")

# ============================================================ EXAMPLE 5
elif example.startswith("5"):
    st.markdown(
        """
### Variable wind over a 4-hour horizon

Real dispatch problems span time, not just one snapshot — and wind output changes hour to
hour. Here the wind fleet's availability follows a fixed weather profile while demand
grows through the afternoon; watch how the mix — and the price — has to keep re-solving
itself every hour.
        """
    )
    wcols = st.columns(4)
    wind_pu = [wcols[i].slider(f"Wind CF, hour {i}", 0.0, 1.0, v, 0.05, key=f"w5_{i}")
               for i, v in enumerate([0.3, 0.6, 0.4, 0.5])]
    dcols = st.columns(4)
    demand_add = [dcols[i].slider(f"Demand add, hour {i} (MW)", 0, 6000, v, 250, key=f"d5_{i}")
                  for i, v in enumerate([0, 1000, 3000, 4000])]

    snapshots = list(range(4))
    loads = [42000 + a for a in demand_add]

    net = Network(buses=["South Africa"], snapshots=snapshots)
    net.add_generator("Coal", "South Africa", 35000, 30)
    net.add_generator("Wind", "South Africa", 3000, 0, p_max_pu=wind_pu)
    net.add_generator("Gas", "South Africa", 8000, 60)
    net.add_generator("Oil", "South Africa", 2000, 80)
    net.add_load("Load", "South Africa", loads)
    r = solve(net)

    st.plotly_chart(dispatch_chart(r["generators_t"], title="Dispatch by hour"),
                     use_container_width=True)

    fig_price = go.Figure()
    fig_price.add_trace(go.Scatter(x=snapshots, y=r["marginal_price"]["South Africa"],
                                    mode="lines+markers", line=dict(color="#dc2626", width=3)))
    fig_price.update_layout(height=260, margin=dict(t=30), title="Clearing price by hour",
                             xaxis_title="Hour", yaxis_title="€/MWh")
    st.plotly_chart(fig_price, use_container_width=True)

    st.info(
        "Notice the price only moves when the **marginal generator changes** — it's flat "
        "at €60/MWh (Gas) across hours where Gas is still the last unit needed, and jumps "
        "to €80/MWh (Oil) the moment demand outgrows what Coal, Wind and Gas can cover "
        "together. Try dragging wind CF down across all four hours: Oil switches on "
        "earlier and stays on longer."
    )

# ============================================================ EXAMPLE 6
elif example.startswith("6"):
    st.markdown(
        """
### Adding storage: price arbitrage

Same variable-wind, 4-hour problem as Example 5, plus one pumped-hydro storage unit. A
storage unit doesn't generate anything on its own — it just **moves energy through time**,
buying (charging) when it's cheap and selling (discharging) when it's expensive. Watch how
much it can flatten the price spike from Example 5 with a fairly small amount of power and
energy capacity.
        """
    )
    c1, c2 = st.columns(2)
    with c1:
        p_nom = st.slider("Storage power capacity (MW)", 0, 3000, 1000, 100)
    with c2:
        max_hours = st.slider("Storage duration (hours of energy at full power)", 1, 12, 6, 1)

    wind_pu = [0.3, 0.6, 0.4, 0.5]
    loads = [42000, 43000, 45000, 46000]
    snapshots = list(range(4))

    net_base = Network(buses=["South Africa"], snapshots=snapshots)
    net_base.add_generator("Coal", "South Africa", 35000, 30)
    net_base.add_generator("Wind", "South Africa", 3000, 0, p_max_pu=wind_pu)
    net_base.add_generator("Gas", "South Africa", 8000, 60)
    net_base.add_generator("Oil", "South Africa", 2000, 80)
    net_base.add_load("Load", "South Africa", loads)
    r_base = solve(net_base)

    net = Network(buses=["South Africa"], snapshots=snapshots)
    net.add_generator("Coal", "South Africa", 35000, 30)
    net.add_generator("Wind", "South Africa", 3000, 0, p_max_pu=wind_pu)
    net.add_generator("Gas", "South Africa", 8000, 60)
    net.add_generator("Oil", "South Africa", 2000, 80)
    net.add_load("Load", "South Africa", loads)
    net.add_storage_unit("PumpedHydro", "South Africa", p_nom, max_hours)
    r = solve(net)

    st.plotly_chart(dispatch_chart(r["generators_t"], title="Dispatch by hour (with storage)"),
                     use_container_width=True)

    c1, c2 = st.columns(2)
    with c1:
        fig_p = go.Figure()
        fig_p.add_trace(go.Bar(x=snapshots, y=r["storage_p_t"]["PumpedHydro"],
                                marker_color=["#dc2626" if v < 0 else "#16a34a"
                                              for v in r["storage_p_t"]["PumpedHydro"]]))
        fig_p.update_layout(height=260, margin=dict(t=30),
                             title="Storage dispatch (+discharge / −charge)",
                             xaxis_title="Hour", yaxis_title="MW")
        st.plotly_chart(fig_p, use_container_width=True)
    with c2:
        fig_soc = go.Figure()
        fig_soc.add_trace(go.Scatter(x=snapshots, y=r["storage_soc_t"]["PumpedHydro"],
                                      mode="lines+markers", fill="tozeroy",
                                      line=dict(color="#eab308", width=3)))
        fig_soc.update_layout(height=260, margin=dict(t=30), title="State of charge",
                               xaxis_title="Hour", yaxis_title="MWh")
        st.plotly_chart(fig_soc, use_container_width=True)

    fig_price = go.Figure()
    fig_price.add_trace(go.Scatter(x=snapshots, y=r_base["marginal_price"]["South Africa"],
                                    mode="lines+markers", name="Without storage (Example 5)",
                                    line=dict(color="#94a3b8", width=2, dash="dot")))
    fig_price.add_trace(go.Scatter(x=snapshots, y=r["marginal_price"]["South Africa"],
                                    mode="lines+markers", name="With storage",
                                    line=dict(color="#dc2626", width=3)))
    fig_price.update_layout(height=280, margin=dict(t=30), title="Clearing price: with vs. without storage",
                             xaxis_title="Hour", yaxis_title="€/MWh",
                             legend=dict(orientation="h", y=1.2))
    st.plotly_chart(fig_price, use_container_width=True)

    savings = r_base["objective"] - r["objective"]
    m1, m2 = st.columns(2)
    m1.metric("System cost without storage", f"€{r_base['objective']:,.0f}")
    m2.metric("System cost with storage", f"€{r['objective']:,.0f}",
               f"−€{savings:,.0f} saved" if savings > 0 else None)

    st.info(
        "This is **price arbitrage**: the storage unit charges in the cheap early hours "
        "(negative bars) and discharges in the expensive later hours (positive bars), "
        "shaving the peak off Oil's most expensive hour and pulling the price spike down "
        "toward the flatter, cheaper price path. It never has to be told to do this — the "
        "LP finds it automatically, because buying low and selling high is simply what "
        "minimises total system cost."
    )

st.divider()
with st.expander("💡 How this model works under the hood"):
    st.markdown(
        """
Every example above builds a small **network** — buses, generators (with a capacity and a
marginal cost), loads, and optionally links or storage — and hands it to one linear
program that minimises total generation cost subject to "generation must equal demand at
every bus, every hour." The solver (`scipy.optimize.linprog`, method `"highs"`) returns not
just the optimal dispatch but the **dual value** of each power-balance constraint, which is
precisely the nodal price you see reported above.

This is a simplified "transport model," exactly like PyPSA's own simple examples: links are
modelled as a single capacity-limited, lossless connection (like an NTC or an HVDC line),
not as physical AC lines obeying Kirchhoff's voltage law. That's a deliberate
simplification — it's enough to teach market splitting, congestion rent, and price
convergence without needing full AC power-flow physics.
        """
    )
