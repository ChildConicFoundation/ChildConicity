import pytest

from src.corpus_normalizers.normalization_engine import (
    SUPPORTED_CORPORA,
    normalize_corpus,
)


def test_engine_supports_only_bates_so_far():
    assert SUPPORTED_CORPORA == ("Bates",)


def test_normalize_corpus_rejects_the_next_corpus(tmp_path):
    with pytest.raises(ValueError, match="only Bates"):
        normalize_corpus("Bloom", str(tmp_path), str(tmp_path / "out"))
