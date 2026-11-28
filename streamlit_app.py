"""Entrypoint for the Meridian Bank Loans RAG Assistant Streamlit app."""

from __future__ import annotations

import streamlit as st

from config_utils import resolve_api_key
from rag_engine import CHAT_MODEL, EMBEDDING_MODEL

st.set_page_config(
    page_title="Meridian Bank Loans RAG Assistant",
    page_icon=":material/account_balance:",
    layout="wide",
)

# Initialize session state in one clear place
st.session_state.setdefault("messages", [])
st.session_state.setdefault("last_retrieved_ids", [])
st.session_state.setdefault("last_query", "")
st.session_state.setdefault("top_k", 4)
st.session_state.setdefault("chunk_size", 750)
st.session_state.setdefault("chunk_overlap", 120)
st.session_state.setdefault("openai_key_override", "")
st.session_state.setdefault("deepseek_key_override", "")

page = st.navigation(
    [
        st.Page(
            "app_pages/chat.py",
            title="Loan assistant",
            icon=":material/chat:",
            help=(
                "Ask questions about Meridian Bank's 3-page Consumer & Retail Loans Guide. "
                "Answers are strictly grounded in FAISS-retrieved excerpts."
            ),
        ),
        st.Page(
            "app_pages/document_viewer.py",
            title="Source document",
            icon=":material/menu_book:",
            help=(
                "Read the complete 3-page banking loans policy document, search keywords, "
                "and inspect the FAISS chunks used for grounding."
            ),
        ),
    ],
    position="top",
)

with st.sidebar:
    st.markdown("**Domain:** :blue-badge[Banking] :green-badge[Loans]")
    st.caption(f"Embeddings: `{EMBEDDING_MODEL}` · LLM: `{CHAT_MODEL}` · Vector DB: `FAISS`")

    openai_key = resolve_api_key("OPENAI_API_KEY", "openai_key_override")
    deepseek_key = resolve_api_key("DEEPSEEK_API_KEY", "deepseek_key_override")

    with st.container(horizontal=True):
        if openai_key:
            st.badge("OpenAI ready", icon=":material/check_circle:", color="green")
        else:
            st.badge("OpenAI missing", icon=":material/error:", color="red")

        if deepseek_key:
            st.badge("DeepSeek ready", icon=":material/check_circle:", color="green")
        else:
            st.badge("DeepSeek missing", icon=":material/error:", color="red")

    st.slider(
        "Retrieved chunks (top-k)",
        min_value=2,
        max_value=6,
        key="top_k",
        help="Number of FAISS chunks sent to DeepSeek as grounding context.",
    )
    st.caption("Temperature is locked to `0.0` for strict policy grounding.")

    with st.expander("API keys (session override)", icon=":material/key:"):
        st.text_input(
            "OpenAI API key",
            type="password",
            key="openai_key_override",
            placeholder="sk-...",
            help="Optional override if OPENAI_API_KEY is not set in secrets or .env.",
        )
        st.text_input(
            "DeepSeek API key",
            type="password",
            key="deepseek_key_override",
            placeholder="sk-...",
            help="Optional override if DEEPSEEK_API_KEY is not set in secrets or .env.",
        )

    if st.button(
        "Clear chat history",
        icon=":material/delete_sweep:",
        width="stretch",
        disabled=not st.session_state.messages,
        key="clear_chat_btn",
    ):
        st.session_state.messages = []
        st.session_state.last_retrieved_ids = []
        st.session_state.last_query = ""
        st.rerun()

st.title(page.title, icon=page.icon)
page.run()
