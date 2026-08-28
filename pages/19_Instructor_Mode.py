import json
from datetime import datetime, timezone

import pandas as pd
import streamlit as st

from data import progress_store
from data.ui_helpers import TOPIC_STUDY_MAP

st.set_page_config(page_title="Instructor Mode", page_icon="🧑‍🏫", layout="wide")

st.title("🧑‍🏫 Instructor Mode")

st.markdown(
    """
This app has no login and no server-side database (see the README): every student's
progress lives only in a local file on their own machine. So a "class view" here works by
**export and upload**, not a shared account: each student downloads a small results file
after working through an assignment, and an instructor uploads however many of those they
collect to see class-wide patterns, no infrastructure required on either side.
"""
)

PROBLEM_NAMES = {
    "p1": "1. Market clearing with a per-unit tax",
    "p2": "2. Merit order and the renewables effect",
    "p3": "3. LCOE and the investment decision",
    "p4": "4. Two-node congestion",
    "p5": "5. Hotelling's Rule for an exhaustible resource",
}

tab_student, tab_instructor = st.tabs(["🎓 For students", "📊 For instructors"])

with tab_student:
    st.subheader("Export your results")
    st.caption(
        "This reads whatever is already saved in your local `.streamlit/progress.json` "
        "(the same file the landing page's 'Welcome back' card uses): nothing new is "
        "computed here, it's just packaged into one small file to hand to your instructor."
    )

    name = st.text_input("Your name (however your instructor will recognise you)")
    quiz = progress_store.get("quiz", {})
    pp = progress_store.get("practice_problems", {})
    game = progress_store.get("power_trader", {})

    if not (quiz or pp or game):
        st.warning(
            "Nothing saved on this machine yet: play the Quiz Challenge, check a Practice "
            "Problem, or finish a Power Trader game round first, then come back here."
        )
    else:
        n_solved = sum(1 for v in pp.values() if v["score"][0] == v["score"][1])
        st.markdown(
            f"""
Here's what would be included:
- **Quiz Challenge**: {quiz.get('attempts', 0)} round(s) played, best score {quiz.get('best_pct', 0):.0f}%
- **Practice Problems**: {n_solved}/5 fully solved
- **Power Trader Game**: {game.get('games_played', 0)} game(s), best profit {game.get('best_profit', 0):,.0f} €
            """
        )
        export = {
            "name": name or "(no name entered)",
            "exported_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "quiz": quiz,
            "practice_problems": pp,
            "power_trader": game,
        }
        st.download_button(
            "⬇️ Download my results (.json)",
            data=json.dumps(export, indent=2),
            file_name=f"results_{(name or 'student').strip().replace(' ', '_')}.json",
            mime="application/json",
            disabled=not name,
            width="stretch",
        )
        if not name:
            st.caption("Enter your name above to enable the download.")

with tab_instructor:
    st.subheader("1. Define the assignment (optional)")
    st.caption(
        "Pick which Practice Problems count as 'the assignment' for the completion-rate "
        "and common-wrong-answers view below. Leave everything selected to just see "
        "results for all five."
    )
    assigned = st.multiselect(
        "Assigned Practice Problems", list(PROBLEM_NAMES.values()), default=list(PROBLEM_NAMES.values())
    )
    assigned_ids = [pid for pid, label in PROBLEM_NAMES.items() if label in assigned]

    st.subheader("2. Upload student result files")
    uploads = st.file_uploader(
        "One .json file per student (from the 'For students' tab above)",
        type="json", accept_multiple_files=True,
    )

    if not uploads:
        st.info("Upload one or more student result files to see the class dashboard.")
        st.stop()

    students = []
    bad_files = []
    for f in uploads:
        try:
            students.append(json.loads(f.getvalue()))
        except (json.JSONDecodeError, UnicodeDecodeError):
            bad_files.append(f.name)
    if bad_files:
        st.error(f"Couldn't read: {', '.join(bad_files)} (not valid exports from this app).")
    if not students:
        st.stop()

    st.divider()
    st.subheader(f"3. Roster ({len(students)} student(s))")

    roster_rows = []
    for s in students:
        pp_s = s.get("practice_problems", {})
        quiz_s = s.get("quiz", {})
        game_s = s.get("power_trader", {})
        n_solved = sum(1 for v in pp_s.values() if v.get("score", [0, 1])[0] == v.get("score", [0, 1])[1])
        roster_rows.append({
            "Name": s.get("name", "?"),
            "Quiz rounds": quiz_s.get("attempts", 0),
            "Quiz best %": quiz_s.get("best_pct", 0.0),
            "Problems solved": f"{n_solved}/5",
            "Trader games": game_s.get("games_played", 0),
            "Trader best profit (€)": game_s.get("best_profit", 0.0),
        })
    st.dataframe(pd.DataFrame(roster_rows), width="stretch", hide_index=True)

    st.divider()
    st.subheader("4. Assignment completion & common wrong answers")

    if not assigned_ids:
        st.info("Pick at least one problem above to see completion details.")
    else:
        comp_rows = []
        wrong_by_problem: dict[str, dict[str, int]] = {pid: {} for pid in assigned_ids}
        attempted_by_problem: dict[str, int] = {pid: 0 for pid in assigned_ids}
        solved_by_problem: dict[str, int] = {pid: 0 for pid in assigned_ids}
        for s in students:
            pp_s = s.get("practice_problems", {})
            for pid in assigned_ids:
                v = pp_s.get(pid)
                if v is None:
                    continue
                attempted_by_problem[pid] += 1
                score = v.get("score", [0, 1])
                if score[0] == score[1]:
                    solved_by_problem[pid] += 1
                for label in v.get("wrong", []):
                    wrong_by_problem[pid][label] = wrong_by_problem[pid].get(label, 0) + 1

        for pid in assigned_ids:
            comp_rows.append({
                "Problem": PROBLEM_NAMES[pid],
                "Attempted": f"{attempted_by_problem[pid]}/{len(students)}",
                "Fully solved": f"{solved_by_problem[pid]}/{len(students)}",
            })
        st.dataframe(pd.DataFrame(comp_rows), width="stretch", hide_index=True)

        st.markdown("**Most commonly missed parts**, per assigned problem (ties broken alphabetically):")
        any_wrong = False
        for pid in assigned_ids:
            counts = wrong_by_problem[pid]
            if not counts:
                continue
            any_wrong = True
            ranked = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))
            top = ", ".join(f"**{label}** ({n}/{attempted_by_problem[pid]})" for label, n in ranked[:5])
            with st.container(border=True):
                st.markdown(f"**{PROBLEM_NAMES[pid]}**")
                st.caption(top)
        if not any_wrong:
            st.success("🎉 No wrong answers recorded on the assigned problems in this batch.")

    st.divider()
    st.subheader("5. Quiz weak spots across the whole class")

    class_misses: dict[str, int] = {}
    class_seen: dict[str, int] = {}
    for s in students:
        quiz_s = s.get("quiz", {})
        for topic, n in quiz_s.get("topic_misses", {}).items():
            class_misses[topic] = class_misses.get(topic, 0) + n
        for topic, n in quiz_s.get("topic_seen", {}).items():
            class_seen[topic] = class_seen.get(topic, 0) + n

    if not class_misses:
        st.info("None of the uploaded students have played the Quiz Challenge yet.")
    else:
        ranked = sorted(
            class_misses.items(),
            key=lambda kv: (-kv[1], TOPIC_STUDY_MAP.get(kv[0], (99, None, "", "", 0))[0]),
        )
        for rank, (topic, n_wrong) in enumerate(ranked, start=1):
            priority, page_path, page_label, why, _guide_page = TOPIC_STUDY_MAP.get(
                topic, (99, None, "Course notes", "Review the lecture material for this topic.", 0)
            )
            n_seen = class_seen.get(topic, n_wrong)
            with st.container(border=True):
                st.markdown(f"**{rank}. {topic}**: missed {n_wrong}/{n_seen} question(s) across the class")
                st.caption(why)
                if page_path:
                    st.page_link(page_path, label=f"Assign: {page_label} →")

with st.expander("💡 What should I notice?"):
    st.markdown(
        """
- **This is deliberately export/upload, not live sync.** No student's data ever leaves
  their machine unless they choose to download and send the file, and nothing here
  requires either side to create an account or run a server.
- **"Common wrong answers" is part-level, not just a percentage.** Because each Practice
  Problem's answer boxes have stable labels (e.g. "a) Q*") across every randomised
  replay, the aggregation tells you *which specific part* trips up the class, not just
  that some problem's overall score was low.
- **Upload a mixed batch and change the assignment selection.** Completion counts and
  the "most commonly missed parts" list both recompute instantly, letting you check
  different subsets of an assigned problem set against the same uploaded files.
        """
    )

st.caption(
    "No data from this page is sent anywhere: uploaded files are only ever processed in "
    "this browser session's memory."
)
