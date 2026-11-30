from src.corpus_normalizers.clark_normalizer import process_directory


def test_process_directory_groups_flat_clark_files_under_shem(tmp_path):
    source_dir = tmp_path / "Clark"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "020223.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Clark|CHI|2;02.23|male|TD|UC|Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "020815a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Clark|CHI|2;08.15|male|TD|UC|Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    shem = (target_dir / "Shem" / "020223.cha").read_text(encoding="utf-8")
    assert "@ChildName: Shem" in shem
    assert "@ChildAge: 2 years 02 months 23 days" in shem
    assert (target_dir / "Shem" / "020815a.cha").exists()
