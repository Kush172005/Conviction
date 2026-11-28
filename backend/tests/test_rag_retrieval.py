import pytest

from app.repositories.rag_chunk_repository import RagChunkRepository


@pytest.mark.asyncio
async def test_vector_search_filters_by_user_and_company():
    repo = RagChunkRepository({'rag_chunks': object()})
    captured = []

    async def aggregate(pipeline):
        captured.extend(pipeline)
        return []

    repo.aggregate = aggregate
    await repo.vector_search(user_id='investor-a', company_id='company-a', query_vector=[0.5], k=3)
    search = captured[0]['$vectorSearch']
    assert search['filter'] == {'user_id': 'investor-a', 'company_id': 'company-a'}
    assert search['limit'] == 3
