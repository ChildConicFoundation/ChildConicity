from src.corpus_normalizers.feldman_normalizer import process_directory


def test_process_directory_keeps_asr_files_unstamped_under_stephen(tmp_path):
    source_dir = tmp_path / "Feldman"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "010201.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Feldman|CHI|1;02.01|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    asr = (
        "@Languages:\teng\n"
        "@ID:\teng|Feldman|PAR1|||||Participant|||\n"
    )
    (source_dir / "020412.cha").write_text(asr, encoding="utf-8")

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Stephen" / "010201.cha").read_text(encoding="utf-8")
    assert "@ChildName: Stephen" in stamped
    assert "@ChildAge: 1 years 02 months 01 days" in stamped

    assert (target_dir / "Stephen" / "020412.cha").read_text(encoding="utf-8") == asr
