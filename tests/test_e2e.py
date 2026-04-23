import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from backend import app, cache, router
import llm_client

client = TestClient(app)

class MockLLMClient:
    def generate(self, prompt: str, max_new_tokens: int = 100) -> str:
        return "Mock response"

@pytest.fixture(autouse=True)
def mock_llm():
    with patch("backend.get_llm_client", return_value=MockLLMClient()):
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

def test_invoke_simple_query():
    # First request - should be cache miss, routed to local model
    req_data = {"query": "Hello there!"}
    response = client.post("/invoke", json=req_data)

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is False
    assert data["model_used"] == "qwen-0.5b-local"
    assert data["cost_estimated"] == 0.0

def test_invoke_complex_query():
    # Should be routed to expensive model
    req_data = {"query": "Please analyze this and provide a summary."}
    response = client.post("/invoke", json=req_data)

    assert response.status_code == 200
    data = response.json()
    assert data["cache_hit"] is False
    assert data["model_used"] == "gpt-4-placeholder"
    assert data["cost_estimated"] == 0.03

def test_cache_flow():
    query = "What is the capital of Japan?"

    # 1st call - Miss
    res1 = client.post("/invoke", json={"query": query})
    assert res1.json()["cache_hit"] is False

    # 2nd call - Hit (exact match)
    res2 = client.post("/invoke", json={"query": query})
    assert res2.json()["cache_hit"] is True
    assert res2.json()["model_used"] == "cache"
    assert res2.json()["cost_estimated"] == 0.0

    # 3rd call - Hit (semantic match)
    res3 = client.post("/invoke", json={"query": "Tell me Japan's capital."})
    assert res3.json()["cache_hit"] is True

def test_metrics_endpoint():
    # Initial state
    res_init = client.get("/metrics")
    assert res_init.json()["total_requests"] == 0

    # Make a few requests
    client.post("/invoke", json={"query": "Hello"}) # simple, miss (savings += 0.03 from router)
    client.post("/invoke", json={"query": "Hello"}) # hit (savings += 0.03 from cache)

    res = client.get("/metrics")
    data = res.json()
    assert data["total_requests"] == 2
    assert data["cache_hits"] == 1
    assert data["cache_hit_rate"] == 0.5
    # Total savings: 0.03 from avoiding GPT-4 on the first simple query
    # + 0.03 from cache hit on the second query
    assert data["total_savings_estimated"] == 0.06
