import numpy as np
import streamlit as st

from data import progress_store
from data.ui_helpers import graded_check

st.set_page_config(page_title="Practice Problems", page_icon="📝", layout="wide")

st.title("📝 Practice Problems")

st.markdown(
    """
Five exercises adapted from the course's problem sets. Work out each part **on paper**,
type your numbers into the boxes, and hit **Check**: you get instant right/wrong feedback
per part, not just a final answer to compare against. Get the full worked derivation any
time from the expander at the bottom of each problem, and hit **🎲 New numbers** to get a
fresh version of the same problem once you've got it.
"""
)

if "pp_score" not in st.session_state:
    # Restore whatever was solved in a previous session (survives a restart); a fresh
    # browser tab on the same machine picks up right where the last one left off.
    # Shape per problem: {"score": [n_correct, n_total], "wrong": [labels of missed parts]}.
    st.session_state.pp_score = dict(progress_store.get("practice_problems", {}))
    if st.session_state.pp_score:
        n_solved = sum(1 for v in st.session_state.pp_score.values() if v["score"][0] == v["score"][1])
        st.info(f"💾 Welcome back: you'd already fully solved **{n_solved}/5** problems. "
                f"Scroll down to see where you left off, or hit **New numbers** for a fresh version.")


def report_score(problem_id: str, n_correct: int, n_total: int, wrong_labels: list[str] | None = None) -> None:
    st.session_state.pp_score[problem_id] = {"score": [n_correct, n_total], "wrong": wrong_labels or []}
    progress_store.set_key("practice_problems", st.session_state.pp_score)
    if n_correct == n_total:
        st.balloons() if n_total >= 3 else None
        st.success(f"**{n_correct}/{n_total} correct.** Nice, that's the full problem.")
    else:
        st.warning(f"**{n_correct}/{n_total} correct.** Check the full solution below for the parts you missed.")


def controls(problem_id: str, default_params: dict, sampler) -> tuple[dict, int]:
    """Shared randomise / reset controls. `sampler()` returns a fresh random params dict."""
    params_key, v_key = f"{problem_id}_params", f"{problem_id}_v"
    if params_key not in st.session_state:
        st.session_state[params_key] = dict(default_params)
        st.session_state[v_key] = 0

    b1, b2, _ = st.columns([1, 1, 3])
    with b1:
        if st.button("🎲 New numbers", key=f"{problem_id}_rand"):
            st.session_state[params_key] = sampler()
            st.session_state[v_key] += 1
            st.session_state.pp_score.pop(problem_id, None)
            st.rerun()
    with b2:
        if st.button("↩ Lecture numbers", key=f"{problem_id}_reset"):
            st.session_state[params_key] = dict(default_params)
            st.session_state[v_key] += 1
            st.session_state.pp_score.pop(problem_id, None)
            st.rerun()
    return st.session_state[params_key], st.session_state[v_key]


# =========================================================================================
# 1. Market clearing with a per-unit tax
# =========================================================================================
st.header("1. Market clearing with a per-unit tax")

P1_DEFAULT = dict(aD=28.0, bD=4.0, aS=1.0, bS=5.0, t=9.0)


def p1_sample():
    rng = np.random.default_rng()
    aD = round(rng.uniform(20, 40), 0)
    bD = round(rng.uniform(2, 6), 1)
    aS = round(rng.uniform(0, aD * 0.3), 0)
    bS = round(rng.uniform(2, 6), 1)
    t = round(rng.uniform(2, max((aD - aS) * 0.4, 3)), 0)
    return dict(aD=aD, bD=bD, aS=aS, bS=bS, t=t)


pr, v = controls("p1", P1_DEFAULT, p1_sample)
aD, bD, aS, bS, t = pr["aD"], pr["bD"], pr["aS"], pr["bS"], pr["t"]

st.markdown(
    rf"""
Demand and supply for a regional power market are given by:

$$p_D(Q) = {aD:g} - {bD:g}\,Q \qquad p_S(Q) = {aS:g} + {bS:g}\,Q$$

The government introduces a **per-unit tax of t = {t:g} €/MWh**, collected from producers.
"""
)

# correct answers, computed live from the current (possibly randomised) parameters
Q0 = (aD - aS) / (bD + bS)
p0 = aD - bD * Q0
CS0 = 0.5 * Q0 * (aD - p0)
PS0 = 0.5 * Q0 * (p0 - aS)
TW0 = CS0 + PS0
Qt = max((aD - aS - t) / (bD + bS), 0.0)
p_consumer = aD - bD * Qt
p_producer = p_consumer - t
CS1 = 0.5 * Qt * (aD - p_consumer)
PS1 = 0.5 * Qt * (p_producer - aS)
TaxRev = t * Qt
TW1 = CS1 + PS1 + TaxRev
DWL = TW0 - TW1

st.markdown("**a)** Find the free-market equilibrium (no tax): price, quantity, consumer surplus (CS), producer surplus (PS).")
c1, c2, c3, c4 = st.columns(4)
a_Q = c1.number_input("Q*", value=None, key=f"p1_a_Q_{v}")
a_p = c2.number_input("p* (€)", value=None, key=f"p1_a_p_{v}")
a_CS = c3.number_input("CS", value=None, key=f"p1_a_CS_{v}")
a_PS = c4.number_input("PS", value=None, key=f"p1_a_PS_{v}")

st.markdown("**b)** Find the new equilibrium quantity, the price consumers pay, and the price producers keep, once the tax is introduced.")
c1, c2, c3 = st.columns(3)
b_Q = c1.number_input("Qₜ", value=None, key=f"p1_b_Q_{v}")
b_pc = c2.number_input("Consumer price (€)", value=None, key=f"p1_b_pc_{v}")
b_pp = c3.number_input("Producer price (€)", value=None, key=f"p1_b_pp_{v}")

st.markdown("**c)** Compute the government's tax revenue and the deadweight loss (DWL) from the tax.")
c1, c2 = st.columns(2)
c_rev = c1.number_input("Tax revenue (€)", value=None, key=f"p1_c_rev_{v}")
c_dwl = c2.number_input("DWL (€)", value=None, key=f"p1_c_dwl_{v}")

if st.button("✅ Check my answers", key="p1_check"):
    n, tot, wrong = graded_check([
        ("a) Q*", a_Q, Q0, ""), ("a) p*", a_p, p0, " €"),
        ("a) CS", a_CS, CS0, ""), ("a) PS", a_PS, PS0, ""),
        ("b) Qₜ", b_Q, Qt, ""), ("b) consumer price", b_pc, p_consumer, " €"),
        ("b) producer price", b_pp, p_producer, " €"),
        ("c) tax revenue", c_rev, TaxRev, " €"), ("c) DWL", c_dwl, DWL, ""),
    ])
    report_score("p1", n, tot, wrong)

with st.expander("💡 Show full worked solution"):
    st.markdown(
        rf"""
**a) Free market:** set $p_D(Q) = p_S(Q)$: ${aD:g} - {bD:g}Q = {aS:g} + {bS:g}Q \Rightarrow Q^* = {Q0:.2f}$,
$p^* = {p0:.2f}$. $CS = 0.5 \times {bD:g} \times {Q0:.2f}^2 = {CS0:.2f}$.
$PS = 0.5 \times {bS:g} \times {Q0:.2f}^2 = {PS0:.2f}$.

**b) With the tax:** the tax drives a wedge between what consumers pay and what producers
keep: consumers still face $p_D(Q)$, but producers only keep $p_D(Q) - t$, so the new
equilibrium solves $p_D(Q) = p_S(Q) + t$:
${aD:g} - {bD:g}Q = {aS:g} + {bS:g}Q + {t:g} \Rightarrow Q_t = {Qt:.2f}$.
Consumer price $p_c = {aD:g} - {bD:g}({Qt:.2f}) = {p_consumer:.2f}$. Producer price
$p_p = p_c - t = {p_producer:.2f}$.

**c)** Tax revenue $= t \cdot Q_t = {t:g} \times {Qt:.2f} = {TaxRev:.2f}$. New
$CS = {CS1:.2f}$, new $PS = {PS1:.2f}$. Total welfare with tax
$= CS+PS+\text{{Revenue}} = {TW1:.2f}$, versus $CS+PS={TW0:.2f}$ without.
**DWL $= {TW0:.2f} - {TW1:.2f} = {DWL:.2f}$.**

Go reproduce this exactly on the **Market Clearing Calculator** page (set
$a_D={aD:g}, b_D={bD:g}, a_S={aS:g}, b_S={bS:g}$, policy = per-unit tax, amount = {t:g}).
"""
    )

st.divider()

# =========================================================================================
# 2. Merit order and the renewables effect
# =========================================================================================
st.header("2. Merit order and the renewables effect")

P2_DEFAULT = dict(wind1=10.0, wind2=18.0, demand=30.0)
FLEET_COSTS = [("Wind", 0.0), ("Nuclear", 15.0), ("Lignite", 25.0), ("Hard Coal", 45.0), ("Gas CCGT", 65.0)]
FIXED_CAPS = {"Nuclear": 8.0, "Lignite": 12.0, "Hard Coal": 10.0, "Gas CCGT": 15.0}


def p2_sample():
    rng = np.random.default_rng()
    wind1 = round(rng.uniform(4, 14), 0)
    wind2 = round(wind1 + rng.uniform(4, 16), 0)
    demand = round(rng.uniform(20, 45), 0)
    return dict(wind1=wind1, wind2=wind2, demand=demand)


def clear_merit_order(wind_cap: float, demand: float):
    """Returns (marginal plant name, clearing price, cumulative-capacity table)."""
    caps = {"Wind": wind_cap, **FIXED_CAPS}
    rows, cum = [], 0.0
    for name, cost in FLEET_COSTS:
        cap = caps[name]
        start = cum
        cum += cap
        rows.append((name, cost, cap, start, cum))
    for name, cost, cap, start, cum_cap in rows:
        if start < demand <= cum_cap:
            return name, cost, rows
    return None, None, rows


pr, v = controls("p2", P2_DEFAULT, p2_sample)
wind1, wind2, demand = pr["wind1"], pr["wind2"], pr["demand"]

st.markdown(
    rf"""
A system has the following plants available, in order of marginal cost (capacities fixed;
only wind and demand change below):

| Plant | Capacity (GW) | Marginal cost (€/MWh) |
|---|---|---|
| Wind | {wind1:g} | 0 |
| Nuclear | {FIXED_CAPS['Nuclear']:g} | 15 |
| Lignite | {FIXED_CAPS['Lignite']:g} | 25 |
| Hard Coal | {FIXED_CAPS['Hard Coal']:g} | 45 |
| Gas CCGT | {FIXED_CAPS['Gas CCGT']:g} | 65 |

**a)** System demand is {demand:g} GW. What is the clearing price, and which plant is marginal?

**b)** Now wind output rises to {wind2:g} GW (more capacity, or a windier day: same idea) while
demand stays at {demand:g} GW. What happens to the clearing price? This is the **merit order
effect**.
"""
)

plant_names = [name for name, _ in FLEET_COSTS]
marginal_a, price_a, _ = clear_merit_order(wind1, demand)
marginal_b, price_b, _ = clear_merit_order(wind2, demand)

c1, c2 = st.columns(2)
a_plant = c1.selectbox("a) Marginal plant", plant_names, index=None, key=f"p2_a_plant_{v}")
a_price = c2.number_input("a) Clearing price (€/MWh)", value=None, key=f"p2_a_price_{v}")
c1, c2 = st.columns(2)
b_plant = c1.selectbox("b) Marginal plant", plant_names, index=None, key=f"p2_b_plant_{v}")
b_price = c2.number_input("b) Clearing price (€/MWh)", value=None, key=f"p2_b_price_{v}")

if st.button("✅ Check my answers", key="p2_check"):
    plant_wrong = []
    for label, student, correct in [("a) marginal plant", a_plant, marginal_a), ("b) marginal plant", b_plant, marginal_b)]:
        if student is None:
            st.warning(f"◻️ **{label}**: no answer selected. (correct: {correct})")
            plant_wrong.append(label)
        elif student == correct:
            st.success(f"✅ **{label}**: {student} — correct.")
        else:
            st.error(f"❌ **{label}**: you said {student}, correct is **{correct}**.")
            plant_wrong.append(label)
    n_num, tot_num, num_wrong = graded_check([
        ("a) clearing price", a_price, price_a, " €/MWh"),
        ("b) clearing price", b_price, price_b, " €/MWh"),
    ])
    n_plant = sum(s == c for s, c in [(a_plant, marginal_a), (b_plant, marginal_b)])
    report_score("p2", n_num + n_plant, tot_num + 2, num_wrong + plant_wrong)

with st.expander("💡 Show full worked solution"):
    st.markdown(
        f"""
**a)** Stack in order: Wind (0 to {wind1:g} GW), Nuclear ({wind1:g} to {wind1+FIXED_CAPS['Nuclear']:g} GW), then
Lignite: cumulative capacity reaches {demand:g} GW inside **{marginal_a}**, clearing price
**{price_a:g} €/MWh**.

**b)** With {wind2:g} GW of wind, the whole stack shifts right. Cumulative capacity now reaches
{demand:g} GW inside **{marginal_b}**, clearing price **{price_b:g} €/MWh**.
{"Same marginal plant, same price this time." if marginal_a == marginal_b else "The marginal plant changed: this is the merit order effect in action — cheap renewables pushed a more expensive plant off the margin, and the price moved with it."}

Try both scenarios on the **Merit Order Simulator** page directly.
"""
    )

st.divider()

# =========================================================================================
# 3. LCOE and the investment decision
# =========================================================================================
st.header("3. LCOE and the investment decision")

P3_DEFAULT = dict(capex=1240.0, fom=35.0, flh=2600.0, r=0.06, price=65.0)


def p3_sample():
    rng = np.random.default_rng()
    capex = round(rng.uniform(900, 1600), 0)
    fom = round(rng.uniform(20, 45), 0)
    flh = round(rng.uniform(2000, 3200), 0)
    r = round(rng.uniform(0.03, 0.08), 3)
    price = round(rng.uniform(50, 85), 0)
    return dict(capex=capex, fom=fom, flh=flh, r=r, price=price)


pr, v = controls("p3", P3_DEFAULT, p3_sample)
capex, fom, flh, r, price = pr["capex"], pr["fom"], pr["flh"], pr["r"], pr["price"]
T = 25
CAP_KW = 100_000.0

st.markdown(
    rf"""
A 100 MW onshore wind farm costs **{capex:g} €/kW** to build, has fixed O&M of
**{fom:g} €/kW/a**, zero marginal cost, a {T}-year lifetime, and runs at
**{flh:g} full load hours/year**. The investor's hurdle rate is **{r*100:g}%**.

**a)** Compute the annual energy production, the Present Value Factor, and the LCOE.

**b)** If the investor can secure a fixed price of **{price:g} €/MWh** for the whole
lifetime (e.g. via a PPA), is the project worth building?
"""
)

I0 = capex * CAP_KW
B = fom * CAP_KW
Q = flh * CAP_KW / 1000
PVF = (1 - (1 + r) ** (-T)) / r
annuity = 1 / PVF
LCOE = (I0 * annuity + B) / Q
NPV = -I0 + (price * Q - B) * PVF

c1, c2, c3 = st.columns(3)
a_Q = c1.number_input("a) Annual production Q (MWh/a)", value=None, key=f"p3_a_Q_{v}")
a_PVF = c2.number_input("a) PVF", value=None, key=f"p3_a_PVF_{v}")
a_LCOE = c3.number_input("a) LCOE (€/MWh)", value=None, key=f"p3_a_LCOE_{v}")
c1, c2 = st.columns(2)
b_NPV = c1.number_input("b) NPV (€)", value=None, key=f"p3_b_NPV_{v}")
b_verdict = c2.radio("b) Worth building?", ["Yes", "No"], index=None, key=f"p3_b_verdict_{v}")

if st.button("✅ Check my answers", key="p3_check"):
    n_num, tot_num, num_wrong = graded_check([
        ("a) Q", a_Q, Q, " MWh/a"), ("a) PVF", a_PVF, PVF, ""), ("a) LCOE", a_LCOE, LCOE, " €/MWh"),
        ("b) NPV", b_NPV, NPV, " €"),
    ])
    correct_verdict = "Yes" if NPV > 0 else "No"
    if b_verdict is None:
        st.warning(f"◻️ **b) verdict**: no answer selected. (correct: {correct_verdict})")
        num_wrong.append("b) verdict")
    elif b_verdict == correct_verdict:
        st.success(f"✅ **b) verdict**: {b_verdict} — correct.")
        n_num += 1
    else:
        st.error(f"❌ **b) verdict**: correct is **{correct_verdict}**.")
        num_wrong.append("b) verdict")
    report_score("p3", n_num, tot_num + 1, num_wrong)

with st.expander("💡 Show full worked solution"):
    st.markdown(
        rf"""
**a)** $I_0 = {capex:g} \times 100{{,}}000 = {I0:,.0f}$ €. $B = {fom:g} \times 100{{,}}000 = {B:,.0f}$ €/a.
$Q = {flh:g} \times 100 = {Q:,.0f}$ MWh/a.
$PVF({r*100:.1f}\%,{T}) = \frac{{1-(1+{r:.4f})^{{-{T}}}}}{{{r:.4f}}} \approx {PVF:.2f}$.
Annuity factor $a = 1/{PVF:.2f} \approx {annuity:.4f}$.
$LCOE = \frac{{{I0:,.0f} \times {annuity:.4f} + {B:,.0f}}}{{{Q:,.0f}}} \approx {LCOE:.1f}$ €/MWh.

**b)** At a guaranteed {price:g} €/MWh, revenue is {"above" if price > LCOE else "below"} the
LCOE of ≈{LCOE:.1f} €/MWh, so **NPV is {"positive" if NPV > 0 else "negative"}**
(NPV = {NPV:,.0f} €): {"worth building." if NPV > 0 else "not worth building at these assumptions."}
Plug the same numbers into the **LCOE & Investment Calculator** page to check the exact
NPV and IRR.
"""
    )

st.divider()

# =========================================================================================
# 4. Two-node congestion
# =========================================================================================
st.header("4. Two-node congestion")

P4_DEFAULT = dict(a1=10.0, b1=0.01, d1=500.0, a2=13.0, b2=0.02, d2=1500.0, K=400.0)


def p4_sample():
    rng = np.random.default_rng()
    a1 = round(rng.uniform(5, 15), 0)
    b1 = round(rng.uniform(0.005, 0.02), 3)
    d1 = round(rng.uniform(300, 900), 0)
    a2 = round(rng.uniform(10, 20), 0)
    b2 = round(rng.uniform(0.01, 0.03), 3)
    d2 = round(rng.uniform(800, 1800), 0)
    K = round(rng.uniform(100, 700), 0)
    return dict(a1=a1, b1=b1, d1=d1, a2=a2, b2=b2, d2=d2, K=K)


pr, v = controls("p4", P4_DEFAULT, p4_sample)
a1, b1, d1, a2, b2, d2, K = pr["a1"], pr["b1"], pr["d1"], pr["a2"], pr["b2"], pr["d2"], pr["K"]
total_d = d1 + d2

st.markdown(
    rf"""
Two regions are connected by a transmission line. Region 1: $P_1(Q_1)={a1:g}+{b1:g}Q_1$,
demand $Q_1^B = {d1:g}$ MW. Region 2: $P_2(Q_2)={a2:g}+{b2:g}Q_2$, demand $Q_2^B={d2:g}$ MW.

**a)** If the line has **zero capacity**, find each region's price.

**b)** If the line has **infinite capacity**, find the common price and the flow.

**c)** If the line capacity is capped at **K = {K:g} MW**, find the flow, both prices, and
the congestion rent earned by the transmission owner.
"""
)

p1_0 = a1 + b1 * d1
p2_0 = a2 + b2 * d2
Q1_inf = np.clip((a2 - a1 + b2 * total_d) / (b1 + b2), 0, total_d)
Q2_inf = total_d - Q1_inf
p_inf = a1 + b1 * Q1_inf
F_inf = Q1_inf - d1
if abs(F_inf) <= K:
    F_K, p1_K, p2_K = F_inf, p_inf, p_inf
else:
    F_K = np.sign(F_inf) * K
    p1_K = a1 + b1 * (d1 + F_K)
    p2_K = a2 + b2 * (d2 - F_K)
rent = abs(p1_K - p2_K) * abs(F_K)

c1, c2 = st.columns(2)
a_p1 = c1.number_input("a) P₁ (€/MWh)", value=None, key=f"p4_a_p1_{v}")
a_p2 = c2.number_input("a) P₂ (€/MWh)", value=None, key=f"p4_a_p2_{v}")
c1, c2, c3 = st.columns(3)
b_Q1 = c1.number_input("b) Q₁ (MW)", value=None, key=f"p4_b_Q1_{v}")
b_p = c2.number_input("b) common price (€/MWh)", value=None, key=f"p4_b_p_{v}")
b_flow = c3.number_input("b) flow 1→2 (MW)", value=None, key=f"p4_b_flow_{v}")
c1, c2, c3, c4 = st.columns(4)
c_flow = c1.number_input("c) flow (MW)", value=None, key=f"p4_c_flow_{v}")
c_p1 = c2.number_input("c) P₁ (€/MWh)", value=None, key=f"p4_c_p1_{v}")
c_p2 = c3.number_input("c) P₂ (€/MWh)", value=None, key=f"p4_c_p2_{v}")
c_rent = c4.number_input("c) congestion rent (€/h)", value=None, key=f"p4_c_rent_{v}")

if st.button("✅ Check my answers", key="p4_check"):
    n, tot, wrong = graded_check([
        ("a) P₁", a_p1, p1_0, " €/MWh"), ("a) P₂", a_p2, p2_0, " €/MWh"),
        ("b) Q₁", b_Q1, Q1_inf, " MW"), ("b) price", b_p, p_inf, " €/MWh"), ("b) flow", b_flow, F_inf, " MW"),
        ("c) flow", c_flow, F_K, " MW"), ("c) P₁", c_p1, p1_K, " €/MWh"), ("c) P₂", c_p2, p2_K, " €/MWh"),
        ("c) congestion rent", c_rent, rent, " €/h"),
    ])
    report_score("p4", n, tot, wrong)

with st.expander("💡 Show full worked solution"):
    st.markdown(
        f"""
**a)** No trade possible: $Q_1={d1:g} \\Rightarrow P_1 = {a1:g}+{b1:g}({d1:g})={p1_0:.2f}$ €/MWh.
$Q_2={d2:g} \\Rightarrow P_2 = {a2:g}+{b2:g}({d2:g})={p2_0:.2f}$ €/MWh.

**b)** Equalise prices with total demand {total_d:g} MW fixed: $Q_1\\approx{Q1_inf:.0f}$,
$Q_2\\approx{Q2_inf:.0f}$, common price $\\approx{p_inf:.2f}$ €/MWh, flow from 1→2
$\\approx{F_inf:.0f}$ MW.

**c)** {"The unconstrained flow exceeds K, so the line is congested." if abs(F_inf) > K else "The unconstrained flow is within K, so the line never binds and this case equals (b)."}
Flow is {"capped at exactly " + f"{K:g} MW." if abs(F_inf) > K else f"{F_K:.0f} MW."}
$Q_1 = {d1:g}{'+' if F_K>=0 else ''}{F_K:.0f} \\Rightarrow P_1={p1_K:.2f}$ €/MWh.
$Q_2 = {d2:g}{'-' if F_K>=0 else '+'}{abs(F_K):.0f} \\Rightarrow P_2={p2_K:.2f}$ €/MWh.
**Congestion rent** $=|{p1_K:.2f}-{p2_K:.2f}|\\times{abs(F_K):.0f}={rent:,.0f}$ €/h.

Reproduce this case on the **Congestion Sandbox** page: its inputs match these exactly.
"""
    )

st.divider()

# =========================================================================================
# 5. Hotelling's Rule for an exhaustible resource
# =========================================================================================
st.header("5. Hotelling's Rule for an exhaustible resource")

P5_DEFAULT = dict(p0=20.0, r=0.05, years=10)


def p5_sample():
    rng = np.random.default_rng()
    p0 = round(rng.uniform(10, 35), 0)
    r = round(rng.uniform(0.02, 0.08), 3)
    years = int(rng.integers(5, 20))
    return dict(p0=p0, r=r, years=years)


pr, v = controls("p5", P5_DEFAULT, p5_sample)
p0, r, years = pr["p0"], pr["r"], pr["years"]
p_t = p0 * (1 + r) ** years

st.markdown(
    rf"""
A gas field has extraction cost of **0 €/MWh** (for simplicity) and the resource owner
can choose when to sell each unit. The discount rate is **{r*100:g}%**. Today's price is
**{p0:g} €/MWh**.

**a)** According to Hotelling's Rule, what price should the resource command in
**{years} years**, assuming the owner is indifferent between extracting now versus later?

**b)** What does this imply about the *scarcity rent* over time, and why does a resource
owner never want price to grow faster or slower than the discount rate?
"""
)

a_pt = st.number_input(f"a) Price in {years} years (€/MWh)", value=None, key=f"p5_a_pt_{v}")

if st.button("✅ Check my answer", key="p5_check"):
    n, tot, wrong = graded_check([("a) price in the future", a_pt, p_t, " €/MWh")])
    report_score("p5", n, tot, wrong)

with st.expander("💡 Show full worked solution"):
    st.markdown(
        rf"""
**a)** Hotelling's Rule says the price of an exhaustible resource (net of extraction cost,
i.e. the **scarcity rent**) must grow at exactly the discount rate for the owner to be
indifferent about *when* to extract: $p_t = p_0 (1+r)^t$.
$p_{{{years}}} = {p0:g} \times (1.{int(round(r*100)):02d})^{{{years}}} \approx {p_t:.1f}$ €/MWh.

**b)** If price grew **faster** than r%, every owner would want to wait (hold reserves in
the ground, since the resource appreciates faster than money in the bank). Supply today
would dry up, pushing today's price up until the growth rate falls back to r%. If price
grew **slower** than r%, everyone would extract and sell immediately, crashing today's
price. Only growth at exactly r% is an equilibrium. This is why scarcity rent is often
called the "user cost" of extraction: it's the opportunity cost of not saving the resource
for later.
"""
    )

st.divider()

# =========================================================================================
# Overall score
# =========================================================================================
if st.session_state.pp_score:
    total_c = sum(v["score"][0] for v in st.session_state.pp_score.values())
    total_t = sum(v["score"][1] for v in st.session_state.pp_score.values())
    st.subheader(f"📊 Your score so far: {total_c}/{total_t} parts correct across {len(st.session_state.pp_score)} problem(s) checked")

st.caption(
    "These problems are adapted from the course's exercise sheets (market clearing/tax "
    "incidence, merit order, LCOE, congestion, and resource economics). More problem types "
    "(shadow prices/KKT, Cournot duopoly, options hedging, screening curves) are on the "
    "roadmap: see the README for what's planned."
)
