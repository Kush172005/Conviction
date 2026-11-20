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


@pytest.mark.asyncio
async def test_answer_includes_source_metadata(monkeypatch):
    from datetime import datetime
    chunk = {'source_type': 'call_transcript', 'source_id': 'call-1', 'title': 'Founder call', 'occurred_at': datetime(2026, 1, 1), 'text': 'Revenue is recurring.'}
    monkeypatch.setattr(chat, 'retrieve_chunks', AsyncMock(return_value=[chunk]))
    monkeypatch.setattr(chat.settings, 'gemini_api_key', 'test')
    monkeypatch.setattr(chat, 'call_gemini_json', AsyncMock(return_value={'answer': 'Recurring revenue.', 'used_chunk_indices': [0]}))
    result = await chat.answer_question(None, user_id='u', company_id='c', company_name='Acme', question='Revenue?')
    assert result['citations'][0]['title'] == 'Founder call'
    assert result['citations'][0]['occurred_at'] == datetime(2026, 1, 1)


@pytest.mark.asyncio
async def test_invalid_citation_indices_do_not_break_the_answer(monkeypatch):
    chunk = {'source_type': 'call_transcript', 'source_id': 'call-1', 'text': 'A note.'}
    monkeypatch.setattr(chat, 'retrieve_chunks', AsyncMock(return_value=[chunk]))
    monkeypatch.setattr(chat.settings, 'gemini_api_key', 'test')
    monkeypatch.setattr(chat, 'call_gemini_json', AsyncMock(return_value={'answer': 'A note.', 'used_chunk_indices': None}))
    result = await chat.answer_question(None, user_id='u', company_id='c', company_name='Acme', question='What happened?')
    assert result == {'answer': 'A note.', 'citations': []}
