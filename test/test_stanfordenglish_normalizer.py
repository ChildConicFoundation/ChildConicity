from src.corpus_normalizers.stanfordenglish_normalizer import process_directory


def test_process_directory_reads_chat_and_ignores_phon(tmp_path):
    source_dir = tmp_path / "StanfordEnglish"
    target_dir = tmp_path / "out"

    chat = source_dir / "CHAT" / "deb"
    chat.mkdir(parents=True)
    (chat / "deb00.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|StanfordEnglish|CHI|0;09.17|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    phon = source_dir / "Phon" / "deb"
    phon.mkdir(parents=True)
    (phon / "decoy.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|StanfordEnglish|CHI|9;99.99|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "deb" / "deb00.cha").read_text(encoding="utf-8")
    assert "@ChildName: deb" in stamped
    assert "@ChildAge: 0 years 09 months 17 days" in stamped
    assert not (target_dir / "deb" / "decoy.cha").exists()
