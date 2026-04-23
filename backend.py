from fastapi import FastAPI, HTTPException
import logging
from models import AgentQuery, AgentResponse, CacheMetrics
from cache import SemanticCache
from router import CostRouter
from llm_client import get_llm_client
import uvicorn

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Agent Cost Optimization Gateway")

# Initialize core components
cache = SemanticCache()
router = CostRouter()

# We load the model lazily on first request to speed up startup,
# or we can try to initialize it globally if space permits.
# get_llm_client()

@app.get("/health")
def health_check():
    """Health check endpoint for HF Spaces."""
    return {"status": "ok"}

@app.post("/invoke", response_model=AgentResponse)
async def invoke_agent(query_req: AgentQuery):
    """
    Main entry point for agent queries.
    1. Check Semantic Cache.
    2. If miss, route based on cost/complexity.
    3. Generate response and update cache.
    """
    query = query_req.query
    logger.info(f"Received query: {query}")

    # 1. Check Semantic Cache
    cached_response = cache.get(query)
    if cached_response:
        # Cache hit - Cost is zero
        return AgentResponse(
            response=cached_response,
            cost_estimated=0.0,
            cache_hit=True,
            model_used="cache"
        )

    # 2. Cost Routing
    model_name, estimated_cost = router.route(query)

    # 3. Generate Response
    try:
        if model_name == "qwen-0.5b-local":
            llm = get_llm_client()
            response_text = llm.generate(query)
        else:
            # Stub for expensive model
            response_text = f"[Simulated Response from {model_name}]: This is a complex query requiring deep reasoning. (Stubbed to save cost)"

        # 4. Save to Cache
        cache.set(query, response_text)

        return AgentResponse(
            response=response_text,
            cost_estimated=estimated_cost,
            cache_hit=False,
            model_used=model_name
        )
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail="Internal server error while processing query.")

@app.get("/metrics", response_model=CacheMetrics)
def get_metrics():
    """Return cost savings and cache metrics."""
    cache_stats = cache.get_metrics()

    # Calculate savings: Every cache hit saves the cost of an average query
    # Assume average query would have gone to the expensive model for this metric
    cache_savings = cache_stats["cache_hits"] * 0.03
    router_savings = router.get_savings()

    total_savings = cache_savings + router_savings

    return CacheMetrics(
        total_requests=cache_stats["total_queries"],
        cache_hits=cache_stats["cache_hits"],
        cache_hit_rate=cache_stats["hit_rate"],
        total_savings_estimated=total_savings
    )

if __name__ == "__main__":
    uvicorn.run("backend:app", host="0.0.0.0", port=8000, reload=True)
