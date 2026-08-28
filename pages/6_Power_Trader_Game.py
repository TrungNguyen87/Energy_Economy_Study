import numpy as np
import pandas as pd
import streamlit as st

from data import progress_store

st.set_page_config(page_title="Power Trader Game", page_icon="🎮", layout="wide")

st.title("🎮 Power Trader: 10-Round Challenge")

st.markdown(
    """
You run a small generation portfolio: a **200 MW gas CCGT plant** and a **150 MW wind
farm**. Every round represents one day-ahead auction. Before the market clears, you must
**submit a bid price** for each plant. Then the market clears (your bids compete against a
randomly generated "rest of the market"), and you find out whether you got dispatched and
what you earned.

**The twist:** in a uniform-price auction, every dispatched generator is paid the *same*
clearing price, no matter what it bid, as long as it bid low enough to be accepted. That
means there's a right answer to "what should I bid?", straight out of Lecture 5 (Energy
Trading) and Lecture 3 (profit maximisation). Can you find it, or will you find out the
hard way?
"""
)

N_ROUNDS = 10
CCGT_CAPACITY = 200.0
WIND_CAPACITY = 150.0
VOLL = 3000.0  # value of lost load / price cap if demand isn't met

# ---------------------------------------------------------------- session state
def init_game():
    st.session_state.game_seed = np.random.randint(0, 10_000_000)
    st.session_state.round = 1
    st.session_state.phase = "bid"
    st.session_state.history = []
    st.session_state.cum_profit = 0.0
    st.session_state.cum_benchmark = 0.0
    st.session_state.current_round_data = None
    st.session_state.game_progress_saved = False

if "round" not in st.session_state:
    init_game()

saved_game = progress_store.get("power_trader", {})

def rng_for_round(round_no):
    return np.random.default_rng(st.session_state.game_seed * 1000 + round_no)

def generate_round_data(round_no):
    rng = rng_for_round(round_no)
    demand = rng.uniform(250, 700)
    wind_cf = rng.uniform(0.05, 0.9)
    gas_fuel_cost = rng.uniform(15, 45)       # €/MWh_th
    co2_price = rng.uniform(20, 120)          # €/tCO2
    # CCGT: efficiency 55%, emission factor 0.2 tCO2/MWh_th -> 0.364 tCO2/MWh_el
    ccgt_true_cost = gas_fuel_cost / 0.55 + 0.364 * co2_price + 3.0  # + VOM
    # background "rest of market" generators
    n_bg = 6
    bg_capacity = rng.uniform(80, 350, n_bg)
    bg_cost = np.sort(rng.uniform(0, 140, n_bg))
    bg_names = [f"Rival plant {i+1}" for i in range(n_bg)]
    return dict(
        demand=demand, wind_cf=wind_cf, gas_fuel_cost=gas_fuel_cost, co2_price=co2_price,
        ccgt_true_cost=ccgt_true_cost, bg_capacity=bg_capacity, bg_cost=bg_cost, bg_names=bg_names,
    )

def clear_market(demand, offers):
    """offers: list of dicts with name, capacity, price. Returns clearing price and dict name->dispatched."""
    df = pd.DataFrame(offers).sort_values("price").reset_index(drop=True)
    df["cum_before"] = df["capacity"].cumsum() - df["capacity"]
    dispatched = {}
    total_cap = df["capacity"].sum()
    if demand >= total_cap:
        for _, r in df.iterrows():
            dispatched[r["name"]] = r["capacity"]
        return VOLL, dispatched
    clearing_price = 0.0
    for _, r in df.iterrows():
        if r["cum_before"] >= demand:
            dispatched[r["name"]] = 0.0
            continue
        take = min(r["capacity"], demand - r["cum_before"])
        dispatched[r["name"]] = take
        clearing_price = r["price"]
    return clearing_price, dispatched

# ---------------------------------------------------------------- sidebar / controls
with st.sidebar:
    st.subheader("Game")
    st.write(f"Round **{min(st.session_state.round, N_ROUNDS)} / {N_ROUNDS}**")
    st.write(f"Cumulative profit: **{st.session_state.cum_profit:.0f} €**")
    if saved_game.get("games_played"):
        st.caption(
            f"💾 All-time: {saved_game['games_played']} game(s) played, best profit ever "
            f"**{saved_game.get('best_profit', 0):,.0f} €**, beat the benchmark "
            f"{saved_game.get('times_beat_benchmark', 0)}×."
        )
    if st.button("🔄 Restart game"):
        init_game()
        st.rerun()

if st.session_state.round > N_ROUNDS:
    st.balloons()
    st.header("🏁 Game over!")
    hist = pd.DataFrame(st.session_state.history)
    st.dataframe(hist.round(1), use_container_width=True, hide_index=True)

    total_profit = st.session_state.cum_profit
    total_benchmark = st.session_state.cum_benchmark
    st.metric("Your total profit", f"{total_profit:.0f} €")
    st.metric("Benchmark: always bid your true marginal cost", f"{total_benchmark:.0f} €")

    if total_benchmark > 0:
        ratio = total_profit / total_benchmark
    else:
        ratio = 1.0 if total_profit >= total_benchmark else 0.0

    beat_benchmark_now = total_profit >= total_benchmark - 1e-6
    if not st.session_state.game_progress_saved:
        progress_store.set_key("power_trader", {
            "games_played": saved_game.get("games_played", 0) + 1,
            "best_profit": max(saved_game.get("best_profit", float("-inf")), total_profit),
            "best_ratio": max(saved_game.get("best_ratio", 0.0), ratio),
            "times_beat_benchmark": saved_game.get("times_beat_benchmark", 0) + (1 if beat_benchmark_now else 0),
        })
        st.session_state.game_progress_saved = True
        saved_game = progress_store.get("power_trader", {})

    if saved_game.get("games_played", 0) > 1:
        st.caption(
            f"💾 Saved. All-time: **{saved_game['games_played']}** games played, best profit "
            f"ever **{saved_game.get('best_profit', 0):,.0f} €**, beat the benchmark "
            f"**{saved_game.get('times_beat_benchmark', 0)}×**."
        )

    if beat_benchmark_now:
        st.success(
            "🏆 **You matched or beat the truthful-bidding benchmark!** In a uniform-price "
            "auction, bidding your true marginal cost is a *weakly dominant strategy* for a "
            "price-taker: you can't systematically do better, but you found bids that did "
            "just as well. Nicely played."
        )
    elif ratio > 0.85:
        st.info("🥈 **Close!** You left a bit of profit on the table by bidding away from "
                "your true cost sometimes.")
    else:
        st.warning("📉 **Room to improve.** You bid too far from your true marginal cost too "
                   "often: either missing dispatch you wanted, or running at a loss.")

    st.markdown(
        """
### The lesson
In a **uniform-price, competitive market** where you're a price-taker (can't move the
market price on your own), your **weakly dominant strategy is to bid your true marginal
cost**:
- Bid *below* cost and you risk being dispatched at a price that loses you money.
- Bid *above* cost and you risk missing dispatch on rounds where the price would have
  covered your costs and then some.
- Bid *at* cost and you're dispatched exactly when it's profitable to be, and never when
  it isn't. The market clearing price does the rest.

This is exactly why real generators in day-ahead markets (EPEX Spot, etc.) are advised to
bid close to marginal cost: see Lecture 5 on **futures and hedging**, where we showed
formally that a future contract "does not distort real-time incentives" for exactly this
reason.
        """
    )
    st.page_link("pages/17_Hedging_Payoff_Builder.py",
                  label="→ See that 'futures don't distort real-time incentives' result proved and "
                        "charted: Hedging Payoff Builder")
    if st.button("🔄 Play again"):
        init_game()
        st.rerun()
    st.stop()

round_no = st.session_state.round

if st.session_state.current_round_data is None:
    st.session_state.current_round_data = generate_round_data(round_no)
rd = st.session_state.current_round_data

st.header(f"Round {round_no}: today's conditions")

c1, c2, c3, c4 = st.columns(4)
c1.metric("System demand forecast", f"{rd['demand']:.0f} MW")
c2.metric("Wind availability", f"{rd['wind_cf']*100:.0f}%", f"{rd['wind_cf']*WIND_CAPACITY:.0f} MW available")
c3.metric("Gas fuel cost", f"{rd['gas_fuel_cost']:.1f} €/MWh_th")
c4.metric("CO₂ price", f"{rd['co2_price']:.0f} €/t")

st.info(
    f"Your CCGT's **true marginal cost** today is **{rd['ccgt_true_cost']:.1f} €/MWh** "
    f"(fuel ÷ efficiency + CO₂ cost × emission factor + variable O&M). "
    f"Your wind farm's true marginal cost is **0 €/MWh** as always."
)

if st.session_state.phase == "bid":
    st.subheader("Submit your bids")
    b1, b2 = st.columns(2)
    with b1:
        ccgt_bid = st.slider("CCGT bid price (€/MWh)", 0.0, 200.0,
                              float(round(rd["ccgt_true_cost"], 1)), 0.5, key=f"ccgt_bid_{round_no}")
    with b2:
        wind_bid = st.slider("Wind bid price (€/MWh)", 0.0, 100.0, 0.0, 0.5, key=f"wind_bid_{round_no}")

    if st.button("✅ Submit bids and clear the market", type="primary"):
        offers = [
            {"name": "You: CCGT", "capacity": CCGT_CAPACITY, "price": ccgt_bid},
            {"name": "You: Wind", "capacity": rd["wind_cf"] * WIND_CAPACITY, "price": wind_bid},
        ]
        for name, cap, cost in zip(rd["bg_names"], rd["bg_capacity"], rd["bg_cost"]):
            offers.append({"name": name, "capacity": cap, "price": cost})

        price, dispatch = clear_market(rd["demand"], offers)
        ccgt_disp = dispatch.get("You: CCGT", 0.0)
        wind_disp = dispatch.get("You: Wind", 0.0)
        profit = ccgt_disp * (price - rd["ccgt_true_cost"]) + wind_disp * (price - 0.0)

        # benchmark: bid true cost
        offers_bm = [
            {"name": "You: CCGT", "capacity": CCGT_CAPACITY, "price": rd["ccgt_true_cost"]},
            {"name": "You: Wind", "capacity": rd["wind_cf"] * WIND_CAPACITY, "price": 0.0},
        ]
        for name, cap, cost in zip(rd["bg_names"], rd["bg_capacity"], rd["bg_cost"]):
            offers_bm.append({"name": name, "capacity": cap, "price": cost})
        price_bm, dispatch_bm = clear_market(rd["demand"], offers_bm)
        ccgt_disp_bm = dispatch_bm.get("You: CCGT", 0.0)
        wind_disp_bm = dispatch_bm.get("You: Wind", 0.0)
        profit_bm = ccgt_disp_bm * (price_bm - rd["ccgt_true_cost"]) + wind_disp_bm * (price_bm - 0.0)

        st.session_state.last_result = dict(
            price=price, ccgt_disp=ccgt_disp, wind_disp=wind_disp, profit=profit,
            price_bm=price_bm, profit_bm=profit_bm, ccgt_bid=ccgt_bid, wind_bid=wind_bid,
        )
        st.session_state.cum_profit += profit
        st.session_state.cum_benchmark += profit_bm
        st.session_state.history.append(dict(
            Round=round_no, Demand=rd["demand"], CCGT_true_cost=rd["ccgt_true_cost"],
            CCGT_bid=ccgt_bid, Wind_bid=wind_bid, Clearing_price=price,
            CCGT_dispatched_MW=ccgt_disp, Wind_dispatched_MW=wind_disp, Profit=profit,
            Benchmark_profit=profit_bm,
        ))
        st.session_state.phase = "result"
        st.rerun()

else:
    r = st.session_state.last_result
    st.subheader("Market cleared!")
    m1, m2, m3 = st.columns(3)
    m1.metric("Clearing price", f"{r['price']:.1f} €/MWh")
    m2.metric("CCGT dispatched", f"{r['ccgt_disp']:.0f} MW",
              "✅ Dispatched" if r["ccgt_disp"] > 0 else "❌ Not dispatched")
    m3.metric("Wind dispatched", f"{r['wind_disp']:.0f} MW",
              "✅ Dispatched" if r["wind_disp"] > 0 else "❌ Not dispatched")

    st.metric("Your profit this round", f"{r['profit']:.0f} €",
              delta=f"{r['profit'] - r['profit_bm']:.0f} € vs. truthful-bid benchmark")

    if r["ccgt_bid"] > r["price"] >= 0 and r["ccgt_disp"] == 0 and rd["ccgt_true_cost"] < r["price"]:
        st.warning("Your CCGT bid too high and missed dispatch, even though the clearing "
                   "price would have been profitable for it. 😬")
    if r["ccgt_disp"] > 0 and r["price"] < rd["ccgt_true_cost"]:
        st.warning("Your CCGT bid below its true cost and got dispatched at a loss. 📉")

    if st.button("➡️ Next round", type="primary"):
        st.session_state.round += 1
        st.session_state.phase = "bid"
        st.session_state.current_round_data = None
        st.rerun()

if st.session_state.history:
    with st.expander("📜 Round-by-round history"):
        st.dataframe(pd.DataFrame(st.session_state.history).round(1),
                     use_container_width=True, hide_index=True)
