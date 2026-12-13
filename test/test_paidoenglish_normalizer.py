from src.corpus_normalizers.paidoenglish_normalizer import process_directory


def test_process_directory_reads_chat_and_ignores_phon(tmp_path):
    source_dir = tmp_path / "PaidoEnglish"
    target_dir = tmp_path / "out"

    chat = source_dir / "CHAT" / "2a"
    chat.mkdir(parents=True)
    (chat / "e2at01f321.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|PaidoEnglish|CHI|2;03.|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    phon = source_dir / "Phon" / "2a"
    phon.mkdir(parents=True)
    (phon / "decoy.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|PaidoEnglish|CHI|9;99.99|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "2a" / "e2at01f321.cha").read_text(encoding="utf-8")
    assert "@ChildName: 2a" in stamped
    assert "@ChildAge: 2 years 03 months 00 days" in stamped
    assert not (target_dir / "2a" / "decoy.cha").exists()
