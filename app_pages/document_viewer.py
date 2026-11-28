"""Source document & FAISS chunk inspector page for grounding verification."""

from __future__ import annotations

import pandas as pd
import streamlit as st

from loan_document import DOCUMENT_PAGES, DOCUMENT_SOURCE, DOCUMENT_TITLE, DOCUMENT_VERSION, get_full_document_text
from rag_engine import CHAT_MODEL, EMBEDDING_MODEL, build_chunks

st.caption(
    f"Inspect the complete hardcoded source text of **{DOCUMENT_TITLE}** (`{DOCUMENT_SOURCE}`, "
    f"version {DOCUMENT_VERSION}) to verify every chatbot answer."
)

chunks = build_chunks(
    chunk_size=st.session_state.chunk_size,
    chunk_overlap=st.session_state.chunk_overlap,
)

col1, col2, col3 = st.columns(3)
col1.metric("Document pages", str(len(DOCUMENT_PAGES)), border=True, height="stretch")
col2.metric("FAISS chunks", str(len(chunks)), border=True, height="stretch")
col3.metric("Model stack", f"{EMBEDDING_MODEL} + {CHAT_MODEL}", border=True, height="stretch")

with st.container(horizontal=True, vertical_alignment="bottom"):
    search_query = st.text_input(
        "Search inside document",
        type="search",
        key="doc_search_query",
        placeholder="Filter paragraphs by keyword (e.g., HELOC, 680, prepayment, deferral)...",
    )
    page_filter = st.segmented_control(
        "Pages",
        options=["All pages", "Page 1", "Page 2", "Page 3"],
        default="All pages",
        key="doc_page_filter",
    )
    st.download_button(
        "Download guide (.txt)",
        data=get_full_document_text().strip(),
        file_name="Meridian_Bank_Loans_Guide_2026.txt",
        mime="text/plain",
        icon=":material/download:",
        key="download_doc_btn",
    )

selected_page_num: int | None = None
if page_filter and page_filter != "All pages":
    selected_page_num = int(page_filter.split()[-1])

query_lower = search_query.strip().lower()
visible_pages = [
    page for page in DOCUMENT_PAGES if selected_page_num is None or page.page_number == selected_page_num
]

matches_found = 0
for page in visible_pages:
    if query_lower and query_lower not in page.content.lower():
        continue
    matches_found += 1
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.subheader(f"Page {page.page_number}: {page.title}")
            st.badge(f"{len(page.content.split())} words", color="blue")

        if query_lower:
            matching_lines = [
                line for line in page.content.splitlines() if query_lower in line.lower()
            ]
            st.caption(f"{len(matching_lines)} matching line(s) for `{search_query.strip()}`:")
            st.code("\n".join(matching_lines), language=None)
            with st.expander("Show full page text"):
                st.text(page.content)
        else:
            st.text(page.content)

if query_lower and matches_found == 0:
    st.warning(
        f"No text matching `{search_query.strip()}` was found in the selected page(s). "
        "Any answer claiming this policy exists would be ungrounded.",
        icon=":material/search_off:",
    )

chunk_inspector = st.expander(
    "Inspect FAISS chunks & last retrieval highlights",
    icon=":material/view_list:",
    on_change="rerun",
)
if chunk_inspector.open:
    with chunk_inspector:
        last_ids = set(st.session_state.get("last_retrieved_ids", []))
        if st.session_state.get("last_query"):
            st.caption(
                f"Highlighting chunks retrieved for last question: **{st.session_state.last_query}**"
            )

        rows = [
            {
                "Chunk ID": c.metadata["chunk_id"],
                "Page": c.metadata["page"],
                "Section": c.metadata["section_title"],
                "Characters": len(c.page_content),
                "Retrieved Last Query": c.metadata["chunk_id"] in last_ids,
                "Preview": c.page_content[:120].replace("\n", " ") + "...",
            }
            for c in chunks
        ]
        st.dataframe(
            pd.DataFrame(rows),
            hide_index=True,
            alt="Table of FAISS text chunks across pages 1 to 3 with character counts and retrieval flags",
        )

        for c in chunks:
            cid = c.metadata["chunk_id"]
            is_hit = cid in last_ids
            label = f"{cid} · Page {c.metadata['page']} ({len(c.page_content)} chars)"
            if is_hit:
                label += " · RETRIEVED"
            with st.container(border=True):
                st.caption(label)
                st.text(c.page_content)
