from src.corpus_normalizers.mcmillan_normalizer import process_directory


def test_process_directory_puts_each_flat_transcript_in_its_own_folder(tmp_path):
    source_dir = tmp_path / "McMillan"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "rachel.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|McMillan|CHI|2;04.|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "triplets.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|McMillan|CHI|2;02.|female|||Target_Child|||\n"
        "@ID:\teng|McMillan|CHI2|2;02.|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "rachel" / "rachel.cha").read_text(encoding="utf-8")
    assert "@ChildName: rachel" in stamped
    assert "@ChildAge: 2 years 04 months 00 days" in stamped
    assert (target_dir / "triplets" / "triplets.cha").exists()
