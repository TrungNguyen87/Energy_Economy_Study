import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Cournot Duopoly", page_icon="⚔️", layout="wide")

st.title("⚔️ Cournot Duopoly")

st.markdown(
    """
Every other simulator in this app assumes generators are **price-takers**: too small to
move the market on their own, so bidding true marginal cost is always their best move.
That stops being true once a market has only a handful of large players. In **Cournot
competition**, each generator picks a *quantity* to produce, knowing full well that its
own output shifts the price everyone gets paid: less like a price-taker, more like two
firms sizing up the same pie.
"""
)

equation(
    r"p(Q) = a - b\,Q, \quad Q = q_1+q_2 \qquad "
    r"\pi_i(q_i, q_j) = \big(p(Q) - c_i\big)\,q_i",
    {
        "p(Q)": "the market price once both firms' output is on the table.",
        "a, b": "the demand curve's choke price and slope, same as the Market Clearing Calculator.",
        "q_1, q_2": "firm 1 and firm 2's chosen output. What each firm actually controls.",
        "c_1, c_2": "each firm's marginal cost (€/MWh).",
        r"\pi_i": "firm $i$'s profit: price minus its own cost, times its own quantity.",
    },
)

st.caption(
    "Each firm maximises its own profit **taking the other's quantity as given**. Setting "
    r"$\partial \pi_i/\partial q_i = 0$ gives firm $i$'s **best response**: the output that "
    "maximises its profit for any fixed choice by the other firm."
)

equation(
    r"\text{Best response: } q_i = BR_i(q_j) = \frac{a - c_i - b\,q_j}{2b} \qquad "
    r"\text{Nash equilibrium: } q_1^{*} = \frac{a - 2c_1 + c_2}{3b},\ \ "
    r"q_2^{*} = \frac{a - 2c_2 + c_1}{3b}",
    {
        "BR_i(q_j)": "firm i's best output, given firm j's quantity: a straight line, downward-sloping in $q_j$.",
        r"q_1^{*}, q_2^{*}": "the Nash equilibrium: the one point where both firms are simultaneously playing their best response to each other.",
    },
)

st.divider()
st.subheader("1. Set the market")

c1, c2, c3 = st.columns(3)
with c1:
    a = st.number_input("Choke price, a (€/MWh)", value=100.0, step=5.0)
    b = st.number_input("Demand slope, b", value=0.05, step=0.01, min_value=0.001, format="%.3f")
with c2:
    cost1 = st.number_input("Firm 1 marginal cost, c₁ (€/MWh)", value=20.0, step=5.0)
with c3:
    cost2 = st.number_input("Firm 2 marginal cost, c₂ (€/MWh)", value=20.0, step=5.0)


q1_star = max(0.0, (a - 2 * cost1 + cost2) / (3 * b))
q2_star = max(0.0, (a - 2 * cost2 + cost1) / (3 * b))
Q_star = q1_star + q2_star
p_star = a - b * Q_star
profit1_star = (p_star - cost1) * q1_star
profit2_star = (p_star - cost2) * q2_star

infeasible = p_star < max(cost1, cost2) - 1e-6 or q1_star <= 0 or q2_star <= 0

st.divider()
st.subheader("2. Reaction functions: where two best responses meet")
st.caption(
    "Each line is one firm's best response to whatever the other firm plays. Neither firm "
    "has any reason to move once both are sitting exactly on the crossing point: that's "
    "the Nash equilibrium."
)

q_max = max((a - min(cost1, cost2)) / b, 1.0) * 1.05
qs = np.linspace(0, q_max, 200)
br1 = [(a - cost1 - b * q2) / (2 * b) for q2 in qs]
br2_q1 = [(a - cost2 - b * q1) / (2 * b) for q1 in qs]

fig = go.Figure()
fig.add_trace(go.Scatter(x=br1, y=qs, mode="lines", name="Firm 1's best response BR₁(q₂)",
                          line=dict(color="#2563eb", width=3)))
fig.add_trace(go.Scatter(x=qs, y=br2_q1, mode="lines", name="Firm 2's best response BR₂(q₁)",
                          line=dict(color="#dc2626", width=3)))
fig.add_trace(go.Scatter(x=[q1_star], y=[q2_star], mode="markers", name="Nash equilibrium",
                          marker=dict(size=14, color="#111827", symbol="star")))
fig.update_xaxes(title="q₁ (Firm 1's output)", range=[0, q_max])
fig.update_yaxes(title="q₂ (Firm 2's output)", range=[0, q_max])
fig.update_layout(height=440, legend=dict(orientation="h", y=-0.2), margin=dict(t=20))
st.plotly_chart(fig, width='stretch')

if infeasible:
    st.warning(
        "At these costs the choke price can't support both firms producing a positive "
        "quantity in equilibrium (one cost is too high relative to $a$). Lower a cost or "
        "raise $a$ to see a proper duopoly."
    )
else:
    m1, m2, m3, m4 = st.columns(4)
    m1.metric("q₁*", f"{q1_star:.1f} MW")
    m2.metric("q₂*", f"{q2_star:.1f} MW")
    m3.metric("Market price p*", f"€{p_star:.1f}/MWh")
    m4.metric("Total output Q*", f"{Q_star:.1f} MW")

st.divider()
st.subheader("3. Play firm 1: can you beat the equilibrium?")
st.caption(
    "Cournot firms move **simultaneously**: firm 2 commits to its equilibrium output q₂* "
    "without seeing what you pick, exactly as in reality. Pick your own output for firm 1 "
    "and watch your profit: it peaks precisely at q₁* from the equilibrium above. That's "
    "what \"Nash equilibrium\" means: given the *other* firm's equilibrium play held fixed, "
    "you cannot do better by unilaterally deviating."
)

q1_play = st.slider("Your output, q₁ (MW)", 0.0, float(q_max), float(q1_star), 1.0)
p_play = a - b * (q1_play + q2_star)
profit1_play = (p_play - cost1) * q1_play

play_qs = np.linspace(0, q_max, 200)
play_profits = [(a - b * (q1 + q2_star) - cost1) * q1 for q1 in play_qs]

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=play_qs, y=play_profits, mode="lines",
                           line=dict(color="#7c3aed", width=3), name="Your profit"))
fig2.add_trace(go.Scatter(x=[q1_play], y=[profit1_play], mode="markers",
                           marker=dict(size=12, color="#111827"), name="Your current choice"))
if not infeasible:
    fig2.add_vline(x=q1_star, line=dict(color="#94a3b8", dash="dot"))
    fig2.add_annotation(x=q1_star, y=max(play_profits) * 1.05, text="q₁* (equilibrium)",
                         showarrow=False, font=dict(size=11, color="#64748b"))
fig2.update_xaxes(title="Your output q₁ (MW)")
fig2.update_yaxes(title="Your profit (€)")
fig2.update_layout(height=340, margin=dict(t=20), showlegend=False)
st.plotly_chart(fig2, width='stretch')

pm1, pm2, pm3 = st.columns(3)
pm1.metric("Firm 2's output (fixed at q₂*)", f"{q2_star:.1f} MW")
pm2.metric("Resulting price", f"€{p_play:.1f}/MWh")
pm3.metric("Your profit", f"€{profit1_play:,.0f}",
           f"{profit1_play - profit1_star:+,.0f} vs. equilibrium" if not infeasible else None)

with st.expander("💡 What if firm 2 *could* react to you?"):
    st.markdown(
        """
The chart above holds firm 2 at its simultaneous-equilibrium output, which is what makes
q₁* the peak. If instead firm 1 could **move first and correctly anticipate firm 2's best
response**, firm 1 would rationally produce *more* than q₁*, anticipating that firm 2 will
partly retreat rather than match it MW-for-MW. That sequential game is called a
**Stackelberg leader-follower** model, and its leader quantity is always at least as large
as the simultaneous Cournot quantity: first-mover advantage is a real, quantifiable thing,
not just a business-book phrase.
"""
    )

st.divider()
st.subheader("4. Where Cournot sits between competition and monopoly")

if abs(cost1 - cost2) > 1e-9:
    st.info(
        "This comparison assumes both firms share one marginal cost, so it's hidden while "
        "$c_1 \\neq c_2$. Set them equal above to see it."
    )
else:
    c = cost1
    Q_pc = max((a - c) / b, 0.0)
    p_pc = c
    Q_m = max((a - c) / (2 * b), 0.0)
    p_m = a - b * Q_m
    Q_c = 2 * (a - c) / (3 * b) if not infeasible else 0.0
    p_c = a - b * Q_c

    def welfare(Q, p, c):
        CS = 0.5 * Q * (a - p)
        PS = (p - c) * Q
        return CS, PS

    rows = [
        ("Perfect competition (many price-takers)", Q_pc, p_pc),
        ("Cournot duopoly (2 firms)", Q_c, p_c),
        ("Monopoly (1 firm)", Q_m, p_m),
    ]

    fig3 = go.Figure()
    names = [r[0] for r in rows]
    fig3.add_trace(go.Bar(x=names, y=[r[1] for r in rows], name="Quantity Q", marker_color="#2563eb"))
    fig3.add_trace(go.Scatter(x=names, y=[r[2] for r in rows], name="Price p", mode="markers+lines",
                               marker=dict(size=12, color="#dc2626"), line=dict(color="#dc2626", width=2),
                               yaxis="y2"))
    fig3.update_layout(
        height=420, margin=dict(t=30, b=90),
        yaxis=dict(title="Quantity Q (MW)"),
        yaxis2=dict(title="Price (€/MWh)", overlaying="y", side="right"),
        xaxis=dict(tickangle=-20),
        legend=dict(orientation="h", y=-0.2),
    )
    st.plotly_chart(fig3, width='stretch')

    st.markdown(
        f"""
| Market structure | Quantity | Price | Consumer surplus | Producer surplus |
|---|---|---|---|---|
| Perfect competition | {Q_pc:.1f} | €{p_pc:.1f} | {welfare(Q_pc, p_pc, c)[0]:.0f} | {welfare(Q_pc, p_pc, c)[1]:.0f} |
| Cournot duopoly | {Q_c:.1f} | €{p_c:.1f} | {welfare(Q_c, p_c, c)[0]:.0f} | {welfare(Q_c, p_c, c)[1]:.0f} |
| Monopoly | {Q_m:.1f} | €{p_m:.1f} | {welfare(Q_m, p_m, c)[0]:.0f} | {welfare(Q_m, p_m, c)[1]:.0f} |
"""
    )
    st.caption(
        "Notice the pattern: quantity falls and price rises as you go from competition → "
        "Cournot → monopoly, with Cournot landing exactly in between. Two firms already "
        "capture most of a monopolist's pricing power over the market: market power doesn't "
        "need to be a single dominant seller to bite."
    )

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Raise firm 2's cost while firm 1's stays put.** Firm 1's best-response line doesn't
  move (it never depended on $c_2$), but firm 2's does, so the equilibrium slides toward
  firm 1 producing more and firm 2 less: exactly what you'd expect from a less competitive
  rival.
- **Try to beat the equilibrium in step 3.** You can't, given firm 2 holds its equilibrium
  quantity. This is the entire content of "Nash equilibrium": not that outcomes are fair or
  efficient, only that no single player can unilaterally do better.
- **Compare total Cournot profit to what one merged firm (monopoly) would earn.** It's
  always less: even though both firms exercise market power, competing against each other
  (even just between two of them) gives away some of the profit a coordinated monopolist
  would have captured. This is the same intuition behind why cartels are unstable, and why
  antitrust regulators watch market concentration in generation the way they watch it
  anywhere else.
- Reproduce the **Market Clearing Calculator**'s free-market numbers here by setting either
  cost very high relative to the other: the low-cost firm's output should approach the
  competitive quantity as its rival is priced out.
        """
    )
