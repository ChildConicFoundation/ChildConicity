from src.corpus_normalizers.warren_normalizer import process_directory


def test_process_directory_groups_flat_files_by_child_name(tmp_path):
    source_dir = tmp_path / "Warren"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "alfred.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Warren|CHI|2;06.|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "allen.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Warren|CHI|2;03.|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    dated = (target_dir / "alfred" / "alfred.cha").read_text(encoding="utf-8")
    assert "@ChildName: alfred" in dated
    assert "@ChildAge: 2 years 06 months 00 days" in dated
    assert (target_dir / "allen" / "allen.cha").is_file()
