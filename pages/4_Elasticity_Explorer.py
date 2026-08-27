import numpy as np
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="Elasticity Explorer", page_icon="🎯", layout="wide")

st.title("🎯 Elasticity Explorer")

st.markdown(
    r"""
**Price elasticity of demand** measures how much consumption reacts to a price change:
"""
)

equation(
    r"\eta_{p,Q} = \frac{\%\text{ change in quantity}}{\%\text{ change in price}} = \frac{dQ}{dp}\cdot\frac{p}{Q}",
    {
        "η (eta)": "the elasticity itself: a unit-free number. |η| < 1 = inelastic, |η| > 1 = elastic, |η| = 1 = unit-elastic.",
        "dQ/dp": "the slope of the demand curve, flipped (how quantity reacts to a tiny price change): equals −1/b for our linear curve.",
        "p, Q": "the price and quantity at the specific point on the curve you're inspecting (elasticity is different at every point on a straight line!).",
    },
)

st.markdown(
    """
For electricity, demand is usually **inelastic**: consumers don't see real-time prices,
have few substitutes, and can't easily change their habits, so a big price rise only
produces a small drop in consumption. Play with the slider below to see how a linear
demand curve's elasticity changes *along the curve*, and what that means for a supplier
trying to maximise revenue.
"""
)

c1, c2 = st.columns([1, 2])
with c1:
    st.subheader("Demand curve")
    st.latex(r"p = a - b\cdot Q")
    a = st.number_input("a (choke price €)", value=30.0, step=1.0)
    b = st.number_input("b (slope)", value=1.0, step=0.1, min_value=0.01)
    Q_point = st.slider("Pick a quantity Q to inspect", 0.1, a / b - 0.1, a / (2 * b), 0.1)

p_point = a - b * Q_point
elasticity = (p_point / Q_point) * (-1 / b)  # dQ/dp = -1/b

with c1:
    st.metric("Price at this quantity", f"{p_point:.2f} €")
    st.metric("Elasticity η at this point", f"{elasticity:.2f}")
    st.caption(
        f"η = (p/Q)·(dQ/dp) = ({p_point:.2f}/{Q_point:.2f}) × (−1/{b:g}) = **{elasticity:.2f}**"
    )
    if elasticity <= -1:
        verdict = "**Elastic**: raising price here would *reduce* total revenue."
    elif -1 < elasticity < 0:
        verdict = "**Inelastic**: raising price here would *increase* total revenue."
    else:
        verdict = "Elasticity is undefined at this point."
    st.info(verdict)

Qs = np.linspace(0.01, a / b - 0.01, 300)
ps = a - b * Qs
revenue = ps * Qs
elast = (ps / Qs) * (-1 / b)

with c2:
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=Qs, y=ps, mode="lines", name="Inverse demand p(Q)",
                              line=dict(color="#2563eb", width=3)))
    fig.add_trace(go.Scatter(x=[Q_point], y=[p_point], mode="markers",
                              marker=dict(size=12, color="#dc2626"), name="Your point"))
    fig.add_vline(x=a / (2 * b), line=dict(color="#94a3b8", dash="dot"))
    fig.add_annotation(x=a / (2 * b), y=a * 1.02, text="η = −1 (isoelastic, revenue-maximising)",
                        showarrow=False, font=dict(size=11, color="#64748b"))
    fig.update_xaxes(title="Quantity Q")
    fig.update_yaxes(title="Price p (€)")
    fig.update_layout(height=340, margin=dict(t=30), title="Demand curve")
    st.plotly_chart(fig, use_container_width=True)

    fig2 = go.Figure()
    fig2.add_trace(go.Scatter(x=Qs, y=revenue, mode="lines", name="Revenue R = p·Q",
                               line=dict(color="#059669", width=3)))
    fig2.add_vline(x=Q_point, line=dict(color="#dc2626", dash="dot"))
    fig2.update_xaxes(title="Quantity Q")
    fig2.update_yaxes(title="Revenue (€)")
    fig2.update_layout(height=280, margin=dict(t=20), title="Revenue: maximised exactly where η = −1")
    st.plotly_chart(fig2, use_container_width=True)

st.divider()
st.subheader("Worked example from the lecture")
st.markdown(
    r"""
A household's monthly demand is $Q_D(p) = 625 - 625p$ (kWh, with $p$ in €/kWh).
At the current price of **0.20 €/kWh**:

- Consumption: $Q_D(0.2) = 625 - 625\cdot 0.2 = 500$ kWh, monthly bill = 0.2 × 500 = **100 €**
- Elasticity: $\eta = -625 \cdot \frac{0.2}{500} = -0.25$ → clearly **inelastic**
- If the price **doubles to 0.40 €/kWh**: $Q_D(0.4) = 375$ kWh, and $\eta = -0.67$: still
  inelastic, but getting closer to elastic (consumers do respond a bit more at higher prices)
- Demand becomes **isoelastic** ($\eta = -1$) at $p = 0.50$ €/kWh, $Q = 312.5$ kWh: this is
  where a revenue-maximising monopolist would want to price, if it could.

Try reproducing this: set $a = 1$ (since $Q_D(p)=625-625p \Rightarrow p = 1 - Q/625$), i.e.
$a=1, b=1/625 \approx 0.0016$, and inspect $Q=500$.
"""
)

with st.expander("💡 Why does this matter for energy policy?"):
    st.markdown(
        """
- **Inelastic demand is why electricity price spikes can be so extreme.** When supply is
  tight, the market has to raise the price a lot before demand actually falls enough to
  balance the system.
- **It's also the economic case for demand response and smart tariffs.** Time-of-use and
  dynamic pricing are attempts to make demand *more* elastic, giving consumers a reason
  and a way to shift consumption, which reduces the need for expensive peaking capacity.
- **Long-run elasticity is usually higher than short-run.** Over years, consumers can
  switch heating systems, buy an EV, or insulate their home: responses that aren't
  available to them tomorrow morning.
        """
    )
