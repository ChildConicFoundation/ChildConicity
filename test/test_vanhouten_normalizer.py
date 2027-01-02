from src.corpus_normalizers.vanhouten_normalizer import process_directory


def test_process_directory_groups_by_surname_across_age_groups(tmp_path):
    source_dir = tmp_path / "VanHouten"
    target_dir = tmp_path / "out"
    for age_group, condition, stem in (
        ("Twos", "freeplay", "huntf"),
        ("Threes", "teaching", "huntt"),
    ):
        folder = source_dir / age_group / condition
        folder.mkdir(parents=True)
        (folder / f"{stem}.cha").write_text(
            "@Languages:\teng\n"
            "@ID:\teng|VanHouten|CHI|2;06.00|female|||Target_Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "hunt").iterdir())
    assert names == ["Threes_teaching.cha", "Twos_freeplay.cha"]
    dated = (target_dir / "hunt" / "Twos_freeplay.cha").read_text(encoding="utf-8")
    assert "@ChildName: hunt" in dated
    assert "@ChildAge: 2 years 06 months 00 days" in dated
