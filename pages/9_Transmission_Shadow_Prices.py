import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from scipy.optimize import linprog

from data.ui_helpers import equation

st.set_page_config(page_title="Transmission Shadow Prices", page_icon="🧮", layout="wide")

st.title("🧮 N Generators Behind a Transmission Line: KKT Conditions")

st.markdown(
    """
This page reproduces, and generalises, the course's programming exercise
**`em_course-Exercises_2.ipynb`** ("Two generators behind a transmission line"). The
original notebook builds a 2-generator version of this exact model in **Pyomo** and solves
it with the **GLPK** solver; we re-ran that original code to get authoritative numbers (see
the box below), and rebuilt the same optimisation with `scipy.optimize.linprog` so you can
edit the fleet table below to **any number of generators** and watch every shadow price
and KKT multiplier update live.
"""
)

st.subheader("The setup")
st.markdown(
    r"""
$N$ generators sit "behind" a single shared transmission line into a market that pays a
**fixed price** $\pi$ for every MWh delivered (think of it as a small price-taking exporter
selling into a much bigger, liquid market: its own output can't move the price). Every
generator wants to produce as much as it can, because $\pi$ is comfortably above its cost,
but each is capped both by its **own capacity** and by how much can physically get down
the **shared line**.
"""
)

equation(
    r"\max_{q_1,\dots,q_N} \ \ \sum_{i=1}^N \big(\pi - c_i\big)\,q_i \quad \text{s.t.} \quad "
    r"0 \le q_i \le \bar q_i\ \ \forall i, \qquad \sum_{i=1}^N q_i \le K",
    {
        r"q_i": "MW dispatched by generator $i$. What we're solving for.",
        r"\pi": "the fixed market price every generator is paid per MWh delivered.",
        r"c_i": "generator $i$'s marginal cost (€/MWh).",
        r"\bar q_i": "generator $i$'s own capacity limit (MW).",
        "K": "the shared transmission line's capacity (MW): every generator must share it.",
    },
)

st.markdown(
    "This is a **linear program (LP)**, and its solution comes with more than just the "
    "optimal $q_1,\\dots,q_N$: every constraint also has a **shadow price** (the LP's "
    "*dual* value, the Lagrange multiplier on that constraint at the optimum): how much "
    "the objective would improve if you relaxed that one constraint by one MW, holding "
    "everything else fixed. That's the real point of the exercise: shadow prices are "
    "exactly how a network operator would price scarce transmission capacity, and they "
    "fall straight out of the **KKT conditions** in section 3 below."
)

st.divider()
st.subheader("1. Set the fleet, market price and line capacity")

DEFAULT_FLEET = pd.DataFrame(
    [
        {"Generator": "Generator 1", "Capacity (MW)": 300.0, "Marginal cost (€/MWh)": 5.0},
        {"Generator": "Generator 2", "Capacity (MW)": 900.0, "Marginal cost (€/MWh)": 10.0},
    ]
)
if "shadow_price_fleet" not in st.session_state:
    st.session_state.shadow_price_fleet = DEFAULT_FLEET.copy()

left, right = st.columns([1.4, 1])
with left:
    st.caption("Edit, add or remove rows (double-click a cell; use the ➕ row at the bottom to add a generator).")
    edited = st.data_editor(
        st.session_state.shadow_price_fleet, num_rows="dynamic",
        use_container_width=True, key="shadow_price_fleet_editor",
    )
    st.session_state.shadow_price_fleet = edited
with right:
    pi = st.number_input("Market price π (€/MWh)", value=23.0, step=1.0)
    K = st.number_input("Transmission capacity K (MW)", value=1000.0, step=50.0)

fleet = st.session_state.shadow_price_fleet.dropna(subset=["Generator", "Capacity (MW)", "Marginal cost (€/MWh)"])
fleet = fleet[fleet["Capacity (MW)"] > 0].reset_index(drop=True)
names = fleet["Generator"].tolist()
caps = fleet["Capacity (MW)"].to_numpy(dtype=float)
costs = fleet["Marginal cost (€/MWh)"].to_numpy(dtype=float)
n = len(names)

if n == 0:
    st.warning("Add at least one generator to the fleet table above.")
    st.stop()

# maximise sum((pi-c_i)*q_i)  <=>  minimise sum((c_i-pi)*q_i)
c_obj = costs - pi
A_ub = np.vstack([np.eye(n), np.ones(n)])
b_ub = np.concatenate([caps, [K]])
bounds = [(0, None)] * n

res = linprog(c_obj, A_ub=A_ub, b_ub=b_ub, bounds=bounds, method="highs")
q_opt = res.x
profit = -res.fun
# scipy's ineqlin.marginals are duals for a *minimisation* problem written as A_ub x <= b_ub;
# since we minimised the negative of profit, the shadow price of "relaxing b by 1" on the
# original maximisation problem is the negative of scipy's marginal for that row.
shadow = -res.ineqlin.marginals
mu = shadow[:n]           # each generator's own-capacity shadow price
lam = shadow[n]           # the shared transmission line's shadow price

st.divider()
st.subheader("2. Optimal dispatch")

m1, m2, m3 = st.columns(3)
m1.metric("Total dispatched", f"{q_opt.sum():.0f} MW")
m2.metric("Line utilisation", f"{q_opt.sum():.0f} / {K:.0f} MW",
          "line binding 🔒" if abs(q_opt.sum() - K) < 1e-6 else "line has spare capacity")
m3.metric("Total profit", f"€{profit:,.0f}")

fig = go.Figure()
fig.add_trace(go.Bar(x=names, y=q_opt, marker_color="#2563eb", name="Dispatched",
                      text=[f"{q:.0f} MW" for q in q_opt], textposition="outside"))
fig.add_trace(go.Bar(x=names, y=caps - q_opt, marker_color="#e2e8f0", name="Unused capacity"))
fig.add_hline(y=K, line=dict(color="#dc2626", dash="dot"),
              annotation_text=f"Line capacity K = {K:.0f} MW", annotation_position="top left")
fig.update_layout(barmode="stack", height=360, margin=dict(t=40),
                   yaxis_title="MW", legend=dict(orientation="h", y=1.15))
st.plotly_chart(fig, use_container_width=True)

st.divider()
st.subheader("3. KKT conditions: where the shadow prices come from")

st.markdown(
    r"""
Write the Lagrangian for the maximisation, with multiplier $\mu_i \ge 0$ on each capacity
constraint $q_i \le \bar q_i$ and $\lambda \ge 0$ on the shared line constraint
$\sum_i q_i \le K$ (and $q_i \ge 0$ handled directly):
"""
)
equation(
    r"\mathcal L = \sum_i (\pi - c_i) q_i - \sum_i \mu_i (q_i - \bar q_i) - \lambda\Big(\sum_i q_i - K\Big)",
    {
        r"\mu_i": "shadow price of generator $i$'s **own** capacity constraint (€/MWh).",
        r"\lambda": "shadow price of the **shared line** constraint (€/MWh): the same for every generator.",
    },
)
st.markdown(
    "The **KKT conditions** at the optimum, for every generator $i$:"
)
equation(
    r"\underbrace{(\pi - c_i) - \mu_i - \lambda \le 0,\ \ q_i\ge 0,\ \ q_i\big[(\pi-c_i)-\mu_i-\lambda\big]=0}"
    r"_{\text{stationarity + complementary slackness on } q_i}"
    r"\qquad \underbrace{\mu_i \ge 0,\ \ \mu_i(q_i-\bar q_i)=0}_{\text{complementary slackness on capacity}}",
    {},
)
st.caption(
    "In words: a generator only runs ($q_i>0$) if its markup net of both multipliers is "
    "exactly zero (it's indifferent between one more or one fewer MW); a generator's own "
    "capacity constraint only has a positive shadow price $\\mu_i$ if that generator is "
    "**actually at its cap**; and the same logic applies to $\\lambda$ and the shared line."
)

kkt_rows = []
for name, cap, cost, q, m in zip(names, caps, costs, q_opt, mu):
    at_cap = abs(q - cap) < 1e-6
    at_zero = q < 1e-6
    status = "at capacity (μᵢ can be > 0)" if at_cap else ("idle (q=0)" if at_zero else "marginal (interior, μᵢ = 0)")
    stationarity = (pi - cost) - m - lam
    kkt_rows.append({
        "Generator": name, "cᵢ (€/MWh)": cost, "q̄ᵢ (MW)": cap, "qᵢ* (MW)": round(q, 1),
        "Status": status, "μᵢ (€/MWh)": round(m, 2),
        "(π−cᵢ)−μᵢ−λ": round(stationarity, 4),
    })
kkt_df = pd.DataFrame(kkt_rows)
st.dataframe(kkt_df, use_container_width=True, hide_index=True)
st.markdown(f"Shared line multiplier: **λ = €{lam:.2f}/MWh** "
            f"({'binding 🔒' if abs(q_opt.sum() - K) < 1e-6 else 'slack, so λ = 0'}).")

st.caption(
    "Read the last column as the numerical check on stationarity: it's **zero** for every "
    "generator that's neither idle nor at its own cap (a true interior/marginal unit), "
    "**negative or zero** for an idle generator (running it wouldn't pay even before "
    "hitting any cap), and **exactly cancelled by μᵢ** for a generator sitting at its own "
    "capacity limit. Try adding a third, cheap generator with plenty of spare capacity: "
    "it should push λ up and can even push a costlier existing generator's μᵢ to zero."
)

with st.expander("💡 Verified against the notebook's original Pyomo + GLPK code (2-generator case)"):
    st.markdown(
        """
Running `em_course-Exercises_2.ipynb`'s exact code (Pyomo model, GLPK solver) with the
notebook's original numbers (π = 23, c₁ = 5, c₂ = 10, q̄₁ = 300, q̄₂ = 900, K = 1000, i.e.
the default two-row fleet above) gives:

| Quantity | Value |
|---|---|
| q₁* | 300 MW (generator 1 fully dispatched) |
| q₂* | 700 MW (generator 2 fills the rest of the line) |
| Total profit | €14,500 |
| Shadow price, transmission constraint (λ) | **€13/MWh** |
| Shadow price, generator 1's capacity (μ₁) | **€5/MWh** |
| Shadow price, generator 2's capacity (μ₂) | €0/MWh (slack: 700 < 900) |

Reset the fleet table above to these two rows and you should see exactly the same numbers:
that's the same LP, solved by a different solver (HiGHS instead of GLPK), which is exactly
the point: **the optimal solution and its shadow prices don't depend on which solver you
use**, only on the model.

**Why is generator 1's capacity worth €5/MWh?** Generator 1 is cheaper (cost 5 vs. 10), so
it gets dispatched first. If you could relax its cap by 1 MW, you'd produce 1 more MW at
generator 1 (profit π−5=18), but since the line is *also* full, you'd have to produce 1 MW
*less* at generator 2 to stay within K (losing π−10=13). Net gain: 18−13 = **5**. That's
μ₁, *given* that the line is already the binding constraint.

**Why is the line worth €13/MWh?** One more MW of line capacity lets you dispatch one more
MW from whichever generator is still under its own cap and would take the next unit: here
that's generator 2, worth π−10 = **13** = λ.
        """
    )

with st.expander("💡 The bigger picture: shadow prices are everywhere in this app"):
    st.markdown(
        """
This N-generator model is a bigger version of ideas you've already met elsewhere:

- The **Merit Order Simulator**'s clearing price is the shadow price of the system-wide
  "generation = demand" balance constraint: exactly the same LP-duality idea, just with
  one shared constraint and no separate per-generator caps priced individually.
- The **Congestion Sandbox**'s congestion rent is the shadow price of a transmission line
  constraint, in a two-node market-clearing model instead of a fixed-price export model.
- The **Multi-Zone Market Simulator** generalises this exact mechanism to a full
  multi-bus, multi-period optimisation: its nodal prices are, again, just shadow prices of
  each bus's power-balance constraint, read straight out of the solver's dual values,
  exactly like μᵢ and λ above.
        """
    )
