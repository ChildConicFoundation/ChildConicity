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
        "Davis-CDI",
        "Demetras1",
        "Demetras2",
        "EHS",
        "Evans",
        "Feldman",
        "Garvey",
        "Gathercole",
        "Gelman",
        "Gleason",
        "Goad",
        "Haggerty",
        "Hall",
        "Higginson",
        "HSLLD",
        "Inkelas",
        "Kuczaj",
        "MacWhinney",
        "McCune",
        "McMillan",
        "Menn",
        "Morisset",
        "Nelson",
        "NewEngland",
        "NewmanRatner",
        "Nicolopoulou",
        "Nippold",
        "OCSC",
        "PaidoEnglish",
        "Penney",
        "Peters",
        "Post",
        "Providence",
        "Rollins",
        "Rowe",
        "Sachs",
        "Sawyer",
        "Snow",
        "Soderstrom",
        "Sprott",
        "StanfordEnglish",
        "VanKleeck",
    )


def test_normalize_rejects_a_corpus_that_has_not_moved(tmp_path):
    with pytest.raises(ValueError, match="StoopsMontag"):
        normalize("StoopsMontag", str(tmp_path), str(tmp_path / "out"))
