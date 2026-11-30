import pytest

from src.corpus_normalizers.normalization_engine import (
    SUPPORTED_CORPORA,
    normalize_corpus,
)


def test_engine_supports_bates_and_bloom_so_far():
    assert SUPPORTED_CORPORA == ("Bates", "Bloom")


def test_normalize_corpus_rejects_the_next_corpus(tmp_path):
    with pytest.raises(ValueError, match="only Bates and Bloom"):
        normalize_corpus("Brent", str(tmp_path), str(tmp_path / "out"))
