from src.corpus_normalizers.suppes_normalizer import process_directory


def test_process_directory_puts_sessions_under_nina(tmp_path):
    source_dir = tmp_path / "Suppes"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "011116.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Suppes|CHI|1;11.16|female|TD||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    dated = (target_dir / "Nina" / "011116.cha").read_text(encoding="utf-8")
    assert "@ChildName: Nina" in dated
    assert "@ChildAge: 1 years 11 months 16 days" in dated
