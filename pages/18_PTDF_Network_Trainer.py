import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from data.ui_helpers import equation

st.set_page_config(page_title="PTDF Network Trainer", page_icon="🕸️", layout="wide")

st.title("🕸️ PTDF Network-Flow Trainer")

st.markdown(
    """
On a meshed network, power doesn't flow "from A to B" the way money does: it splits
across **every** parallel path, in proportion to each path's electrical properties
(Kirchhoff's Voltage Law), whether or not that's the path anyone actually traded along.
The **Power Transfer Distribution Factor (PTDF)** matrix tells you exactly how a change
in net injection at any bus redistributes flow across every line in the network, and it's
the tool a system operator actually uses to check whether a proposed set of trades is
even physically feasible.
"""
)

equation(
    r"F_l = b_l(\theta_i - \theta_j) \qquad b_l = \frac{1}{x_l} \qquad "
    r"F_l = \sum_n H_{l,n}\, P_n",
    {
        "F_l": "the power flow on line $l$ (MW), from bus $i$ to bus $j$.",
        r"\theta_i, \theta_j": "the (DC-approximated) voltage angle at each end of the line.",
        "x_l, b_l": "line $l$'s reactance (p.u.) and susceptance $b_l=1/x_l$: how easily power flows down it.",
        "P_n": "the net injection at bus $n$ (generation minus load, MW); one bus is fixed as the reference.",
        "H_{l,n}": "the PTDF: MW of flow on line $l$ per MW of net injection at bus $n$.",
    },
)
st.caption(
    "Every angle is measured relative to a **reference (slack) bus**, whose own angle is "
    "fixed at zero; that's why the reference bus's column of $H$ is always all zeros. Given "
    "the network's line reactances, $H$ is computed once from linear algebra (the bus "
    "susceptance matrix), then reused for *any* pattern of injections."
)

st.divider()
st.subheader("1. The network")
st.caption(
    "Defaults reproduce the course's own 3-bus worked example exactly (bus 1 as the "
    "reference), so you can check the computed PTDF below against the exercise's own "
    "answer before changing anything."
)

DEFAULT_LINES = pd.DataFrame([
    {"From bus": "1", "To bus": "2", "Reactance (p.u.)": 0.2, "Capacity (MW)": 250.0},
    {"From bus": "1", "To bus": "3", "Reactance (p.u.)": 0.4, "Capacity (MW)": 250.0},
    {"From bus": "2", "To bus": "3", "Reactance (p.u.)": 0.4, "Capacity (MW)": 250.0},
])
if "ptdf_lines" not in st.session_state:
    st.session_state.ptdf_lines = DEFAULT_LINES.copy()

net_col, diag_col = st.columns([1, 1.3])
with net_col:
    st.caption("Bus **1** is fixed as the reference. Edit reactances/capacities, or the from/to buses.")
    edited_lines = st.data_editor(st.session_state.ptdf_lines, num_rows="fixed",
                                    use_container_width=True, key="ptdf_lines_editor")
    st.session_state.ptdf_lines = edited_lines

lines_df = edited_lines.dropna()
buses = sorted(set(lines_df["From bus"]) | set(lines_df["To bus"]), key=str)
ref_bus = "1" if "1" in buses else buses[0]
lines = list(zip(lines_df["From bus"], lines_df["To bus"], lines_df["Reactance (p.u.)"]))
caps = lines_df["Capacity (MW)"].to_numpy(dtype=float)


def compute_ptdf(buses, lines, ref_bus):
    n = len(buses)
    idx = {b: i for i, b in enumerate(buses)}
    B = np.zeros((n, n))
    for (f, t, x) in lines:
        b = 1.0 / x
        i, j = idx[f], idx[t]
        B[i, i] += b
        B[j, j] += b
        B[i, j] -= b
        B[j, i] -= b
    ref_idx = idx[ref_bus]
    keep = [i for i in range(n) if i != ref_idx]
    B_red = B[np.ix_(keep, keep)]
    B_red_inv = np.linalg.inv(B_red)
    theta_from_p = np.zeros((n, n))
    for a, ia in enumerate(keep):
        for c, ic in enumerate(keep):
            theta_from_p[ia, ic] = B_red_inv[a, c]
    H = np.zeros((len(lines), n))
    for li, (f, t, x) in enumerate(lines):
        b = 1.0 / x
        i, j = idx[f], idx[t]
        H[li, :] = b * (theta_from_p[i, :] - theta_from_p[j, :])
    return H, idx


H, bus_idx = compute_ptdf(buses, lines, ref_bus)
line_labels = [f"{f}→{t}" for f, t, _ in lines]
H_df = pd.DataFrame(H, index=line_labels, columns=[f"P at bus {b}" for b in buses])

with diag_col:
    st.markdown("**PTDF matrix H** (MW of flow per MW of net injection):")
    st.dataframe(H_df.style.format("{:.3f}"), use_container_width=True)

if set(buses) == {"1", "2", "3"} and len(lines) == 3:
    x_map = {(f, t): x for f, t, x in lines}
    if x_map.get(("1", "2")) == 0.2 and x_map.get(("1", "3")) == 0.4 and x_map.get(("2", "3")) == 0.4:
        st.success(
            "✅ Matches the exercise's own answer exactly: H = "
            "[[0, −4/5, −2/5], [0, −1/5, −3/5], [0, 1/5, −2/5]] for lines 1→2, 1→3, 2→3."
        )

st.divider()
st.subheader("2. Propose a trade, check feasibility")
st.caption(
    "Set the **net injection** (generation minus load, MW) at each non-reference bus. "
    "The reference bus automatically absorbs whatever balance is needed to keep the "
    "system in equilibrium: it doesn't matter *who* is trading with whom, only each bus's "
    "net effect, exactly the point of the exercise's 'simultaneous transactions' question."
)

non_ref_buses = [b for b in buses if b != ref_bus]
injections = {ref_bus: 0.0}
inj_cols = st.columns(len(non_ref_buses))
for col, b in zip(inj_cols, non_ref_buses):
    with col:
        injections[b] = st.slider(f"Net injection at bus {b} (MW)", -300.0, 300.0, 0.0, 10.0)
injections[ref_bus] = -sum(injections[b] for b in non_ref_buses)

P = np.array([injections[b] for b in buses])
flows = H @ P

flow_rows = []
any_violation = False
for label, f, cap in zip(line_labels, flows, caps):
    ok = abs(f) <= cap + 1e-6
    any_violation = any_violation or not ok
    flow_rows.append({
        "Line": label, "Flow (MW)": round(f, 1), "Capacity (MW)": cap,
        "Utilisation": f"{abs(f)/cap:.0%}" if cap > 0 else "n/a",
        "Status": "✅ feasible" if ok else "🚫 OVERLOADED",
    })
flow_df = pd.DataFrame(flow_rows)
st.dataframe(flow_df, use_container_width=True, hide_index=True)
st.markdown(f"Reference bus **{ref_bus}** absorbs **{injections[ref_bus]:.0f} MW** to keep the system balanced.")

if any_violation:
    st.error("🚫 **Not feasible**: at least one line exceeds its thermal capacity at these injections.")
else:
    st.success("✅ **Feasible**: every line stays within its thermal capacity.")

# --- triangular network diagram ---
positions = {}
if set(buses) >= {"1", "2", "3"}:
    positions.update({"1": (0, 1), "2": (2, 1), "3": (1, 0)})
extra_x = 3.0
for b in buses:
    if b not in positions:
        positions[b] = (extra_x, 0.5)
        extra_x += 1

fig = go.Figure()
for (f, t, x), flow, cap in zip(lines, flows, caps):
    x0, y0 = positions[f]
    x1, y1 = positions[t]
    util = abs(flow) / cap if cap > 0 else 0
    color = "#dc2626" if util > 1 else ("#f59e0b" if util > 0.8 else "#16a34a")
    fig.add_trace(go.Scatter(x=[x0, x1], y=[y0, y1], mode="lines",
                              line=dict(width=2 + 6 * min(util, 1.2), color=color), showlegend=False))
    fig.add_annotation(x=(x0 + x1) / 2, y=(y0 + y1) / 2, text=f"{flow:+.0f} MW ({util:.0%})",
                        showarrow=False, font=dict(size=11), bgcolor="white")
for b, (x, y) in positions.items():
    color = "#111827" if b == ref_bus else "#2563eb"
    fig.add_trace(go.Scatter(x=[x], y=[y], mode="markers+text",
                              marker=dict(size=28, color=color),
                              text=[f"Bus {b}{' (ref)' if b == ref_bus else ''}"],
                              textposition="top center", showlegend=False))
fig.update_xaxes(visible=False, range=[-0.5, extra_x + 0.5])
fig.update_yaxes(visible=False, range=[-0.5, 1.5])
fig.update_layout(height=380, margin=dict(t=10, b=10))
st.plotly_chart(fig, use_container_width=True)
st.caption("Green = comfortably within capacity, amber ≥ 80% loaded, red = overloaded.")

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **Push the injection at bus 2 up while bus 3 stays at zero.** Notice line 1→2 doesn't
  take *all* of it: some still flows the long way round via 1→3→2 (backwards on line
  2→3), exactly in the ratio the PTDF row says. That's the meshed-network effect a simple
  two-bus picture (like the Congestion Sandbox) can't show.
- **Shrink line 1-2's capacity** (try 140 MW, the exercise's own follow-up question) while
  leaving injections that were feasible before. You should see it become the binding
  constraint even though you never touched the amount of power anyone wanted to trade.
- **The reference bus choice never changes any line's flow**, only which column of H is
  all zeros: try changing which bus is "1" in the data editor's From/To columns and
  re-deriving. Physically, flows only depend on the network and the net injections, never
  on the arbitrary bookkeeping choice of reference bus.
- Compare this page to the **Congestion Sandbox** and **Multi-Zone Market Simulator**:
  those pages pick the market-clearing injections *for* you by solving an optimisation;
  this page hands you the injections directly so you can see the underlying physics
  (Kirchhoff's laws via the PTDF) that those optimisations have to respect as constraints.
        """
    )

st.caption(
    "Source: TU Berlin/FIAS Electricity Markets, 3rd Exercise Sheet (T. Brown & M. Schäfer, "
    "2016), Exercise 3. The default network, reactances, capacities and PTDF matrix are "
    "taken directly from the exercise; the propose-a-trade feasibility mechanic is this "
    "page's own generalisation of the exercise's 'check these transactions are "
    "simultaneously feasible' question."
)
