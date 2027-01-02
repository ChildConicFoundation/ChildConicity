from src.corpus_normalizers.champaign_normalizer import process_directory


def test_process_directory_groups_by_child_and_dates_empty_ages_from_the_folder(tmp_path):
    source_dir = tmp_path / "Champaign"
    target_dir = tmp_path / "out"

    for age_folder, stem, age in (
        ("21P", "57B", "1;09."),
        ("21X", "57B", "1;09."),
        ("21P", "08G", ""),
    ):
        folder = source_dir / age_folder
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stem}.cha").write_text(
            "@Languages:\teng\n"
            f"@ID:\teng|Champaign|CHI|{age}|female|||Target_Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "57B").iterdir())
    assert names == ["21P.cha", "21X.cha"]

    dated = (target_dir / "57B" / "21P.cha").read_text(encoding="utf-8")
    assert "@ChildName: 57B" in dated
    assert "@ChildAge: 1 years 09 months 00 days" in dated

    from_folder = (target_dir / "08G" / "21P.cha").read_text(encoding="utf-8")
    assert "@ChildAge: 1 years 09 months 00 days" in from_folder
