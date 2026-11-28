"""Loan assistant chat page with FAISS retrieval and DeepSeek streaming."""

from __future__ import annotations

import streamlit as st

from config_utils import get_cached_vectorstore, resolve_api_key
from loan_document import DOCUMENT_TITLE, SUGGESTED_QUESTIONS
from rag_engine import RetrievedChunk, stream_rag_answer


def _render_sources_expander(chunks: list[dict | RetrievedChunk]) -> None:
    """Display retrieved policy chunks and page numbers so users can verify grounding."""
    if not chunks:
        return
    with st.expander(f"Verify grounding sources ({len(chunks)} chunks)", icon=":material/fact_check:"):
        for chunk in chunks:
            if isinstance(chunk, dict):
                page = chunk["page"]
                chunk_id = chunk["chunk_id"]
                section_title = chunk["section_title"]
                score = chunk["score"]
                content = chunk["content"]
            else:
                page = chunk.page
                chunk_id = chunk.chunk_id
                section_title = chunk.section_title
                score = chunk.score
                content = chunk.content

            with st.container(border=True):
                st.caption(
                    f":blue-badge[Page {page}] `{chunk_id}` · {section_title} · L2 distance: `{score:.3f}`"
                )
                st.text(content)


st.caption(
    f"Grounded strictly in **{DOCUMENT_TITLE}** (3 pages). "
    "Open **Source document** above to inspect the full text."
)

openai_key = resolve_api_key("OPENAI_API_KEY", "openai_key_override")
deepseek_key = resolve_api_key("DEEPSEEK_API_KEY", "deepseek_key_override")

if not openai_key or not deepseek_key:
    missing = []
    if not openai_key:
        missing.append("`OPENAI_API_KEY` (for `text-embedding-3-small`)")
    if not deepseek_key:
        missing.append("`DEEPSEEK_API_KEY` (for `deepseek-chat`)")
    st.warning(
        "Configure "
        + " and ".join(missing)
        + " in Streamlit Cloud Secrets, a local `.streamlit/secrets.toml` / `.env` file, "
        + "or the **API keys (session override)** panel in the sidebar.",
        title="API keys required",
        icon=":material/key:",
    )
    st.stop()

try:
    with st.spinner("Indexing 3-page banking loans guide in FAISS..."):
        vectorstore, all_chunks = get_cached_vectorstore(
            openai_api_key=openai_key,
            chunk_size=st.session_state.chunk_size,
            chunk_overlap=st.session_state.chunk_overlap,
        )
except Exception as exc:
    st.error(
        f"Could not build the FAISS index with `text-embedding-3-small`: {exc}",
        title="Embedding error",
        icon=":material/error:",
    )
    st.stop()

st.caption(f"FAISS index active: {len(all_chunks)} chunks across 3 pages.")

# Replay existing conversation
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if msg["role"] == "assistant" and msg.get("sources"):
            _render_sources_expander(msg["sources"])

prompt = st.chat_input(
    "Ask a question about Meridian Bank loans...",
    submit_mode="disable",
    key="loan_chat_input",
)

if not st.session_state.messages:
    suggestions_slot = st.empty()
    selected = suggestions_slot.pills(
        "Suggested banking questions",
        list(SUGGESTED_QUESTIONS.keys()),
        key="suggested_question_pills",
    )
    if selected and not prompt:
        prompt = SUGGESTED_QUESTIONS[selected]
    if prompt:
        suggestions_slot.empty()

if prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        try:
            with st.status(":shimmer[Searching FAISS index]", type="compact") as status:
                with st.status("Retrieving matching loan policy chunks", type="step"):
                    retrieved_chunks, token_stream = stream_rag_answer(
                        vectorstore=vectorstore,
                        question=prompt,
                        deepseek_api_key=deepseek_key,
                        k=st.session_state.top_k,
                        temperature=0.0,
                    )
                    for item in retrieved_chunks:
                        st.caption(
                            f"Page {item.page} · {item.chunk_id} ({item.section_title}) · L2 `{item.score:.3f}`"
                        )
                pages_hit = ", ".join(str(p) for p in sorted({c.page for c in retrieved_chunks}))
                status.update(
                    label=f"Grounded in {len(retrieved_chunks)} excerpts (Page {pages_hit})",
                    state="complete",
                )

            answer_text = st.write_stream(token_stream)
            if not isinstance(answer_text, str):
                answer_text = str(answer_text)

            serialized_sources = [
                {
                    "chunk_id": c.chunk_id,
                    "page": c.page,
                    "section_title": c.section_title,
                    "score": c.score,
                    "content": c.content,
                }
                for c in retrieved_chunks
            ]
            _render_sources_expander(serialized_sources)

            st.session_state.last_query = prompt
            st.session_state.last_retrieved_ids = [c.chunk_id for c in retrieved_chunks]
            st.session_state.messages.append(
                {
                    "role": "assistant",
                    "content": answer_text,
                    "sources": serialized_sources,
                }
            )
        except Exception as exc:
            st.error(
                f"Failed to generate a grounded response from `deepseek-chat`: {exc}",
                title="Generation error",
                icon=":material/error:",
            )
