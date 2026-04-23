import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from api import app, cache, router
import llm_client

client = TestClient(app)

class MockLLMClient:
    def generate(self, prompt: str, max_new_tokens: int = 100) -> str:
        return "Mock response"

@pytest.fixture(autouse=True)
def mock_llm():
    with patch("api.get_llm_client", return_value=MockLLMClient()):
        yield


@pytest.fixture(autouse=True)
def reset_state():
    """Reset cache and router state before each test."""
    cache.clear()
    router.total_savings = 0.0
    yield

def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_chat_endpoint_simple_query():
    """Test the /chat endpoint with a simple query - should use local model."""
    req_data = {"query": "Hello there!"}
    response = client.post("/chat", json=req_data)

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is False
    assert data["model_used"] == "qwen-0.5b-local"
    assert data["cost_estimated"] == 0.0
    assert "response" in data
    assert len(data["response"]) > 0


def test_chat_endpoint_complex_query():
    """Test the /chat endpoint with a complex query - should use expensive model stub."""
    req_data = {"query": "Please analyze this code and provide a detailed summary."}
    response = client.post("/chat", json=req_data)

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is False
    assert data["model_used"] == "gpt-4-placeholder"
    assert data["cost_estimated"] == 0.03
    assert "response" in data
    assert "Simulated Response" in data["response"]


def test_chat_cache_flow():
    """Test that caching works correctly across multiple requests."""
    query = "What is the capital of Japan?"

    # 1st call - Miss
    res1 = client.post("/chat", json={"query": query})
    assert res1.status_code == 200
    assert res1.json()["cache_hit"] is False

    # 2nd call - Hit (exact match)
    res2 = client.post("/chat", json={"query": query})
    assert res2.status_code == 200
    assert res2.json()["cache_hit"] is True
    assert res2.json()["model_used"] == "cache"
    assert res2.json()["cost_estimated"] == 0.0

    # 3rd call - Hit (semantic match)
    res3 = client.post("/chat", json={"query": "Tell me Japan's capital."})
    assert res3.status_code == 200
    assert res3.json()["cache_hit"] is True


def test_full_e2e_workflow():
    """Complete E2E test: health check, multiple queries, verify caching and routing."""
    # Step 1: Health check
    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "ok"

    # Step 2: Send a simple query (should use local model)
    simple_query = "Hi, how are you?"
    res1 = client.post("/chat", json={"query": simple_query})
    assert res1.status_code == 200
    data1 = res1.json()
    assert data1["cache_hit"] is False
    assert data1["model_used"] == "qwen-0.5b-local"
    assert data1["cost_estimated"] == 0.0
    original_response = data1["response"]

    # Step 3: Repeat the same query (should be cached)
    res2 = client.post("/chat", json={"query": simple_query})
    assert res2.status_code == 200
    data2 = res2.json()
    assert data2["cache_hit"] is True
    assert data2["model_used"] == "cache"
    assert data2["cost_estimated"] == 0.0
    assert data2["response"] == original_response  # Same cached response

    # Step 4: Send a complex query (should use expensive model stub)
    complex_query = "Analyze this architecture and compare it with microservices."
    res3 = client.post("/chat", json={"query": complex_query})
    assert res3.status_code == 200
    data3 = res3.json()
    assert data3["cache_hit"] is False
    assert data3["model_used"] == "gpt-4-placeholder"
    assert data3["cost_estimated"] == 0.03
    assert "Simulated Response" in data3["response"]

    # Step 5: Verify all responses have required fields
    for res in [res1, res2, res3]:
        data = res.json()
        assert "response" in data
        assert "cost_estimated" in data
        assert "cache_hit" in data
        assert "model_used" in data
