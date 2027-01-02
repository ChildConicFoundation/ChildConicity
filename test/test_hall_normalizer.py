from src.corpus_normalizers.hall_normalizer import process_directory


def test_process_directory_groups_by_stem_and_leaves_par_only_unstamped(tmp_path):
    source_dir = tmp_path / "Hall"
    target_dir = tmp_path / "out"

    for group, stem in (("BlackPro", "anc"), ("WhiteWork", "boo")):
        folder = source_dir / group
        folder.mkdir(parents=True)
        (folder / f"{stem}.cha").write_text(
            "@Languages:\teng\n"
            "@ID:\teng|Hall|PAR0|||||Participant|||\n"
            "@ID:\teng|Hall|PAR1|||||Participant|||\n",
            encoding="utf-8",
        )

    process_directory(str(source_dir), str(target_dir))

    anc = (target_dir / "anc" / "BlackPro.cha").read_text(encoding="utf-8")
    assert "@ChildAge:" not in anc
    assert (target_dir / "boo" / "WhiteWork.cha").exists()
