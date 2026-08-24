import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.optimize import linprog

from data.ui_helpers import equation

st.set_page_config(page_title="Transmission Shadow Prices", page_icon="🧮", layout="wide")

st.title("🧮 Two Generators Behind a Transmission Line")

st.markdown(
    """
This page reproduces — and lets you play with — the course's programming exercise
**`em_course-Exercises_2.ipynb`** ("Two generators behind a transmission line"). The
original notebook builds this exact model in **Pyomo** and solves it with the **GLPK**
solver; we re-ran that original code to get authoritative numbers (see the box below), and
rebuilt the same optimisation with `scipy.optimize.linprog` here so you can drag the
sliders and watch the answer update live.
"""
)

st.subheader("The setup")
st.markdown(
    r"""
Two generators sit "behind" a single shared transmission line into a market that pays a
**fixed price** $\pi$ for every MWh delivered (think of it as a small price-taking exporter
selling into a much bigger, liquid market — its own output can't move the price). Both
generators want to produce as much as they can, because $\pi$ is comfortably above both of
their costs — but they're capped both by their own capacity **and** by how much can
physically get down the shared line.
"""
)

equation(
    r"\max_{q_1,\, q_2} \ \ \pi\,(q_1+q_2) - c_1 q_1 - c_2 q_2 \quad \text{s.t.} \quad "
    r"0 \le q_1 \le \bar q_1,\ \ 0 \le q_2 \le \bar q_2,\ \ q_1+q_2 \le K",
    {
        r"q_1, q_2": "MW dispatched by generator 1 and generator 2 — what we're solving for.",
        r"\pi": "the fixed market price both generators are paid per MWh delivered.",
        r"c_1, c_2": "each generator's marginal cost (€/MWh).",
        r"\bar q_1, \bar q_2": "each generator's own capacity limit (MW).",
        "K": "the shared transmission line's capacity (MW) — both generators must share it.",
    },
)

st.markdown(
    "This is a **linear program (LP)**, and its solution comes with more than just the "
    "optimal $q_1, q_2$: every constraint also has a **shadow price** (the LP's *dual* "
    "value) — how much the objective would improve if you relaxed that one constraint by "
    "one MW, holding everything else fixed. That's the real point of the exercise: shadow "
    "prices are exactly how a network operator would price scarce transmission capacity."
)

st.divider()
st.subheader("1. Set the parameters")

c1, c2, c3 = st.columns(3)
with c1:
    st.markdown("**Generator 1**")
    q1_cap = st.number_input("Capacity q̄₁ (MW)", value=300.0, step=10.0)
    c1_cost = st.number_input("Marginal cost c₁ (€/MWh)", value=5.0, step=1.0)
with c2:
    st.markdown("**Generator 2**")
    q2_cap = st.number_input("Capacity q̄₂ (MW)", value=900.0, step=10.0)
    c2_cost = st.number_input("Marginal cost c₂ (€/MWh)", value=10.0, step=1.0)
with c3:
    st.markdown("**Market & line**")
    pi = st.number_input("Market price π (€/MWh)", value=23.0, step=1.0)
    K = st.number_input("Transmission capacity K (MW)", value=1000.0, step=50.0)

# maximise pi*(q1+q2) - c1*q1 - c2*q2  <=>  minimise (c1-pi)*q1 + (c2-pi)*q2
c_obj = [c1_cost - pi, c2_cost - pi]
A_ub = [[1, 0], [0, 1], [1, 1]]
b_ub = [q1_cap, q2_cap, K]
bounds = [(0, None), (0, None)]

res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")

q1_opt, q2_opt = res.x
profit = -res.fun
# scipy's ineqlin.marginals are the duals for a *minimisation* problem written as A_ub x <= b_ub;
# since we minimised the negative of profit, the shadow price of "relaxing b by 1" on the
# original maximisation problem is the negative of scipy's marginal for that row.
shadow = -res.ineqlin.marginals
shadow_upper1, shadow_upper2, shadow_transmission = shadow

st.divider()
st.subheader("2. Optimal dispatch")

m1, m2, m3, m4 = st.columns(4)
m1.metric("q₁* (Generator 1)", f"{q1_opt:,.0f} MW",
           "at capacity ✅" if abs(q1_opt - q1_cap) < 1e-6 else None)
m2.metric("q₂* (Generator 2)", f"{q2_opt:,.0f} MW",
           "at capacity ✅" if abs(q2_opt - q2_cap) < 1e-6 else None)
m3.metric("Line utilisation", f"{q1_opt + q2_opt:,.0f} / {K:,.0f} MW",
           "line binding 🔒" if abs(q1_opt + q2_opt - K) < 1e-6 else "line has spare capacity")
m4.metric("Total profit", f"€{profit:,.0f}")

fig = go.Figure()
fig.add_trace(go.Bar(
    x=["Generator 1", "Generator 2"], y=[q1_opt, q2_opt],
    marker_color=["#2563eb", "#0e7c86"], name="Dispatched",
    text=[f"{q1_opt:,.0f} MW", f"{q2_opt:,.0f} MW"], textposition="outside",
))
fig.add_trace(go.Bar(
    x=["Generator 1", "Generator 2"], y=[q1_cap - q1_opt, q2_cap - q2_opt],
    marker_color="#e2e8f0", name="Unused capacity",
))
fig.add_hline(y=K, line=dict(color="#dc2626", dash="dot"),
              annotation_text=f"Line capacity K = {K:,.0f} MW", annotation_position="top left")
fig.update_layout(barmode="stack", height=340, margin=dict(t=40),
                   yaxis_title="MW", legend=dict(orientation="h", y=1.15))
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("3. Shadow prices — what the notebook is really about")

st.markdown(
    "Each constraint's shadow price tells you **how much one more MW of that specific "
    "thing would be worth**, if you could relax it — holding the market price π and every "
    "other constraint fixed."
)

shadow_df = pd.DataFrame(
    [
        ["q₁ ≤ q̄₁ (Generator 1's own capacity)", shadow_upper1,
         "binding" if abs(q1_opt - q1_cap) < 1e-6 else "slack"],
        ["q₂ ≤ q̄₂ (Generator 2's own capacity)", shadow_upper2,
         "binding" if abs(q2_opt - q2_cap) < 1e-6 else "slack"],
        ["q₁ + q₂ ≤ K (shared transmission line)", shadow_transmission,
         "binding" if abs(q1_opt + q2_opt - K) < 1e-6 else "slack"],
    ],
    columns=["Constraint", "Shadow price (€/MWh)", "Status"],
)
st.dataframe(shadow_df.style.format({"Shadow price (€/MWh)": "{:.2f}"}),
             use_container_width=True, hide_index=True)

st.markdown(
    f"""
A **slack** constraint (room to spare) always has a shadow price of **zero** — relaxing
something that isn't even limiting you yet is worth nothing. Only **binding** constraints
(at their limit) can have a positive shadow price, and even then only if relaxing them
would actually let you make more profit.

With the numbers above, once the line is binding, the *marginal* generator behind it is
whichever one still has spare capacity — one more MW of line capacity lets you dispatch one
more MW **from that generator**, worth its markup over cost: **π − c** for whichever
generator would take the next MW. That's exactly the shadow price you see for the
transmission constraint.
"""
)

with st.expander("💡 Verified against the notebook's original Pyomo + GLPK code"):
    st.markdown(
        """
Running `em_course-Exercises_2.ipynb`'s exact code (Pyomo model, GLPK solver) with the
notebook's original numbers — π = 23, c₁ = 5, c₂ = 10, q̄₁ = 300, q̄₂ = 900, K = 1000 —
gives:

| Quantity | Value |
|---|---|
| q₁* | 300 MW (generator 1 fully dispatched) |
| q₂* | 700 MW (generator 2 fills the rest of the line) |
| Total profit | €14,500 |
| Shadow price, transmission constraint | **€13/MWh** |
| Shadow price, generator 1's capacity | **€5/MWh** |
| Shadow price, generator 2's capacity | €0/MWh (slack — 700 < 900) |

Reset the sliders above to these defaults and you should see exactly the same numbers —
that's the same LP, solved by a different solver (HiGHS instead of GLPK), which is exactly
the point: **the optimal solution and its shadow prices don't depend on which solver you
use**, only on the model.

**Why is generator 1's capacity worth €5/MWh?** Generator 1 is cheaper (cost 5 vs. 10), so
it gets dispatched first. If you could relax its cap by 1 MW, you'd produce 1 more MW at
generator 1 (profit π−5=18) — but since the line is *also* full, you'd have to produce 1
MW *less* at generator 2 to stay within K (losing π−10=13). Net gain: 18−13 = **5**. That's
the shadow price of "generator 1 gets one more MW of nameplate capacity," *given* that the
line is already the binding constraint.

**Why is the line worth €13/MWh?** One more MW of line capacity lets you dispatch one more
MW from whichever generator is still under its own cap and would take the next unit — here
that's generator 2, worth π−10 = **13**.
        """
    )

with st.expander("💡 The bigger picture: shadow prices are everywhere in this app"):
    st.markdown(
        """
This tiny two-generator model is a miniature version of ideas you've already met
elsewhere in this lab:

- The **Merit Order Simulator**'s clearing price is the shadow price of the system-wide
  "generation = demand" balance constraint — exactly the same LP-duality idea, just with
  one shared constraint instead of three.
- The **Congestion Sandbox**'s congestion rent is the shadow price of a transmission line
  constraint, in a two-node market-clearing model instead of a fixed-price export model.
- The **Multi-Zone Market Simulator** (next page) generalises this exact mechanism to a
  full multi-bus, multi-period optimisation — its nodal prices are, again, just shadow
  prices of each bus's power-balance constraint, read straight out of the solver.
        """
    )
