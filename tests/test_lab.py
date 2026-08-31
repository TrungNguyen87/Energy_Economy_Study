"""Regression tests for the Electricity Markets Lab.

Two kinds of test live here:

1. **Smoke tests**: every page renders without raising. Cheap, and catches the class of
   breakage (a renamed helper, a Streamlit API deprecation) that is otherwise only found
   by clicking through 22 pages by hand.
2. **Numeric regression tests**: each page that reproduces a worked example from the
   course has that example's answer pinned here. Every "verified against the lecture"
   claim in `CHANGELOG.md` was, until now, a one-off manual check that nothing stopped a
   later refactor from silently invalidating. These tests are what make those claims hold
   over time.

Run with ``pytest`` (see `requirements-dev.txt`). Pages are exercised through Streamlit's
own ``AppTest`` harness, always entered via ``app.py`` and ``switch_page``: run standalone,
a page's ``st.page_link`` calls raise, because AppTest only knows about the page registry
when it starts from the app's entrypoint.
"""

import glob
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parent.parent
PAGES = sorted(p.replace("\\", "/") for p in glob.glob("pages/*.py", root_dir=ROOT))
TIMEOUT = 200


def run_page(page: str) -> AppTest:
    """Start the app and switch to `page`, the way a real user reaches it."""
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=TIMEOUT).run()
    assert not at.exception, [e.value for e in at.exception]
    at.switch_page(page).run()
    return at


def texts(at: AppTest) -> str:
    """Every bit of rendered text on the page, flattened, for substring assertions."""
    parts = []
    for group in (at.markdown, at.caption, at.latex, at.success, at.info, at.warning, at.error):
        parts.extend(str(el.value) for el in group)
    parts.extend(f"{m.label} {m.value} {m.delta}" for m in at.metric)
    parts.extend(str(el.value) for el in at.get("text"))
    return "\n".join(parts)


# ---------------------------------------------------------------------------- smoke tests

def test_app_entrypoint_renders():
    at = AppTest.from_file(str(ROOT / "app.py"), default_timeout=TIMEOUT).run()
    assert not at.exception, [e.value for e in at.exception]


@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders(page):
    at = run_page(page)
    assert not at.exception, [e.value for e in at.exception]


def test_every_page_link_target_exists():
    """A page_link to a path that doesn't exist raises at runtime, and a page renamed
    without updating its inbound links is the easiest way to cause that."""
    missing = []
    for src in [ROOT / "app.py", *(ROOT / "pages").glob("*.py"), ROOT / "data" / "ui_helpers.py"]:
        for target in re.findall(r'"(pages/[^"]+\.py)"', src.read_text(encoding="utf-8")):
            if not (ROOT / target).exists():
                missing.append(f"{src.name} -> {target}")
    assert not missing, f"page_link targets that don't exist: {missing}"


# ------------------------------------------------------- worked examples from the course

def test_congestion_reproduces_lecture_9_numbers():
    """Lecture 9's two-node example: separate markets at 15 and 43 €/MWh, a single market
    clearing at ≈24.33 €/MWh, and 6400 €/h of congestion rent at K = 400 MW."""
    body = texts(run_page("pages/5_Congestion_Sandbox.py"))
    assert "P₁ = 15.00 €/MWh" in body
    assert "P₂ = 43.00 €/MWh" in body
    assert "P₁ = 24.33 €/MWh" in body
    assert "Congestion rent = 6400 €/h" in body


def test_congestion_self_check_grades_the_derated_case():
    """Halving K to 200 MW: Q₁ = 700, P₁ = 17, P₂ = 39, rent = 4400 €/h."""
    at = run_page("pages/5_Congestion_Sandbox.py")
    at.number_input(key="cong_p1").set_value(17.0)
    at.number_input(key="cong_p2").set_value(39.0)
    at.number_input(key="cong_f").set_value(200.0)
    at.number_input(key="cong_rent").set_value(4400.0)
    at.radio(key="cong_binding").set_value("Yes")
    at.button(key="cong_check").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    assert any("5/5 correct" in s.value for s in at.success)


def test_shadow_prices_reproduce_the_pyomo_notebook():
    """The course's Exercises_2 notebook: q₁ = 300, q₂ = 700, profit = €14,500, λ = €13/MWh,
    μ₁ = €5/MWh, μ₂ = 0. The page defaults to that exact 2-generator fleet."""
    body = texts(run_page("pages/9_Transmission_Shadow_Prices.py"))
    assert "€14,500" in body
    assert "λ = €13.00/MWh" in body


def test_ptdf_matches_the_fias_exercise_sheet():
    """The FIAS 3rd Exercise Sheet's own PTDF answer, for its own 3-node network."""
    body = texts(run_page("pages/18_PTDF_Network_Trainer.py"))
    assert "Matches the exercise's own answer exactly" in body


def test_lcoe_stress_test_grades_correctly():
    """Defaults (100 kW, 800 €/kW, 20 €/kW/a, 1000 FLH, 5%, 20 a, 90 €/MWh) stressed by
    −30% full-load hours and +2 points of hurdle rate: Q = 70 MWh/a, PVF ≈ 10.594,
    LCOE ≈ 136.45 €/MWh, NPV ≈ −34,446 €, so the project no longer clears the bar."""
    at = run_page("pages/3_LCOE_and_Investment.py")
    at.number_input(key="lcoe_q").set_value(70.0)
    at.number_input(key="lcoe_pvf").set_value(10.594)
    at.number_input(key="lcoe_lcoe").set_value(136.45)
    at.number_input(key="lcoe_npv").set_value(-34446.0)
    at.radio(key="lcoe_verdict").set_value("No")
    at.button(key="lcoe_check").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    assert any("5/5 correct" in s.value for s in at.success)


# --------------------------------------------------------------------- energy balances

def test_energy_balances_defaults():
    """100 MW at 219 GWh/a is CF = 25% and 2190 FLH; a 40%/75% chain is 30% overall; a
    COP 3.5 heat pump on a 45%-efficient grid beats a 90% boiler (break-even COP = 2.0);
    and 250 TWh of renewables is 8.5% of primary energy under the physical-content
    convention against 19.7% under partial substitution."""
    at = run_page("pages/1_Energy_Balances.py")
    metrics = {m.label: m.value for m in at.metric}
    assert metrics["Capacity factor"] == "25.0 %"
    assert metrics["Full-load hours"] == "2,190 h/a"
    assert metrics["Overall efficiency"] == "30.0 %"
    assert metrics["Break-even COP"] == "2.00"
    assert metrics["Renewable share, method A"] == "8.5 %"
    assert metrics["Renewable share, method B"] == "19.7 %"


def test_energy_balances_self_check_grades_correctly():
    at = run_page("pages/1_Energy_Balances.py")
    at.number_input(key="eb_flh").set_value(2190.0)
    at.number_input(key="eb_cf").set_value(25.0)
    at.number_input(key="eb_tj").set_value(788.4)      # 219 GWh in TJ
    at.number_input(key="eb_back").set_value(3.33)     # 1 / (0.40 × 0.75)
    at.number_input(key="eb_share").set_value(8.5)
    at.button(key="eb_check").click().run()
    assert not at.exception, [e.value for e in at.exception]
    assert not at.error, [e.value for e in at.error]
    assert len([s for s in at.success if "correct." in s.value]) == 5


def test_energy_balances_unit_converter():
    """1 TWh = 3.6 PJ = 1,000,000 MWh, and sustained over a year is 114.2 MW."""
    body = texts(run_page("pages/1_Energy_Balances.py"))
    assert "**3.6** PJ" in body
    assert "**1,000,000** MWh" in body
    assert "114.2 MW" in body


# ------------------------------------------------------------------- data-layer contracts

def test_quiz_bank_is_well_formed():
    from data.quiz_questions import QUESTIONS
    from data.ui_helpers import TOPIC_STUDY_MAP

    assert len(QUESTIONS) >= 66
    seen = set()
    for q in QUESTIONS:
        assert len(q["options"]) == 4, q["q"]
        assert 0 <= q["answer"] < 4, q["q"]
        assert q["explain"].strip(), q["q"]
        assert q["topic"] in TOPIC_STUDY_MAP, f"{q['topic']} has no entry in TOPIC_STUDY_MAP"
        assert q["q"] not in seen, f"duplicate question: {q['q']}"
        seen.add(q["q"])


def test_every_topic_has_somewhere_to_send_a_student():
    """Quiz remediation dead-ends were a real bug once: a missed topic pointing at lecture
    slides this project never shipped. Every topic must resolve to a page that exists."""
    from data.ui_helpers import TOPIC_STUDY_MAP

    for topic, (priority, path, label, why, guide_page) in TOPIC_STUDY_MAP.items():
        assert path and (ROOT / path).exists(), f"{topic} points at a missing page: {path}"
        assert label and why, topic
        assert guide_page > 0, topic
    priorities = [v[0] for v in TOPIC_STUDY_MAP.values()]
    assert priorities == sorted(priorities) == list(range(len(priorities))), (
        "study_priority must stay in the course's own lecture order: it is the tie-breaker "
        "for the quiz's 'what to study first' ranking."
    )


def test_graded_check_tolerance_and_wrong_labels():
    from data.ui_helpers import graded_check

    n_ok, n_tot, wrong = graded_check([
        ("a", 100.0, 100.0, ""),        # exact
        ("b", 102.0, 100.0, ""),        # inside the 3% tolerance
        ("c", 110.0, 100.0, ""),        # outside it
        ("d", None, 100.0, ""),         # unanswered counts as wrong, not as a crash
    ])
    assert (n_ok, n_tot) == (2, 4)
    assert wrong == ["c", "d"]


def test_progress_store_round_trips(tmp_path, monkeypatch):
    from data import progress_store

    monkeypatch.setattr(progress_store, "PROGRESS_PATH", tmp_path / "progress.json")
    assert progress_store.load() == {}                       # nothing saved yet
    progress_store.set_key("quiz", {"attempts": 2})
    progress_store.set_key("power_trader", {"games_played": 1})
    assert progress_store.get("quiz") == {"attempts": 2}
    assert progress_store.load()["power_trader"] == {"games_played": 1}
    progress_store.reset()
    assert progress_store.load() == {}


def test_corrupt_progress_file_does_not_crash_the_app(tmp_path, monkeypatch):
    from data import progress_store

    path = tmp_path / "progress.json"
    path.write_text("{not json", encoding="utf-8")
    monkeypatch.setattr(progress_store, "PROGRESS_PATH", path)
    assert progress_store.load() == {}
