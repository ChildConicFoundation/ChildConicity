from src.corpus_normalizers.mccune_normalizer import process_directory


def test_process_directory_stamps_chi_ages_and_keeps_par_only(tmp_path):
    source_dir = tmp_path / "McCune"
    target_dir = tmp_path / "out"

    alice = source_dir / "Alice"
    alice.mkdir(parents=True)
    (alice / "010428.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|McCune|CHI|1;04.28|female|||Target_Child|||\n",
        encoding="utf-8",
    )
    (alice / "000908.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|McCune|PAR0|||||Participant|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Alice" / "010428.cha").read_text(encoding="utf-8")
    assert "@ChildName: Alice" in stamped
    assert "@ChildAge: 1 years 04 months 28 days" in stamped
    assert "@ChildAge:" not in (target_dir / "Alice" / "000908.cha").read_text(
        encoding="utf-8"
    )
