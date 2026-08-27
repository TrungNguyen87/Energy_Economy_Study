from pathlib import Path

import pypdfium2 as pdfium
import streamlit as st

from data.ui_helpers import TOPIC_STUDY_MAP

st.set_page_config(page_title="Study Guide", page_icon="📖", layout="wide")

st.title("📖 Beginner's Study Guide")

st.markdown(
    """
**How electricity gets priced, from first principles to carbon markets.** Thirteen ideas,
in the order they build on each other, for anyone starting an energy economics course with
no assumed background beyond high-school algebra. This is the companion to every
simulator in this app: read the idea here, then go break it on the matching page.
"""
)

PDF_PATH = Path(__file__).resolve().parent.parent / "assets" / "electricity_markets_primer.pdf"

# Guide's own 13 topics, in order, mapped to the quiz/simulator topic keys in TOPIC_STUDY_MAP
# so this page and the Quiz Challenge's remediation stay driven by one source of truth.
GUIDE_TOPICS = [
    (1, "Why electricity markets exist", "Introduction"),
    (2, "Energy balances", "Energy Balances"),
    (3, "Microeconomics toolkit", "Microeconomics"),
    (4, "Electricity market structure", "Electricity Markets"),
    (5, "Energy trading", "Energy Trading"),
    (6, "The grid & congestion", "The Grid"),
    (7, "Financial management", "Financial Management"),
    (8, "Investment & resource adequacy", "Investment"),
    (9, "Renewables support schemes", "Renewables Support"),
    (10, "Resource economics", "Resource Management"),
    (11, "Gas markets", "Gas Markets"),
    (12, "Carbon markets", "Carbon Markets"),
    (13, "The road ahead", "The Future"),
]

if not PDF_PATH.exists():
    st.error(
        f"Couldn't find the guide at `{PDF_PATH}`. Expected "
        "`assets/electricity_markets_primer.pdf` in the repo."
    )
    st.stop()


@st.cache_resource(show_spinner=False)
def load_pdf(path_str: str) -> pdfium.PdfDocument:
    return pdfium.PdfDocument(path_str)


@st.cache_data(show_spinner=False)
def render_page(path_str: str, page_num: int, scale: float = 2.3):
    doc = load_pdf(path_str)
    bitmap = doc[page_num - 1].render(scale=scale)
    return bitmap.to_pil()


pdf = load_pdf(str(PDF_PATH))
n_pages = len(pdf)

if "guide_page_num" not in st.session_state:
    st.session_state.guide_page_num = 1


def go_to_page(n: int) -> None:
    st.session_state.guide_page_num = max(1, min(n_pages, n))


def on_topic_change() -> None:
    label = st.session_state.guide_topic_select
    _, _, topic_key = GUIDE_TOPICS[labels.index(label)]
    go_to_page(TOPIC_STUDY_MAP[topic_key][4])


def on_slider_change() -> None:
    go_to_page(st.session_state.guide_slider)


labels = [f"{n:02d} · {title}" for n, title, _ in GUIDE_TOPICS]

nav1, nav2 = st.columns([2, 1])
with nav1:
    st.selectbox(
        "Jump to a topic", labels, index=0, key="guide_topic_select", on_change=on_topic_change
    )
with nav2:
    st.download_button(
        "⬇️ Download the PDF",
        data=PDF_PATH.read_bytes(),
        file_name="electricity_markets_primer.pdf",
        mime="application/pdf",
        use_container_width=True,
    )

p1, p2, p3 = st.columns([1, 4, 1])
with p1:
    st.button("← Previous", on_click=go_to_page, args=(st.session_state.guide_page_num - 1,),
               disabled=st.session_state.guide_page_num <= 1, use_container_width=True)
with p2:
    st.slider(
        f"Page {st.session_state.guide_page_num} of {n_pages}", 1, n_pages,
        value=st.session_state.guide_page_num, key="guide_slider",
        on_change=on_slider_change, label_visibility="visible",
    )
with p3:
    st.button("Next →", on_click=go_to_page, args=(st.session_state.guide_page_num + 1,),
               disabled=st.session_state.guide_page_num >= n_pages, use_container_width=True)

st.image(
    render_page(str(PDF_PATH), st.session_state.guide_page_num),
    use_container_width=True,
)

st.divider()
st.subheader("Where to practice each idea")
st.caption(
    "Every topic in the guide maps to a page in this app. Read the section above, then "
    "click through and break it."
)

cols = st.columns(3)
for i, (n, title, topic_key) in enumerate(GUIDE_TOPICS):
    priority, page_path, page_label, why, guide_pg = TOPIC_STUDY_MAP[topic_key]
    with cols[i % 3]:
        with st.container(border=True):
            st.markdown(f"**{n:02d} · {title}**")
            st.caption(why)
            if page_path and page_path != "pages/0_Study_Guide.py":
                st.page_link(page_path, label=f"Try: {page_label} →")
            else:
                st.button(
                    f"Read page {guide_pg}", key=f"jump_{n}",
                    on_click=go_to_page, args=(guide_pg,),
                )
