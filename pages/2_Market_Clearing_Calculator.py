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
        "p_S(Q), p_D(Q)": "the price supply/demand would need to clear a given quantity Q, i.e. the curves you see on the chart.",
        "a_S, a_D": "intercepts: the minimum price a supplier will ever accept, and the maximum price a buyer will ever pay (the 'choke price').",
        "b_S, b_D": "slopes: how steeply price has to move to bring one more unit of Q onto the market.",
    },
)

st.markdown(
    "Set the intercepts and slopes, add an optional **tax** or **subsidy**, and the app "
    "solves for the market clearing price/volume and the consumer surplus (CS), producer "
    "surplus (PS), tax revenue / subsidy cost, and deadweight/welfare loss: exactly like "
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
    # equilibrium price, previewed here so the floor/ceiling defaults actually bind
    _p_eq = aD - bD * ((aD - aS) / (bD + bS))
    if policy in ("Per-unit tax", "Per-unit subsidy"):
        policy_value = st.number_input("Amount (€/unit)", value=9.0, step=1.0, min_value=0.0)
    elif policy == "Price floor (minimum price)":
        policy_value = st.number_input("Price level (€)", value=round(_p_eq * 1.25, 1), step=1.0,
                                        help=f"A floor only binds above the equilibrium price of {_p_eq:.2f} €.")
    elif policy == "Price ceiling (maximum price)":
        policy_value = st.number_input("Price level (€)", value=round(_p_eq * 0.75, 1), step=1.0,
                                        help=f"A ceiling only binds below the equilibrium price of {_p_eq:.2f} €.")

st.divider()
st.markdown("#### The condition you are solving right now")
POLICY_CONDITION = {
    "None": (
        r"p_D(Q) = p_S(Q)",
        "With no intervention there is a single price. The market clears where the buyers' "
        "curve meets the sellers' curve.",
    ),
    "Per-unit tax": (
        r"p_D(Q) = p_S(Q) + t",
        "A tax drives a **wedge** between the two sides. Buyers pay $p_D$, sellers keep "
        "$p_D - t$, and the state collects $t$ on every unit. Sellers therefore need the "
        "market price to be $t$ higher than before to supply the same quantity.",
    ),
    "Per-unit subsidy": (
        r"p_D(Q) + s = p_S(Q)",
        "A subsidy is a negative tax. Sellers receive the price buyers pay **plus** $s$ from "
        "the state, so they are willing to supply more than they otherwise would.",
    ),
    "Price floor (minimum price)": (
        r"p = \bar{p}, \qquad Q^{\mathrm{traded}} = \min\big(Q_D(\bar{p}),\, Q_S(\bar{p})\big)",
        "The price is fixed by law above the equilibrium, so the two curves no longer decide "
        "it. Quantity is set by whichever side is **smaller** at that price, which for a "
        "binding floor is demand. Everything sellers would have offered above that goes unsold.",
    ),
    "Price ceiling (maximum price)": (
        r"p = \underline{p}, \qquad Q^{\mathrm{traded}} = \min\big(Q_D(\underline{p}),\, Q_S(\underline{p})\big)",
        "The price is capped below the equilibrium. Again the short side decides quantity, "
        "which for a binding ceiling is supply. The demand that goes unmet is a shortage, not "
        "a price signal.",
    ),
}
_cond, _explain = POLICY_CONDITION[policy]
st.latex(_cond)
st.caption(_explain)

# --- baseline (no policy) equilibrium ---
Q0 = (aD - aS) / (bD + bS)
p0 = aD - bD * Q0
CS0 = 0.5 * Q0 * (aD - p0)
PS0 = 0.5 * Q0 * (p0 - aS)
TW0 = CS0 + PS0

results = {"Baseline (no policy)": dict(Q=Q0, p=p0, CS=CS0, PS=PS0, extra=0.0, extra_label="", TW=TW0)}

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
        st.warning("Price floor is below the natural equilibrium price. It has no effect.")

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
        st.warning("Price ceiling is above the natural equilibrium price. It has no effect.")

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
        if r.get("extra_label"):
            st.write(f"- {r['extra_label']}: `{r['extra']:.2f}`")
        st.write(f"- **Total welfare: `{r['TW']:.2f}`**")
        if "DWL" in r:
            st.write(f"- 🔻 Deadweight loss vs baseline: `{r['DWL']:.2f}`")
        st.markdown("---")

st.divider()
st.subheader("Step-by-step solution")
st.caption(
    f"Worked through for the policy you selected (**{policy}**), with your numbers "
    "substituted at every line. Change any input above and the whole derivation redoes itself."
)

st.markdown("##### Step 1. Solve the free market, so you have something to compare against")
st.latex(
    rf"a_S + b_S Q = a_D - b_D Q \;\Longrightarrow\; Q^{{*}} = \frac{{a_D - a_S}}{{b_D + b_S}}"
    rf" = \frac{{{aD:g} - {aS:g}}}{{{bD:g} + {bS:g}}} = \mathbf{{{Q0:.2f}}}"
)
st.latex(rf"p^{{*}} = a_D - b_D Q^{{*}} = {aD:g} - {bD:g} \times {Q0:.2f} = \mathbf{{{p0:.2f}}}\ €")
st.latex(
    rf"CS_0 = \tfrac{{1}}{{2}} Q^{{*}} (a_D - p^{{*}}) = \tfrac{{1}}{{2}} \times {Q0:.2f} "
    rf"\times ({aD:g} - {p0:.2f}) = \mathbf{{{CS0:.2f}}}"
)
st.latex(
    rf"PS_0 = \tfrac{{1}}{{2}} Q^{{*}} (p^{{*}} - a_S) = \tfrac{{1}}{{2}} \times {Q0:.2f} "
    rf"\times ({p0:.2f} - {aS:g}) = \mathbf{{{PS0:.2f}}}"
)
st.latex(rf"TW_0 = CS_0 + PS_0 = \mathbf{{{TW0:.2f}}}")

if policy == "None":
    st.success(
        "With no intervention this is the whole answer. Total welfare of "
        f"**{TW0:.2f}** is the largest this market can produce: any policy below will move "
        "quantity away from " f"{Q0:.2f}" " and shrink it."
    )

elif policy == "Per-unit tax" and "With tax" in results:
    r = results["With tax"]
    t = policy_value
    st.markdown("##### Step 2. Insert the tax wedge and re-solve for quantity")
    st.markdown(
        "Sellers now need $t$ more than before, so replace $p_S(Q)$ with $p_S(Q) + t$ and "
        "solve again:"
    )
    st.latex(
        rf"a_D - b_D Q = a_S + b_S Q + t \;\Longrightarrow\; Q_t = "
        rf"\frac{{a_D - a_S - t}}{{b_D + b_S}} = \frac{{{aD:g} - {aS:g} - {t:g}}}"
        rf"{{{bD:g} + {bS:g}}} = \mathbf{{{r['Q']:.2f}}}"
    )
    st.markdown("##### Step 3. Read off the two prices")
    st.latex(rf"p^{{\mathrm{{buyers}}}} = a_D - b_D Q_t = {aD:g} - {bD:g} \times {r['Q']:.2f} "
             rf"= \mathbf{{{r['p']:.2f}}}\ €")
    st.latex(rf"p^{{\mathrm{{sellers}}}} = p^{{\mathrm{{buyers}}}} - t = {r['p']:.2f} - {t:g} "
             rf"= \mathbf{{{r['p_producer']:.2f}}}\ €")
    st.caption(
        "Notice that the buyer price rose by less than the full tax and the seller price fell "
        "by the rest. How the burden splits depends only on the two slopes: the steeper "
        "(more inelastic) side pays more of it."
    )
    st.markdown("##### Step 4. Recompute welfare and find what was destroyed")
    st.latex(rf"CS_1 = \tfrac{{1}}{{2}} \times {r['Q']:.2f} \times ({aD:g} - {r['p']:.2f}) "
             rf"= \mathbf{{{r['CS']:.2f}}}")
    st.latex(rf"PS_1 = \tfrac{{1}}{{2}} \times {r['Q']:.2f} \times ({r['p_producer']:.2f} - {aS:g}) "
             rf"= \mathbf{{{r['PS']:.2f}}}")
    st.latex(rf"\text{{Tax revenue}} = t \times Q_t = {t:g} \times {r['Q']:.2f} "
             rf"= \mathbf{{{r['extra']:.2f}}}")
    st.latex(rf"TW_1 = CS_1 + PS_1 + \text{{revenue}} = {r['CS']:.2f} + {r['PS']:.2f} + "
             rf"{r['extra']:.2f} = \mathbf{{{r['TW']:.2f}}}")
    st.latex(
        rf"DWL = TW_0 - TW_1 = {TW0:.2f} - {r['TW']:.2f} = \mathbf{{{r['DWL']:.2f}}}"
    )
    st.markdown("The same deadweight loss falls straight out of the triangle's area:")
    st.latex(
        rf"DWL = \tfrac{{1}}{{2}} \, t \,(Q^{{*}} - Q_t) = \tfrac{{1}}{{2}} \times {t:g} "
        rf"\times ({Q0:.2f} - {r['Q']:.2f}) = \mathbf{{{0.5*t*(Q0-r['Q']):.2f}}}"
    )
    st.info(
        "The tax revenue is **not** a loss: it is a transfer from buyers and sellers to the "
        "state, and it still counts in total welfare. Only the triangle is genuinely "
        f"destroyed, because those {Q0 - r['Q']:.2f} units of trade simply stop happening."
    )

elif policy == "Per-unit subsidy" and "With subsidy" in results:
    r = results["With subsidy"]
    s = policy_value
    st.markdown("##### Step 2. Insert the subsidy and re-solve for quantity")
    st.markdown("A subsidy is a negative tax, so the wedge runs the other way:")
    st.latex(
        rf"a_D - b_D Q + s = a_S + b_S Q \;\Longrightarrow\; Q_s = "
        rf"\frac{{a_D - a_S + s}}{{b_D + b_S}} = \frac{{{aD:g} - {aS:g} + {s:g}}}"
        rf"{{{bD:g} + {bS:g}}} = \mathbf{{{r['Q']:.2f}}}"
    )
    st.markdown("##### Step 3. Read off the two prices")
    st.latex(rf"p^{{\mathrm{{buyers}}}} = a_D - b_D Q_s = {aD:g} - {bD:g} \times {r['Q']:.2f} "
             rf"= \mathbf{{{r['p']:.2f}}}\ €")
    st.latex(rf"p^{{\mathrm{{sellers}}}} = p^{{\mathrm{{buyers}}}} + s = {r['p']:.2f} + {s:g} "
             rf"= \mathbf{{{r['p_producer']:.2f}}}\ €")
    st.markdown("##### Step 4. Recompute welfare, and notice who pays for it")
    st.latex(rf"CS_1 = \tfrac{{1}}{{2}} \times {r['Q']:.2f} \times ({aD:g} - {r['p']:.2f}) "
             rf"= \mathbf{{{r['CS']:.2f}}}")
    st.latex(rf"PS_1 = \tfrac{{1}}{{2}} \times {r['Q']:.2f} \times ({r['p_producer']:.2f} - {aS:g}) "
             rf"= \mathbf{{{r['PS']:.2f}}}")
    st.latex(rf"\text{{Cost to the state}} = s \times Q_s = {s:g} \times {r['Q']:.2f} "
             rf"= \mathbf{{{abs(r['extra']):.2f}}}")
    st.latex(rf"TW_1 = CS_1 + PS_1 - \text{{cost}} = {r['CS']:.2f} + {r['PS']:.2f} - "
             rf"{abs(r['extra']):.2f} = \mathbf{{{r['TW']:.2f}}}")
    st.latex(
        rf"DWL = \tfrac{{1}}{{2}} \, s \,(Q_s - Q^{{*}}) = \tfrac{{1}}{{2}} \times {s:g} "
        rf"\times ({r['Q']:.2f} - {Q0:.2f}) = \mathbf{{{0.5*s*(r['Q']-Q0):.2f}}}"
    )
    st.info(
        "Both buyers and sellers are better off, and yet welfare **fell**. The subsidy pushes "
        f"trade past the efficient {Q0:.2f} units, and on those extra units the cost of "
        "producing exceeds what anyone actually values them at. The taxpayer covers the "
        "difference, which is why the loss is real even though nobody in the market feels it."
    )

elif policy.startswith("Price floor") and "With price floor" in results:
    r = results["With price floor"]
    pf = policy_value
    st.markdown("##### Step 2. The price is no longer solved for, it is imposed")
    st.latex(rf"\bar{{p}} = {pf:g}\ € \;>\; p^{{*}} = {p0:.2f}\ € \quad\text{{(so the floor binds)}}")
    st.markdown("##### Step 3. Ask each side separately what it wants at that price")
    st.latex(rf"Q_D(\bar{{p}}) = \frac{{a_D - \bar{{p}}}}{{b_D}} = \frac{{{aD:g} - {pf:g}}}{{{bD:g}}} "
             rf"= \mathbf{{{max((aD-pf)/bD, 0):.2f}}}")
    st.latex(rf"Q_S(\bar{{p}}) = \frac{{\bar{{p}} - a_S}}{{b_S}} = \frac{{{pf:g} - {aS:g}}}{{{bS:g}}} "
             rf"= \mathbf{{{max((pf-aS)/bS, 0):.2f}}}")
    st.markdown("##### Step 4. The short side decides how much actually trades")
    st.latex(rf"Q^{{\mathrm{{traded}}}} = \min(Q_D, Q_S) = \mathbf{{{r['Q']:.2f}}}")
    st.latex(rf"\text{{Excess supply, left unsold}} = Q_S - Q_D = \mathbf{{{r['extra']:.2f}}}")
    st.latex(rf"CS_1 = \mathbf{{{r['CS']:.2f}}}, \qquad PS_1 = \mathbf{{{r['PS']:.2f}}}, "
             rf"\qquad TW_1 = \mathbf{{{r['TW']:.2f}}}")
    st.latex(rf"DWL = TW_0 - TW_1 = {TW0:.2f} - {r['TW']:.2f} = \mathbf{{{r['DWL']:.2f}}}")
    st.info(
        "Sellers would love to supply "
        f"{max((pf-aS)/bS, 0):.2f} units at this price, but only {r['Q']:.2f} find a buyer. "
        "The rest is unsold stock, and someone has to absorb it. This is the classic "
        "agricultural price-support problem."
    )

elif policy.startswith("Price ceiling") and "With price ceiling" in results:
    r = results["With price ceiling"]
    pc = policy_value
    st.markdown("##### Step 2. The price is no longer solved for, it is imposed")
    st.latex(rf"\underline{{p}} = {pc:g}\ € \;<\; p^{{*}} = {p0:.2f}\ € \quad\text{{(so the cap binds)}}")
    st.markdown("##### Step 3. Ask each side separately what it wants at that price")
    st.latex(rf"Q_D(\underline{{p}}) = \frac{{a_D - \underline{{p}}}}{{b_D}} = "
             rf"\frac{{{aD:g} - {pc:g}}}{{{bD:g}}} = \mathbf{{{max((aD-pc)/bD, 0):.2f}}}")
    st.latex(rf"Q_S(\underline{{p}}) = \frac{{\underline{{p}} - a_S}}{{b_S}} = "
             rf"\frac{{{pc:g} - {aS:g}}}{{{bS:g}}} = \mathbf{{{max((pc-aS)/bS, 0):.2f}}}")
    st.markdown("##### Step 4. The short side decides how much actually trades")
    st.latex(rf"Q^{{\mathrm{{traded}}}} = \min(Q_D, Q_S) = \mathbf{{{r['Q']:.2f}}}")
    st.latex(rf"\text{{Shortage}} = Q_D - Q_S = \mathbf{{{r['extra']:.2f}}}")
    st.latex(rf"CS_1 = \mathbf{{{r['CS']:.2f}}}, \qquad PS_1 = \mathbf{{{r['PS']:.2f}}}, "
             rf"\qquad TW_1 = \mathbf{{{r['TW']:.2f}}}")
    st.latex(rf"DWL = TW_0 - TW_1 = {TW0:.2f} - {r['TW']:.2f} = \mathbf{{{r['DWL']:.2f}}}")
    st.info(
        f"At {pc:g} € buyers want {max((aD-pc)/bD, 0):.2f} units but sellers only offer "
        f"{r['Q']:.2f}. The gap does not clear through price any more, so it clears through "
        "queues, rationing, or nothing at all. Price caps during an energy crisis run into "
        "exactly this."
    )

else:
    st.info(
        "The policy you selected does not bind at these numbers, so the market still clears "
        "at the free-market equilibrium above. A price floor only bites when it sits **above** "
        f"the equilibrium price of {p0:.2f} €, and a ceiling only when it sits **below** it."
    )

with st.expander("💡 Try this"):
    st.markdown(
        """
- Reproduce the lecture example: `a_D=28, b_D=4, a_S=1, b_S=5` with **no policy** should
  give `Q*=3, p*=16, CS=18, PS=22.5`. Now add a **tax of 9 €/unit**: you should get
  `Q*=2, p*=20` (consumer price), producer price `11`, tax revenue `18`, and a deadweight
  loss of `4.5`.
- Push a **price ceiling** below the equilibrium price (e.g. an energy price cap during a
  crisis) and watch a shortage (excess demand) appear: consumers who value it most don't
  necessarily get it, because it's now first-come-first-served or rationed.
- A **price floor** above equilibrium (e.g. a minimum wage, or historically the EU's
  agricultural price supports) creates unsold surplus, unless a buyer of last resort
  steps in.
        """
    )
