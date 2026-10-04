from app.services.rag.chunking import chunk_text


def test_empty_and_short_text():
    assert chunk_text('   ') == []
    assert chunk_text(' A brief note. ') == ['A brief note.']


def test_chunks_keep_the_original_text():
    text = 'First conversation.\n\nSecond conversation.\n\nThird conversation.'
    chunks = chunk_text(text, chunk_size=25, overlap=5)
    assert all(part in ' '.join(chunks) for part in ('First conversation.', 'Second conversation.', 'Third conversation.'))


def test_long_paragraph_has_overlap_only_once():
    text = 'abcdefghijklmnopqrstuvwxyz'
    chunks = chunk_text(text, chunk_size=10, overlap=3)
    assert chunks == ['abcdefghij', 'hij\n\nklmnopqrst', 'rst\n\nuvwxyz']


def test_invalid_chunk_settings_are_rejected():
    import pytest
    with pytest.raises(ValueError):
        chunk_text('text', chunk_size=10, overlap=10)
