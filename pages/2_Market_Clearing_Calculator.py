import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Market Clearing Calculator", page_icon="💰", layout="wide")

st.title("💰 Market Clearing Calculator")

st.markdown(
    r"""
This page is the algebra behind the picture on the Merit Order page. We use **linear**
inverse supply and demand functions:
"""
)

equation(
    r"p_S(Q) = a_S + b_S \cdot Q \qquad p_D(Q) = a_D - b_D \cdot Q",
    {
        "p_S(Q), p_D(Q)": "the price supply/demand would need to clear a given quantity Q — i.e. the curves you see on the chart.",
        "a_S, a_D": "intercepts — the minimum price a supplier will ever accept, and the maximum price a buyer will ever pay (the 'choke price').",
        "b_S, b_D": "slopes — how steeply price has to move to bring one more unit of Q onto the market.",
    },
)

st.markdown(
    "Set the intercepts and slopes, add an optional **tax** or **subsidy**, and the app "
    "solves for the market clearing price/volume and the consumer surplus (CS), producer "
    "surplus (PS), tax revenue / subsidy cost, and deadweight/welfare loss — exactly like "
    "the worked examples in Lecture 3 (Basics of Microeconomics)."
)

c1, c2, c3 = st.columns(3)
with c1:
    st.subheader("Demand")
    st.latex(r"p = a_D - b_D\cdot Q")
    aD = st.number_input("$a_D$ (choke price, €)", value=28.0, step=1.0)
    bD = st.number_input("$b_D$ (demand slope)", value=4.0, step=0.5, min_value=0.01)
with c2:
    st.subheader("Supply")
    st.latex(r"p = a_S + b_S\cdot Q")
    aS = st.number_input("$a_S$ (minimum supply price, €)", value=1.0, step=1.0)
    bS = st.number_input("$b_S$ (supply slope)", value=5.0, step=0.5, min_value=0.0)
with c3:
    st.subheader("Policy")
    policy = st.radio("Intervention", ["None", "Per-unit tax", "Per-unit subsidy",
                                        "Price floor (minimum price)", "Price ceiling (maximum price)"])
    policy_value = 0.0
    if policy in ("Per-unit tax", "Per-unit subsidy"):
        policy_value = st.number_input("Amount (€/unit)", value=9.0, step=1.0, min_value=0.0)
    elif policy in ("Price floor (minimum price)", "Price ceiling (maximum price)"):
        policy_value = st.number_input("Price level (€)", value=20.0, step=1.0)

# --- baseline (no policy) equilibrium ---
Q0 = (aD - aS) / (bD + bS)
p0 = aD - bD * Q0
CS0 = 0.5 * Q0 * (aD - p0)
PS0 = 0.5 * Q0 * (p0 - aS)
TW0 = CS0 + PS0

results = {"Baseline (no policy)": dict(Q=Q0, p=p0, CS=CS0, PS=PS0, extra=0.0, extra_label="—", TW=TW0)}

if policy == "Per-unit tax":
    t = policy_value
    # supply curve shifts up by t: p_S_tax(Q) = aS + t + bS*Q
    Q1 = (aD - aS - t) / (bD + bS)
    Q1 = max(Q1, 0)
    p_consumer = aD - bD * Q1
    p_producer = p_consumer - t
    CS1 = 0.5 * Q1 * (aD - p_consumer)
    PS1 = 0.5 * Q1 * (p_producer - aS)
    TaxRev = t * Q1
    TW1 = CS1 + PS1 + TaxRev
    DWL = TW0 - TW1
    results["With tax"] = dict(Q=Q1, p=p_consumer, p_producer=p_producer, CS=CS1, PS=PS1,
                                extra=TaxRev, extra_label="Tax revenue", TW=TW1, DWL=DWL)

elif policy == "Per-unit subsidy":
    s = policy_value
    Q1 = (aD - aS + s) / (bD + bS)
    p_consumer = aD - bD * Q1
    p_producer = p_consumer + s
    CS1 = 0.5 * Q1 * (aD - p_consumer)
    PS1 = 0.5 * Q1 * (p_producer - aS)
    SubCost = s * Q1
    TW1 = CS1 + PS1 - SubCost
    DWL = TW1 - TW0  # subsidies usually reduce welfare vs optimum too (over-production)
    results["With subsidy"] = dict(Q=Q1, p=p_consumer, p_producer=p_producer, CS=CS1, PS=PS1,
                                    extra=-SubCost, extra_label="Subsidy cost (borne by state)",
                                    TW=TW1, DWL=TW0 - TW1)

elif policy == "Price floor (minimum price)":
    pf = policy_value
    if pf > p0:
        Qd = max((aD - pf) / bD, 0)
        Qs = max((pf - aS) / bS, 0)
        Qtraded = min(Qd, Qs)
        # consumer/producer surplus at the quantity actually traded, evaluated at price pf
        CS1 = (aD - pf) * Qtraded - 0.5 * bD * Qtraded**2
        PS1 = (pf - aS) * Qtraded - 0.5 * bS * Qtraded**2
        TW1 = CS1 + PS1
        results["With price floor"] = dict(Q=Qtraded, p=pf, CS=CS1, PS=PS1, extra=Qd - Qs,
                                            extra_label="Excess supply (unsold)", TW=TW1,
                                            DWL=TW0 - TW1)
    else:
        st.warning("Price floor is below the natural equilibrium price — it has no effect.")

elif policy == "Price ceiling (maximum price)":
    pc = policy_value
    if pc < p0:
        Qd = max((aD - pc) / bD, 0)
        Qs = max((pc - aS) / bS, 0)
        Qtraded = min(Qd, Qs)
        CS1 = (aD - pc) * Qtraded - 0.5 * bD * Qtraded**2
        PS1 = (pc - aS) * Qtraded - 0.5 * bS * Qtraded**2
        TW1 = CS1 + PS1
        results["With price ceiling"] = dict(Q=Qtraded, p=pc, CS=CS1, PS=PS1, extra=Qd - Qs,
                                              extra_label="Excess demand (shortage)", TW=TW1,
                                              DWL=TW0 - TW1)
    else:
        st.warning("Price ceiling is above the natural equilibrium price — it has no effect.")

st.divider()
left, right = st.columns([1.3, 1])

with left:
    Qmax = max(aD / bD, Q0 * 1.6, 1)
    qs = np.linspace(0, Qmax, 200)
    pS = aS + bS * qs
    pD = aD - bD * qs

    fig = go.Figure()
    fig.add_trace(go.Scatter(x=qs, y=pS, mode="lines", name="Supply", line=dict(color="#dc2626", width=3)))
    fig.add_trace(go.Scatter(x=qs, y=pD, mode="lines", name="Demand", line=dict(color="#2563eb", width=3)))
    fig.add_trace(go.Scatter(x=[Q0], y=[p0], mode="markers", name="Baseline equilibrium",
                              marker=dict(color="black", size=9)))

    if "With tax" in results:
        r = results["With tax"]
        fig.add_trace(go.Scatter(x=qs, y=pS + policy_value, mode="lines", name="Supply + tax",
                                  line=dict(color="#dc2626", width=2, dash="dash")))
        fig.add_trace(go.Scatter(x=[r["Q"]], y=[r["p"]], mode="markers", name="New equilibrium (consumer price)",
                                  marker=dict(color="#7c3aed", size=9)))
    if "With subsidy" in results:
        r = results["With subsidy"]
        fig.add_trace(go.Scatter(x=qs, y=pS - policy_value, mode="lines", name="Supply − subsidy",
                                  line=dict(color="#dc2626", width=2, dash="dash")))
        fig.add_trace(go.Scatter(x=[r["Q"]], y=[r["p"]], mode="markers", name="New equilibrium (consumer price)",
                                  marker=dict(color="#7c3aed", size=9)))
    for label in ("With price floor", "With price ceiling"):
        if label in results:
            r = results[label]
            fig.add_hline(y=r["p"], line=dict(color="#059669", dash="dot"))
            fig.add_trace(go.Scatter(x=[r["Q"]], y=[r["p"]], mode="markers", name="Quantity traded",
                                      marker=dict(color="#059669", size=9)))

    fig.update_xaxes(title="Quantity Q", range=[0, Qmax])
    fig.update_yaxes(title="Price p (€)", range=[0, max(aD, aS + bS * Qmax) * 1.05])
    fig.update_layout(height=460, legend=dict(orientation="h", y=-0.2))
    st.plotly_chart(fig, use_container_width=True)

with right:
    st.subheader("Results")
    st.caption(
        "**CS** = consumer surplus (area between demand curve and price, what buyers gain) "
        "· **PS** = producer surplus (area between price and supply curve, what sellers gain) "
        "· **TW** = total welfare = CS + PS (+ any tax revenue / − subsidy cost) "
        "· **DWL** = deadweight loss, welfare destroyed by the policy that nobody captures."
    )
    for label, r in results.items():
        st.markdown(f"**{label}**")
        st.write(f"- Quantity: `{r['Q']:.2f}`")
        st.write(f"- Price: `{r['p']:.2f} €`" + (f" (producer receives `{r.get('p_producer', r['p']):.2f} €`)"
                                                    if "p_producer" in r else ""))
        st.write(f"- Consumer surplus: `{r['CS']:.2f}`")
        st.write(f"- Producer surplus: `{r['PS']:.2f}`")
        if r.get("extra_label", "—") != "—":
            st.write(f"- {r['extra_label']}: `{r['extra']:.2f}`")
        st.write(f"- **Total welfare: `{r['TW']:.2f}`**")
        if "DWL" in r:
            st.write(f"- 🔻 Deadweight loss vs baseline: `{r['DWL']:.2f}`")
        st.markdown("---")

with st.expander("🔢 How the baseline equilibrium is actually solved (updates live)"):
    st.markdown(
        "Set supply equal to demand, $p_S(Q)=p_D(Q)$, and solve for Q — with your current "
        "numbers, that's:"
    )
    st.latex(
        rf"a_S + b_S Q = a_D - b_D Q \;\Rightarrow\; Q^* = \frac{{a_D - a_S}}{{b_D + b_S}}"
        rf" = \frac{{{aD:g} - {aS:g}}}{{{bD:g} + {bS:g}}} = {Q0:.2f}"
    )
    st.latex(rf"p^* = a_D - b_D\cdot Q^* = {aD:g} - {bD:g}\times {Q0:.2f} = {p0:.2f}\ €")
    st.markdown(
        "**Try it:** raise `a_D` (consumers willing to pay more at zero quantity) and watch "
        "both `Q*` and `p*` rise. Raise `b_S` (supply gets steeper / more inelastic) and "
        "watch `Q*` fall while `p*` rises — the same demand now has to 'push' harder against "
        "a stiffer supply curve to clear the market."
    )

with st.expander("💡 Try this"):
    st.markdown(
        """
- Reproduce the lecture example: `a_D=28, b_D=4, a_S=1, b_S=5` with **no policy** should
  give `Q*=3, p*=16, CS=18, PS=22.5`. Now add a **tax of 9 €/unit** — you should get
  `Q*=2, p*=20` (consumer price), producer price `11`, tax revenue `18`, and a deadweight
  loss of `4.5`.
- Push a **price ceiling** below the equilibrium price (e.g. an energy price cap during a
  crisis) and watch a shortage (excess demand) appear — consumers who value it most don't
  necessarily get it, because it's now first-come-first-served or rationed.
- A **price floor** above equilibrium (e.g. a minimum wage, or historically the EU's
  agricultural price supports) creates unsold surplus, unless a buyer of last resort
  steps in.
        """
    )
