from src.corpus_normalizers.stoopsmontag_normalizer import process_directory


def test_process_directory_groups_by_visit_and_prefixes_condition(tmp_path):
    source_dir = tmp_path / "StoopsMontag"
    target_dir = tmp_path / "out"

    for condition in ("New", "Owned"):
        folder = source_dir / "11020" / condition
        folder.mkdir(parents=True)
        (folder / "01_Idea.cha").write_text(
            "@Languages:\teng\n"
            "@ID:\teng|StoopsMontag|CHI|||||Target_Child|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "11020").iterdir())
    assert names == ["New_01_Idea.cha", "Owned_01_Idea.cha"]
    content = (target_dir / "11020" / "New_01_Idea.cha").read_text(encoding="utf-8")
    assert "@ChildName:" not in content
    assert "@ChildAge:" not in content
