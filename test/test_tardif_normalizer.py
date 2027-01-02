from src.corpus_normalizers.tardif_normalizer import process_directory


def test_process_directory_groups_flat_files_by_stem(tmp_path):
    source_dir = tmp_path / "Tardif"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "e01.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Tardif|CHI|1;08.02|female|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "e02.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Tardif|CHI|1;07.14|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    dated = (target_dir / "e01" / "e01.cha").read_text(encoding="utf-8")
    assert "@ChildName: e01" in dated
    assert "@ChildAge: 1 years 08 months 02 days" in dated
    assert (target_dir / "e02" / "e02.cha").is_file()
