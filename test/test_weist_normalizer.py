from src.corpus_normalizers.weist_normalizer import process_directory


def test_process_directory_stamps_child_subdir_sessions(tmp_path):
    source_dir = tmp_path / "Weist"
    target_dir = tmp_path / "out"
    (source_dir / "Ben").mkdir(parents=True)
    (source_dir / "Ben" / "020406.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Weist|CHI|2;04.06||||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    dated = (target_dir / "Ben" / "020406.cha").read_text(encoding="utf-8")
    assert "@ChildName: Ben" in dated
    assert "@ChildAge: 2 years 04 months 06 days" in dated
