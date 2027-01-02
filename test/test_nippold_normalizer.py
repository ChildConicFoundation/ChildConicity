from src.corpus_normalizers.nippold_normalizer import process_directory


def test_process_directory_puts_each_flat_transcript_in_its_own_folder(tmp_path):
    source_dir = tmp_path / "Nippold"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "AF.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Nippold|CHI|13;01.|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "ZM.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Nippold|CHI|14;02.|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "AF" / "AF.cha").read_text(encoding="utf-8")
    assert "@ChildName: AF" in stamped
    assert "@ChildAge: 13 years 01 months 00 days" in stamped
    assert (target_dir / "ZM" / "ZM.cha").exists()
