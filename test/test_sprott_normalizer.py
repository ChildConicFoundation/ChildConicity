from src.corpus_normalizers.sprott_normalizer import process_directory


def test_process_directory_groups_flat_sessions_by_activity_stem(tmp_path):
    source_dir = tmp_path / "Sprott"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "01Goldilocks.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Sprott|SI|3;05.||||Child|||\n"
        "@ID:\teng|Sprott|JE|3;11.||||Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "02MarblePlay.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Sprott|TP|2;10.||||Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    assert (target_dir / "01Goldilocks" / "01Goldilocks.cha").is_file()
    assert (target_dir / "02MarblePlay" / "02MarblePlay.cha").is_file()
    content = (target_dir / "01Goldilocks" / "01Goldilocks.cha").read_text(
        encoding="utf-8"
    )
    assert "@ChildName:" not in content
    assert "@ChildAge:" not in content
