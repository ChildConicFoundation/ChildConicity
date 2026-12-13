from src.corpus_normalizers.goad_normalizer import process_directory


def test_process_directory_reads_chat_and_ignores_phon(tmp_path):
    source_dir = tmp_path / "Goad"
    target_dir = tmp_path / "out"

    chat = source_dir / "CHAT" / "Julia"
    chat.mkdir(parents=True)
    (chat / "11024.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Goad|CHI|1;10.24|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    phon = source_dir / "Phon" / "Julia"
    phon.mkdir(parents=True)
    (phon / "decoy.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Goad|CHI|9;99.99|female|||Target_Child|||\n",
        encoding="utf-8",
    )

    process_directory(str(source_dir), str(target_dir))

    stamped = (target_dir / "Julia" / "11024.cha").read_text(encoding="utf-8")
    assert "@ChildName: Julia" in stamped
    assert "@ChildAge: 1 years 10 months 24 days" in stamped
    assert not (target_dir / "Julia" / "decoy.cha").exists()
