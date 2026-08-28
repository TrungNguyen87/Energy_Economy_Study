import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Gas Double Marginalisation", page_icon="🔥", layout="wide")

st.title("🔥 Gas Markets: Double Marginalisation")

st.markdown(
    """
Gas often reaches a market through **two** monopolists stacked on top of each other: a
producer/pipeline operator who controls the only pipe in (think Gazprom), and a domestic
importer who alone resells it to retail customers. Each maximises **its own** profit,
independently. The lecture's punchline: **two monopolies in a row are worse than one**.
This page walks through why, using the exact two-stage game from the lecture.
"""
)

st.info(
    "**Why is there a pipeline monopoly at all?** Long-distance pipelines have strong "
    "economies of scale and, once built, are a **sunk cost**: the operator's profit then "
    "depends entirely on the goodwill of whoever is at the other end (the **hold-up "
    "problem**). This page starts *after* the pipeline capacity $K$ is built and its cost "
    "$c$ is fixed; the lecture's first game stage is the operator choosing $K$ itself, "
    "anticipating exactly the pricing game below."
)

st.divider()
st.subheader("1. Stage 2 (solved first): the importer sets the retail price")

equation(
    r"p_{\text{retail}}(Q) = a - b\,Q \qquad \max_Q\ \Pi_{\text{imp}}(Q) = Q\cdot(p_{\text{retail}}-p_{\text{imp}}) "
    r"\ \Rightarrow\ Q^{*}(p_{\text{imp}}) = \frac{a-p_{\text{imp}}}{2b},\ \ "
    r"p_{\text{retail}}^{*}(p_{\text{imp}}) = \frac{a+p_{\text{imp}}}{2}",
    {
        "a, b": "the retail demand curve's choke price and slope.",
        r"p_{\text{imp}}": "the import price the pipeline/producer charges the importer (its marginal cost).",
        "Q": "gas volume sold to retail customers.",
        r"\Pi_{\text{imp}}": "the importer's profit: margin over its own cost $p_{\\text{imp}}$, times volume.",
    },
)
st.caption(
    "This is just the linear-demand monopoly result you've seen before (same algebra as "
    "the Merit Order/monopoly cases elsewhere in this app), with the importer's own cost "
    "$p_{\\text{imp}}$ standing in for a normal marginal cost."
)

st.subheader("2. Stage 1: the producer picks the import price, anticipating stage 2")

equation(
    r"\max_{p_{\text{imp}}}\ \Pi_{\text{producer}}(p_{\text{imp}}) = (p_{\text{imp}}-c)\cdot Q^{*}(p_{\text{imp}}) "
    r"\ \Rightarrow\ p_{\text{imp}}^{*} = \frac{a+c}{2}",
    {"c": "the producer/pipeline's own marginal cost of extracting and transporting the gas."},
)
st.caption(
    "The producer can see exactly how the importer will react to any price it sets (the "
    "$Q^{*}(p_{\\text{imp}})$ curve above), so it picks the import price that maximises "
    "*its own* profit given that reaction: a **Stackelberg-leader** move, not a simultaneous "
    "one."
)

st.divider()
st.subheader("3. Set the market")

c1, c2, c3 = st.columns(3)
with c1:
    a = st.number_input("Choke price, a (€/MWh)", value=100.0, step=5.0)
with c2:
    b = st.number_input("Demand slope, b", value=0.05, step=0.01, min_value=0.001, format="%.3f")
with c3:
    c = st.number_input("Producer's marginal cost, c (€/MWh)", value=20.0, step=5.0)

if c >= a:
    st.warning(
        "The producer's cost c must be below the choke price a for anyone to profitably "
        "sell any gas at all. Lower c or raise a to see the game play out."
    )
    st.stop()

p_imp_star = (a + c) / 2
Q_star = (a - c) / (4 * b)
p_retail_star = (3 * a + c) / 4

st.divider()
st.subheader("4. Play the producer: find the profit-maximising import price")
st.caption(
    "The importer always best-responds with $Q^{*}(p_{\\text{imp}})=(a-p_{\\text{imp}})/2b$, "
    "exactly as in section 1. Drag the producer's chosen import price and watch its own "
    "profit peak precisely at $p_{\\text{imp}}^{*}$ from section 2."
)

p_imp_play = st.slider("Producer's chosen import price (€/MWh)", float(c), float(a), float(p_imp_star), 1.0)
Q_play = max(0.0, (a - p_imp_play) / (2 * b))
producer_profit_play = (p_imp_play - c) * Q_play

p_imps = np.linspace(c, a, 200)
Qs = np.clip((a - p_imps) / (2 * b), 0, None)
producer_profits = (p_imps - c) * Qs

fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=p_imps, y=producer_profits, mode="lines",
                           line=dict(color="#7c3aed", width=3), name="Producer's profit"))
fig1.add_trace(go.Scatter(x=[p_imp_play], y=[producer_profit_play], mode="markers",
                           marker=dict(size=12, color="#111827"), name="Your choice"))
fig1.add_vline(x=p_imp_star, line=dict(color="#94a3b8", dash="dot"))
fig1.add_annotation(x=p_imp_star, y=max(producer_profits) * 1.05, text="p*ᵢₘₚ",
                     showarrow=False, font=dict(size=11, color="#64748b"))
fig1.update_xaxes(title="Import price p_imp (€/MWh)")
fig1.update_yaxes(title="Producer's profit (€)")
fig1.update_layout(height=340, margin=dict(t=20), showlegend=False)
st.plotly_chart(fig1, width='stretch')

pm1, pm2, pm3 = st.columns(3)
pm1.metric("Importer's response Q*(p_imp)", f"{Q_play:.1f} MW")
pm2.metric("Resulting retail price", f"€{(a - b * Q_play):.1f}/MWh")
pm3.metric("Producer's profit", f"€{producer_profit_play:,.0f}",
           f"{producer_profit_play - (p_imp_star - c) * Q_star:+,.0f} vs. optimum")

st.divider()
st.subheader("5. Perfect competition vs. one monopoly vs. two: the cost of double marginalisation")

Q_pc = max((a - c) / b, 0.0)
p_pc = c
Q_coop = max((a - c) / (2 * b), 0.0)
p_coop = (a + c) / 2

def welfare(Q, p):
    CS = 0.5 * Q * (a - p)
    PS = (p - c) * Q
    return CS, PS

profit_imp_noncoop = (1 / (4 * b)) * ((a - c) / 2) ** 2
profit_producer_noncoop = (1 / (2 * b)) * ((a - c) / 2) ** 2
profit_coop = (1 / b) * ((a - c) / 2) ** 2

rows = [
    ("Perfect competition (no monopoly)", Q_pc, p_pc, 0.0, welfare(Q_pc, p_pc)[0]),
    ("Single monopoly (importer + producer cooperate)", Q_coop, p_coop, profit_coop, welfare(Q_coop, p_coop)[0]),
    ("Double marginalisation (non-cooperative)", Q_star, p_retail_star,
     profit_imp_noncoop + profit_producer_noncoop, welfare(Q_star, p_retail_star)[0]),
]

fig2 = go.Figure()
names = [r[0] for r in rows]
fig2.add_trace(go.Bar(x=names, y=[r[1] for r in rows], name="Quantity Q", marker_color="#2563eb"))
fig2.add_trace(go.Scatter(x=names, y=[r[2] for r in rows], name="Retail price", mode="markers+lines",
                           marker=dict(size=12, color="#dc2626"), line=dict(color="#dc2626", width=2),
                           yaxis="y2"))
fig2.update_layout(
    height=420, margin=dict(t=30, b=90),
    yaxis=dict(title="Quantity Q (MW)"),
    yaxis2=dict(title="Retail price (€/MWh)", overlaying="y", side="right"),
    xaxis=dict(tickangle=-20),
    legend=dict(orientation="h", y=-0.2),
)
st.plotly_chart(fig2, width='stretch')

st.markdown(
    "| Market structure | Quantity | Retail price | Combined monopoly profit | Consumer surplus |\n"
    "|---|---|---|---|---|\n"
    + "\n".join(
        f"| {name} | {q:.1f} | €{p:.1f} | €{profit:,.0f} | €{cs:,.0f} |"
        for name, q, p, profit, cs in rows
    )
)

st.warning(
    f"Cooperating (a single vertically-integrated monopoly) earns **€{profit_coop:,.0f}**, "
    f"more than the two monopolists earn **combined** when they compete "
    f"(€{profit_imp_noncoop + profit_producer_noncoop:,.0f}), *and* charges consumers a "
    f"lower price (€{p_coop:.1f} vs. €{p_retail_star:.1f}/MWh). **Double marginalisation "
    f"is a lose-lose-lose**: worse for consumers, and worse for the two monopolists' "
    f"combined profit, than if they'd simply merged or agreed a transfer price at cost. "
    f"What's worse than a monopoly? Two monopolies, each unaware of how much value the "
    f"other one is destroying by also marking up."
)

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Retail price ranks exactly as you'd expect**: cheapest under perfect competition
  ($p=c$), most expensive under double marginalisation, with the single, cooperating
  monopoly sitting *below* the double-marginalisation price despite still being a
  monopoly. Two independent markups compound; one combined markup doesn't need to.
- **Raise the producer's cost $c$** and watch every price rise and quantity fall in
  lock-step across all three scenarios, but the *gap* between cooperative and
  non-cooperative retail prices stays proportional: double marginalisation always adds
  roughly a quarter of $(a-c)$ on top of the single-monopoly price here.
- **This is the same logic as the Cournot Duopoly page's welfare comparison**, just
  stacked *vertically* along a supply chain instead of horizontally between two
  competitors. Vertical integration (or a fair transfer-pricing agreement) fixes double
  marginalisation the way merging fixes Cournot competition, at the cost of the same
  antitrust concerns.
- Real-world alternatives to full vertical integration exist precisely because of this
  problem: **long-term contracts** with pre-agreed pricing (common in gas before the shift
  to spot-indexed pricing) can approximate the cooperative outcome without an outright
  merger.
        """
    )

st.caption(
    "Source: TU Berlin Energy Economics, Lecture 11 (Gas Markets). All formulas — the "
    "importer's and producer's profit maximisation, the resulting Nash equilibrium, and "
    "the cooperative comparison — are taken directly from the lecture's own derivation."
)
