from src.corpus_normalizers.sawyer_normalizer import process_directory


def test_process_directory_groups_flat_sessions_by_date_stem(tmp_path):
    source_dir = tmp_path / "Sawyer"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "1-14-92.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Sawyer|A|||||Child|||\n"
        "@ID:\teng|Sawyer|JW|||||Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "1-15-92.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Sawyer|MU|||||Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    assert (target_dir / "1-14-92" / "1-14-92.cha").is_file()
    assert (target_dir / "1-15-92" / "1-15-92.cha").is_file()
    content = (target_dir / "1-14-92" / "1-14-92.cha").read_text(encoding="utf-8")
    assert "@ChildName:" not in content
    assert "@ChildAge:" not in content
