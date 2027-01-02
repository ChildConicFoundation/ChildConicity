from src.corpus_normalizers.rollins_normalizer import process_directory


def test_process_directory_groups_by_letter_id_and_dates_from_month_suffix(tmp_path):
    source_dir = tmp_path / "Rollins"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "af06.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Rollins|MOT|||||Mother|||\n",
        encoding="utf-8",
    )
    (source_dir / "af12.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Rollins|CHI|||||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "jw12a.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Rollins|MOT|||||Mother|||\n",
        encoding="utf-8",
    )
    (source_dir / "jw12b.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Rollins|MOT|||||Mother|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "af").iterdir())
    assert names == ["06.cha", "12.cha"]

    dated = (target_dir / "af" / "06.cha").read_text(encoding="utf-8")
    assert "@ChildName: af" in dated
    assert "@ChildAge: 0 years 06 months 00 days" in dated

    assert (target_dir / "jw" / "12a.cha").exists()
    assert (target_dir / "jw" / "12b.cha").exists()
