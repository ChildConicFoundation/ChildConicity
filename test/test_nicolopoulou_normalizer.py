from src.corpus_normalizers.nicolopoulou_normalizer import process_directory


def test_process_directory_groups_by_full_stem_across_studies(tmp_path):
    source_dir = tmp_path / "Nicolopoulou"
    target_dir = tmp_path / "out"

    for study, stem, age in (
        ("MP93", "MP93_01kai_2", "3;04.12"),
        ("MP94", "MP94_22Kai_2", "4;01."),
    ):
        folder = source_dir / study
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{stem}.cha").write_text(
            "@Languages:\teng\n"
            f"@ID:\teng|Nicolopoulou|CHI|{age}|female|||Target_Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "MP93_01kai_2" / "MP93.cha").read_text(encoding="utf-8")
    assert "@ChildName: MP93_01kai_2" in stamped
    assert "@ChildAge: 3 years 04 months 12 days" in stamped
    assert (target_dir / "MP94_22Kai_2" / "MP94.cha").exists()
