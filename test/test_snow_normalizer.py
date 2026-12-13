from src.corpus_normalizers.snow_normalizer import process_directory


def test_process_directory_puts_sessions_under_nathaniel(tmp_path):
    source_dir = tmp_path / "Snow"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "020518a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Snow|CHI|2;05.18|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "021100c.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Snow|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    dated = (target_dir / "Nathaniel" / "020518a.cha").read_text(encoding="utf-8")
    assert "@ChildName: Nathaniel" in dated
    assert "@ChildAge: 2 years 05 months 18 days" in dated

    unstamped = (target_dir / "Nathaniel" / "021100c.cha").read_text(encoding="utf-8")
    assert "@ChildName:" not in unstamped
    assert "@ChildAge:" not in unstamped
