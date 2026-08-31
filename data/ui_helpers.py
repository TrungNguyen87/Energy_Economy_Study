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

# topic -> (study_priority, page_path_or_None, page_label, why, guide_pdf_page)
# study_priority mirrors the "sensible order" app.py recommends for newcomers; used as a
# tie-breaker when two missed topics have the same number of wrong answers.
# guide_pdf_page is the page number of that topic's section in assets/electricity_markets_primer.pdf
# (the Beginner's Study Guide), used to deep-link the Study Guide page's PDF viewer via "#page=N".
# Ordered to match the course's actual lecture sequence (and the Study Guide's topic
# numbering 01-13), so study_priority below is just each entry's position in this dict.
TOPIC_STUDY_MAP: dict[str, tuple[int, str | None, str, str, int]] = {
    "Introduction": (
        0, "pages/0_Study_Guide.py", "Study Guide, topic 01",
        "No dedicated simulator: this is scene-setting: what electricity markets are and why they're designed the way they are.",
        2,
    ),
    "Energy Balances": (
        1, "pages/1_Energy_Balances.py", "Energy Balances",
        "Units, capacity factor and full-load hours, plus the primary/final/useful energy chain: the vocabulary every later topic assumes.",
        3,
    ),
    "Microeconomics": (
        2, "pages/2_Market_Clearing_Calculator.py", "Market Clearing Calculator",
        "Start here: supply/demand curves, surplus, and tax/subsidy incidence underpin almost everything else in the course.",
        5,
    ),
    "Electricity Markets": (
        3, "pages/1_Merit_Order_Simulator.py", "Merit Order Simulator",
        "The core mental model of the whole course: how generators stack up by cost and set the clearing price.",
        9,
    ),
    "Energy Trading": (
        4, "pages/6_Power_Trader_Game.py", "Power Trader Game",
        "Bidding strategy in a uniform-price auction: play it under pressure to make the theory stick.",
        12,
    ),
    "The Grid": (
        5, "pages/5_Congestion_Sandbox.py", "Congestion Sandbox",
        "Transmission constraints, nodal/zonal pricing, and where congestion rent comes from.",
        14,
    ),
    "Financial Management": (
        6, "pages/3_LCOE_and_Investment.py", "LCOE & Investment Calculator",
        "Present value, annuities, NPV: the toolkit behind every investment decision in the course.",
        16,
    ),
    "Investment": (
        7, "pages/3_LCOE_and_Investment.py", "LCOE & Investment Calculator",
        "How a generator decides whether to get built: LCOE, NPV and IRR, worked interactively.",
        19,
    ),
    "Renewables Support": (
        8, "pages/14_Renewables_Support.py", "Renewables Support Schemes",
        "Compare FIT, market premium, CfD and green certificates on the same generator to see how each changes both revenue and incentives.",
        21,
    ),
    "Resource Management": (
        9, "pages/8_Practice_Problems.py", "Practice Problems (#5, Hotelling's Rule)",
        "Exhaustible-resource pricing over time: why scarcity rent grows at the discount rate.",
        23,
    ),
    "Gas Markets": (
        10, "pages/16_Gas_Double_Marginalisation.py", "Gas Double Marginalisation",
        "Play the pipeline operator and see why two monopolies stacked in a supply chain are worse than one.",
        24,
    ),
    "Carbon Markets": (
        11, "pages/15_Carbon_Market_Simulator.py", "Carbon Market Simulator",
        "Set a carbon tax or run a cap-and-trade between two firms to see how each instrument prices emissions.",
        26,
    ),
    "The Future": (
        12, "pages/0_Study_Guide.py", "Study Guide, topic 13",
        "Forward-looking topics without a fixed formula: read the Study Guide's closing section, 'The road ahead'.",
        28,
    ),
}


def graded_check(
    rows: list[tuple[str, float | None, float, str]], tol_pct: float = 3.0
) -> tuple[int, int, list[str]]:
    """Render pass/fail feedback for a set of (label, student_value, correct_value, unit) rows.

    Used by the Practice Problems page to auto-grade a guided answer box against a value
    computed live from the problem's current (possibly randomised) parameters. A tolerance
    of a few percent absorbs rounding in the student's own arithmetic without being so loose
    that a wrong method still passes. Returns (n_correct, n_total, wrong_labels): labels are
    static part descriptions (e.g. "a) Q*"), stable across randomised replays, so Instructor
    Mode can aggregate "which part gets missed most" across many students' saved results.
    """
    n_correct = 0
    wrong_labels: list[str] = []
    for label, student, correct, unit in rows:
        if student is None:
            st.warning(f"◻️ **{label}**: no answer entered. (correct: {correct:.2f}{unit})")
            wrong_labels.append(label)
            continue
        tol = max(abs(correct) * tol_pct / 100, 0.05)
        if abs(student - correct) <= tol:
            n_correct += 1
            st.success(f"✅ **{label}**: {student:g}{unit} — correct.")
        else:
            st.error(f"❌ **{label}**: you said {student:g}{unit}, correct is **{correct:.2f}{unit}**.")
            wrong_labels.append(label)
    return n_correct, len(rows), wrong_labels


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
                    st.markdown(f"&nbsp;&nbsp;**{label}**: {desc}", unsafe_allow_html=True)


def _render_ranked_topics(miss_counts: dict, seen_counts: dict, unit: str) -> None:
    """Shared renderer behind study_plan() and all_time_weak_spots(): rank topics by
    misses (ties broken by the course's own topic order), and link each to its page."""
    ranked = sorted(
        miss_counts.items(),
        key=lambda kv: (-kv[1], TOPIC_STUDY_MAP.get(kv[0], (99, None, "", "", 0))[0]),
    )
    for rank, (topic, n_wrong) in enumerate(ranked, start=1):
        priority, page_path, page_label, why, _guide_page = TOPIC_STUDY_MAP.get(
            topic, (99, None, "Course notes", "Review the lecture material for this topic.", 0)
        )
        n_seen = seen_counts[topic]
        with st.container(border=True):
            st.markdown(f"**{rank}. {topic}**: missed {n_wrong}/{n_seen} {unit}")
            st.caption(why)
            if page_path:
                st.page_link(page_path, label=f"Go to {page_label} →")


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
        st.success("🎉 No misses this round: nothing urgent to review. Try the **Practice "
                    "Problems** page to stress-test what you know, or replay with a fresh "
                    "shuffle to keep it up.")
        return

    st.subheader("📚 What to study first")
    st.caption(
        "Ranked by how many of these you missed, then by the order the course builds on "
        "itself: fix the earliest foundation first, since later topics lean on it."
    )
    _render_ranked_topics(miss_counts, seen_counts, "question(s) this round")


def all_time_weak_spots(topic_misses: dict, topic_seen: dict) -> None:
    """Like study_plan(), but ranked over every quiz attempt ever played on this
    machine (persisted via data/progress_store.py), not just the current round."""
    if not topic_misses:
        return
    st.subheader("📚 Your weak spots across every quiz you've played")
    st.caption(
        "Ranked the same way as 'what to study first' above, but pooled across every "
        "attempt saved on this machine, so a topic you keep missing stays visible even "
        "after a round where you happened not to be asked about it."
    )
    _render_ranked_topics(topic_misses, topic_seen, "question(s) all-time")
