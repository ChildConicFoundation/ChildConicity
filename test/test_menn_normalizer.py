from src.corpus_normalizers.menn_normalizer import process_directory


def test_process_directory_reads_flat_chat_and_ignores_phon(tmp_path):
    source_dir = tmp_path / "Menn"
    target_dir = tmp_path / "out"

    chat = source_dir / "CHAT"
    chat.mkdir(parents=True)
    (chat / "010015.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Menn|CHI|1;00.15|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    phon = source_dir / "Phon" / "Menn"
    phon.mkdir(parents=True)
    (phon / "decoy.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Menn|CHI|9;99.99|male|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Jacob" / "010015.cha").read_text(encoding="utf-8")
    assert "@ChildName: Jacob" in stamped
    assert "@ChildAge: 1 years 00 months 15 days" in stamped
    assert not (target_dir / "Jacob" / "decoy.cha").exists()
    assert not (target_dir / "Menn").exists()
