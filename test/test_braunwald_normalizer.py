from src.corpus_normalizers.braunwald_normalizer import process_directory


def test_process_directory_keeps_root_and_diary_when_names_collide(tmp_path):
    source_dir = tmp_path / "Braunwald"
    target_dir = tmp_path / "out"
    diary = source_dir / "0diary"
    diary.mkdir(parents=True)

    (source_dir / "010510.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Braunwald|CHI|1;05.10|female|||Target_Child|||\n"
        "*CHI:\troot .\n",
        encoding="utf-8",
    )
    (diary / "010510.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Braunwald|CHI|01;05.10|female|||Target_Child|||\n"
        "*CHI:\tdiary .\n",
        encoding="utf-8",
    )
    (diary / "010301.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Braunwald|CHI|01;03.01|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    without_child = (
        "@Languages:\teng\n"
        "@ID:\teng|Braunwald|PAR0|||||Participant|||\n"
    )
    (source_dir / "020308a.cha").write_text(without_child, encoding="utf-8")

    process_directory(str(source_dir), str(target_dir))

    laura = target_dir / "Laura"
    names = sorted(path.name for path in laura.iterdir())
    assert names == [
        "010510.cha",
        "020308a.cha",
        "0diary_010301.cha",
        "0diary_010510.cha",
    ]

    root = (laura / "010510.cha").read_text(encoding="utf-8")
    assert "@ChildName: Laura" in root
    assert "@ChildAge: 1 years 05 months 10 days" in root
    assert "root" in root

    diary_copy = (laura / "0diary_010510.cha").read_text(encoding="utf-8")
    assert "@ChildAge: 01 years 05 months 10 days" in diary_copy
    assert "diary" in diary_copy

    assert (laura / "020308a.cha").read_text(encoding="utf-8") == without_child
