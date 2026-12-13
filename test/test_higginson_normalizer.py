from src.corpus_normalizers.higginson_normalizer import process_directory


def test_process_directory_keeps_april_june_may_child_folders(tmp_path):
    source_dir = tmp_path / "Higginson"
    target_dir = tmp_path / "out"

    june = source_dir / "June"
    june.mkdir(parents=True)
    (june / "june05.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Higginson|CHI|1;05.|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "June" / "june05.cha").read_text(encoding="utf-8")
    assert "@ChildName: June" in stamped
    assert "@ChildAge: 1 years 05 months 00 days" in stamped
