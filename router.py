import logging
from typing import Tuple

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CostRouter:
    """
    Routes queries to different models based on complexity to optimize costs.
    """
    def __init__(self):
        # Cost per 1k requests (estimated)
        self.costs = {
            "qwen-0.5b-local": 0.00,  # Free local CPU model
            "gpt-4-placeholder": 0.03 # Expensive model
        }
        self.total_savings = 0.0

    def analyze_complexity(self, query: str) -> str:
        """
        Simple heuristic to determine query complexity.
        In a real scenario, this could use a classifier model.
        """
        complex_keywords = ["analyze", "summarize", "code", "explain", "compare"]
        query_lower = query.lower()

        # If it's long or contains complex keywords, consider it complex
        if len(query) > 150 or any(keyword in query_lower for keyword in complex_keywords):
            return "complex"
        return "simple"

    def route(self, query: str) -> Tuple[str, float]:
        """
        Route the query and return the selected model and estimated cost.
        """
        complexity = self.analyze_complexity(query)

        if complexity == "simple":
            selected_model = "qwen-0.5b-local"
            # We "saved" the cost of calling the expensive model
            self.total_savings += self.costs["gpt-4-placeholder"]
            logger.info(f"Routed to cheap model ({selected_model})")
        else:
            selected_model = "gpt-4-placeholder"
            logger.info(f"Routed to expensive model ({selected_model})")

        cost = self.costs[selected_model]
        return selected_model, cost

    def get_savings(self) -> float:
        """Return total estimated cost savings."""
        return self.total_savings
