from pydantic import BaseModel
from typing import List


class IngestResponse(BaseModel):
    """Response model returned from the /ingest endpoint."""

    total_chunks: int
    files: List[str]


class QueryRequest(BaseModel):
    """Request model for the /query endpoint."""

    question: str
    k: int = 6  # number of context chunks to retrieve


class QueryResponse(BaseModel):
    """Response model returned from the /query endpoint."""

    answer: str
    contexts: List[str]