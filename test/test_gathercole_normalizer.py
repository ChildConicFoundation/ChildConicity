from src.corpus_normalizers.gathercole_normalizer import process_directory


def test_process_directory_puts_each_session_in_its_own_folder(tmp_path):
    source_dir = tmp_path / "Gathercole"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "01.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Gathercole|ERN|2;10.|female|||Target_Child|||\n"
        "@ID:\teng|Gathercole|JEF|2;09.|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "02.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Gathercole|LUK|2;11.|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    # No CHI code ⇒ left unstamped; still one folder per session stem.
    assert "@ChildAge:" not in (target_dir / "01" / "01.cha").read_text(encoding="utf-8")
    assert (target_dir / "02" / "02.cha").exists()
