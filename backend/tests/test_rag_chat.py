from unittest.mock import AsyncMock

import pytest

from app.services.rag import chat
from app.services.rag.retrieval import RetrievalUnavailable


@pytest.mark.asyncio
async def test_empty_search_does_not_call_a_model(monkeypatch):
    monkeypatch.setattr(chat, 'retrieve_chunks', AsyncMock(return_value=[]))
    model = AsyncMock()
    monkeypatch.setattr(chat, 'call_gemini_json', model)
    result = await chat.answer_question(None, user_id='u', company_id='c', company_name='Acme', question='Revenue?')
    assert 'indexed' in result['answer']
    assert result['citations'] == []
    model.assert_not_awaited()


@pytest.mark.asyncio
async def test_search_failure_is_not_reported_as_missing_data(monkeypatch):
    monkeypatch.setattr(chat, 'retrieve_chunks', AsyncMock(side_effect=RetrievalUnavailable()))
    result = await chat.answer_question(None, user_id='u', company_id='c', company_name='Acme', question='Revenue?')
    assert 'temporarily unavailable' in result['answer']
    assert result['citations'] == []
