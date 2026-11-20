from unittest.mock import AsyncMock

import pytest

from app.services.rag import indexer


@pytest.mark.asyncio
async def test_failed_embeddings_leave_existing_chunks_alone(monkeypatch):
    repo = AsyncMock()
    monkeypatch.setattr(indexer, 'RagChunkRepository', lambda db: repo)
    monkeypatch.setattr(indexer, 'embed_texts', AsyncMock(return_value=[None]))
    await indexer.index_source(None, user_id='u', company_id='c', source_type='call_transcript', source_id='s', text='A call', occurred_at=None)
    repo.insert_chunks.assert_not_awaited()
    repo.delete_by_source.assert_not_awaited()


@pytest.mark.asyncio
async def test_new_batch_is_inserted_before_old_chunks_are_removed(monkeypatch):
    events = []
    repo = AsyncMock()
    async def insert(docs):
        events.append('insert')
    async def remove(**kwargs):
        events.append('remove')
        assert kwargs['user_id'] == 'u' and kwargs['company_id'] == 'c'
        assert kwargs['except_batch']
    repo.insert_chunks.side_effect = insert
    repo.delete_by_source.side_effect = remove
    monkeypatch.setattr(indexer, 'RagChunkRepository', lambda db: repo)
    monkeypatch.setattr(indexer, 'embed_texts', AsyncMock(return_value=[[0.1] * 768]))
    await indexer.index_source(None, user_id='u', company_id='c', source_type='call_transcript', source_id='s', text='A call', occurred_at=None)
    assert events == ['insert', 'remove']


@pytest.mark.asyncio
async def test_failed_insert_does_not_remove_old_chunks(monkeypatch):
    repo = AsyncMock()
    repo.insert_chunks.side_effect = RuntimeError('database unavailable')
    monkeypatch.setattr(indexer, 'RagChunkRepository', lambda db: repo)
    monkeypatch.setattr(indexer, 'embed_texts', AsyncMock(return_value=[[0.1] * 768]))
    await indexer.index_source(None, user_id='u', company_id='c', source_type='call_transcript', source_id='s', text='A call', occurred_at=None)
    repo.delete_batch.assert_awaited_once()
    repo.delete_by_source.assert_not_awaited()
