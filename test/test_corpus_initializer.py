from unittest.mock import call, patch
from pathlib import Path

import pytest

from src.corpus_initialization import CorpusInitializer
from src.corpus_normalizers.normalizer import SUPPORTED_CORPORA


def test_corpus_initializer_initialize_all_uses_source_and_output_roots(tmp_path):
    source_root = tmp_path / "source"
    output_root = tmp_path / "output"
    initializer = CorpusInitializer(
        source_root=str(source_root),
        output_root=str(output_root),
    )

    with patch("src.corpus_initialization.initializer.normalize") as mock_normalize:
        initializer.initialize_all()

    assert mock_normalize.call_args_list == [
        call(
            corpus_name,
            str(source_root / corpus_name),
            str(output_root / f".{corpus_name}.pending"),
        )
        for corpus_name in SUPPORTED_CORPORA
    ]


def test_corpus_initializer_removes_pending_output_after_failure(tmp_path):
    source_root = tmp_path / "source"
    output_root = tmp_path / "Corpora_modified"
    source_root.mkdir()
    output_root.mkdir()
    existing_output = output_root / "Bates"
    existing_output.mkdir()
    (existing_output / "existing.cha").write_text("keep me", encoding="utf-8")

    initializer = CorpusInitializer(
        source_root=str(source_root),
        output_root=str(output_root),
    )

    def failing_processor(_source_dir, target_dir):
        target = Path(target_dir) / "partial.cha"
        target.write_text("partial", encoding="utf-8")
        raise RuntimeError("boom")

    with pytest.raises(RuntimeError, match="boom"):
        initializer._initialize_corpus("Bates", failing_processor)

    assert not (output_root / ".Bates.pending").exists()
    assert (existing_output / "existing.cha").read_text(encoding="utf-8") == "keep me"
