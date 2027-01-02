from src.corpus_normalizers.inkelas_normalizer import process_directory


def test_process_directory_reads_chat_and_ignores_phon(tmp_path):
    source_dir = tmp_path / "Inkelas"
    target_dir = tmp_path / "out"

    chat = source_dir / "CHAT" / "E"
    chat.mkdir(parents=True)
    (chat / "000608.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Inkelas|CHI|0;06.08|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    phon = source_dir / "Phon" / "E"
    phon.mkdir(parents=True)
    (phon / "decoy.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Inkelas|CHI|9;99.99|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "E" / "000608.cha").read_text(encoding="utf-8")
    assert "@ChildName: E" in stamped
    assert "@ChildAge: 0 years 06 months 08 days" in stamped
    assert not (target_dir / "E" / "decoy.cha").exists()
