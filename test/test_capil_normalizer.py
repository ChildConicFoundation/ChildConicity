from src.corpus_normalizers.capil_normalizer import process_directory


def test_process_directory_retargets_child_spk_and_leaves_adults_unstamped(tmp_path):
    source_dir = tmp_path / "CAPIL"
    target_dir = tmp_path / "out"
    (source_dir / "child").mkdir(parents=True)
    (source_dir / "adult").mkdir(parents=True)

    child = (
        "@Languages:\teng\n"
        "@Participants:\tSPK Speaker\n"
        "@ID:\teng|CAPIL|SPK|5;06.|female||Multiple|Speaker|||\n"
        "*SPK:\thello .\n"
    )
    adult = (
        "@Languages:\teng\n"
        "@Participants:\tSPK Speaker\n"
        "@ID:\teng|CAPIL|SPK|19;00.|female||Multiple|Speaker|||\n"
        "*SPK:\tadult .\n"
    )
    (source_dir / "child" / "21-66F_Artist.cha").write_text(child, encoding="utf-8")
    (source_dir / "adult" / "21-19F_Expos.cha").write_text(adult, encoding="utf-8")

    process_directory(str(source_dir), str(target_dir))

    child_out = (target_dir / "child_21" / "21-66F_Artist.cha").read_text(encoding="utf-8")
    assert "@Participants:\tCHI Target_Child" in child_out
    assert "|CAPIL|CHI|5;06.|" in child_out
    assert "*CHI:\thello ." in child_out
    assert "@ChildName: child_21" in child_out
    assert "@ChildAge: 5 years 06 months 00 days" in child_out

    adult_out = (target_dir / "adult_21" / "21-19F_Expos.cha").read_text(encoding="utf-8")
    assert adult_out == adult
    assert "@ChildAge" not in adult_out
