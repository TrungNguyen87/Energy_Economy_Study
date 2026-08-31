import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation, graded_check

st.set_page_config(page_title="Two-Node Congestion Sandbox", page_icon="🔌", layout="wide")

st.title("🔌 Two-Node Transmission Congestion Sandbox")

st.markdown(
    r"""
Two regions, each with their own generator supply curve and fixed (inelastic) demand,
connected by one transmission line of capacity $K$. This reproduces the two-node example
from Lecture 9 (The Electricity Grid), based on Strbac & Kirschen.
"""
)

equation(
    r"P_1(Q_1) = a_1 + b_1 Q_1 \qquad P_2(Q_2) = a_2 + b_2 Q_2 \qquad "
    r"F = Q_1 - Q_1^B = Q_2^B - Q_2,\ \ |F|\le K",
    {
        "P_1, P_2": "local price at each node, set by whichever generator is marginal there.",
        "a_i, b_i": "each node's local generator supply curve (intercept & slope), same idea as the Market Clearing page.",
        "Q_1^B, Q_2^B": "each node's fixed local demand (the 'B' is for 'base'. It doesn't respond to price here).",
        "F": "power flow across the line, from node 1 to node 2 (negative = flowing the other way).",
        "K": "the line's transmission capacity: flow can never exceed this in either direction.",
    },
)

c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Node 1")
    a1 = st.number_input("a₁ (€/MWh)", value=10.0, step=1.0)
    b1 = st.number_input("b₁ (slope)", value=0.01, step=0.005, format="%.3f")
    demand1 = st.number_input("Demand Q₁ᴮ (MW)", value=500.0, step=50.0)
with c2:
    st.subheader("Node 2")
    a2 = st.number_input("a₂ (€/MWh)", value=13.0, step=1.0)
    b2 = st.number_input("b₂ (slope)", value=0.02, step=0.005, format="%.3f")
    demand2 = st.number_input("Demand Q₂ᴮ (MW)", value=1500.0, step=50.0)
with c3:
    st.subheader("Transmission line")
    K = st.slider("Capacity K (MW)", 0, 2000, 400, 10)

total_demand = demand1 + demand2

# Unconstrained (K=inf) solution: equalise prices, Q1+Q2 = total_demand
# a1 + b1*Q1 = a2 + b2*(total_demand - Q1)
Q1_inf = (a2 - a1 + b2 * total_demand) / (b1 + b2)
Q1_inf = np.clip(Q1_inf, 0, total_demand)
Q2_inf = total_demand - Q1_inf
p_inf = a1 + b1 * Q1_inf
F_inf = Q1_inf - demand1

# Separate markets (K=0)
Q1_0, Q2_0 = demand1, demand2
p1_0 = a1 + b1 * Q1_0
p2_0 = a2 + b2 * Q2_0

# Constrained by K
if abs(F_inf) <= K:
    Q1_K, Q2_K = Q1_inf, Q2_inf
    p1_K = p2_K = p_inf
    F_K = F_inf
else:
    F_K = np.sign(F_inf) * K
    Q1_K = demand1 + F_K
    Q2_K = demand2 - F_K
    p1_K = a1 + b1 * Q1_K
    p2_K = a2 + b2 * Q2_K

congestion_rent = abs(p1_K - p2_K) * abs(F_K)

st.divider()
tbl1, tbl2, tbl3 = st.columns(3)
for col, title, Q1v, Q2v, p1v, p2v, Fv in [
    (tbl1, "K = 0 (separate markets)", Q1_0, Q2_0, p1_0, p2_0, 0.0),
    (tbl3, f"K = {K} MW (your setting)", Q1_K, Q2_K, p1_K, p2_K, F_K),
    (tbl2, "K = ∞ (single market)", Q1_inf, Q2_inf, p_inf, p_inf, F_inf),
]:
    with col:
        st.markdown(f"**{title}**")
        st.write(f"Q₁ = {Q1v:.0f} MW,  P₁ = {p1v:.2f} €/MWh")
        st.write(f"Q₂ = {Q2v:.0f} MW,  P₂ = {p2v:.2f} €/MWh")
        st.write(f"Flow 1→2 = {Fv:.0f} MW")
        st.write(f"Congestion rent = {abs(p1v-p2v)*abs(Fv):.0f} €/h")

st.caption(
    "**Congestion rent** = |P₁ − P₂| × |F|: the price gap between the two nodes, times the "
    "MW actually flowing. It's the money the line's owner collects for enabling cheaper power "
    "to reach the expensive node; it only appears when the line is the binding constraint "
    "(strictly between K=0 and K=∞)."
)

st.divider()
st.subheader("Congestion rent as a function of transmission capacity")
Ks = np.linspace(0, max(abs(F_inf) * 1.6, 100), 100)
rents = []
for k in Ks:
    if abs(F_inf) <= k:
        rents.append(0.0)
    else:
        f = np.sign(F_inf) * k
        q1 = demand1 + f
        q2 = demand2 - f
        pp1 = a1 + b1 * q1
        pp2 = a2 + b2 * q2
        rents.append(abs(pp1 - pp2) * abs(f))

fig = go.Figure()
fig.add_trace(go.Scatter(x=Ks, y=rents, mode="lines", line=dict(color="#7c3aed", width=3)))
fig.add_vline(x=K, line=dict(color="#dc2626", dash="dot"))
fig.update_xaxes(title="Line capacity K (MW)")
fig.update_yaxes(title="Congestion rent (€/h)")
fig.update_layout(height=360, margin=dict(t=20))
st.plotly_chart(fig, width='stretch')

st.caption(
    "Notice the congestion rent is **zero at both extremes** (no interconnection at all, "
    "or so much interconnection that prices fully converge) and **peaks somewhere in the "
    "middle**: the network operator earns most from moderate, binding scarcity, exactly "
    "as in the lecture's figure from Kirschen."
)

st.page_link("pages/13_Tariff_Design.py",
              label="→ Related: how the grid's costs (and this page's congestion rent) reach a retail bill: Tariff Design")
st.page_link("pages/18_PTDF_Network_Trainer.py",
              label="→ Related: this page's two nodes generalise to a meshed, many-line network in the PTDF Network Trainer")

with st.expander("💡 Reproduce the lecture's worked numbers"):
    st.markdown(
        """
With the defaults above (`a₁=10, b₁=0.01, Q₁ᴮ=500, a₂=13, b₂=0.02, Q₂ᴮ=1500`):

- **K = 0**: P₁ = 15 €/MWh, P₂ = 43 €/MWh (separate markets)
- **K = ∞**: Q₁ = 1433 MW, Q₂ = 567 MW, common price ≈ 24.33 €/MWh, flow = 933 MW
- **K = 400 MW**: Q₁ = 900, P₁ = 19 €/MWh; Q₂ = 1100, P₂ = 35 €/MWh; congestion rent = 6400 €/h

These match the numbers worked through in Lecture 9. Try dragging K from 0 to 2000 and
watch the two prices converge.
        """
    )


st.divider()
st.subheader("Check yourself: halve the line")

st.caption(
    "The three tables above solve the market for K = 0, K = ∞ and the K you set. This box "
    "asks for a fourth case they don't show, so you have to run the model yourself: "
    "everything is computed live from the parameters currently in the boxes at the top of "
    "the page, so change any of them and the correct answers change too. Within 3% counts."
)

K_test = K / 2

st.markdown(
    f"""
The interconnector is derated to **half its capacity**, from {K:.0f} MW to **{K_test:.0f} MW**.
Nothing else changes: the two supply curves and both demands stay exactly as you set them.
Work out the new dispatch, the two local prices and the congestion rent.
"""
)

if abs(F_inf) <= K_test:
    F_test = F_inf
    Q1_test, Q2_test = Q1_inf, Q2_inf
    p1_test = p2_test = p_inf
    congested_test = "No"
else:
    F_test = np.sign(F_inf) * K_test
    Q1_test = demand1 + F_test
    Q2_test = demand2 - F_test
    p1_test = a1 + b1 * Q1_test
    p2_test = a2 + b2 * Q2_test
    congested_test = "Yes"
rent_test = abs(p1_test - p2_test) * abs(F_test)

x1, x2, x3 = st.columns(3)
ans_p1 = x1.number_input("a) Price at node 1, P₁ (€/MWh)", value=None, key="cong_p1")
ans_p2 = x2.number_input("b) Price at node 2, P₂ (€/MWh)", value=None, key="cong_p2")
ans_F = x3.number_input("c) Flow 1→2, F (MW)", value=None, key="cong_f")
x4, x5 = st.columns(2)
ans_rent = x4.number_input("d) Congestion rent (€/h)", value=None, key="cong_rent")
ans_congested = x5.radio("e) Is the line congested at this capacity?", ["Yes", "No"],
                          index=None, key="cong_binding")

if st.button("✅ Check my answers", key="cong_check"):
    n_ok, n_tot, _wrong = graded_check([
        ("a) P₁", ans_p1, p1_test, " €/MWh"),
        ("b) P₂", ans_p2, p2_test, " €/MWh"),
        ("c) flow", ans_F, F_test, " MW"),
        ("d) congestion rent", ans_rent, rent_test, " €/h"),
    ])
    if ans_congested is None:
        st.warning(f"◻️ **e) congested?**: no answer selected. (correct: {congested_test})")
    elif ans_congested == congested_test:
        st.success(f"✅ **e) congested?**: {ans_congested} — correct.")
        n_ok += 1
    else:
        st.error(f"❌ **e) congested?**: correct is **{congested_test}**.")
    if n_ok == n_tot + 1:
        st.success(f"**{n_ok}/{n_tot + 1} correct.** You can solve a two-node market by hand.")
    else:
        st.warning(f"**{n_ok}/{n_tot + 1} correct.** The working is in the expander below.")

with st.expander("💡 Show the working"):
    st.markdown(
        rf"""
**Step 1: does the line bind?** Solve the unconstrained market first, by setting the two
local prices equal with total generation fixed at total demand
({demand1:.0f} + {demand2:.0f} = {total_demand:.0f} MW). That gives
$Q_1 = {Q1_inf:.0f}$ MW and a flow of $F = Q_1 - Q_1^B = {Q1_inf:.0f} - {demand1:.0f}
= {F_inf:.0f}$ MW. Compare $|F| = {abs(F_inf):.0f}$ MW against the derated capacity of
{K_test:.0f} MW: **{"the line binds, so the flow is capped" if congested_test == "Yes" else "the line does not bind, so nothing changes"}**.

**Step 2: dispatch.** {"Fix the flow at the limit: $F = " + f"{F_test:.0f}" + r"$ MW, so $Q_1 = Q_1^B + F = " + f"{Q1_test:.0f}" + r"$ MW and $Q_2 = Q_2^B - F = " + f"{Q2_test:.0f}" + r"$ MW." if congested_test == "Yes" else "The unconstrained dispatch stands: $Q_1 = " + f"{Q1_test:.0f}" + r"$ MW, $Q_2 = " + f"{Q2_test:.0f}" + r"$ MW."}

**Step 3: prices.** Read each node's price off its own supply curve at its own output:
$P_1 = {a1:g} + {b1:g} 	imes {Q1_test:.0f} = {p1_test:.2f}$ €/MWh and
$P_2 = {a2:g} + {b2:g} 	imes {Q2_test:.0f} = {p2_test:.2f}$ €/MWh.

**Step 4: congestion rent.** $|P_1 - P_2| 	imes |F| = |{p1_test:.2f} - {p2_test:.2f}|
	imes {abs(F_test):.0f} = {rent_test:,.0f}$ €/h.
{"Prices separate because the line cannot carry all the cheap power that wants to flow." if congested_test == "Yes" else "The prices converge and the rent is zero: an uncongested line earns nothing, however big it is."}

Compare that with the {congestion_rent:,.0f} €/h at your original {K:.0f} MW setting, and
with the rent-versus-capacity curve above: halving the capacity moves you along that curve.
"""
    )
