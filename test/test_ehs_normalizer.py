from src.corpus_normalizers.ehs_normalizer import process_directory


def test_process_directory_groups_by_child_and_dates_from_month_folders(tmp_path):
    source_dir = tmp_path / "EHS"
    target_dir = tmp_path / "out"

    for age_folder, stem, age in (
        ("14-mot", "1456", "1;02."),
        ("24-mot", "1456", "1;11.22"),
        ("14-mot", "0758", ""),
        ("nice-mean", "1456", ""),
    ):
        folder = source_dir / age_folder
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stem}.cha").write_text(
            "@Languages:\teng\n"
            f"@ID:\teng|EHS|CHI|{age}|male|||Target_Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "1456").iterdir())
    assert names == ["14-mot.cha", "24-mot.cha", "nice-mean.cha"]

    dated = (target_dir / "1456" / "24-mot.cha").read_text(encoding="utf-8")
    assert "@ChildName: 1456" in dated
    assert "@ChildAge: 1 years 11 months 22 days" in dated

    from_folder = (target_dir / "0758" / "14-mot.cha").read_text(encoding="utf-8")
    assert "@ChildAge: 1 years 02 months 00 days" in from_folder

    unstamped = (target_dir / "1456" / "nice-mean.cha").read_text(encoding="utf-8")
    assert "@ChildAge" not in unstamped
