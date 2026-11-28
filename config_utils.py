"""Configuration, secrets resolution, and cached resource helpers."""

from __future__ import annotations

import hashlib
import os

import streamlit as st
from dotenv import load_dotenv

from rag_engine import build_vectorstore

load_dotenv(override=False)


def resolve_api_key(env_name: str, session_override_key: str) -> str:
    """Resolve an API key from session override, Streamlit secrets, or environment."""
    override = str(st.session_state.get(session_override_key, "")).strip()
    if override:
        return override

    try:
        secret_val = st.secrets.get(env_name, "")
        if isinstance(secret_val, str) and secret_val.strip():
            return secret_val.strip()
    except Exception:
        pass

    return os.getenv(env_name, "").strip()


def _key_fingerprint(api_key: str) -> str:
    """Short non-reversible hash so raw keys are not used directly as cache keys."""
    return hashlib.sha256(api_key.encode("utf-8")).hexdigest()[:16]


@st.cache_resource(max_entries=4, show_spinner=False)
def _cached_vectorstore(key_hash: str, openai_api_key: str, chunk_size: int, chunk_overlap: int):
    """Build and cache the FAISS vector store in memory."""
    _ = key_hash  # explicit cache partition
    return build_vectorstore(
        openai_api_key=openai_api_key,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )


def get_cached_vectorstore(openai_api_key: str, chunk_size: int, chunk_overlap: int):
    """Return cached (FAISS vectorstore, chunks) for the active OpenAI key and chunk config."""
    return _cached_vectorstore(
        key_hash=_key_fingerprint(openai_api_key),
        openai_api_key=openai_api_key,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
