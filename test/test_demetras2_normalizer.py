from src.corpus_normalizers.demetras2_normalizer import process_directory


def test_process_directory_keeps_father_and_mother_copies_with_prefixes(tmp_path):
    source_dir = tmp_path / "Demetras2"
    target_dir = tmp_path / "out"
    father = source_dir / "Jimmy" / "father"
    mother = source_dir / "Jimmy" / "mother"
    father.mkdir(parents=True)
    mother.mkdir(parents=True)

    (father / "020212.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Demetras2|CHI|2;02.12|male|||Child|||\n",
        encoding="utf-8",
    )
    mother_only = (
        "@Languages:\teng\n"
        "@ID:\teng|Demetras2|CHI|||||Child|||\n"
    )
    (mother / "020212.cha").write_text(mother_only, encoding="utf-8")

    process_directory(str(source_dir), str(target_dir))

    names = sorted(path.name for path in (target_dir / "Jimmy").iterdir())
    assert names == ["father_020212.cha", "mother_020212.cha"]

    dated = (target_dir / "Jimmy" / "father_020212.cha").read_text(encoding="utf-8")
    assert "@ChildName: Jimmy" in dated
    assert "@ChildAge: 2 years 02 months 12 days" in dated

    assert (target_dir / "Jimmy" / "mother_020212.cha").read_text(encoding="utf-8") == mother_only
