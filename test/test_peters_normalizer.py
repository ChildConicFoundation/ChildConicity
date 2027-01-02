from src.corpus_normalizers.peters_normalizer import process_directory


def test_process_directory_puts_flat_sessions_under_seth(tmp_path):
    source_dir = tmp_path / "Peters"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "010327a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Peters|CHI|1;03.27|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "020103a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Peters|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Seth" / "010327a.cha").read_text(encoding="utf-8")
    assert "@ChildName: Seth" in stamped
    assert "@ChildAge: 1 years 03 months 27 days" in stamped
    assert "@ChildAge:" not in (target_dir / "Seth" / "020103a.cha").read_text(
        encoding="utf-8"
    )
