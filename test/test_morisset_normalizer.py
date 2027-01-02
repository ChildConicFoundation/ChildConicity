from src.corpus_normalizers.morisset_normalizer import process_directory


def test_process_directory_groups_sites_under_each_child_stem(tmp_path):
    source_dir = tmp_path / "Morisset"
    target_dir = tmp_path / "out"

    seattle = source_dir / "Seattle"
    seattle.mkdir(parents=True)
    (seattle / "702m30.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Morisset|CHI|2;06.|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "702m30" / "Seattle.cha").read_text(encoding="utf-8")
    assert "@ChildName: 702m30" in stamped
    assert "@ChildAge: 2 years 06 months 00 days" in stamped
