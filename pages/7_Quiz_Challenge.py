import random

import streamlit as st

from data.quiz_questions import QUESTIONS
from data.ui_helpers import TOPIC_STUDY_MAP, study_plan

st.set_page_config(page_title="Quiz Challenge", page_icon="❓", layout="wide")

st.title("❓ Quiz Challenge")

st.markdown(
    f"""
**{len(QUESTIONS)} exam-style questions** pulled straight from the course: introduction,
energy balances, microeconomics, electricity markets, energy trading, financial management,
investment, renewables support, the grid, resource management, gas markets, carbon markets,
and the future of the energy system. Shuffled every playthrough, with instant explanations
and a streak counter.
"""
)

N_QUESTIONS_PER_ROUND = 15


def init_quiz():
    order = list(range(len(QUESTIONS)))
    random.shuffle(order)
    st.session_state.quiz_order = order[:N_QUESTIONS_PER_ROUND]
    st.session_state.quiz_idx = 0
    st.session_state.quiz_score = 0
    st.session_state.quiz_streak = 0
    st.session_state.quiz_best_streak = 0
    st.session_state.quiz_answered = False
    st.session_state.quiz_selected = None
    st.session_state.quiz_log = []


if "quiz_order" not in st.session_state:
    init_quiz()

with st.sidebar:
    st.subheader("Quiz")
    st.write(f"Question **{min(st.session_state.quiz_idx + 1, N_QUESTIONS_PER_ROUND)} / {N_QUESTIONS_PER_ROUND}**")
    st.write(f"Score: **{st.session_state.quiz_score} / {N_QUESTIONS_PER_ROUND}**")
    st.write(f"🔥 Current streak: **{st.session_state.quiz_streak}**")
    st.write(f"🏅 Best streak: **{st.session_state.quiz_best_streak}**")
    if st.button("🔄 Restart quiz"):
        init_quiz()
        st.rerun()

# ---------------------------------------------------------------- end screen
if st.session_state.quiz_idx >= N_QUESTIONS_PER_ROUND:
    st.balloons()
    st.header("🏁 Quiz complete!")
    pct = 100 * st.session_state.quiz_score / N_QUESTIONS_PER_ROUND
    st.metric("Final score", f"{st.session_state.quiz_score} / {N_QUESTIONS_PER_ROUND}", f"{pct:.0f}%")
    st.metric("Best streak", st.session_state.quiz_best_streak)

    if pct >= 90:
        st.success("🏆 **Outstanding**: that's exam-ready mastery.")
    elif pct >= 70:
        st.info("🥈 **Solid grasp**: a bit more review and you'll be in top shape.")
    elif pct >= 50:
        st.warning("📚 **Getting there**: revisit the topics you missed below.")
    else:
        st.error("🔁 **Keep studying**: work through the study guide and try again.")

    st.divider()
    study_plan(st.session_state.quiz_log)

    st.divider()
    st.subheader("Review")
    for row in st.session_state.quiz_log:
        icon = "✅" if row["correct"] else "❌"
        with st.expander(f"{icon} [{row['topic']}] {row['q']}"):
            st.write(f"Your answer: {row['chosen']}")
            if not row["correct"]:
                st.write(f"Correct answer: {row['correct_text']}")
            st.caption(row["explain"])

    if st.button("🔄 Play again", type="primary"):
        init_quiz()
        st.rerun()
    st.stop()

# ---------------------------------------------------------------- active question
qi = st.session_state.quiz_order[st.session_state.quiz_idx]
question = QUESTIONS[qi]

st.caption(f"Topic: {question['topic']}")
st.subheader(question["q"])

if not st.session_state.quiz_answered:
    choice = st.radio(
        "Choose an answer:",
        options=list(range(len(question["options"]))),
        format_func=lambda i: question["options"][i],
        key=f"quiz_radio_{st.session_state.quiz_idx}",
        index=None,
    )
    if st.button("✅ Submit answer", type="primary", disabled=choice is None):
        st.session_state.quiz_selected = choice
        st.session_state.quiz_answered = True
        correct = choice == question["answer"]
        if correct:
            st.session_state.quiz_score += 1
            st.session_state.quiz_streak += 1
            st.session_state.quiz_best_streak = max(
                st.session_state.quiz_best_streak, st.session_state.quiz_streak
            )
        else:
            st.session_state.quiz_streak = 0
        st.session_state.quiz_log.append(
            dict(
                topic=question["topic"],
                q=question["q"],
                chosen=question["options"][choice],
                correct=correct,
                correct_text=question["options"][question["answer"]],
                explain=question["explain"],
            )
        )
        st.rerun()
else:
    chosen = st.session_state.quiz_selected
    correct_idx = question["answer"]
    for i, opt in enumerate(question["options"]):
        if i == correct_idx:
            st.success(f"✅ {opt}")
        elif i == chosen:
            st.error(f"❌ {opt}  ← your answer")
        else:
            st.write(f"◻️ {opt}")

    if chosen == correct_idx:
        st.success(f"Correct! 🔥 Streak: {st.session_state.quiz_streak}")
    else:
        st.error("Not quite.")

    st.info(f"💡 {question['explain']}")

    if chosen != correct_idx:
        _, page_path, page_label, _, _guide_page = TOPIC_STUDY_MAP.get(
            question["topic"], (99, None, "Course notes", "", 0)
        )
        if page_path:
            st.page_link(page_path, label=f"↪ Shaky on {question['topic']}? Try {page_label}")

    if st.button("➡️ Next question", type="primary"):
        st.session_state.quiz_idx += 1
        st.session_state.quiz_answered = False
        st.session_state.quiz_selected = None
        st.rerun()
