import logging
from typing import List

from app.config import settings
from app.repositories.rag_chunk_repository import RagChunkRepository
from app.services.rag.embeddings import embed_query

logger = logging.getLogger("rag.retrieval")


class RetrievalUnavailable(Exception):
    """The search service could not retrieve evidence."""


async def retrieve_chunks(
    db, *, user_id: str, company_id: str, query: str, k: int = 8
) -> List[dict]:
    """
    Embed the question and run a $vectorSearch pre-filtered by user_id+company_id.
    Returns an empty list when no matches are indexed; raises on search failure.
    """
    vector = await embed_query(query, api_key=settings.gemini_api_key)
    if not vector:
        raise RetrievalUnavailable("Question embedding unavailable")

    try:
        repo = RagChunkRepository(db)
        return await repo.vector_search(
            user_id=user_id, company_id=company_id, query_vector=vector, k=k
        )
    except Exception:
        logger.exception("Vector search failed for company_id=%s", company_id)
        raise RetrievalUnavailable("Vector search unavailable")
