from src.corpus_normalizers.bernstein_normalizer import process_directory


def test_process_directory_merges_children_and_interview_into_one_folder_per_child(tmp_path):
    source_dir = tmp_path / "Bernstein"
    target_dir = tmp_path / "out"

    children_marie = source_dir / "Children" / "Marie"
    interview_marie = source_dir / "Interview" / "Marie"
    children_marie.mkdir(parents=True)
    interview_marie.mkdir(parents=True)

    (children_marie / "010600.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Bernstein|CHI|1;06.|female|TD|MC|Target_Child|||\n",
        encoding="utf-8",
    )
    (interview_marie / "marie1.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Bernstein|CHI|1;05.|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    mother_only = (
        "@Languages:\teng\n"
        "@ID:\teng|Bernstein|MOT||female|||Mother|||\n"
    )
    (children_marie / "mother.cha").write_text(mother_only, encoding="utf-8")

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "Marie").iterdir())
    assert names == ["010600.cha", "marie1.cha", "mother.cha"]

    play = (target_dir / "Marie" / "010600.cha").read_text(encoding="utf-8")
    assert "@ChildName: Marie" in play
    assert "@ChildAge: 1 years 06 months 00 days" in play

    interview = (target_dir / "Marie" / "marie1.cha").read_text(encoding="utf-8")
    assert "@ChildAge: 1 years 05 months 00 days" in interview

    assert (target_dir / "Marie" / "mother.cha").read_text(encoding="utf-8") == mother_only
