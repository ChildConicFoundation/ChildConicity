import pytest

from src.corpus_normalizers.normalizer import SUPPORTED_CORPORA, normalize


def test_supported_corpora_so_far():
    assert SUPPORTED_CORPORA == (
        "Bates",
        "Bloom",
        "Brent",
        "Brown",
        "HSLLD",
        "Kuczaj",
        "NewEngland",
        "Post",
    )


def test_normalize_rejects_the_next_corpus(tmp_path):
    with pytest.raises(ValueError, match="Providence"):
        normalize("Providence", str(tmp_path), str(tmp_path / "out"))
