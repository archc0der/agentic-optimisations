from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
from cache import SemanticCache
from router import CostRouter
from llm_client import get_llm_client

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="AI Agent Chat API")

# Initialize core components
cache = SemanticCache()
router = CostRouter()


class ChatRequest(BaseModel):
    """Schema for chat requests."""
    query: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Schema for chat responses."""
    response: str
    cost_estimated: float
    cache_hit: bool
    model_used: str


@app.get("/health")
def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Main chat endpoint.
    1. Check Semantic Cache.
    2. If miss, route based on cost/complexity.
    3. Generate response and update cache.
    """
    query = request.query
    logger.info(f"Received chat query: {query}")

    # Initialize response to avoid undefined variable errors
    response_text = ""

    try:
        # 1. Check Semantic Cache
        cached_response = cache.get(query)
        if cached_response:
            # Cache hit - Cost is zero
            return ChatResponse(
                response=cached_response,
                cost_estimated=0.0,
                cache_hit=True,
                model_used="cache"
            )

        # 2. Cost Routing
        model_name, estimated_cost = router.route(query)

        # 3. Generate Response
        if model_name == "qwen-0.5b-local":
            llm = get_llm_client()
            response_text = llm.generate(query)
        else:
            # Stub for expensive model
            response_text = f"[Simulated Response from {model_name}]: This is a complex query requiring deep reasoning. (Stubbed to save cost)"

        # 4. Save to Cache
        cache.set(query, response_text)

        return ChatResponse(
            response=response_text,
            cost_estimated=estimated_cost,
            cache_hit=False,
            model_used=model_name
        )
    except Exception as e:
        logger.error(f"Error processing chat query: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8000, reload=True)
