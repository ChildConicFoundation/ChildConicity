from src.corpus_normalizers.haggerty_normalizer import process_directory


def test_process_directory_puts_the_single_session_under_helen(tmp_path):
    source_dir = tmp_path / "Haggerty"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "haggerty.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Haggerty|CHI|2;07.18|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Helen" / "haggerty.cha").read_text(encoding="utf-8")
    assert "@ChildName: Helen" in stamped
    assert "@ChildAge: 2 years 07 months 18 days" in stamped
