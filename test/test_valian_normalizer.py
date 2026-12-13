from src.corpus_normalizers.valian_normalizer import process_directory


def test_process_directory_groups_by_child_and_session_letter(tmp_path):
    source_dir = tmp_path / "Valian"
    target_dir = tmp_path / "out"
    source_dir.mkdir()
    (source_dir / "01a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Valian|CHI|2;01.03|female|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "01b.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Valian|CHI|2;01.12|female|TD||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "01").iterdir())
    assert names == ["a.cha", "b.cha"]
    dated = (target_dir / "01" / "a.cha").read_text(encoding="utf-8")
    assert "@ChildName: 01" in dated
    assert "@ChildAge: 2 years 01 months 03 days" in dated
