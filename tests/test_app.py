"""Unit and Streamlit AppTest tests for the Banking Loans RAG Chatbot."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch

import pytest
from streamlit.testing.v1 import AppTest

from loan_document import DOCUMENT_PAGES
from rag_engine import RetrievedChunk, build_chunks, format_retrieved_context

APP_PATH = Path(__file__).resolve().parent.parent / "streamlit_app.py"


def test_document_has_three_pages_and_chunks():
    assert len(DOCUMENT_PAGES) == 3
    chunks = build_chunks(chunk_size=750, chunk_overlap=120)
    assert len(chunks) >= 6
    pages_covered = {c.metadata["page"] for c in chunks}
    assert pages_covered == {1, 2, 3}
    assert all(c.metadata["chunk_id"].startswith("C") for c in chunks)


def test_format_retrieved_context_includes_page_and_chunk_id():
    sample = [
        RetrievedChunk(
            chunk_id="C03",
            page=2,
            section_title="Home Equity Loans (HELOAN), HELOC & Collateral Rules",
            content="HELOC early closure fee is $450 within 24 months.",
            score=0.25,
        )
    ]
    formatted = format_retrieved_context(sample)
    assert "[Page 2 | Chunk C03 |" in formatted
    assert "$450" in formatted


def test_chat_page_shows_warning_when_keys_missing(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("DEEPSEEK_API_KEY", raising=False)
    at = AppTest.from_file(APP_PATH, default_timeout=15).run()
    assert not at.exception
    assert at.warning
    assert "API keys required" in at.warning[0].value or "OPENAI_API_KEY" in at.warning[0].value


def test_chat_and_document_pages_with_mocked_rag(monkeypatch):
    monkeypatch.setenv("OPENAI_API_KEY", "sk-test-openai")
    monkeypatch.setenv("DEEPSEEK_API_KEY", "sk-test-deepseek")

    fake_chunks = build_chunks()
    fake_retrieved = [
        RetrievedChunk(
            chunk_id="C01",
            page=1,
            section_title="Personal Loans, Auto Loans & Eligibility Criteria",
            content="Tier C (FICO 660 to 699): 14.50% to 18.90% APR, 1.50% origination fee.",
            score=0.18,
        )
    ]

    def fake_stream(*args, **kwargs):
        return fake_retrieved, iter(["For FICO 680, Tier C applies: 14.50% to 18.90% APR [Page 1, Section 1.1]."])

    with (
        patch("config_utils.get_cached_vectorstore", return_value=(object(), fake_chunks)),
        patch("rag_engine.stream_rag_answer", side_effect=fake_stream),
    ):
        at = AppTest.from_file(APP_PATH, default_timeout=15).run()
        assert not at.exception
        assert not at.warning

        # Submit a chat question
        at.chat_input(key="loan_chat_input").set_value("What is the APR for FICO 680?").run()
        assert not at.exception
        assert any("14.50% to 18.90% APR" in m.value for m in at.markdown)
        assert at.session_state["last_retrieved_ids"] == ["C01"]

        # Switch to Source document page and verify all 3 pages + search work
        at.switch_page("app_pages/document_viewer.py").run()
        assert not at.exception
        assert len(at.metric) == 3
        assert at.metric[0].value == "3"

        at.text_input(key="doc_search_query").set_value("HELOC").run()
        assert not at.exception
        assert not at.warning
