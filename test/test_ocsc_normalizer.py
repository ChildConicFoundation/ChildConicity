from src.corpus_normalizers.ocsc_normalizer import process_directory


def test_process_directory_groups_age_folders_under_each_child_stem(tmp_path):
    source_dir = tmp_path / "OCSC"
    target_dir = tmp_path / "out"

    age4 = source_dir / "4"
    age4.mkdir(parents=True)
    (age4 / "4001.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|OCSC|CHI|4;01.27|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "4001" / "4.cha").read_text(encoding="utf-8")
    assert "@ChildName: 4001" in stamped
    assert "@ChildAge: 4 years 01 months 27 days" in stamped
