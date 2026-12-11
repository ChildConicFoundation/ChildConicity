from src.corpus_normalizers.garvey_normalizer import process_directory


def test_process_directory_puts_each_dyad_in_its_own_folder(tmp_path):
    source_dir = tmp_path / "Garvey"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "amyann.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Garvey|CHI|5;02.|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "kengay.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Garvey|CHI|5;02.|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "amyann" / "amyann.cha").read_text(encoding="utf-8")
    assert "@ChildName: amyann" in stamped
    assert "@ChildAge: 5 years 02 months 00 days" in stamped
    assert (target_dir / "kengay" / "kengay.cha").exists()
