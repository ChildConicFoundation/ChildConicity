from src.corpus_normalizers.rowe_normalizer import process_directory


def test_process_directory_groups_by_child_and_dates_from_month_folders(tmp_path):
    source_dir = tmp_path / "Rowe"
    target_dir = tmp_path / "out"

    for age_folder in ("10", "12"):
        folder = source_dir / age_folder
        folder.mkdir(parents=True)
        (folder / "112.cha").write_text(
            "@Languages:\teng\n"
            "@ID:\teng|Rowe|CHI||female|||Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "112").iterdir())
    assert names == ["10.cha", "12.cha"]

    dated = (target_dir / "112" / "10.cha").read_text(encoding="utf-8")
    assert "@ChildName: 112" in dated
    assert "@ChildAge: 0 years 10 months 00 days" in dated
