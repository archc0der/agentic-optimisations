import streamlit as st
import requests
import time

# Configure page
st.set_page_config(
    page_title="AI Agent Gateway",
    page_icon="🛡️",
    layout="wide"
)

# Backend URL (assuming running locally on port 8000 alongside Streamlit, or via HF Spaces internal routing)
# Since Streamlit and FastAPI might run in different processes in HF Spaces, we can just hit localhost:8000
BACKEND_URL = "http://localhost:8000"

def fetch_metrics():
    """Fetch metrics from the FastAPI backend."""
    try:
        response = requests.get(f"{BACKEND_URL}/metrics")
        if response.status_code == 200:
            return response.json()
    except Exception as e:
        st.sidebar.error(f"Could not connect to backend: {e}")
    return {"total_requests": 0, "cache_hits": 0, "cache_hit_rate": 0.0, "total_savings_estimated": 0.0}

def send_query(query: str):
    """Send a query to the backend gateway."""
    try:
        response = requests.post(f"{BACKEND_URL}/invoke", json={"query": query})
        if response.status_code == 200:
            return response.json()
        else:
            st.error(f"Error from backend: {response.text}")
    except Exception as e:
        st.error(f"Connection error: {e}")
    return None

# --- UI Layout ---

st.title("🛡️ Cost-Aware AI Agent Gateway")
st.markdown("""
This gateway sits between your applications and LLM providers. It optimizes costs using:
1. **Semantic Caching:** Catches duplicate/similar queries.
2. **Cost Routing:** Sends simple queries to free local models and complex ones to premium models.
""")

# Sidebar Metrics
st.sidebar.header("Cost & Performance Metrics")
metrics = fetch_metrics()

col1, col2 = st.sidebar.columns(2)
col1.metric("Cache Hit Rate", f"{metrics['cache_hit_rate']*100:.1f}%")
col2.metric("Total Saved", f"${metrics['total_savings_estimated']:.4f}")

st.sidebar.markdown(f"**Total Requests:** {metrics['total_requests']}")
st.sidebar.markdown(f"**Cache Hits:** {metrics['cache_hits']}")

st.sidebar.markdown("---")
st.sidebar.markdown("### 💡 Interview Note")
st.sidebar.markdown("""
- **Cache Hits** save 100% of LLM cost.
- **Local Routing** uses `Qwen3.5-0.5B` on CPU (free).
- *Stubs included in repo for multi-provider routing and K8s deployment.*
""")

# Main Chat Interface
if "messages" not in st.session_state:
    st.session_state.messages = []

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if "meta" in message:
            st.caption(f"🔧 Model: `{message['meta']['model']}` | 💰 Cost: `${message['meta']['cost']:.4f}` | ⚡ Cache: `{'Hit' if message['meta']['cache'] else 'Miss'}`")

# Chat input
if prompt := st.chat_input("Ask the agent something..."):
    # User message
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # Assistant response
    with st.chat_message("assistant"):
        with st.spinner("Processing via Gateway..."):
            start_time = time.time()
            result = send_query(prompt)
            end_time = time.time()

            if result:
                response_text = result["response"]
                st.markdown(response_text)

                meta = {
                    "model": result["model_used"],
                    "cost": result["cost_estimated"],
                    "cache": result["cache_hit"]
                }

                st.caption(f"⏱️ {end_time - start_time:.2f}s | 🔧 Model: `{meta['model']}` | 💰 Cost: `${meta['cost']:.4f}` | ⚡ Cache: `{'Hit' if meta['cache'] else 'Miss'}`")

                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response_text,
                    "meta": meta
                })

                # Force refresh to update sidebar metrics
                st.rerun()
