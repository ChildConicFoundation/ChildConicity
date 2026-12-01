import pytest

from src.corpus_normalizers.normalizer import SUPPORTED_CORPORA, normalize


def test_supported_corpora_so_far():
    assert SUPPORTED_CORPORA == (
        "ACAD",
        "Bates",
        "Bernstein",
        "Bliss",
        "Bloom",
        "Bohannon",
        "Braunwald",
        "Brent",
        "Brown",
        "CAPIL",
        "Champaign",
        "Clark",
        "ComptonPater",
        "Davis",
        "HSLLD",
        "Kuczaj",
        "NewEngland",
        "Post",
        "Providence",
        "Sachs",
        "VanKleeck",
    )


def test_normalize_rejects_a_corpus_that_has_not_moved(tmp_path):
    with pytest.raises(ValueError, match="Davis-CDI"):
        normalize("Davis-CDI", str(tmp_path), str(tmp_path / "out"))
