"""Small shared UI helpers for consistent equation rendering across pages.

Streamlit's markdown math support can silently mis-render when a single
``st.markdown`` string contains more than one ``$$...$$`` block (it can end up
treating everything between the *first* opening ``$$`` and the *last* closing
``$$`` as one formula). The safe pattern used everywhere in this app is:
one ``st.latex()`` call per formula, plus a plain-language symbol legend
right underneath it so a reader with zero background can look up every
letter without leaving the page.
"""

import streamlit as st

# topic -> (study_priority, page_path_or_None, page_label, why)
# study_priority mirrors the "sensible order" app.py recommends for newcomers; used as a
# tie-breaker when two missed topics have the same number of wrong answers.
TOPIC_STUDY_MAP: dict[str, tuple[int, str | None, str, str]] = {
    "Introduction": (
        0, None, "Course overview",
        "No dedicated simulator — this is scene-setting: what electricity markets are and why they're designed the way they are.",
    ),
    "Microeconomics": (
        1, "pages/2_Market_Clearing_Calculator.py", "Market Clearing Calculator",
        "Start here — supply/demand curves, surplus, and tax/subsidy incidence underpin almost everything else in the course.",
    ),
    "Electricity Markets": (
        2, "pages/1_Merit_Order_Simulator.py", "Merit Order Simulator",
        "The core mental model of the whole course: how generators stack up by cost and set the clearing price.",
    ),
    "Energy Trading": (
        3, "pages/6_Power_Trader_Game.py", "Power Trader Game",
        "Bidding strategy in a uniform-price auction — play it under pressure to make the theory stick.",
    ),
    "Financial Management": (
        4, "pages/3_LCOE_and_Investment.py", "LCOE & Investment Calculator",
        "Present value, annuities, NPV — the toolkit behind every investment decision in the course.",
    ),
    "Investment": (
        4, "pages/3_LCOE_and_Investment.py", "LCOE & Investment Calculator",
        "How a generator decides whether to get built: LCOE, NPV and IRR, worked interactively.",
    ),
    "Renewables Support": (
        5, "pages/3_LCOE_and_Investment.py", "LCOE & Investment Calculator",
        "Try plugging in a feed-in tariff as your 'expected achieved price' to see how support schemes de-risk investment.",
    ),
    "The Grid": (
        6, "pages/5_Congestion_Sandbox.py", "Congestion Sandbox",
        "Transmission constraints, nodal/zonal pricing, and where congestion rent comes from.",
    ),
    "Resource Management": (
        7, "pages/8_Practice_Problems.py", "Practice Problems (#5, Hotelling's Rule)",
        "Exhaustible-resource pricing over time — why scarcity rent grows at the discount rate.",
    ),
    "Gas Markets": (
        8, None, "Course notes on Gas Markets",
        "No dedicated simulator yet — review the lecture slides on gas market structure and pricing.",
    ),
    "Carbon Markets": (
        9, "pages/1_Merit_Order_Simulator.py", "Merit Order Simulator (CO₂ price slider)",
        "Use the CO₂ price slider there to see how carbon pricing reshuffles the merit order.",
    ),
    "Energy Balances": (
        10, None, "Course notes on Energy Balances",
        "No dedicated simulator yet — review the lecture slides on primary/final energy accounting.",
    ),
    "The Future": (
        11, None, "Course notes / class discussion",
        "Forward-looking topics without a fixed formula — review lecture slides and discussion notes.",
    ),
}


def equation(latex: str, symbols: dict[str, str] | None = None, key: str | None = None) -> None:
    """Render one display equation via st.latex(), with an optional symbol legend under it.

    st.latex() always renders exactly one formula and never touches Streamlit's
    markdown-math parser, so it can't collide with surrounding $...$ text.
    """
    st.latex(latex)
    if symbols:
        cols = st.columns(2)
        items = list(symbols.items())
        half = (len(items) + 1) // 2
        for col, chunk in zip(cols, (items[:half], items[half:])):
            with col:
                for sym, desc in chunk:
                    label = ", ".join(f"${part.strip()}$" for part in sym.split(","))
                    st.markdown(f"&nbsp;&nbsp;**{label}** — {desc}", unsafe_allow_html=True)


def study_plan(quiz_log: list[dict]) -> None:
    """Given the quiz's per-question log (topic, correct bool), render a ranked
    'study this first' list: topics with the most misses first, tied topics broken
    by the course's suggested learning order.
    """
    if not quiz_log:
        return

    miss_counts: dict[str, int] = {}
    seen_counts: dict[str, int] = {}
    for row in quiz_log:
        topic = row["topic"]
        seen_counts[topic] = seen_counts.get(topic, 0) + 1
        if not row["correct"]:
            miss_counts[topic] = miss_counts.get(topic, 0) + 1

    if not miss_counts:
        st.success("🎉 No misses this round — nothing urgent to review. Try the **Practice "
                    "Problems** page to stress-test what you know, or replay with a fresh "
                    "shuffle to keep it up.")
        return

    ranked = sorted(
        miss_counts.items(),
        key=lambda kv: (-kv[1], TOPIC_STUDY_MAP.get(kv[0], (99, None, "", ""))[0]),
    )

    st.subheader("📚 What to study first")
    st.caption(
        "Ranked by how many of these you missed, then by the order the course builds on "
        "itself — fix the earliest foundation first, since later topics lean on it."
    )
    for rank, (topic, n_wrong) in enumerate(ranked, start=1):
        priority, page_path, page_label, why = TOPIC_STUDY_MAP.get(
            topic, (99, None, "Course notes", "Review the lecture material for this topic.")
        )
        n_seen = seen_counts[topic]
        with st.container(border=True):
            st.markdown(f"**{rank}. {topic}** — missed {n_wrong}/{n_seen} question(s) this round")
            st.caption(why)
            if page_path:
                st.page_link(page_path, label=f"Go to {page_label} →")
