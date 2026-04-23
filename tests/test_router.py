import pytest
from router import CostRouter

@pytest.fixture
def router():
    return CostRouter()

def test_analyze_complexity_simple(router):
    assert router.analyze_complexity("Hi there") == "simple"
    assert router.analyze_complexity("What is 2+2?") == "simple"

def test_analyze_complexity_complex(router):
    assert router.analyze_complexity("Can you analyze this log file and summarize the errors?") == "complex"
    assert router.analyze_complexity("Write a python code to do binary search") == "complex"
    # Test length threshold
    long_query = "a" * 151
    assert router.analyze_complexity(long_query) == "complex"

def test_route_simple(router):
    model, cost = router.route("Hello")
    assert model == "qwen-0.5b-local"
    assert cost == 0.0
    assert router.get_savings() == 0.03 # Saved GPT-4 cost

def test_route_complex(router):
    model, cost = router.route("Summarize this document")
    assert model == "gpt-4-placeholder"
    assert cost == 0.03
