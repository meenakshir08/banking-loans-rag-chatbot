# Meridian Bank — Loans Policy RAG Chatbot

A Streamlit-based Retrieval-Augmented Generation (RAG) chatbot for **Banking / Loans**, powered by:
- **Embeddings:** OpenAI `text-embedding-3-small`
- **Vector Store:** FAISS (`faiss-cpu`, built in-memory and cached via `@st.cache_resource`)
- **LLM:** DeepSeek `deepseek-chat` (`temperature=0.0` for strict context grounding)

## Features
- **Hardcoded 3-page Banking Loans Policy Guide** (`loan_document.py`) covering Personal Loans, Auto Loans, Co-signer Rules, HELOANs, HELOCs, Collateral/Appraisals, Late Fees, Prepayment Penalties, Hardship Deferrals, and Loyalty Discounts.
- **Strict Grounding & Citations:** Answers only from retrieved FAISS chunks with `[Page X, Section Y]` citations and refuses out-of-scope questions.
- **Verify Grounding Sources:** Every assistant response includes an expandable source-chunk viewer with FAISS L2 distances, plus a dedicated **Source document** page with full 3-page text, keyword search, and a FAISS chunk inspector.
- **Streamlit Cloud Ready:** Reads keys seamlessly from `st.secrets`, `.env`, or optional sidebar overrides.

## Run Locally

```bash
uv venv
uv pip install -r requirements.txt
uv run streamlit run streamlit_app.py
```

Create `.streamlit/secrets.toml` (see `.streamlit/secrets.toml.example`) or a `.env` file with:
```toml
OPENAI_API_KEY = "sk-..."
DEEPSEEK_API_KEY = "sk-..."
```

## Deploy to Streamlit Community Cloud

1. Push this folder to a GitHub repository.
2. Go to [share.streamlit.io](https://share.streamlit.io/) and click **New app**.
3. Select your repository, branch, and set **Main file path** to `streamlit_app.py`.
4. Open **Advanced settings -> Secrets** and paste:
   ```toml
   OPENAI_API_KEY = "sk-..."
   DEEPSEEK_API_KEY = "sk-..."
   ```
5. Click **Deploy**.
