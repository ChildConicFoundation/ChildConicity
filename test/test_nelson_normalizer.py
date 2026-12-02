from src.corpus_normalizers.nelson_normalizer import process_directory


def test_process_directory_puts_flat_sessions_under_emily(tmp_path):
    source_dir = tmp_path / "Nelson"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "010719.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Nelson|CHI|1;07.19|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "011018.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Nelson|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Emily" / "010719.cha").read_text(encoding="utf-8")
    assert "@ChildName: Emily" in stamped
    assert "@ChildAge: 1 years 07 months 19 days" in stamped
    assert "@ChildAge:" not in (target_dir / "Emily" / "011018.cha").read_text(
        encoding="utf-8"
    )
