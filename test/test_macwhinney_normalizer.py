from src.corpus_normalizers.macwhinney_normalizer import process_directory


def test_process_directory_keeps_root_and_prefixed_asr_sessions(tmp_path):
    source_dir = tmp_path / "MacWhinney"
    target_dir = tmp_path / "out"
    young = source_dir / "0young-ASR"
    older = source_dir / "0older-ASR"
    young.mkdir(parents=True)
    older.mkdir(parents=True)

    (source_dir / "010411a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|MacWhinney|CHI|1;04.11|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "010603c.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|MacWhinney|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )
    (young / "000203a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|MacWhinney|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )
    (older / "070809a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|MacWhinney|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    ross = target_dir / "Ross"
    names = sorted(path.name for path in ross.iterdir())
    assert names == [
        "010411a.cha",
        "010603c.cha",
        "0older-ASR_070809a.cha",
        "0young-ASR_000203a.cha",
    ]

    stamped = (ross / "010411a.cha").read_text(encoding="utf-8")
    assert "@ChildName: Ross" in stamped
    assert "@ChildAge: 1 years 04 months 11 days" in stamped
    assert "@ChildAge:" not in (ross / "010603c.cha").read_text(encoding="utf-8")
