from src.corpus_normalizers.newmanratner_normalizer import process_directory


def test_process_directory_merges_month_and_interview_under_each_child(tmp_path):
    source_dir = tmp_path / "NewmanRatner"
    target_dir = tmp_path / "out"

    month = source_dir / "07"
    interview = source_dir / "Interviews" / "07"
    month.mkdir(parents=True)
    interview.mkdir(parents=True)

    (month / "4269LP.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|NewmanRatner|MOT||female|||Mother|||\n",
        encoding="utf-8",
    )
    (month / "4619WZ.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|NewmanRatner|CHI|0;07.|male|||Target_Child|||\n",
        encoding="utf-8",
    )
    (interview / "4269LP.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|NewmanRatner|MOT||female|||Mother|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    from_folder = (target_dir / "4269LP" / "07.cha").read_text(encoding="utf-8")
    assert "@ChildName: 4269LP" in from_folder
    assert "@ChildAge: 0 years 07 months 00 days" in from_folder

    assert (target_dir / "4269LP" / "Interviews_07.cha").exists()

    stamped = (target_dir / "4619WZ" / "07.cha").read_text(encoding="utf-8")
    assert "@ChildAge: 0 years 07 months 00 days" in stamped
