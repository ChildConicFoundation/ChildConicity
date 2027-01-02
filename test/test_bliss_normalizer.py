from src.corpus_normalizers.bliss_normalizer import process_directory


def test_process_directory_puts_each_flat_transcript_in_its_own_child_folder(tmp_path):
    source_dir = tmp_path / "Bliss"
    target_dir = tmp_path / "out"
    source_dir.mkdir()

    (source_dir / "noraimee.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Bliss|CHI|5;04.|female|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "norjusti.cha").write_text(
        "@Languages:\teng\n"
        "@ID:\teng|Bliss|CHI|4;06.|male|TD||Target_Child|||\n",
        encoding="utf-8",
    )
    (source_dir / "0types.txt").write_text("ignore me\n", encoding="utf-8")

    process_directory(str(source_dir), str(target_dir))

    aimee = (target_dir / "noraimee" / "noraimee.cha").read_text(encoding="utf-8")
    assert "@ChildName: noraimee" in aimee
    assert "@ChildAge: 5 years 04 months 00 days" in aimee

    justi = (target_dir / "norjusti" / "norjusti.cha").read_text(encoding="utf-8")
    assert "@ChildName: norjusti" in justi
    assert "@ChildAge: 4 years 06 months 00 days" in justi
