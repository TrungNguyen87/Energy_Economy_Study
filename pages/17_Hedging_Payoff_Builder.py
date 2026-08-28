import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Hedging Payoff Builder", page_icon="🛡️", layout="wide")

st.title("🛡️ Hedging: Futures, Options and Swaps")

st.markdown(
    """
Anyone with a **physical** position in electricity, a generator hoping for high prices
(**long**), a consumer hoping for low ones (**short**), can offset that risk with a
matching **financial** position: a future, an option, or a swap. Hedging never makes the
expected outcome better; it trades away some upside to cut away downside. This page builds
the exact payoff diagrams from the lecture and lets you see, numerically, how much risk
each instrument actually removes.
"""
)

st.divider()
st.subheader("1. Choose your physical position")

pos = st.radio("You are a...", ["Generator (long: you profit from high prices)",
                                 "Consumer (short: you profit from low prices)"], horizontal=True)
is_generator = pos.startswith("Generator")

c1, c2 = st.columns(2)
with c1:
    Y = st.number_input("Volume (MWh)", value=100.0, step=10.0)
with c2:
    if is_generator:
        ref_cost = st.number_input("Your marginal cost, MC (€/MWh)", value=15.0, step=1.0)
    else:
        ref_cost = st.number_input("Your willingness to pay, WTP (€/MWh)", value=100.0, step=5.0)

p_min, p_max = 0.0, max(ref_cost * 2.5, 60.0)
prices = np.linspace(p_min, p_max, 200)

if is_generator:
    phys = (prices - ref_cost) * Y
else:
    phys = (ref_cost - prices) * Y

st.divider()
st.subheader("2. Hedge with a future (or, equivalently, a swap)")

equation(
    r"\Pi_{\text{phys}}(P) = (P-MC)\cdot Y \qquad \Pi_{\text{future}}(P) = (F-P)\cdot X \qquad "
    r"\Pi_{\text{net}}(P) = \Pi_{\text{phys}}(P) + \Pi_{\text{future}}(P)"
    if is_generator else
    r"\Pi_{\text{phys}}(P) = (WTP-P)\cdot Y \qquad \Pi_{\text{future}}(P) = (P-F)\cdot X \qquad "
    r"\Pi_{\text{net}}(P) = \Pi_{\text{phys}}(P) + \Pi_{\text{future}}(P)",
    {
        "P": "the spot price you'll actually face, unknown today.",
        "F": "the price you lock in today by selling (generator) or buying (consumer) a future.",
        "X": "the volume you hedge with the future. Set X=Y below for a **full** hedge.",
    },
)

f1, f2 = st.columns(2)
with f1:
    F_price = st.number_input("Futures price, F (€/MWh)", value=float(round(ref_cost * 1.3, 0)), step=1.0)
with f2:
    X_hedge = st.slider("Volume hedged, X (MWh)", 0.0, float(Y), float(Y), 5.0)

if is_generator:
    fut = (F_price - prices) * X_hedge
else:
    fut = (prices - F_price) * X_hedge
net_fut = phys + fut

fig1 = go.Figure()
fig1.add_trace(go.Scatter(x=prices, y=phys, mode="lines", name="Physical position",
                           line=dict(color="#94a3b8", width=2, dash="dot")))
fig1.add_trace(go.Scatter(x=prices, y=fut, mode="lines", name="Futures position",
                           line=dict(color="#f59e0b", width=2, dash="dot")))
fig1.add_trace(go.Scatter(x=prices, y=net_fut, mode="lines", name="Net (physical + futures)",
                           line=dict(color="#2563eb", width=3)))
fig1.add_hline(y=0, line=dict(color="#111827", width=1))
fig1.update_xaxes(title="Spot price at delivery, P (€/MWh)")
fig1.update_yaxes(title="Profit (€)")
fig1.update_layout(height=380, margin=dict(t=20), legend=dict(orientation="h", y=-0.2))
st.plotly_chart(fig1, use_container_width=True)

if abs(X_hedge - Y) < 1e-9:
    locked = (F_price - ref_cost) * Y if is_generator else (ref_cost - F_price) * Y
    st.success(
        f"**Fully hedged (X = Y):** the net line is completely flat at **€{locked:,.0f}**, "
        "regardless of the spot price. This is exactly the lecture's point: a future only "
        "adds a *constant* to your profit function, so your real-time decisions (whether to "
        "run, whether to consume) are completely undistorted, it's the price risk, not the "
        "dispatch incentive, that gets hedged away."
    )
else:
    st.caption(
        "With X < Y you're only **partially** hedged: the net line still slopes with price, "
        "just less steeply than the unhedged physical position. Push the slider to X = Y "
        "for a full hedge."
    )

st.divider()
st.subheader("3. Hedge with an option instead")

option_name = "put option (right to sell)" if is_generator else "call option (right to buy)"
equation(
    (r"\Pi_{\text{put}}(P) = \max(K-P,\,0)\cdot Y - \text{premium}\cdot Y"
     if is_generator else
     r"\Pi_{\text{call}}(P) = \max(P-K,\,0)\cdot Y - \text{premium}\cdot Y"),
    {
        "K": "the strike price: what you're guaranteed to sell at (generator) or buy at (consumer).",
        r"\text{premium}": "the fixed, upfront cost per MWh of buying the option, paid regardless of outcome.",
    },
)
st.caption(
    f"You'd naturally hedge with a **{option_name}**: it protects your downside "
    f"{'(low prices)' if is_generator else '(high prices)'} while keeping the "
    f"{'upside' if is_generator else 'upside of low prices'}, at the cost of the premium. "
    "Unlike a future, an option's payoff is **asymmetric**: you only exercise it when it "
    "helps you."
)

o1, o2 = st.columns(2)
with o1:
    K_strike = st.number_input("Strike price, K (€/MWh)", value=float(round(ref_cost * 1.3, 0)), step=1.0)
with o2:
    premium = st.number_input("Premium (€/MWh)", value=2.0, step=0.5)

if is_generator:
    opt = np.maximum(K_strike - prices, 0) * Y - premium * Y
else:
    opt = np.maximum(prices - K_strike, 0) * Y - premium * Y
net_opt = phys + opt

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=prices, y=phys, mode="lines", name="Physical position",
                           line=dict(color="#94a3b8", width=2, dash="dot")))
fig2.add_trace(go.Scatter(x=prices, y=opt, mode="lines", name="Option position",
                           line=dict(color="#f59e0b", width=2, dash="dot")))
fig2.add_trace(go.Scatter(x=prices, y=net_opt, mode="lines", name="Net (physical + option)",
                           line=dict(color="#16a34a", width=3)))
fig2.add_vline(x=K_strike, line=dict(color="#94a3b8", dash="dot"))
fig2.add_hline(y=0, line=dict(color="#111827", width=1))
fig2.update_xaxes(title="Spot price at delivery, P (€/MWh)")
fig2.update_yaxes(title="Profit (€)")
fig2.update_layout(height=380, margin=dict(t=20), legend=dict(orientation="h", y=-0.2))
st.plotly_chart(fig2, use_container_width=True)

floor_or_ceiling = (K_strike - ref_cost - premium) * Y if is_generator else (ref_cost - K_strike - premium) * Y
st.caption(
    f"Notice the **net** line is flat at €{floor_or_ceiling:,.0f} on the protected side of "
    f"K = €{K_strike:.0f}, but keeps sloping with price on the other side: an option buys "
    f"you a **{'floor' if is_generator else 'ceiling'}**, not a fixed number, and you keep "
    "paying the premium either way, win or lose."
)

with st.expander(f"💡 The option writer's side (whoever sold you the {option_name.split(' (')[0]})"):
    st.markdown(
        "The writer's payoff is the exact mirror image of yours: they collect the premium "
        "up front, then owe you whatever you're owed at expiry. Their upside is capped at "
        "the premium; their downside is not capped at all, which is exactly why option "
        "premiums exist: you're paying someone else to take on unlimited downside risk."
    )
    fig3 = go.Figure()
    fig3.add_trace(go.Scatter(x=prices, y=-opt, mode="lines", line=dict(color="#dc2626", width=3),
                               name="Writer's payoff"))
    fig3.add_hline(y=0, line=dict(color="#111827", width=1))
    fig3.update_xaxes(title="Spot price at delivery, P (€/MWh)")
    fig3.update_yaxes(title="Writer's profit (€)")
    fig3.update_layout(height=300, margin=dict(t=20), showlegend=False)
    st.plotly_chart(fig3, use_container_width=True)

st.divider()
st.subheader("4. Which hedge actually reduces your risk?")
st.caption(
    "Set three price scenarios with your own probabilities (they'll be renormalised to sum "
    "to 100%), then compare **no hedge**, a **full futures hedge**, and the **option hedge** "
    "from above on both expected profit and risk (standard deviation across the scenarios). "
    "Hedging should barely move the expected value, but should shrink the spread a lot."
)

scen_df = pd.DataFrame([
    {"Scenario": "Low price", "Price (€/MWh)": max(ref_cost - 30, 0.0), "Probability (%)": 30},
    {"Scenario": "Mid price", "Price (€/MWh)": ref_cost + 10, "Probability (%)": 40},
    {"Scenario": "High price (spike)", "Price (€/MWh)": ref_cost + 60, "Probability (%)": 30},
])
if "hedge_scenarios" not in st.session_state:
    st.session_state.hedge_scenarios = scen_df
edited_scen = st.data_editor(st.session_state.hedge_scenarios, num_rows="fixed",
                              use_container_width=True, key="hedge_scenario_editor")
st.session_state.hedge_scenarios = edited_scen

probs = edited_scen["Probability (%)"].to_numpy(dtype=float)
probs = probs / probs.sum() if probs.sum() > 0 else np.full(len(probs), 1 / len(probs))
scen_prices = edited_scen["Price (€/MWh)"].to_numpy(dtype=float)


def pnl(P):
    physical = (P - ref_cost) * Y if is_generator else (ref_cost - P) * Y
    futures = ((F_price - P) if is_generator else (P - F_price)) * Y  # full hedge, X=Y
    option = (np.maximum(K_strike - P, 0) if is_generator else np.maximum(P - K_strike, 0)) * Y - premium * Y
    return physical, physical + futures, physical + option


phys_pnl, fut_pnl, opt_pnl = pnl(scen_prices)

summary_rows = []
for label, pnl_arr in [("No hedge", phys_pnl), ("Full futures hedge", fut_pnl), ("Option hedge", opt_pnl)]:
    mean = float(np.sum(probs * pnl_arr))
    std = float(np.sqrt(np.sum(probs * (pnl_arr - mean) ** 2)))
    summary_rows.append((label, mean, std))

st.markdown(
    "| Hedge | Expected profit | Risk (std. dev.) |\n|---|---|---|\n"
    + "\n".join(f"| {label} | €{mean:,.0f} | €{std:,.0f} |" for label, mean, std in summary_rows)
)

best = min(summary_rows, key=lambda r: r[2])
st.success(
    f"**Lowest risk at these scenario probabilities: {best[0]}** (€{best[2]:,.0f} std. "
    f"dev.), for an expected profit of €{best[1]:,.0f}. Compare that to **no hedge** "
    f"(€{summary_rows[0][2]:,.0f} std. dev.): hedging should cost you little to nothing in "
    "expectation while cutting the spread substantially. If it doesn't, your instrument or "
    "strike is mismatched to your actual exposure, try moving F or K closer to your own "
    "MC/WTP."
)

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Set X (futures volume) below Y and watch section 2's expected-vs-risk trade-off in
  section 4 change.** A partial hedge leaves you partially exposed: less risk reduction,
  but you also don't fully give up the upside a full hedge removes.
- **Push the strike K in section 3 very close to your own MC/WTP.** The option becomes
  expensive to exercise rarely and behaves almost like a full hedge; push it far away and
  it behaves almost like no hedge at all, just minus the premium.
- **This page's CfD-style "full hedge" result is exactly the Renewables Support page's
  CfD formula**: a CfD is a swap on the generator's own output, settled every period, so
  its numbers there (`Revenue = K·G` regardless of price shape) are the same constant-payoff
  idea as the flat "net" line here.
        """
    )

st.caption(
    "Source: TU Berlin Energy Economics, Lecture 5 (Energy Trading). The futures P&L "
    "formulas, the put/call payoff and profit formulas, and the 'futures don't distort "
    "real-time incentives' result are all taken directly from the lecture."
)
