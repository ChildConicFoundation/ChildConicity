"""Every supported normalizer must keep one output transcript per expected input.

The fixture tree mirrors the real Eng-NA layouts (session folders, ``CHAT/``,
``00more/``, HSLLD visits) and plants traps for the silent drops we already hit.
When ``Corpora/<name>`` is present locally, the same count runs against the
download; CI skips that layer because the corpora are not in the repo.
"""

from __future__ import annotations

import contextlib
import io
from pathlib import Path

import pytest

from src.corpus_normalizers.normalizer import SUPPORTED_CORPORA, normalize
from normalization_tree import (
    HSLLD_EXCLUDED_RELATIVE_PATHS,
    count_cha_files,
    expected_source_count,
    expected_source_transcripts,
    write_normalization_tree,
)

PROJECT_ROOT = Path(__file__).resolve().parents[1]
REAL_CORPORA_ROOT = PROJECT_ROOT / "Corpora"


@pytest.fixture
def corpora_tree(tmp_path):
    return write_normalization_tree(tmp_path / "Corpora")


def _normalize_quietly(corpus_name, source_dir, target_dir):
    with contextlib.redirect_stdout(io.StringIO()):
        normalize(corpus_name, str(source_dir), str(target_dir))


def _assert_keeps_every_transcript(corpus_name, source_dir, target_dir):
    source_dir = Path(source_dir)
    target_dir = Path(target_dir)
    expected = expected_source_transcripts(corpus_name, source_dir)
    expected_count = len(expected)

    _normalize_quietly(corpus_name, source_dir, target_dir)

    output_files = sorted(path for path in target_dir.rglob("*.cha") if path.is_file())
    assert len(output_files) == expected_count, (
        f"{corpus_name}: expected {expected_count} output transcripts "
        f"from {expected_count} inputs, got {len(output_files)}"
    )
    assert count_cha_files(target_dir) == expected_source_count(corpus_name, source_dir)


@pytest.mark.parametrize("corpus_name", SUPPORTED_CORPORA)
def test_fixture_tree_keeps_every_expected_transcript(corpora_tree, tmp_path, corpus_name):
    source_dir = corpora_tree / corpus_name
    target_dir = tmp_path / "out" / corpus_name
    assert source_dir.is_dir(), f"fixture tree is missing {corpus_name}"

    _assert_keeps_every_transcript(corpus_name, source_dir, target_dir)


def test_fixture_tree_covers_every_supported_corpus(corpora_tree):
    assert sorted(path.name for path in corpora_tree.iterdir() if path.is_dir()) == sorted(
        SUPPORTED_CORPORA
    )


def test_fixture_tree_plants_the_traps_that_used_to_hide_drops(corpora_tree):
    # Providence used to walk the download root and see only CHAT/ and Phon/.
    assert (corpora_tree / "Providence" / "Phon" / "Ethan" / "decoy.cha").is_file()
    assert expected_source_count("Providence", corpora_tree / "Providence") == 3
    assert (corpora_tree / "Providence" / "CHAT").exists()

    # Bates only reads session folders; a root orphan must not inflate the count.
    assert (corpora_tree / "Bates" / "orphan.cha").is_file()
    assert expected_source_count("Bates", corpora_tree / "Bates") == 3

    # NewEngland used to ignore 00more entirely.
    more = list((corpora_tree / "NewEngland").rglob("00more/*.cha"))
    assert len(more) == 3

    # HSLLD used to overwrite when the same file name appeared twice.
    assert (corpora_tree / "HSLLD" / "HV2" / "TP" / "jestp2.cha").is_file()
    assert (corpora_tree / "HSLLD" / "HV3" / "TP" / "jestp2.cha").is_file()
    assert (corpora_tree / "HSLLD" / "HV2" / "TP" / "bratp2.cha").is_file()
    assert (corpora_tree / "HSLLD" / "HV2" / "BR" / "bratp2.cha").is_file()


def test_fixture_providence_does_not_copy_phon_decoys(corpora_tree, tmp_path):
    target_dir = tmp_path / "providence-out"
    _assert_keeps_every_transcript("Providence", corpora_tree / "Providence", target_dir)
    output_names = {path.name for path in target_dir.rglob("*.cha")}
    assert "decoy.cha" not in output_names


def test_fixture_hslld_keeps_both_copies_of_a_repeated_name(corpora_tree, tmp_path):
    target_dir = tmp_path / "hslld-out"
    _assert_keeps_every_transcript("HSLLD", corpora_tree / "HSLLD", target_dir)

    jes = sorted(path.name for path in (target_dir / "jes").iterdir())
    assert jes == ["HV2_TP_jestp2.cha", "HV3_TP_jestp2.cha"]

    bra = sorted(path.name for path in (target_dir / "bra").iterdir())
    assert "HV2_TP_bratp2.cha" in bra
    assert "HV2_BR_bratp2.cha" in bra


def test_fixture_hslld_leaves_excluded_names_out(corpora_tree, tmp_path):
    target_dir = tmp_path / "hslld-out"
    _normalize_quietly("HSLLD", corpora_tree / "HSLLD", target_dir)
    assert not any(path.name == "cal_jakbr1.cha" for path in target_dir.rglob("*.cha"))
    assert "HV1/BR/cal_jakbr1.cha" in HSLLD_EXCLUDED_RELATIVE_PATHS


def test_fixture_newengland_keeps_more_sessions(corpora_tree, tmp_path):
    target_dir = tmp_path / "ne-out"
    _assert_keeps_every_transcript("NewEngland", corpora_tree / "NewEngland", target_dir)
    assert (target_dir / "Target07" / "14_more_07.cha").is_file()
    assert (target_dir / "Target02" / "14_more_02a.cha").is_file()
    assert (target_dir / "Target100" / "14_more_100.cha").is_file()


@pytest.mark.parametrize("corpus_name", SUPPORTED_CORPORA)
def test_downloaded_corpus_keeps_every_expected_transcript(tmp_path, corpus_name):
    source_dir = REAL_CORPORA_ROOT / corpus_name
    if not source_dir.is_dir():
        pytest.skip(f"{source_dir} is not available in this checkout")

    _assert_keeps_every_transcript(corpus_name, source_dir, tmp_path / corpus_name)
