from src.corpus_normalizers.soderstrom_normalizer import process_directory


def test_process_directory_stamps_child_subdir_sessions(tmp_path):
    source_dir = tmp_path / "Soderstrom"
    target_dir = tmp_path / "out"
    (source_dir / "Joe").mkdir(parents=True)
    (source_dir / "Joe" / "000530.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Soderstrom|CHI|0;05.30|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    dated = (target_dir / "Joe" / "000530.cha").read_text(encoding="utf-8")
    assert "@ChildName: Joe" in dated
    assert "@ChildAge: 0 years 05 months 30 days" in dated
