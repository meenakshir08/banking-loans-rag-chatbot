"""FAISS + OpenAI Embeddings + DeepSeek Chat RAG engine for Banking Loans."""

from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Iterator

os.environ.setdefault("KMP_DUPLICATE_LIB_OK", "TRUE")

from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from loan_document import DOCUMENT_PAGES, DOCUMENT_SOURCE

EMBEDDING_MODEL = "text-embedding-3-small"
CHAT_MODEL = "deepseek-chat"

STRICT_RAG_SYSTEM_PROMPT = """You are Meridian Bank's Consumer & Retail Loans Policy Assistant.
Your job is to answer user questions strictly and exclusively from the retrieved policy excerpts below.

GROUNDING RULES:
1. Use ONLY facts, numbers, thresholds, formulas, and rules explicitly present in the provided CONTEXT EXCERPTS.
2. Do NOT use external banking knowledge, assumptions, or unstated policies—even if you know how banking usually works.
3. Always cite the exact page number(s) and section(s) from the excerpts (e.g., [Page 1, Section 1.1]).
4. If the user asks for a comparison or simple calculation directly derivable from numbers in the excerpts (such as late fee = max(5% of installment, $25) capped at $75), show the calculation briefly using those exact rules.
5. If the answer or part of the answer is NOT present in the excerpts, explicitly state what is missing using:
   "I cannot find this in the Meridian Bank Loans Policy Guide."
   Do not guess or extrapolate."""

STRICT_RAG_USER_PROMPT = """CONTEXT EXCERPTS FROM THE MERIDIAN BANK LOANS POLICY GUIDE:
{context}

USER QUESTION:
{question}

Provide a clear, well-structured answer grounded strictly in the excerpts above with page citations."""


@dataclass(frozen=True)
class RetrievedChunk:
    """A retrieved chunk along with its FAISS L2 distance score."""

    chunk_id: str
    page: int
    section_title: str
    content: str
    score: float


def build_chunks(chunk_size: int = 750, chunk_overlap: int = 120) -> list[Document]:
    """Split the hardcoded 3-page banking document into metadata-rich chunks."""
    base_docs = [
        Document(
            page_content=page.content,
            metadata={
                "source": DOCUMENT_SOURCE,
                "page": page.page_number,
                "section_title": page.title,
            },
        )
        for page in DOCUMENT_PAGES
    ]
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
    )
    chunks = splitter.split_documents(base_docs)
    for idx, chunk in enumerate(chunks, start=1):
        chunk.metadata["chunk_id"] = f"C{idx:02d}"
    return chunks


def build_vectorstore(
    openai_api_key: str,
    chunk_size: int = 750,
    chunk_overlap: int = 120,
) -> tuple[FAISS, list[Document]]:
    """Embed chunks using OpenAI text-embedding-3-small and index them in FAISS."""
    if not openai_api_key.strip():
        raise ValueError("OPENAI_API_KEY is required to build the FAISS embeddings index.")

    chunks = build_chunks(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    embeddings = OpenAIEmbeddings(
        model=EMBEDDING_MODEL,
        api_key=openai_api_key.strip(),
    )
    vectorstore = FAISS.from_documents(chunks, embeddings)
    return vectorstore, chunks


def retrieve_chunks(
    vectorstore: FAISS,
    query: str,
    k: int = 4,
) -> list[RetrievedChunk]:
    """Search the FAISS index and return the top-k chunks with similarity scores."""
    results = vectorstore.similarity_search_with_score(query, k=k)
    retrieved: list[RetrievedChunk] = []
    for doc, score in results:
        retrieved.append(
            RetrievedChunk(
                chunk_id=str(doc.metadata.get("chunk_id", "?")),
                page=int(doc.metadata.get("page", 0)),
                section_title=str(doc.metadata.get("section_title", "")),
                content=doc.page_content,
                score=float(score),
            )
        )
    return retrieved


def format_retrieved_context(chunks: list[RetrievedChunk]) -> str:
    """Format retrieved chunks into clearly labeled context blocks for the prompt."""
    blocks = []
    for item in chunks:
        blocks.append(
            f"[Page {item.page} | Chunk {item.chunk_id} | {item.section_title}]\n{item.content}"
        )
    return "\n\n---\n\n".join(blocks)


def create_chat_model(deepseek_api_key: str, temperature: float = 0.0, max_tokens: int = 700) -> ChatDeepSeek:
    """Instantiate the DeepSeek chat model."""
    if not deepseek_api_key.strip():
        raise ValueError("DEEPSEEK_API_KEY is required to run deepseek-chat.")
    return ChatDeepSeek(
        model=CHAT_MODEL,
        temperature=temperature,
        max_tokens=max_tokens,
        api_key=deepseek_api_key.strip(),
    )


def build_messages(question: str, chunks: list[RetrievedChunk]):
    """Build prompt messages from retrieved chunks and user question."""
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", STRICT_RAG_SYSTEM_PROMPT),
            ("human", STRICT_RAG_USER_PROMPT),
        ]
    )
    return prompt.format_messages(
        context=format_retrieved_context(chunks),
        question=question,
    )


def stream_rag_answer(
    vectorstore: FAISS,
    question: str,
    deepseek_api_key: str,
    k: int = 4,
    temperature: float = 0.0,
) -> tuple[list[RetrievedChunk], Iterator[str]]:
    """Retrieve context from FAISS and return (retrieved_chunks, token_stream)."""
    chunks = retrieve_chunks(vectorstore, question, k=k)
    model = create_chat_model(deepseek_api_key=deepseek_api_key, temperature=temperature)
    messages = build_messages(question=question, chunks=chunks)

    def _token_generator() -> Iterator[str]:
        for chunk in model.stream(messages):
            text = chunk.content if isinstance(chunk.content, str) else ""
            if text:
                yield text

    return chunks, _token_generator()


def invoke_rag_answer(
    vectorstore: FAISS,
    question: str,
    deepseek_api_key: str,
    k: int = 4,
    temperature: float = 0.0,
) -> tuple[list[RetrievedChunk], str]:
    """Non-streaming helper useful for tests and programmatic invocation."""
    chunks = retrieve_chunks(vectorstore, question, k=k)
    model = create_chat_model(deepseek_api_key=deepseek_api_key, temperature=temperature)
    messages = build_messages(question=question, chunks=chunks)
    response = model.invoke(messages)
    content = response.content if isinstance(response.content, str) else str(response.content)
    return chunks, content.strip()
