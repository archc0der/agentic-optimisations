import pytest
import os
from cache import SemanticCache

@pytest.fixture
def cache():
    # Use a temporary DB for testing
    test_db = "test_cache.db"
    cache_instance = SemanticCache(db_path=test_db, threshold=0.90)
    yield cache_instance
    # Cleanup
    if os.path.exists(test_db):
        os.remove(test_db)

def test_cache_miss(cache):
    response = cache.get("What is the capital of France?")
    assert response is None
    assert cache.total_queries == 1
    assert cache.cache_hits == 0

def test_cache_hit_exact(cache):
    query = "What is the capital of France?"
    expected_response = "The capital of France is Paris."

    cache.set(query, expected_response)
    response = cache.get(query)

    assert response == expected_response
    assert cache.cache_hits == 1

def test_cache_hit_semantic(cache):
    cache.set("What's the capital of France?", "Paris")

    # Slightly different wording, should trigger semantic hit
    response = cache.get("Tell me the capital of France.")

    assert response == "Paris"
    assert cache.cache_hits == 1

def test_metrics(cache):
    cache.set("query 1", "response 1")
    cache.get("query 1") # Hit
    cache.get("completely different query") # Miss

    metrics = cache.get_metrics()
    assert metrics["total_queries"] == 2
    assert metrics["cache_hits"] == 1
    assert metrics["hit_rate"] == 0.5
