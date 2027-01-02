from src.corpus_normalizers.penney_normalizer import process_directory


def test_process_directory_merges_tasks_under_each_child_and_ignores_phon(tmp_path):
    source_dir = tmp_path / "Penney"
    target_dir = tmp_path / "out"

    for task in ("Narrative", "PictureNaming"):
        folder = source_dir / "CHAT" / task
        folder.mkdir(parents=True)
        (folder / "D05.cha").write_text(
            "@Languages:\teng\n"
            "@ID:\teng|Penney|CHI|6;01.05|male|||Target_Child|||\n",
            encoding="utf-8",
        )

    phon = source_dir / "Phon" / "Narrative"
    phon.mkdir(parents=True)
    (phon / "decoy.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Penney|CHI|9;99.99|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "D05").iterdir())
    assert names == ["Narrative.cha", "PictureNaming.cha"]
    stamped = (target_dir / "D05" / "Narrative.cha").read_text(encoding="utf-8")
    assert "@ChildName: D05" in stamped
    assert "@ChildAge: 6 years 01 months 05 days" in stamped
    assert not (target_dir / "D05" / "decoy.cha").exists()
