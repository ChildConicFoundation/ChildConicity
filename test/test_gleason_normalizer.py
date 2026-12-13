from src.corpus_normalizers.gleason_normalizer import process_directory


def test_process_directory_groups_conditions_under_each_child(tmp_path):
    source_dir = tmp_path / "Gleason"
    target_dir = tmp_path / "out"

    for condition, age in (("Father", "2;01."), ("Dinner", ""), ("Mother", "2;01.")):
        folder = source_dir / condition
        folder.mkdir(parents=True)
        (folder / "andy.cha").write_text(
            "@Languages:\teng\n"
            f"@ID:\teng|Gleason|CHI|{age}|male|||Target_Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "andy").iterdir())
    assert names == ["Dinner.cha", "Father.cha", "Mother.cha"]

    stamped = (target_dir / "andy" / "Father.cha").read_text(encoding="utf-8")
    assert "@ChildName: andy" in stamped
    assert "@ChildAge: 2 years 01 months 00 days" in stamped

    unstamped = (target_dir / "andy" / "Dinner.cha").read_text(encoding="utf-8")
    assert "@ChildAge:" not in unstamped
