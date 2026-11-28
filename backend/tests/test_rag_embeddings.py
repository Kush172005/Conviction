from app.services.rag.embeddings import OUTPUT_DIMENSIONS, valid_embedding


def test_embedding_must_have_the_right_shape_and_finite_values():
    assert valid_embedding([0.1] * OUTPUT_DIMENSIONS)
    assert not valid_embedding([0.1])
    assert not valid_embedding([float('nan')] * OUTPUT_DIMENSIONS)
    assert not valid_embedding([True] * OUTPUT_DIMENSIONS)
    assert not valid_embedding(None)
