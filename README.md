# Cost-Aware AI Agent Gateway

This project is a production-ready prototype for an AI Agent Gateway designed to optimize costs by intercepting agent queries before they reach expensive LLM APIs.

It is built to demonstrate core concepts of **AI Economics** and **Production Agent Infrastructure**, designed specifically to run on Hugging Face Spaces (free CPU tier).

## Core Features

1. **Semantic Cache Layer:** Catches semantically identical/similar queries using lightweight sentence embeddings (`all-MiniLM-L6-v2`) and returns cached responses, saving 100% of LLM compute for hits.
2. **Cost Router:** A heuristic-based router that analyzes query complexity. Simple queries are handled by a local, fast model (`Qwen3.5-0.5B-Instruct`), while complex queries are routed (stubbed) to premium models like GPT-4.
3. **Gateway Metrics:** Real-time dashboard showing cache hit rate and total estimated dollar savings.

## Tech Stack

- **Backend:** FastAPI, Python 3.9
- **Frontend:** Streamlit
- **ML Models:** `Qwen/Qwen3.5-0.5B-Instruct`, `sentence-transformers/all-MiniLM-L6-v2`
- **Cache:** SQLite + NumPy

## Enterprise Scope (Stubs)

The repository includes several stub files that outline how this gateway would scale in a true enterprise setting (e.g., SOC2 compliance, rate limiting, K8s). See files like `enterprise_audit.py`, `rate_limiter.py`, and the `kubernetes/` folder.

## Running Locally

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Start the FastAPI backend:
   ```bash
   uvicorn backend:app --host 0.0.0.0 --port 8000
   ```
3. In a separate terminal, start the Streamlit UI:
   ```bash
   streamlit run app.py
   ```

## Running Tests

Execute the test suite using pytest:
```bash
pytest tests/
```
