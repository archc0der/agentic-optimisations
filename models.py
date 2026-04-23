from pydantic import BaseModel
from typing import Optional

class AgentQuery(BaseModel):
    """Schema for incoming agent queries."""
    query: str
    session_id: Optional[str] = None

class AgentResponse(BaseModel):
    """Schema for agent responses."""
    response: str
    cost_estimated: float
    cache_hit: bool
    model_used: str

class CacheMetrics(BaseModel):
    """Schema for cache and cost metrics."""
    total_requests: int
    cache_hits: int
    cache_hit_rate: float
    total_savings_estimated: float
