from src.corpus_normalizers.evans_normalizer import process_directory


def test_process_directory_puts_each_dyad_in_its_own_folder(tmp_path):
    source_dir = tmp_path / "Evans"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "dyad01.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Evans|CHI|6;07.17|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "dyad02.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Evans|CHI|5;11.09|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "dyad01" / "dyad01.cha").read_text(encoding="utf-8")
    assert "@ChildName: dyad01" in stamped
    assert "@ChildAge: 6 years 07 months 17 days" in stamped
    assert (target_dir / "dyad02" / "dyad02.cha").exists()
