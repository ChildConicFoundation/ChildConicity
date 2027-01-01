import pytest

from src.corpus_normalizers.normalizer import SUPPORTED_CORPORA
from src.data_io.corpus_selection import (
    CORPUS_DATA_ROOT_KEY,
    TARGET_CORPORA,
    corpora_shown_in_gui,
    discover_available_corpora,
    filter_corpus_data,
    is_unselectable_corpus,
    require_corpus_data_root,
)
from src.data_io.unavailable_corpora import UNSELECTABLE_CORPORA


def test_discover_available_corpora_lists_only_directories(tmp_path):
    processed_root = tmp_path / "Corpora_modified"
    processed_root.mkdir()
    (processed_root / "Brent").mkdir()
    (processed_root / "Post").mkdir()
    (processed_root / "README.txt").write_text("hola", encoding="utf-8")

    assert discover_available_corpora(str(processed_root)) == ["Brent", "Post"]


def test_filter_corpus_data_keeps_only_selected_corpora():
    corpus_data = {
        "Corpora_modified": {
            "Brent": {"a": {}},
            "Post": {"b": {}},
            "VanKleeck": {"c": {}},
        }
    }

    filtered_data = filter_corpus_data(corpus_data, ["Post", "VanKleeck"])

    assert filtered_data == {
        "Corpora_modified": {
            "Post": {"b": {}},
            "VanKleeck": {"c": {}},
        }
    }


def test_filter_corpus_data_returns_original_data_for_all():
    corpus_data = {"Corpora_modified": {"Brent": {"a": {}}}}

    assert filter_corpus_data(corpus_data, None) == corpus_data


def test_require_corpus_data_root_rejects_custom_root_key():
    corpus_data = {"MyCorpus": {"Brent": {"a": {}}}}

    with pytest.raises(ValueError, match=CORPUS_DATA_ROOT_KEY):
        require_corpus_data_root(corpus_data)


def test_filter_corpus_data_rejects_custom_root_key():
    corpus_data = {"MyCorpus": {"Brent": {"a": {}}, "Post": {"b": {}}}}

    with pytest.raises(ValueError, match=CORPUS_DATA_ROOT_KEY):
        filter_corpus_data(corpus_data, ["Post"])


def test_target_corpora_match_the_supported_normalizers():
    assert TARGET_CORPORA == SUPPORTED_CORPORA
    assert "Bates" in TARGET_CORPORA
    assert "Providence" in TARGET_CORPORA
    assert "Weist" in TARGET_CORPORA


def test_undownloadable_corpora_stay_visible_but_unselectable():
    assert UNSELECTABLE_CORPORA == ("Lego",)
    assert is_unselectable_corpus("Lego")
    assert is_unselectable_corpus("lego")
    assert not is_unselectable_corpus("Brent")
    assert "Lego" not in TARGET_CORPORA
    assert corpora_shown_in_gui()[-1] == "Lego"
    assert set(corpora_shown_in_gui()) == set(TARGET_CORPORA) | {"Lego"}
