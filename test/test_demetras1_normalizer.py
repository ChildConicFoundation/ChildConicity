from src.corpus_normalizers.demetras1_normalizer import process_directory


def test_process_directory_groups_flat_demetras1_files_under_trevor(tmp_path):
    source_dir = tmp_path / "Demetras1"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "020029.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Demetras1|CHI|2;00.29|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "021004.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Demetras1|CHI|2;10.04|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    trevor = (target_dir / "Trevor" / "020029.cha").read_text(encoding="utf-8")
    assert "@ChildName: Trevor" in trevor
    assert "@ChildAge: 2 years 00 months 29 days" in trevor
    assert (target_dir / "Trevor" / "021004.cha").exists()
